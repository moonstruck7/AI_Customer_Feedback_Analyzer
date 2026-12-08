"""Feedback items and filtering endpoints (/items, filters)."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def list_items() -> dict[str, list]:
    """List feedback items with optional filters."""
    return {"items": []}
