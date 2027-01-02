"""Bounded, anonymous measurements for the regional directory (not the map API)."""
from collections import Counter, OrderedDict
import json
import re
import threading
import time
from urllib.parse import parse_qsl, urlsplit


# These are positive reasons to leave a navigation alone. Missing a header
# is never sufficient evidence to block a visitor.
PROTECTED = ('Cookie', 'Authorization', 'Referer', 'Origin', 'If-None-Match',
             'If-Modified-Since', 'Sec-Fetch-User', 'Sec-Fetch-Mode', 'Sec-Fetch-Site',
             'Sec-Fetch-Dest', 'Sec-CH-UA', 'Upgrade-Insecure-Requests',
             'X-Requested-With', 'Accept-Language', 'Purpose', 'Sec-Purpose')
# A validator alone is not a navigation when a client explicitly names
# GoogleOther. Keep validators as an exemption for unclassified browsers.
VALIDATORS = ('If-None-Match', 'If-Modified-Since')
OTHER_EXEMPT = tuple(k for k in PROTECTED if k not in VALIDATORS)
SEARCH = ('google', 'bing', 'applebot', 'duckduck', 'yahoo', 'yandex', 'baidu',
          'oai-searchbot', 'chatgpt-user', 'meta-webindexer')
REGION_PRODUCTS = ('GoogleOther', 'AhrefsBot', 'SemrushBot', 'Bytespider', 'MJ12bot')
GOOGLE_OTHER = re.compile(r'(?<![a-z0-9_-])googleother(?![a-z0-9_-])', re.ASCII)
GOOGLE_SEARCH = ('googlebot', 'google-inspectiontool', 'adsbot-google',
                 'mediapartners-google', 'google-site-verification', 'storebot-google')
WINDOW = 300


