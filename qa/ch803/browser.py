"""CH-803 SCR-04 UI and registration API checks with a dedicated PostgreSQL fixture."""

import os
import runpy
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
import uvicorn

ROOT = Path(__file__).resolve().parent
backend = ROOT.parents[1] / "back-end"
integration = backend / "tests/integration"
sys.path.insert(0, str(integration))
fixtures = runpy.run_path(str(integration / "conftest.py"))

alembic_config = fixtures["alembic_config"]
engine = fixtures["engine"]

import secrets
from datetime import UTC

import test_registration as registration_fixtures
from app.core.config import get_security_settings, get_settings
from app.core.passwords import get_password_hasher
from app.main import create_app
from app.models import Event, Participation, User
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

setup_event = registration_fixtures.setup_event
channels = os.getenv("QA_CHANNELS", "chrome,msedge,firefox").split(",")
if not set(channels) <= {"chrome", "msedge", "firefox", "chromium"} or len(
    set(channels)
) != len(channels):
    raise ValueError("Invalid QA_CHANNELS")


def validate_database(url):
    dsn = make_url(url)
    if (
        dsn.drivername != "postgresql+psycopg"
        or dsn.host != "127.0.0.1"
        or dsn.database != "qa_ch803_test"
        or dsn.query
    ):
        raise ValueError("Expected a dedicated loopback qa_ch803_test database")


@pytest.fixture(scope="session")
def database_url():
    url = os.environ["TEST_DATABASE_URL"]
    validate_database(url)
    check = create_engine(url)
    try:
        with check.connect() as connection:
            tables = set(inspect(connection).get_table_names(schema="public"))
            if tables and (
                tables != {"alembic_version"}
                or connection.scalar(
                    text("SELECT count(*) FROM public.alembic_version")
                )
            ):
                raise ValueError("Refusing to migrate a nonempty QA database")
    finally:
        check.dispose()
    return url


def configure(monkeypatch):
    url = os.environ["TEST_DATABASE_URL"]
    validate_database(url)
    secret = secrets.token_hex(38)
    for key, value in {
        "DATABASE_URL": url,
        "JWT_SECRET": secrets.token_hex(40),
        "SCHEDULER_SECRET": secret,
        "BCRYPT_ROUNDS": "10",
    }.items():
        monkeypatch.setenv(key, value)
    for func in (get_settings, get_security_settings, get_password_hasher):
        func.cache_clear()
    return secret


@pytest.mark.parametrize("case", ["join", "pending", "full", "cancel", "withdraw"])
@pytest.mark.parametrize(
    "channel,width", [(ch, w) for w in (1366, 360) for ch in channels]
)
def test_scr04(engine, setup_event, monkeypatch, case, channel, width):
    from datetime import datetime, timedelta

    service, event, students, guest = setup_event()
    configure(monkeypatch)
    password = "Aa9" + secrets.token_hex(12)
    if case == "withdraw":
        service.request_participation(guest, event)
    uid = guest.user_id if case in ("withdraw", "pending") else students[0].user_id
    with Session(engine) as db, db.begin():
        item = db.get_one(Event, event)
        item.starts_at = datetime.now(UTC) + timedelta(days=10)
        item.ends_at = item.starts_at + timedelta(hours=2)
        item.cutoff_at = item.starts_at - timedelta(hours=72)
        if case == "full":
            item.capacity = 1
        item.title = "Campus Fair"
        user = db.get_one(User, uid)
        user.password_hash = get_password_hasher().hash(password)
        email = user.email
    run_browser(create_app(), engine, event, email, password, case, channel, width)
    with Session(engine) as db:
        status = db.scalar(
            select(Participation.status).where(
                Participation.event_id == event, Participation.user_id == uid
            )
        )
        assert (
            status
            == {
                "join": "Registered",
                "pending": "PendingConfirmation",
                "full": None,
                "cancel": "CancelledByUser",
                "withdraw": "CancelledByUser",
            }[case]
        )


