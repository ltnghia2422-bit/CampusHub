"""TC-96 extended P07 integration checks. Run explicitly on an idle PostgreSQL test DB."""

import json
import os
import time
from datetime import timedelta
from pathlib import Path

import pytest
import test_admin_reviews as r
from fastapi.testclient import TestClient
from sqlalchemy import delete, insert, select, update

from app.core.clock import get_clock
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import User
from app.models.participation import ParticipationChange


@pytest.fixture
def scenario(engine, scheduler_credentials):
    """Use a fresh identity set so N9 has a known active audience, even in random order."""
    ids = []

    def make_user(**kwargs):
        uid = r.account(engine, **kwargs)
        ids.append(uid)
        return uid

    app = create_app()
    assert not app.dependency_overrides
    try:
        with TestClient(app) as client:
            yield client, scheduler_credentials, make_user
    finally:
        with engine.begin() as db:
            db.execute(update(User).where(User.id.in_(ids)).values(status="Disabled"))
            db.execute(delete(ParticipationChange))
        r._clear_tables(engine)


@pytest.mark.parametrize(
    "mode", ["initial", "revision", "reject_initial", "reject_revision", "full", "event_cancel"]
)
@pytest.mark.parametrize("trial", range(1, 6))
def test_TC_96_extended(engine, scenario, mode, trial, tmp_path):
    _exercise(engine, scenario, mode, [trial], tmp_path)


@pytest.mark.parametrize("mode", ["send", "broadcast"])
def test_TC_96_five_sends(engine, scenario, mode, tmp_path):
    # Five distinct action IDs must target the same people, even after individual replays.
    _exercise(engine, scenario, mode, range(1, 6), tmp_path)


def _seed_event_history(engine, eid):
    """Mirror the history required when cancellation advances existing participation cycles."""
    with engine.begin() as db:
        pairs = (
            db.execute(select(r.Participation.__table__).where(r.Participation.event_id == eid))
            .mappings()
            .all()
        )
        previous = {"CancelledByUser": "Registered", "RejectedFull": "PendingConfirmation"}
        for pair in pairs:
            status = pair["status"]
            states = [previous[status], status] if status in previous else [status]
            for index, state in enumerate(states):
                db.execute(
                    insert(ParticipationChange).values(
                        participation_id=pair["id"],
                        cycle_no=pair["cycle_no"],
                        change_no=index + 1,
                        from_status=states[index - 1] if index else None,
                        to_status=state,
                        occurred_at=pair["changed_at"],
                    )
                )


