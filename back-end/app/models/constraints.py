"""SQL fragments shared by the CHECK constraints of the table mappings."""

from enum import StrEnum


def one_of(column: str, values: type[StrEnum]) -> str:
    return f"{column} IN ({', '.join(repr(str(value)) for value in values)})"


def nonblank(column: str) -> str:
    # \S rather than btrim(): btrim() alone would accept a value made of tabs or newlines.
    return rf"{column} ~ '\S'"


def nonblank_if_present(column: str) -> str:
    return f"{column} IS NULL OR {nonblank(column)}"


def trimmed(column: str) -> str:
    return rf"{column} !~ '^\s|\s$'"


def final_decision(open_statuses: str, decider: str) -> str:
    """Open records carry no decision; final ones carry Admin, nonblank note and time."""
    return (
        f"(status IN ({open_statuses}) AND {decider} IS NULL AND decision_note IS NULL"
        " AND decided_at IS NULL)"
        f" OR (status NOT IN ({open_statuses}) AND {decider} IS NOT NULL AND decided_at IS NOT NULL"
        f" AND decision_note IS NOT NULL AND {nonblank('decision_note')})"
    )
