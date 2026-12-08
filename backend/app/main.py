"""FastAPI entry point."""

from fastapi import FastAPI

from backend.app.api import alerts, auth, ingest, items

app = FastAPI(title="AI Customer Feedback Analyzer API")

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(ingest.router, prefix="/ingest", tags=["ingest"])
app.include_router(items.router, prefix="/items", tags=["items"])
app.include_router(alerts.router, prefix="/alerts", tags=["alerts"])


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
