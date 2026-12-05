"""Technical endpoints that belong to no business module."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["core"])


class HealthResponse(BaseModel):
    status: str


@router.get("/health")
def health() -> HealthResponse:
    """Liveness check; it deliberately does not touch the database."""
    return HealthResponse(status="ok")
