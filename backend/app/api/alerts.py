"""Urgency and anomaly alert endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_alerts() -> dict[str, list]:
    """Return active urgency and anomaly alerts."""
    return {"alerts": []}
