"""TC-09: event pages preserve seat counts, tag membership, and order."""

from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import event, insert
from sqlalchemy.orm import Session
from support import START, add_user, before_start, event_row

from app.events.repository import SqlAlchemyEventRepository
from app.events.schemas import EventFilter, EventSortBy
from app.models.events import Event, EventTag, Tag


@pytest.fixture
def catalog(db):
    owner = add_user(db, f"{uuid4().hex}@example.test")
    tags = [db.scalar(insert(Tag).values(name=uuid4().hex).returning(Tag.id)) for _ in range(2)]
    ids = []
    for i in range(4):
        fields = event_row(
            owner,
            status="Draft" if i == 3 else "Published",
            capacity=[3, 5, 5, 8][i],
            created_at=START - timedelta(days=5 - i),
        )
        ids.append(db.scalar(insert(Event).values(**fields).returning(Event.id)))
    for eid, tid in [(ids[0], tags[1]), (ids[0], tags[0]), (ids[2], tags[1])]:
        db.execute(insert(EventTag).values(event_id=eid, tag_id=tid))
    return owner, tags, ids[:3]


def page(db, owner, offset=0, **filters):
    with Session(db) as session:
        return SqlAlchemyEventRepository(session).discover_published(
            filter_params=EventFilter(organizer_id=owner, **filters),
            now=before_start(100),
            limit=2,
            offset=offset,
        )


def test_TC_09_tags_do_not_multiply_rows_or_queries(db, catalog):
    owner, tags, ids = catalog
    statements = []

    def capture(conn, cursor, statement, params, context, many):
        statements.append(statement)

    event.listen(db, "before_cursor_execute", capture)
    try:
        rows, total = page(db, owner)
    finally:
        event.remove(db, "before_cursor_execute", capture)
    assert len(statements) == 1
    assert total == 3 and [r.id for r in rows] == ids[:2]
    assert [tag.id for tag in rows[0].tags] == tags
    assert rows[1].tags == [] and rows[1].registered_count == 0
    last, total = page(db, owner, offset=2)
    assert total == 3 and [r.id for r in last] == ids[2:]
    assert page(db, owner, offset=4) == ([], 3)


def test_TC_09_filter_keeps_other_tags_and_correct_total(db, catalog):
    owner, tags, ids = catalog
    rows, total = page(db, owner, tag_ids=tags)
    assert total == 1 and [r.id for r in rows] == ids[:1]
    assert [tag.id for tag in rows[0].tags] == tags
    assert page(db, owner, q="absent") == ([], 0)


@pytest.mark.parametrize(
    ("sort", "positions"),
    [
        (EventSortBy.STARTS_AT_ASC, [0, 1, 2]),
        (EventSortBy.STARTS_AT_DESC, [2, 1, 0]),
        (EventSortBy.CREATED_AT_DESC, [2, 1, 0]),
        (EventSortBy.REMAINING_SEATS_DESC, [1, 2, 0]),
    ],
)
def test_TC_09_sort_is_stable_across_pages(db, catalog, sort, positions):
    owner, _, ids = catalog
    result = []
    for offset in (0, 2):
        rows, total = page(db, owner, offset, sort_by=sort)
        assert total == 3
        result.extend(r.id for r in rows)
    assert result == [ids[i] for i in positions]


@pytest.mark.parametrize("keyword", ["%", "_", "!", "50%_OFF!"])
def test_TC_10_search_metacharacters_are_literal(db, catalog, keyword):
    owner, _, ids = catalog
    db.execute(Event.__table__.update().where(Event.id == ids[0]).values(title="Save 50%_off!"))
    db.execute(
        Event.__table__.update().where(Event.id == ids[1]).values(description="50%_OFF! now")
    )
    db.execute(
        Event.__table__.update()
        .where(Event.id == ids[2])
        .values(title="50Xoff", description="Plain")
    )
    rows, total = page(db, owner, q=keyword)
    assert total == 2
    assert [r.id for r in rows] == ids[:2]
