"""FastAPI application entry point."""

from fastapi import FastAPI

from app.auth.router import router as auth_router
from app.core.errors import register_error_handlers
from app.core.router import router as core_router
from app.events.router import router as events_router
from app.notifications.router import router as notifications_router
from app.registrations.router import router as registrations_router


def create_app() -> FastAPI:
    application = FastAPI(title="CampusHub API")
    register_error_handlers(application)
    for router in (
        core_router,
        auth_router,
        events_router,
        registrations_router,
        notifications_router,
    ):
        application.include_router(router)
    return application


app = create_app()
