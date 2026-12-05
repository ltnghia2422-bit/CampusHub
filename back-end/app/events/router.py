"""HTTP interface (CMP-01) for events: validate input and call the service."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/events", tags=["events"])
