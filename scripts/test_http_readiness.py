"""Readiness must not compete with catalog work or repeat a lost response."""
import http.client
import json
import os
import sqlite3
import sys
import threading
from types import SimpleNamespace
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'outputs'))
import circlematch_db_app as app
import circlematch_delivery as delivery


class ReadinessTests(unittest.TestCase):
    def test_health_avoids_db_and_summary_even_when_catalog_is_unavailable(self):
        with patch.object(app, 'connect', side_effect=AssertionError('database touched')), \
             patch.object(app, 'summary', side_effect=AssertionError('catalog touched')), \
             patch.dict(os.environ, {'RENDER_GIT_COMMIT': 'test-revision'}):
            server = app.CircleMatchHTTPServer(('127.0.0.1', 0), app.Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection('127.0.0.1', server.server_port, timeout=1)
                conn.request('GET', '/healthz')
                response = conn.getresponse()
                self.assertEqual(response.status, 200)
                self.assertEqual(json.loads(response.read()),
                                 {'ok': True, 'check': 'http', 'revision': 'test-revision'})
                self.assertIn('no-store', response.getheader('Cache-Control'))
                conn.close()
                self.assertEqual(server.request_queue_size, 128)
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=3)

    def test_disconnected_health_does_not_attempt_another_response(self):
        handler = object.__new__(app.Handler)
        handler.path = '/healthz'
        with patch.object(handler, 'send_json', side_effect=BrokenPipeError) as send:
            handler.do_GET()
        self.assertTrue(handler.close_connection)
        self.assertEqual(send.call_count, 1)

    def test_summary_api_still_returns_catalog_counts(self):
        handler = object.__new__(app.Handler)
        handler.path = '/api/summary'
        with patch.object(app, 'summary', return_value={'circles': 123}) as summary, \
             patch.object(handler, 'send_json') as send:
            handler.do_GET()
        summary.assert_called_once()
        self.assertEqual(send.call_args.args[0], {'circles': 123})

    def test_latency_is_bounded_aggregate_without_query_or_credentials(self):
        reports = []
        now = [0]
        stats = delivery.DeliveryStats(interval=60, clock=lambda: now[0], emit=reports.append)
        stats.record('/events/private-id/guest?token=secret', 200, 10, 'Mozilla/5.0', duration_ms=1200)
        now[0] = 60
        stats.record('/events/another-id/guest', 200, 20, 'Mozilla/5.0', duration_ms=25)
        row = reports[0]['rows'][0]
        self.assertEqual(row['route'], '/events/:event')
        self.assertEqual((row['requests'], row['duration_ms_total'], row['duration_ms_max'], row['slow_requests']),
                         (2, 1225, 1200, 1))
        for secret in ('private-id', 'another-id', 'secret', 'token'):
            self.assertNotIn(secret, json.dumps(reports))

    def test_worker_error_diagnostics_do_not_copy_error_content(self):
        stop = threading.Event()
        messages = []
        def record(message):
            messages.append(message)
            stop.set()
        with patch.object(app, 'threading', SimpleNamespace(Event=lambda: stop, Thread=threading.Thread)), \
             patch.object(app, 'connect'), patch.object(app.login_security, 'prune'), \
             patch.object(app, 'process_attendance_reminders'), \
             patch.object(app, 'process_event_email', side_effect=sqlite3.OperationalError('private@example.test')), \
             patch.object(app, 'log', side_effect=record):
            _, thread = app.start_event_email_worker()
            thread.join(timeout=2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(len(messages), 1)
        self.assertIn('stage=email_outbox', messages[0])
        self.assertNotIn('private@example.test', messages[0])


if __name__ == '__main__':
    unittest.main()
