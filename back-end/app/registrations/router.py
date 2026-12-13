"""HTTP interface (CMP-01) for registrations: validate input and call the service."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/registrations", tags=["registrations"])