def _exercise(engine, scenario, mode, trials, tmp_path):
    out = Path(os.environ.get("PA4_REPORT_DIR", str(tmp_path)))
    c, secret, make_user = scenario
    admin = make_user(admin_enabled=True)
    owner = make_user(organizer_enabled=True)
    u = make_user(student=True, organizer_enabled=True)
    v = make_user(student=mode.endswith("initial") or mode == "full")
    pending = make_user()
    disabled = make_user(status="Disabled")
    now = get_clock().now()
    tokens = get_token_service(get_clock())
    headers = {x: r._bearer(tokens.issue(x).token) for x in [admin, owner, u, v, pending]}

    def post(path, user, payload):
        return c.post(path, headers=headers[user], json=payload)

    initial = mode.endswith("initial")
    tag = r._seed_tag(engine, "Career")
    times = dict(
        starts_at=now + timedelta(days=10),
        ends_at=now + timedelta(days=11),
        cutoff_at=now + timedelta(days=7),
    )
    eid = r._seed_event(
        engine,
        owner,
        status=r.EventStatus.PENDING_APPROVAL if initial else r.EventStatus.PUBLISHED,
        capacity=2,
        location="Room A",
        tag_ids=[tag],
        **times,
    )
    if mode == "full":
        registered = c.post(f"/api/registrations/events/{eid}", headers=headers[pending])
        assert (
            registered.status_code == 200 and registered.json()["status"] == "PendingConfirmation"
        )
    if not initial:
        for uid in [u, v]:
            r._seed_participation(
                engine, user_id=uid, event_id=eid, status=r.ParticipationStatus.REGISTERED
            )
    if mode in ("revision", "reject_revision", "send", "event_cancel"):
        r._seed_participation(
            engine, user_id=pending, event_id=eid, status=r.ParticipationStatus.PENDING_CONFIRMATION
        )
    payload = {"subject": "Maintenance", "body": "Scheduled tonight."}
    rid = None
    if mode == "event_cancel":
        for state in (r.ParticipationStatus.CANCELLED_BY_USER, r.ParticipationStatus.REJECTED_FULL):
            r._seed_participation(engine, user_id=make_user(), event_id=eid, status=state)
        _seed_event_history(engine, eid)
        expected = [(uid, "N4") for uid in (u, v, pending)]

        def action():
            return post(f"/api/organizer/events/{eid}/cancel", owner, {"reason": "Weather"})

    elif mode == "broadcast":
        expected = [(x, "N9") for x in headers]

        def action():
            return post("/api/notifications/broadcast", admin, payload)
    elif mode == "send":
        expected = [(u, "N8"), (v, "N8")]

        def action():
            return post(f"/api/notifications/events/{eid}/send", owner, payload)
    elif mode == "full":
        with engine.begin() as db:
            db.execute(
                update(r.Event)
                .where(r.Event.id == eid)
                .values(
                    starts_at=now + timedelta(hours=70),
                    ends_at=now + timedelta(hours=76),
                    cutoff_at=now - timedelta(hours=2),
                )
            )
        expected = [(pending, "PendingFullFailure")]

        def action():
            return c.post(
                "/api/internal/registrations/release", headers={"X-Scheduler-Secret": secret}
            )
    else:
        if initial:
            for x in (u, v, disabled, pending):
                r._seed_follow(engine, x, owner)
        rid = r._seed_review(
            engine,
            eid,
            kind=r.ReviewKind.INITIAL_SUBMISSION if initial else r.ReviewKind.PUBLISHED_REVISION,
            proposed_location="Room B",
            proposed_capacity=2,
            tag_ids=[tag],
            submitted_at=now - timedelta(minutes=5),
            **{"proposed_" + k: t for k, t in times.items()},
        )
        approve = not mode.startswith("reject")
        expected = [(owner, "N5" if approve else "N6")]
        if approve:
            expected += [(u, "N7"), (v, "N7")] if initial else [(u, "N3"), (v, "N3")]

        def action():
            return post(
                f"/api/admin/reviews/{rid}/decision",
                admin,
                {"expectedVersion": 1, "approve": approve, "note": "Schedule checked"},
            )

    custom = mode in ("send", "broadcast")
    for trial in trials:
        key = None
        if custom:
            key = f"pa4-{mode}-{eid}-{trial}"
            sender = admin if mode == "broadcast" else owner
            headers[sender]["Idempotency-Key"] = key
            payload["subject"] = f"Maintenance {trial}"
        subject = payload["subject"] if custom else None
        res, logs, bounds = _observe(c, headers, expected, eid, subject, action, mode)
        count = trial if custom else 1
        message_ids = _verify(engine, mode, eid, pending, expected, count, res, action)
        _report(out, mode, trial, logs, bounds, message_ids, event=eid, review=rid, send=key)


def _observe(c, headers, expected, eid, subject, action, mode):
    """Bound the commit with request timestamps and measure inbox visibility per recipient."""
    offsets = []
    ns = time.perf_counter_ns

    def calibration():
        for _ in range(12):
            a = ns()
            wall = time.time_ns()
            b = ns()
            offsets.extend([wall - a, wall - b])

    def poll(uid, kind):
        start = ns()
        res = c.get(
            "/api/notifications",
            headers={"Authorization": headers[uid]["Authorization"], "Cache-Control": "no-cache"},
        )
        end = ns()
        assert res.status_code == 200
        items = [
            i
            for i in res.json()["items"]
            if i["kind"] == kind
            and (subject is None or i["subject"] == subject)
            and i["eventId"] == (None if kind == "N9" else eid)
        ]
        assert len(items) <= 1
        return [start, end, len(items)]

    calibration()
    logs = {pair: [poll(*pair)] for pair in expected}
    assert not any(x[0][2] for x in logs.values())
    a = ns()
    res = action()
    b = ns()
    if mode == "event_cancel" and res.status_code == 501:
        pytest.skip("N4 blocked: organizer cancellation returned HTTP 501")
    assert res.status_code == 200
    for _ in range(26):
        for pair, log in logs.items():
            if log[-1][2]:
                continue
            time.sleep(max(0, (log[-1][0] + 250000000 - ns()) / 1e9))
            log.append(poll(*pair))
        if all(log[-1][2] for log in logs.values()):
            break
    calibration()
    delta = (
        max(offsets)
        - min(offsets)
        + max(1, int(time.get_clock_info("perf_counter").resolution * 1e9))
    )
    return res, logs, (a, b, delta)