class RegionTraffic:
    """Call only for GETs already strictly classified by listing_policy as db_map.

    No database, network or raw request logging. Python's process-local salted
    hashes stay in RAM. The summary contains fixed labels and counts only.
    """
    def __init__(self, clock=time.monotonic, interval=60, capacity=2048, emit=None):
        self.clock, self.interval, self.capacity = clock, interval, capacity
        self.emit = emit or (lambda x: print(json.dumps(x, separators=(',', ':')), flush=True))
        self.lock = threading.Lock()
        self.clients = OrderedDict()
        self.reset(clock())

    def reset(self, now):
        self.since = now
        self.counts = Counter()
        self.distinct = {k: Counter() for k in ('source', 'agent', 'target', 'selection')}

    def remember(self, key, now, selection, many, reordered):
        # At most 24 distinct selections per source + agent. Repeated loads,
        # changing sport, zoom and pagination never inflate selection counts.
        while self.clients and next(iter(self.clients.values()))[0] <= now - WINDOW:
            self.clients.popitem(last=False)
        _, recent = self.clients.pop(key, (now, OrderedDict()))
        self.clients[key] = now, recent
        if len(self.clients) > self.capacity:
            self.clients.popitem(last=False)
        while recent and next(iter(recent.values()))[0] <= now - WINDOW:
            recent.popitem(last=False)
        old = recent.pop(selection, None)
        legacy = now if reordered else (old[2] if old else None)
        recent[selection] = now, many, legacy
        if len(recent) > 24:
            recent.popitem(last=False)
        multi = sum(item[1] for item in recent.values())
        stale = sum(item[1] and item[2] is not None and item[2] > now - WINDOW
                    for item in recent.values())
        return len(recent), multi, stale

    def check(self, target, headers, address, kind):
        params = dict(parse_qsl(urlsplit(target).query, keep_blank_values=True,
                                max_num_fields=32, errors='strict'))
        raw = params.get('places', '')
        places = list(dict.fromkeys(p.strip()[:80] for p in raw.split(',') if p.strip()))[:100]
        ordered = tuple(sorted(places, key=lambda p: p.encode('utf-16-be')))
        many = len(ordered) >= 2
        reordered = many and tuple(places) != ordered
        agent = headers.get('User-Agent', '').lower()
        navigation = any(headers.get(k) for k in PROTECTED)
        protected = navigation or any(k in agent for k in SEARCH)
        # GoogleOther is a separate product from Googlebot. Never infer
        # product identity from mobile Chrome or from a bare Google token.
        other = (kind in {'browser', 'other'} and GOOGLE_OTHER.search(agent)
                 and not any(k in agent for k in GOOGLE_SEARCH))
        report = None
        result = 'pass'
        with self.lock:
            now = self.clock()
            if now - self.since >= self.interval:
                if self.counts:
                    report = dict(type='region_summary', seconds=round(now-self.since),
                                  counts=dict(self.counts), **{
                        k: [len(v), max(v.values(), default=0)] for k, v in self.distinct.items()})
                self.reset(now)
            counts = self.counts
            counts['total'] += 1
            if other:
                counts['google_other'] += 1
                if any(headers.get(k) for k in VALIDATORS):
                    counts['googleother_revalidation'] += 1
                if not any(headers.get(k) for k in OTHER_EXEMPT):
                    result = 'googleother'
            elif any(k in agent for k in GOOGLE_SEARCH):
                counts['google_search_family'] += 1
            if kind == 'browser':
                counts['browser'] += 1
                if other:
                    counts['browser_google_other'] += 1
                elif 'google-inspectiontool' in agent:
                    counts['inspection'] += 1
                elif 'google' in agent:
                    counts['other_google_string'] += 1
                elif any(t in agent for t in SEARCH):
                    counts['other_search_string'] += 1
                counts['multi' if many else 'single' if ordered else 'map_only'] += 1
                if len(ordered) >= 4:
                    counts['four_plus'] += 1
                if reordered:
                    counts['old_order'] += 1
                if raw and raw != ','.join(ordered):
                    counts['noncanonical'] += 1
                if not any(headers.get(k) for k in PROTECTED if k != 'Accept-Language'):
                    counts['no_nav'] += 1
                for label, present in (
                    ('stage', params.get('c_map')), ('sport', params.get('sport')),
                    ('paged', params.get('page')), ('credential', headers.get('Cookie') or headers.get('Authorization')),
                    ('ref', headers.get('Referer')), ('lang', headers.get('Accept-Language')),
                    ('fetch', headers.get('Sec-Fetch-Mode')), ('click', headers.get('Sec-Fetch-User')),
                    ('upgrade', headers.get('Upgrade-Insecure-Requests')), ('html', 'text/html' in headers.get('Accept', '')),
                    ('prefetch', headers.get('Purpose') or headers.get('Sec-Purpose')),
                    ('headless', 'headless' in agent), ('search_token', any(t in agent for t in SEARCH)),
                    ('chrome', 'chrome/' in agent), ('firefox', 'firefox/' in agent),
                    ('safari_only', 'safari/' in agent and 'chrome/' not in agent),
                    ('mobile', 'mobile' in agent), ('self_identified_link', 'http' in agent),
                    ('empty_accept', not headers.get('Accept')), ('wildcard', headers.get('Accept') == '*/*'),
                    ('old_chrome', re.search(r'chrome/[1-9][0-9]?[.]', agent)),
                    ('missing_source', not address)):
                    if present:
                        counts[label] += 1
                # Summary pairs are (number of distinct values, largest count).
                for k, v in (('source', address), ('agent', agent), ('target', target), ('selection', ordered)):
                    if v and len(self.distinct[k]) < self.capacity:
                        self.distinct[k][hash(v)] += 1
                if not protected and address and ordered:
                    counts['eligible'] += 1
                    n, multi, stale = self.remember(hash((address, agent)), now, hash(ordered), many, reordered)
                    if n >= 3:
                        counts['sequence'] += 1
                    if (multi >= 8 and stale >= 3) or multi >= 16 or n >= 24:
                        result = 'sequence'
            elif kind == 'seo-crawl' and not any(k in agent for k in SEARCH) and not (
                    headers.get('Cookie') or headers.get('Authorization')):
                result = 'seo'
            if result != 'pass':
                counts['denied_' + result] += 1
        if report:
            try:
                self.emit(report)
            except Exception:
                pass
        return result
