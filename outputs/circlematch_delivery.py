"""Public-response caching and bounded, credential-free delivery diagnostics."""
from collections import defaultdict, OrderedDict
import gzip
import hashlib
import ipaddress
import json
import os
import re
import threading
import time
from urllib.parse import parse_qsl, urlsplit
from circlematch_region_traffic import RegionTraffic, REGION_PRODUCTS, WINDOW as REGION_WINDOW

PUBLIC_LISTINGS = {'/', '/events', '/venues', '/circles', '/social', '/social/circles',
                   '/sports', '/social/sports', '/regions', '/guides'}
PUBLIC_INFORMATION = {'/privacy', '/terms', '/operator', '/about-data', '/contact'}
CRAWLER_ENTRY_PAGES = {'/signin', '/settings'}
CRAWLER_PUBLIC_CATALOGS = {'/api/venues', '/api/tennis-courts'}
# These are self-declared products, not authenticated identities. Keep the
# robots.txt opt-out and the origin policy in sync. Search and previews use
# different product tokens and keep their existing limits.
TRAINING_BOTS = ('GPTBot', 'meta-externalagent')
TRAINING_PRODUCT = re.compile(
    r'(?<![a-z0-9_-])(?:' + '|'.join(map(re.escape, TRAINING_BOTS)) + r')(?![a-z0-9_-])',
    re.IGNORECASE | re.ASCII)
# Shared only by nonessential automated crawlers, never ordinary visitors.
CRAWLER_REQUESTS_PER_MINUTE = 2
CRAWLER_REQUESTS_PER_DAY = 120
CRAWLER_BODY_BYTES_PER_DAY = 2 * 1024 * 1024
SEARCH_CRAWLER_REQUESTS_PER_DAY = 600
SEARCH_CRAWLER_BODY_BYTES_PER_DAY = 20 * 1024 * 1024
GUARD_DECISIONS = {'not_target', 'exempt_cookie', 'exempt_authorization',
                   'protected_search', 'protected_service', 'user_preview',
                   'limited_allowed', 'limited_denied', 'training_denied',
                   'region_sequence_denied', 'region_seo_denied', 'region_googleother_denied'}
DELIVERY_ENCODINGS = {'identity', 'gzip', 'other'}
LIMIT_REASONS = {'none', 'minute', 'daily', 'family'}
COMPRESSIBLE_TYPES = {'text/html', 'text/css', 'text/javascript', 'application/javascript',
                      'application/json', 'application/xml', 'text/plain', 'image/svg+xml'}


def public_listing(path):
    return urlsplit(path).path in PUBLIC_LISTINGS


def public_document(path):
    path = urlsplit(path).path
    parts = path.split('/')
    return (path in PUBLIC_LISTINGS or path in PUBLIC_INFORMATION
            or (len(parts) == 3 and parts[1] in {'circles', 'guides'} and bool(parts[2])))


DIRECTORY_FILTERS = {'sport', 'region', 'prefecture', 'audience', 'tab', 'page', 'places', 'c_map'}
VENUE_FILTERS = {'area', 'municipality', 'sort', 'page', 'places', 'facility_kind',
                 'venue_type', 'operator_type', 'registration', 'open_from', 'open_until',
                 'night_lighting', 'indoor', 'show_suspended', 'map', 'price_status', 'price_max',
                 'booking_channel'}


def listing_policy(target):
    """Return a bounded diagnostic label and optional edge TTL. Never change the cache key."""
    url = urlsplit(target)
    if url.path not in {'/', '/venues'}:
        return 'other', None
    if not url.query:
        return ('home', 300) if url.path == '/' else ('venues', 3600)
    if len(url.query) > 1024:
        return 'long_query', None
    try:
        pairs = parse_qsl(url.query, keep_blank_values=True, max_num_fields=32,
                          strict_parsing=True, errors='strict')
    except ValueError:
        return 'nonstandard', None
    query = dict(pairs)
    if len(query) != len(pairs):
        return 'repeated_fields', None
    if query.keys() & {'q', 'v_q', 'name', 'v_name'}:
        return 'keyword', None
    if url.path == '/venues':
        if all(k in DIRECTORY_FILTERS or k.removeprefix('v_') in VENUE_FILTERS for k in query):
            if query.keys() & {'map', 'v_map', 'places', 'v_places'}:
                return 'venue_map', 3600
            return 'venue_filter', 3600
    elif query.keys() <= DIRECTORY_FILTERS:
        if query.get('tab') == 'db':
            if query.keys() & {'places', 'c_map'}:
                return 'db_map', 300
            return 'db', 300
        return 'events_or_region', None
    return 'other_query', None


