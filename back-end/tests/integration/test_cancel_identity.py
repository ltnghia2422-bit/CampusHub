from unittest.mock import Mock

import pytest
from identity_support import change
from sqlalchemy import select
from sqlalchemy.orm import Session
from test_auth_dependencies import (
    bearer,
    published_event,
)
from test_auth_dependencies import clock as clock
from test_auth_dependencies import overrides as overrides
from test_auth_dependencies import registrations as registrations
from test_auth_dependencies import signed_in as signed_in
from test_event_registration import Notices

from app.auth.adapters import CancellationIdentity
from app.auth.dependencies import get_event_identity, get_event_principal, get_identity_service
from app.events.repository import EventCancellationRepository
from app.events.router import get_current_user, get_event_service
from app.events.service import CancellationDependencies, EventService
from app.models import Event, NotificationMessage, Participation
from app.registrations.router import registration_service


@pytest.mark.parametrize(
    "scenario", ["cancel_retry", "permission_removed", "n4_rollback", "mid_request"]
)
def test_ch109_real_identity(scenario, registrations, signed_in, engine):
    owner, token = signed_in(organizer_enabled=True)
    student, ticket = signed_in(student=True)
    event = published_event(engine, owner)
    client = registrations
    deps = client.app.dependency_overrides
    service = deps[registration_service]()
    notices = Notices(fail=scenario == "n4_rollback")

    class ChangeOnLock(EventCancellationRepository):
        def lock_event(self, tx, event_id):
            row = super().lock_event(tx, event_id)
            if scenario == "mid_request":
                change(engine, owner, organizer_enabled=False)
            return row

    events = EventService(
        Mock(),
        get_event_identity(),
        notices,
        service.clock,
        cancellation=CancellationDependencies(
            service.store,
            ChangeOnLock(),
            service,
            CancellationIdentity(deps[get_identity_service]()),
        ),
    )
    deps[get_current_user] = get_event_principal
    deps[get_event_service] = lambda: events
    auth = bearer(token.token)
    result = client.post(f"/api/registrations/events/{event}", headers=bearer(ticket.token))
    assert result.status_code in (200, 201), result.text
    mark = f"/api/events/{event}/participants/{student}/attendance"
    assert client.patch(mark, headers=auth, json={"attended": True}).status_code == 200

    def cancel():
        return client.post(
            f"/api/organizer/events/{event}/cancel", headers=auth, json={"reason": "Weather"}
        )

    if scenario == "permission_removed":
        change(engine, owner, organizer_enabled=False)
        assert cancel().status_code == 403
    elif scenario == "mid_request":
        assert cancel().status_code == 403
    elif scenario == "n4_rollback":
        with pytest.raises(RuntimeError, match="N4 after flush"):
            cancel()
    else:
        assert cancel().status_code == 200
        assert cancel().status_code == 200

    success = scenario == "cancel_retry"
    with Session(engine) as db:
        assert db.get_one(Event, event).status == ("Cancelled" if success else "Published")
        pair = db.scalars(select(Participation).filter_by(event_id=event, user_id=student)).one()
        assert pair.status == ("CancelledByOrganizer" if success else "Registered")
        messages = db.scalars(
            select(NotificationMessage).filter_by(event_id=event, kind="N4")
        ).all()
        assert len(messages) == int(success)
