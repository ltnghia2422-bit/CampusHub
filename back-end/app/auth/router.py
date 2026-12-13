"""HTTP interface (CMP-01) for auth: validate input and call the service."""

from fastapi import APIRouter

router = APIRouter(prefix="/api/auth", tags=["auth"])