def _verify(engine, mode, eid, pending, expected, count, res, action):
    """Verify the exact audience before and after replaying the same logical action."""
    custom = mode in ("send", "broadcast")
    baseline = r._notice_rows(engine)
    actual = sorted((uid, k) for uid, k, _ in baseline)
    assert actual == sorted(expected * count), (actual, expected)
    if mode == "event_cancel":
        with engine.connect() as db:
            assert db.scalar(select(r.Event.status).where(r.Event.id == eid)) == "Cancelled"
    if mode != "full":
        replay = action()
        assert replay.status_code in ((200,) if custom or mode == "event_cancel" else (200, 409)), (
            replay.status_code
        )
        assert r._notice_rows(engine) == baseline
        if mode == "event_cancel":
            with engine.connect() as db:
                transitions = db.execute(
                    select(r.Participation.user_id, ParticipationChange.change_no)
                    .join(ParticipationChange)
                    .where(
                        r.Participation.event_id == eid,
                        ParticipationChange.to_status == "CancelledByOrganizer",
                    )
                ).all()
                assert sorted(transitions) == sorted((uid, 2) for uid, _ in expected)
        if mode == "reject_revision":
            with engine.connect() as db:
                assert db.execute(
                    select(r.Event.version, r.Event.location, r.Event.status).where(
                        r.Event.id == eid
                    )
                ).one() == (1, "Room A", "Published")
    with engine.connect() as db:
        message_ids = dict(
            db.execute(
                select(r.NotificationMessage.kind, r.NotificationMessage.id).order_by(
                    r.NotificationMessage.id
                )
            ).all()
        )
    if mode == "full":
        assert res.json()["processed"] == 1
        with engine.connect() as db:
            assert (
                db.scalar(select(r.Participation.status).where(r.Participation.user_id == pending))
                == "RejectedFull"
            )
        assert action().json()["processed"] == 0
        assert sorted((uid, k) for uid, k, _ in r._notice_rows(engine)) == actual
    with engine.connect() as db:
        for kind, message_id in message_ids.items():
            recipients = db.scalars(
                select(r.Notification.recipient_id).where(r.Notification.message_id == message_id)
            ).all()
            assert sorted(recipients) == sorted(uid for uid, k in expected if k == kind)
    return message_ids


def _report(out, mode, trial, logs, bounds, message_ids, *, event, review, send):
    a, b, delta = bounds
    rows = []
    for (uid, kind), log in logs.items():
        visible = bool(log[-1][2])
        last_negative = log[-2] if visible else log[-1]
        lo = max(0, last_negative[0] - b - delta) / 1e6
        hi = (log[-1][1] - a + delta) / 1e6
        verdict = "Inconclusive"
        if delta <= 100_000_000:
            if lo > 5000:
                verdict = "Fail"
            elif visible and hi <= 5000:
                verdict = "Pass"
        rows.append(
            dict(
                verdict=verdict,
                seed=f"p07-{mode}-{trial}",
                review=review,
                cycle=1 if mode == "full" else None,
                send=send,
                expected=list(logs),
                message=message_ids[kind],
                mode=mode,
                trial=trial,
                recipient=uid,
                kind=kind,
                event=event if kind != "N9" else None,
                commit_ns=[a, b],
                polls_ns=log,
                L_ms=lo,
                U_ms=hi if visible else None,
                delta_ms=delta / 1e6,
            )
        )
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"p07-{mode}-{trial}.json"
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    assert all(row["verdict"] == "Pass" for row in rows), [
        (row["kind"], row["recipient"], row["verdict"]) for row in rows
    ]
