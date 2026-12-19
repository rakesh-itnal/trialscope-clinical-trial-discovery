from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.requests import Request
from starlette.responses import Response

HTTP_REQUESTS = Counter(
    "trialscope_http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
HTTP_LATENCY = Histogram(
    "trialscope_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)
UPSTREAM_ERRORS = Counter(
    "trialscope_upstream_errors_total",
    "Failures from public data providers",
    ["provider", "reason"],
)


async def metrics_endpoint(_: Request) -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
