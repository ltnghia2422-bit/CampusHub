"""FastAPI application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from app.auth.router import router as auth_router
from app.core.config import CorsSettings
from app.core.errors import register_error_handlers
from app.core.router import router as core_router
from app.events.feedback_qa_router import router as feedback_qa_router
from app.events.review_router import router as admin_reviews_router
from app.events.router import router as events_router
from app.notifications.email import attach_email_background_tasks
from app.notifications.router import router as notifications_router
from app.registrations.attendance import router as attendance_router
from app.registrations.router import build_release_task, internal_router
from app.registrations.router import router as registrations_router
from app.registrations.service import PriorityReleaseTask
from app.registrations.statistics import router as stats_router
from app.todos.router import router as todos_router

# Optional extensions outside F01-F07 (advanced-features plan v2). The core application must start
# and work without them, so each one is mounted from this list and can be dropped here.
EXTENSION_ROUTERS: tuple[APIRouter, ...] = (todos_router,)


def create_app(
    *,
    release_task: PriorityReleaseTask | None = None,
    extensions: tuple[APIRouter, ...] = EXTENSION_ROUTERS,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        task = (
            release_task
            if release_task is not None
            else build_release_task(application.dependency_overrides)
        )
        if task is not None:
            await run_in_threadpool(task.tick)
        application.state.release_task = task
        try:
            yield
        finally:
            application.state.release_task = None

    application = FastAPI(
        title="CampusHub API",
        lifespan=lifespan,
        dependencies=[Depends(attach_email_background_tasks)],
    )
    application.state.release_task = release_task
    register_error_handlers(application)
    # Bearer tokens travel in a header, never in a cookie, so credentials stay off.
    application.add_middleware(
        CORSMiddleware,
        allow_origins=CorsSettings().origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
        expose_headers=["Retry-After"],
    )
    for router in (
        core_router,
        auth_router,
        events_router,
        feedback_qa_router,
        admin_reviews_router,
        registrations_router,
        stats_router,
        internal_router,
        attendance_router,
        notifications_router,
        *extensions,
    ):
        application.include_router(router)
    return application


app = create_app()
