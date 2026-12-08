"""Ingestion endpoints (/ingest, webhooks, survey endpoint)."""

from fastapi import APIRouter

router = APIRouter()


@router.post("/")
def ingest_feedback() -> dict[str, str]:
    """Ingest incoming customer feedback items."""
    return {"status": "accepted"}


@router.post("/webhook")
def ingest_webhook() -> dict[str, str]:
    """Receive webhook feedback payloads."""
    return {"status": "received"}


@router.post("/survey")
def ingest_survey() -> dict[str, str]:
    """Receive survey submission payloads."""
    return {"status": "received"}
