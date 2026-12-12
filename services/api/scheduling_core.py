"""Shared interval-aware persistence and availability for Scheduling APIs."""
from __future__ import annotations

import os
from collections.abc import Generator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

import psycopg
from fastapi import HTTPException
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://padx:padx_local_only@db:5432/padx"
)
PROVIDERS = {"provider-101": "practice-101", "provider-102": "practice-101"}
DURATIONS = {30, 45}


@contextmanager
def db() -> Generator[psycopg.Connection, None, None]:
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        yield connection


def valid_provider(provider_id: str, practice_id: str) -> bool:
    return PROVIDERS.get(provider_id) == practice_id


def candidate_slots(
    now: datetime,
    days: int,
    duration_minutes: int,
    increment_minutes: int,
) -> list[datetime]:
    """Generate synthetic UTC weekday starts that fit within 09:00–17:00."""
    now = now.astimezone(timezone.utc)
    slots: list[datetime] = []
    for offset in range(days + 1):
        day = (now + timedelta(days=offset)).date()
        if day.weekday() >= 5:
            continue
        opening = datetime(day.year, day.month, day.day, 9, tzinfo=timezone.utc)
        closing = opening + timedelta(hours=8)
        start = opening
        while start + timedelta(minutes=duration_minutes) <= closing:
            if start > now:
                slots.append(start)
            start += timedelta(minutes=increment_minutes)
    return slots


def overlaps(
    start1: datetime,
    end1: datetime,
    start2: datetime,
    end2: datetime,
) -> bool:
    """Return whether half-open appointment intervals intersect."""
    return start1 < end2 and start2 < end1


def filter_available_slots(
    candidates: Sequence[datetime],
    duration_minutes: int,
    bookings: Sequence[Mapping[str, Any]],
) -> list[datetime]:
    """Remove candidate starts that overlap any confirmed booking interval."""
    return [
        start
        for start in candidates
        if not any(
            overlaps(
                start,
                start + timedelta(minutes=duration_minutes),
                booking["starts_at"],
                booking["ends_at"],
            )
            for booking in bookings
        )
    ]


def available_slots(
    provider_id: str,
    practice_id: str,
    days: int,
    duration_minutes: int,
    increment_minutes: int,
) -> list[datetime]:
    """Read bookings once and return starts free for the full requested duration."""
    if not valid_provider(provider_id, practice_id):
        raise HTTPException(404, "Unknown provider and practice combination")
    candidates = candidate_slots(
        datetime.now(timezone.utc), days, duration_minutes, increment_minutes
    )
    if not candidates:
        return []

    earliest = candidates[0]
    latest = candidates[-1] + timedelta(minutes=duration_minutes)
    with db() as connection:
        bookings = connection.execute(
            """
            SELECT starts_at, ends_at FROM bookings
            WHERE provider_id = %s AND status = 'confirmed'
              AND starts_at < %s AND ends_at > %s
            """,
            (provider_id, latest, earliest),
        ).fetchall()
    return filter_available_slots(candidates, duration_minutes, bookings)


def create_booking(
    *,
    patient_id: str,
    provider_id: str,
    practice_id: str,
    starts_at: datetime,
    duration_minutes: int,
    idempotency_key: str,
    increment_minutes: int,
    slot_unavailable_detail: str,
    conflict_detail: str,
    idempotency_conflict_detail: str,
) -> dict[str, Any]:
    """Create or recover a booking under shared idempotency and provider locks.

    The request-key lock is acquired before the provider lock so retries resolve
    before calendar validation. The database exclusion constraint remains the
    final protection against overlapping writes outside this application path.
    """
    ends_at = starts_at + timedelta(minutes=duration_minutes)
    try:
        with db() as connection:
            with connection.transaction():
                connection.execute(
                    "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                    (idempotency_key,),
                )
                existing = connection.execute(
                    "SELECT * FROM bookings WHERE request_key = %s",
                    (idempotency_key,),
                ).fetchone()
                if existing:
                    same_request = (
                        existing["patient_id"] == patient_id
                        and existing["provider_id"] == provider_id
                        and existing["practice_id"] == practice_id
                        and existing["starts_at"] == starts_at
                        and existing["ends_at"] == ends_at
                    )
                    if not same_request:
                        raise HTTPException(409, idempotency_conflict_detail)
                    return existing

                if starts_at not in candidate_slots(
                    datetime.now(timezone.utc),
                    14,
                    duration_minutes,
                    increment_minutes,
                ):
                    raise HTTPException(422, slot_unavailable_detail)

                connection.execute(
                    "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                    (provider_id,),
                )
                conflict = connection.execute(
                    """
                    SELECT id FROM bookings
                    WHERE provider_id = %s AND status = 'confirmed'
                      AND starts_at < %s AND ends_at > %s
                    LIMIT 1
                    """,
                    (provider_id, ends_at, starts_at),
                ).fetchone()
                if conflict:
                    raise HTTPException(409, conflict_detail)

                row = connection.execute(
                    """
                    INSERT INTO bookings
                      (id, patient_id, provider_id, practice_id, starts_at,
                       ends_at, request_key, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'confirmed')
                    RETURNING *
                    """,
                    (
                        uuid4(),
                        patient_id,
                        provider_id,
                        practice_id,
                        starts_at,
                        ends_at,
                        idempotency_key,
                    ),
                ).fetchone()
                return row
    except psycopg.errors.ExclusionViolation as exc:
        raise HTTPException(409, conflict_detail) from exc


def booking_by_request(request_key: str) -> dict[str, Any] | None:
    """Retrieve a booking by its idempotency key for safe outcome recovery."""
    with db() as connection:
        return connection.execute(
            "SELECT * FROM bookings WHERE request_key = %s", (request_key,)
        ).fetchone()


def booking_by_id(booking_id: Any) -> dict[str, Any] | None:
    """Retrieve a booking by UUID for the legacy and v2 lookup contracts."""
    with db() as connection:
        return connection.execute(
            "SELECT * FROM bookings WHERE id = %s", (booking_id,)
        ).fetchone()
