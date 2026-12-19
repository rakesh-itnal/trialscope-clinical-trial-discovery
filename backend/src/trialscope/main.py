from contextlib import asynccontextmanager
from time import perf_counter
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from trialscope.api.v1.router import api_router
from trialscope.core.config import get_settings
from trialscope.core.logging import configure_logging
from trialscope.core.metrics import HTTP_LATENCY, HTTP_REQUESTS, metrics_endpoint
from trialscope.api.dependencies import get_clinical_trials_client, get_pubmed_client

settings = get_settings()
configure_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await get_clinical_trials_client().close()
    await get_pubmed_client().close()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Public clinical-trial discovery and research literature search. Not for diagnosis or eligibility decisions.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.middleware("http")
async def observe_requests(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    elapsed = perf_counter() - started
    route = request.scope.get("route")
    path = getattr(route, "path", request.url.path)
    HTTP_REQUESTS.labels(request.method, path, str(response.status_code)).inc()
    HTTP_LATENCY.labels(request.method, path).observe(elapsed)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


app.include_router(api_router, prefix=settings.api_prefix)
app.add_route("/metrics", metrics_endpoint, methods=["GET"])


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    return {"service": settings.app_name, "docs": "/docs", "api": settings.api_prefix}
