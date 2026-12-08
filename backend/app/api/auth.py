"""Authentication and RBAC endpoints (login, RBAC)."""

from fastapi import APIRouter

router = APIRouter()


@router.post("/login")
def login() -> dict[str, str]:
    """Authenticate a user and issue an access token."""
    return {"status": "not_implemented"}
