"""Check local proxy header normalization and preserve public rate limits."""
import os
from email.message import Message
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'outputs'))
import circlematch_delivery as delivery


class ProxyTest(TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {'RENDER': '', 'CIRCLEMATCH_LOOPBACK_PROXY': 'nginx'}))
        self.h = delivery.DeliveryMixin()
        self.h.client_address = ('127.0.0.1', 38000)
        self.h.headers = Message()
        self.h.headers['X-Forwarded-For'] = '198.51.100.21, 198.51.100.22'
        self.h.headers['CF-Connecting-IP'] = '198.51.100.23'

    def test_distinguish_clients(self):
        self.h.headers['X-Real-IP'] = '192.0.2.1'
        self.assertEqual(self.h.request_peer(), '192.0.2.1')
        self.assertEqual(self.h.observed_client(), '192.0.2.1')
        self.h.headers.replace_header('X-Real-IP', '2001:db8:0::1')
        self.assertEqual(self.h.request_peer(), '2001:db8::1')

    def test_other_origins_ignored(self):
        self.h.headers['X-Real-IP'] = '192.0.2.1'
        self.h.client_address = ('192.0.2.3', 38000)
        self.assertEqual(self.h.request_peer(), '192.0.2.3')

    def test_fallback(self):
        self.assertEqual(self.h.request_peer(), '127.0.0.1')
        self.h.headers['X-Real-IP'] = 'unknown'
        self.assertEqual(self.h.request_peer(), '127.0.0.1')
        self.h.headers['X-Real-IP'] = '192.0.2.1'
        self.assertEqual(self.h.request_peer(), '127.0.0.1')

    def test_vps_limits(self):
        self.assertTrue(delivery.enforce_public_limits())
        self.h.headers['X-Real-IP'] = '192.0.2.1'
        with patch.object(delivery.LIMITER, 'allow', return_value=True) as allow:
            self.assertTrue(self.h.catalog_allowed(True))
            allow.assert_called_once_with('192.0.2.1', True)

    def test_render_unchanged(self):
        self.h.headers['X-Real-IP'] = '192.0.2.1'
        os.environ['CIRCLEMATCH_LOOPBACK_PROXY'] = ''
        self.assertFalse(delivery.enforce_public_limits())
        os.environ['RENDER'] = 'true'
        self.assertTrue(delivery.enforce_public_limits())
        self.assertEqual(self.h.request_peer(), '127.0.0.1')
        self.assertEqual(self.h.observed_client(), '198.51.100.23')