def accepts_gzip(header):
    wildcard = False
    for value in header.lower().split(','):
        encoding, *parameters = value.strip().split(';')
        quality = 1.0
        for parameter in parameters:
            key, _, number = parameter.strip().partition('=')
            if key == 'q':
                try:
                    quality = float(number)
                except ValueError:
                    quality = 0
        if encoding == 'gzip':
            return 0 < quality <= 1
        if encoding == '*':
            wildcard = 0 < quality <= 1
    return wildcard


def etag(body):
    return '"' + hashlib.sha256(body).hexdigest() + '"'


def unchanged(header, tag):
    return any(value.strip().removeprefix('W/') in {tag, '*'} for value in header.split(','))


def route_group(path):
    path = urlsplit(path).path
    if path.startswith('/assets/'):
        extension = path.rsplit('.', 1)[-1]
        return '/assets/' + (extension if extension in {'css', 'js', 'json', 'png', 'webp', 'svg', 'woff2'} else 'other')
    if path in PUBLIC_LISTINGS | PUBLIC_INFORMATION | {'/api/venues', '/api/tennis-courts', '/healthz',
                '/api/circles', '/api/circle-stats', '/api/region-counts',
                '/api/events', '/robots.txt', '/sitemap.xml', '/ads.txt',
                '/circles', '/social', '/social/circles', '/sports', '/social/sports',
                '/regions', '/guides', '/operator', '/about-data', '/contact',
                '/signin', '/settings', '/representative', '/mypage', '/notifications', '/payments'}:
        return path
    if path.startswith('/events/'):
        return '/events/:event'
    if path.startswith('/guides/'):
        return '/guides/:article'
    if path.startswith('/circles/'):
        return '/circles/:profile'
    if path.startswith('/api/'):
        return '/api/other'
    return '/other'


def client_group(user_agent):
    agent = user_agent.lower()
    if 'circlematch-access-check' in agent:
        return 'release-check'
    if any(word in agent for word in ('circlematchcontactresearch', 'circlematchdatabot', 'circlematchbot')):
        return 'research'
    if any(word in agent for word in ('render/', 'render-health', 'go-http-client')):
        return 'health-or-go-client'
    for family, words in (
            ('google', ('googlebot', 'adsbot-google', 'mediapartners-google')),
            ('bing', ('bingbot', 'bingpreview')),
            ('apple', ('applebot',)),
            ('openai', ('gptbot', 'oai-searchbot', 'chatgpt-user')),
            ('meta', ('meta-external', 'facebookexternalhit', 'meta-webindexer')),
            ('ahrefs', ('ahrefsbot',)), ('semrush', ('semrushbot',)),
            ('bytespider', ('bytespider',)), ('mj12', ('mj12bot',))):
        if any(word in agent for word in words):
            return family + '-crawler'
    if any(word in agent for word in ('bot', 'crawler', 'spider')):
        return 'crawler'
    if any(word in agent for word in ('python', 'curl', 'wget', 'node', 'undici', 'codex')):
        return 'script'
    return 'browser' if 'mozilla/' in agent else 'other'


