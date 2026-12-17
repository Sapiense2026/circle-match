# HTTP Readiness

`GET /healthz` is a fast HTTP/process readiness check. Database initialization
must finish successfully before the production listener starts. The response
contains `ok`, `check: "http"`, and `revision` when Render provides its Git SHA.
It does not assert that every database operation or external provider is healthy.
Catalog counts remain available at `/api/summary` and are not calculated for
each infrastructure probe.

The production threaded server uses a connection backlog of 128. This is a
pending connection queue, not a new worker count, pricing tier, or request limit.
Client disconnects do not cause a second attempt to send an HTTP error response.
They do not trigger retries of applications, payments, or notifications.

Existing bounded `delivery_summary` reports also include `duration_ms_total`,
`duration_ms_max`, and `slow_requests` (at least one second). These measure
completed handler time, including local response writes, not Render edge
latency or a percentile. Route groups omit IDs, query strings, cookies, request
bodies, email addresses, and raw user agents. Metrics preserve the existing
one-minute emission cadence and crawler safeguards.

Background email/payment worker failures include a fixed processing stage and
SQLite error code, not exception messages, SQL, recipients, or provider secrets.

An edge 502 and a disconnected health response do not alone prove the same
root cause. Compare complete metric intervals and these diagnostics after
deployment; continue investigating if the periodic errors persist.
