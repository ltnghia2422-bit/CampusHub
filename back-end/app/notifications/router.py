"""HTTP interface (CMP-01) for notifications: validate input and call the service."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/notifications", tags=["notifications"])