def crawler_kind(user_agent):
    """Fixed, self-declared purpose labels; a UA is not proof of identity."""
    agent = user_agent.lower()
    family = client_group(user_agent)
    if family in {'release-check', 'research', 'health-or-go-client'}:
        return 'service'
    # Restricted purposes take precedence over conflicting, appended tokens.
    for token, kind in (
            ('gptbot', 'openai-training'), ('meta-externalagent', 'meta-training'),
            ('meta-externalads', 'meta-ads'), ('oai-searchbot', 'openai-search'),
            ('chatgpt-user', 'openai-user-fetch'), ('oai-adsbot', 'openai-ad-check'),
            ('meta-webindexer', 'meta-search'), ('meta-externalfetcher', 'meta-user-fetch'),
            ('facebookexternalhit', 'meta-preview')):
        if token in agent:
            return kind
    if family in {'google-crawler', 'bing-crawler', 'apple-crawler'}:
        return 'search'
    if family in {'ahrefs-crawler', 'semrush-crawler', 'bytespider-crawler', 'mj12-crawler'}:
        return 'seo-crawl'
    if family == 'crawler' or family.endswith('-crawler'):
        return 'generic-crawl'
    return family if family in {'browser', 'script'} else 'other'


def host_group(host_header):
    """Only fixed labels leave this function; never log the raw Host value."""
    if not isinstance(host_header, str):
        return 'other'
    authority = host_header.strip().lower()
    if (not authority or any(char in authority for char in '/?#@')
            or any(char.isspace() for char in authority)):
        return 'other'
    try:
        parsed = urlsplit('//' + authority)
        port = parsed.port
        if port is not None and not 1 <= port <= 65535:
            return 'other'
        hostname = parsed.hostname
    except ValueError:
        return 'other'
    if hostname in {'circle-match.jp', 'www.circle-match.jp'}:
        return 'custom-domain'
    if hostname == 'circle-match.onrender.com':
        return 'default-onrender'
    return 'other'


class DeliveryStats:
    def __init__(self, interval=60, clock=time.monotonic, emit=None):
        self.interval, self.clock = interval, clock
        self.emit = emit or (lambda value: print(json.dumps(value, separators=(',', ':')), flush=True))
        self.lock = threading.Lock()
        self.since = clock()
        self.rows = defaultdict(lambda: [0, 0, 0, 0, 0])

    def record(self, path, status, size, user_agent, decision='not_target',
               encoding='identity', limit='none', host='', duration_ms=0):
        # Keep the original four-argument API, and never copy arbitrary labels.
        decision = decision if decision in GUARD_DECISIONS else 'not_target'
        encoding = encoding if encoding in DELIVERY_ENCODINGS else 'other'
        limit = limit if limit in LIMIT_REASONS else 'none'
        listing, _ = listing_policy(path)
        with self.lock:
            key = (route_group(path), int(status), client_group(user_agent),
                   crawler_kind(user_agent), decision, encoding, limit, host_group(host), listing)
            self.rows[key][0] += 1
            self.rows[key][1] += max(0, int(size))
            duration_ms = max(0, int(duration_ms))
            self.rows[key][2] += duration_ms
            self.rows[key][3] = max(self.rows[key][3], duration_ms)
            self.rows[key][4] += int(duration_ms >= 1000)
            if self.clock() - self.since < self.interval:
                return
            report = {'type': 'delivery_summary', 'seconds': round(self.clock() - self.since),
                      'rows': [{'route': key[0], 'status': key[1], 'client': key[2],
                                'requests': value[0], 'body_bytes': value[1],
                                'duration_ms_total': value[2], 'duration_ms_max': value[3],
                                'slow_requests': value[4],
                                'crawler': key[3], 'guard': key[4],
                                'encoding': key[5], 'limit': key[6], 'host': key[7], 'listing': key[8]}
                               for key, value in sorted(self.rows.items())]}
            self.rows.clear()
            self.since = self.clock()
        # Diagnostics must never interrupt a login, application or webhook.
        try:
            self.emit(report)
        except Exception:
            pass