@pytest.mark.parametrize("case", ["TC32-P1", "TC32-P2"])
@pytest.mark.parametrize(
    "channel,width", [(ch, w) for w in (1366, 360) for ch in channels]
)
def test_TC_32_lost_response(engine, monkeypatch, case, channel, width):
    """Check the scripted recovery path. PA4 also requires a manual UI review."""
    from datetime import datetime, timedelta

    import test_admin_reviews as r
    from app.core.clock import FixedClock, get_clock
    from test_registration import snapshot

    configure(monkeypatch)
    password = "Aa9" + secrets.token_hex(12)
    clock = FixedClock(datetime.fromisoformat("2030-01-10T08:59:59+07:00"))
    cutoff = clock.now() + timedelta(seconds=1)
    owner = r.account(engine, organizer_enabled=True)
    uid = r.account(engine, student=True)
    event = r._seed_event(
        engine,
        owner,
        status=r.EventStatus.PUBLISHED,
        title="Campus Fair",
        capacity=3,
        starts_at=cutoff + timedelta(hours=72),
        ends_at=cutoff + timedelta(hours=74),
        cutoff_at=cutoff,
    )
    with Session(engine) as db, db.begin():
        user = db.get_one(User, uid)
        user.password_hash = get_password_hasher().hash(password)
        email = user.email
    assert snapshot(engine, event) == ([], [], [])
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: clock
    run_browser(app, engine, event, email, password, case, channel, width)
    pairs, history, notices = snapshot(engine, event)
    assert len(pairs) == 1
    expected = "Registered" if case == "TC32-P1" else "CancelledByUser"
    assert pairs[0][:3] == (uid, expected, 1)
    transitions = [(uid, 1, None, "Registered")]
    kinds = ["N1"]
    if case == "TC32-P2":
        transitions.append((uid, 2, "Registered", "CancelledByUser"))
        kinds.append("N2")
    assert history == transitions
    assert sorted(n[:2] for n in notices) == [(uid, k) for k in kinds]


def run_browser(app, engine, event, email, password, case, channel, width):
    from datetime import datetime, timedelta

    dist = backend.parent / "front-end/dist"
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    app.mount("/assets", StaticFiles(directory=dist / "assets"))

    @app.get("/registrations")
    @app.get("/login")
    @app.get("/events/{path:path}")
    def ui(path: str = ""):
        return FileResponse(dist / "index.html")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(
            uvicorn.Config(app, log_level="warning", access_log=False, ws="none")
        )
        worker = threading.Thread(
            target=server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        worker.start()
        try:
            for _ in range(200):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            if case == "withdraw":
                with Session(engine) as db, db.begin():
                    item = db.get_one(Event, event)
                    item.starts_at = datetime.now(UTC) + timedelta(hours=48)
                    item.ends_at = item.starts_at + timedelta(hours=2)
                    item.cutoff_at = item.starts_at - timedelta(hours=72)
            env = {
                key: os.environ[key]
                for key in (
                    "PATH",
                    "TEMP",
                    "TMP",
                    "USERPROFILE",
                    "SYSTEMROOT",
                    "LOCALAPPDATA",
                    "APPDATA",
                    "HOME",
                    "PLAYWRIGHT_BROWSERS_PATH",
                    "XDG_CACHE_HOME",
                    "CI",
                    "PROGRAMFILES",
                    "PROGRAMFILES(X86)",
                )
                if key in os.environ
            }
            env.update(
                QA_PORT=str(sock.getsockname()[1]),
                QA_EVENT=str(event),
                QA_CASE=case,
                QA_CHANNEL=channel,
                QA_WIDTH=str(width),
                QA_OUT=str(out),
                QA_EMAIL=email,
                QA_PASSWORD=password,
            )
            subprocess.run(
                [shutil.which("node"), "browser.cjs"],
                cwd=ROOT,
                env=env,
                timeout=80,
                check=True,
            )
        finally:
            server.should_exit = True
            worker.join(timeout=10)
            assert not worker.is_alive()