class CatalogLimiter:
    """Only public catalog GETs are limited; no account or payment routes enter here."""
    def __init__(self, clock=time.monotonic, capacity=4096, limits=(30, 240)):
        self.clock, self.capacity = clock, capacity
        self.limits = limits
        self.lock = threading.Lock()
        self.clients = OrderedDict()

    def allow(self, address, paginated):
        now = self.clock()
        with self.lock:
            key = (address, bool(paginated))
            limit = self.limits[int(bool(paginated))]
            tokens, updated = self.clients.pop(key, (limit, now))
            tokens = min(limit, tokens + (now - updated) * limit / 60)
            allowed = tokens >= 1
            self.clients[key] = (tokens - int(allowed), now)
            while len(self.clients) > self.capacity:
                self.clients.popitem(last=False)
            return allowed


class CrawlerDailyBudget:
    """UTC-day, process-local budget for the restricted crawler pool.

    Counts admissions and actual response-body writes, not headers. In-flight
    responses can cross the byte threshold; restarting this process resets it.
    This is a backstop, not a durable provider billing or monthly spending cap.
    """
    def __init__(self, clock=time.time, requests=CRAWLER_REQUESTS_PER_DAY,
                 body_bytes=CRAWLER_BODY_BYTES_PER_DAY):
        self.clock, self.request_limit, self.byte_limit = clock, requests, body_bytes
        self.lock = threading.Lock()
        self.day = int(clock() // 86400)
        self.requests = self.body_bytes = 0

    def _roll_day(self):
        day = int(self.clock() // 86400)
        # A backwards clock correction must not grant another daily budget.
        if day > self.day:
            self.day = day
            self.requests = self.body_bytes = 0

    def allow(self):
        with self.lock:
            self._roll_day()
            if self.requests >= self.request_limit or self.body_bytes >= self.byte_limit:
                return False
            self.requests += 1
            return True

    def record_body(self, size):
        with self.lock:
            self._roll_day()
            self.body_bytes += max(0, int(size))

    def retry_after(self):
        with self.lock:
            self._roll_day()
            return max(1, (self.day + 1) * 86400 - int(self.clock()))


def client_address(peer, forwarded='', on_render=False, connecting_ip=''):
    # Public Render traffic traverses Cloudflare. Its overwritten client header
    # avoids grouping unrelated users under a shared proxy address. If proxy
    # provenance is ambiguous, fail open instead of limiting the whole site.
    if on_render:
        candidate = connecting_ip or (forwarded.strip() if ',' not in forwarded else '')
        if not candidate:
            return None
    else:
        candidate = peer
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


class _MeteredWriter:
    def __init__(self, writer, handler):
        self.writer, self.handler = writer, handler

    def write(self, value):
        result = self.writer.write(value)
        if getattr(self.handler, '_delivery_body', False):
            self.handler._delivery_bytes += len(value) if result is None else result
        return result

    def __getattr__(self, name):
        return getattr(self.writer, name)


STATS = DeliveryStats()
REGION_TRAFFIC = RegionTraffic()
LIMITER = CatalogLimiter()
CRAWLER_LIMITER = CatalogLimiter(limits=(CRAWLER_REQUESTS_PER_MINUTE,) * 2)
CRAWLER_DAILY_BUDGET = CrawlerDailyBudget()
# Keep the old aggregate family ceiling. Splitting purposes must not increase it.
CRAWLER_FAMILY_LIMITER = CatalogLimiter(limits=(20, 20))
SEARCH_CRAWLER_LIMITER = CatalogLimiter(limits=(2, 2))
SEARCH_CRAWLER_DAILY_BUDGET = CrawlerDailyBudget(
    requests=SEARCH_CRAWLER_REQUESTS_PER_DAY,
    body_bytes=SEARCH_CRAWLER_BODY_BYTES_PER_DAY)


def local_nginx():
    return os.getenv('CIRCLEMATCH_LOOPBACK_PROXY') == 'nginx'


def enforce_public_limits():
    return bool(os.environ.get('RENDER')) or local_nginx()


class DeliveryMixin:
    def setup(self):
        super().setup()
        self.wfile = _MeteredWriter(self.wfile, self)

    def handle_one_request(self):
        started = time.monotonic()
        self._delivery_status = None
        self._delivery_body = False
        self._delivery_bytes = 0
        self._delivery_guard = 'not_target'
        self._delivery_encoding = 'identity'
        self._delivery_limit = 'none'
        self._delivery_daily_budget = None
        try:
            return super().handle_one_request()
        finally:
            if self._delivery_daily_budget is not None:
                try:
                    self._delivery_daily_budget.record_body(self._delivery_bytes)
                except Exception:
                    pass
            if self._delivery_status is not None:
                try:
                    STATS.record(getattr(self, 'path', ''), self._delivery_status,
                                 self._delivery_bytes, self.headers.get('User-Agent', ''),
                                 decision=self._delivery_guard, encoding=self._delivery_encoding,
                                 limit=self._delivery_limit, host=self.headers.get('Host', ''),
                                 duration_ms=(time.monotonic() - started) * 1000)
                except Exception:
                    pass

    def send_response(self, code, message=None):
        self._delivery_status = code
        return super().send_response(code, message)

    def send_header(self, keyword, value):
        if keyword.lower() == 'content-encoding':
            self._delivery_encoding = 'gzip' if value.lower() == 'gzip' else 'other'
        return super().send_header(keyword, value)

    def end_headers(self):
        super().end_headers()
        self._delivery_body = True

    def send_public(self, body, content_type, max_age=300, encoding=None, vary=None, edge_age=None):
        if content_type.partition(';')[0] in COMPRESSIBLE_TYPES:
            varies = [value.strip() for value in (vary or '').split(',') if value.strip()]
            if 'accept-encoding' not in {value.lower() for value in varies}:
                varies.append('Accept-Encoding')
            vary = ', '.join(varies)
            if not encoding and accepts_gzip(self.headers.get('Accept-Encoding', '')):
                body = gzip.compress(body, compresslevel=6, mtime=0)
                encoding = 'gzip'
        tag = etag(body)
        same = unchanged(self.headers.get('If-None-Match', ''), tag)
        self.send_response(304 if same else 200)
        self.send_header('Cache-Control', f'public, max-age={max_age}, must-revalidate')
        if edge_age is not None:
            self.send_header('CDN-Cache-Control', f'public, max-age={edge_age}, must-revalidate')
        self.send_header('ETag', tag)
        if vary:
            self.send_header('Vary', vary)
        if encoding:
            self.send_header('Content-Encoding', encoding)
        if not same:
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if not same:
            self.wfile.write(body)

    def send_anonymous_listing(self, body):
        # Profile contact consent/visibility must be rechecked on each request.
        max_age = 0 if urlsplit(self.path).path.startswith('/circles/') else 60
        edge_age = None
        if (self.command == 'GET' and 'Cookie' not in self.headers
                and 'Authorization' not in self.headers
                and '取得できませんでした'.encode() not in body):
            _, edge_age = listing_policy(self.path)
        self.send_public(body, 'text/html; charset=utf-8', max_age=max_age,
                         vary='Cookie, Authorization, Accept-Encoding', edge_age=edge_age)

    def request_peer(self):
        peer = self.client_address[0]
        if local_nginx() and peer == '127.0.0.1':
            # Only the dedicated loopback proxy may supply this header.
            addresses = self.headers.get_all('X-Real-IP', [])
            if len(addresses) == 1 and '%' not in addresses[0]:
                return client_address(addresses[0].strip()) or peer
        return peer

    def observed_client(self):
        if local_nginx():
            return self.request_peer()
        return client_address(self.client_address[0], self.headers.get('X-Forwarded-For', ''),
                              True, self.headers.get('CF-Connecting-IP', ''))

    def public_crawler_allowed(self):
        path = urlsplit(self.path).path
        if getattr(self, 'command', 'GET') != 'GET' or not enforce_public_limits():
            self._delivery_guard = 'not_target'
            return True
        agent = self.headers.get('User-Agent', '')
        # Refuse before generating the page, looking up assets, or charging a
        # shared rate budget. A cookie or conditional GET must not undo opt-out.
        if path not in {'/robots.txt', '/healthz'} and TRAINING_PRODUCT.search(agent):
            self._delivery_guard = 'training_denied'
            self.send_response(403)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('CDN-Cache-Control', 'no-store')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return False
        public_asset = path.startswith('/assets/')
        limited_path = (public_document(self.path) or public_asset
                        or path in CRAWLER_ENTRY_PAGES | CRAWLER_PUBLIC_CATALOGS)
        if not limited_path:
            self._delivery_guard = 'not_target'
            return True
        if path == '/' and listing_policy(self.path)[0] == 'db_map':
            try:
                decision = REGION_TRAFFIC.check(self.path, self.headers, self.observed_client(),
                                                crawler_kind(agent))
            except Exception:
                decision = 'pass'  # A diagnostics failure must never break a search.
            if decision in {'sequence', 'seo', 'googleother'}:
                self._delivery_guard = 'region_' + decision + '_denied'
                self.send_response(429 if decision == 'sequence' else 403)
                if decision == 'sequence':
                    self.send_header('Retry-After', str(REGION_WINDOW))
                self.send_header('Cache-Control', 'private, no-store')
                self.send_header('CDN-Cache-Control', 'no-store')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return False
        if self.headers.get('Cookie'):
            self._delivery_guard = 'exempt_cookie'
            return True
        if self.headers.get('Authorization'):
            self._delivery_guard = 'exempt_authorization'
            return True
        family, kind = client_group(agent), crawler_kind(agent)
        # Assets previously had no crawler guard. Extend only the automated
        # pools; user fetches/previews and ordinary traffic keep that behavior.
        if public_asset and kind not in {
                'openai-training', 'meta-training', 'meta-ads', 'seo-crawl',
                'generic-crawl', 'openai-search', 'meta-search'}:
            self._delivery_guard = 'not_target'
            return True
        if kind == 'search':
            # These three search families were already exempt before this change.
            self._delivery_guard = 'protected_search'
            return True
        if kind == 'service':
            self._delivery_guard = 'protected_service'
            return True
        if not (family == 'crawler' or family.endswith('-crawler')):
            self._delivery_guard = 'not_target'
            return True

        budget = None
        limiter = None
        if kind in {'openai-search', 'meta-search'}:
            decision = 'protected_search'
            limiter, budget = SEARCH_CRAWLER_LIMITER, SEARCH_CRAWLER_DAILY_BUDGET
        elif kind in {'openai-user-fetch', 'meta-user-fetch', 'meta-preview'}:
            decision = 'user_preview'
        elif kind == 'openai-ad-check':
            decision = 'protected_service'
        else:
            decision = 'limited_allowed'
            limiter, budget = CRAWLER_LIMITER, CRAWLER_DAILY_BUDGET

        # Source-address rotation does not mint new tokens. Purpose-specific
        # throttles come first so rejected training floods cannot drain shares.
        if limiter is not None and not limiter.allow(family, False):
            self._delivery_guard, self._delivery_limit = 'limited_denied', 'minute'
            self.send_rate_limit('crawler_rate_limit', 30)
            return False
        # User fetches/previews keep the legacy ceiling instead of becoming
        # unlimited when their purpose is separated from automated crawling.
        if not CRAWLER_FAMILY_LIMITER.allow(family, False):
            self._delivery_guard, self._delivery_limit = 'limited_denied', 'family'
            self.send_rate_limit('crawler_rate_limit', 3)
            return False
        if budget is not None and not budget.allow():
            self._delivery_guard, self._delivery_limit = 'limited_denied', 'daily'
            self.send_rate_limit('crawler_daily_budget', budget.retry_after())
            return False
        self._delivery_guard = decision
        self._delivery_daily_budget = budget
        return True

    def send_rate_limit(self, code, retry):
        body = json.dumps({'error': code, 'retry_after': retry}, separators=(',', ':')).encode()
        self.send_response(429)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Retry-After', str(retry))
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def catalog_allowed(self, paginated):
        if not enforce_public_limits():
            return True
        address = self.observed_client()
        if address is None or LIMITER.allow(address, paginated):
            return True
        self.send_rate_limit('catalog_rate_limit', 2)
        return False


