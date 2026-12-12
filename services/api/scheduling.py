"""Synthetic PADX scheduling reference. Scheduling alone commits appointments."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg.rows import dict_row
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/api/scheduling", tags=["Scheduling"])
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://padx:padx_local_only@db:5432/padx")
SLOT_MINUTES = 30  # Reference fixture only, not CVS policy.
PROVIDERS = {"provider-101": "practice-101", "provider-102": "practice-101"}

class BookingRequest(BaseModel):
    patient_id: str = Field(min_length=1, max_length=80)
    provider_id: str
    practice_id: str
    starts_at: datetime

    @field_validator("starts_at")
    @classmethod
    def must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("starts_at must include a timezone")
        return value.astimezone(timezone.utc)

class Booking(BaseModel):
    id: UUID
    patient_id: str
    provider_id: str
    practice_id: str
    starts_at: datetime
    ends_at: datetime
    request_key: str
    status: str

@contextmanager
def db() -> Iterator[psycopg.Connection]:
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        yield connection

def valid_provider(provider_id: str, practice_id: str) -> bool:
    return PROVIDERS.get(provider_id) == practice_id

def candidate_slots(now: datetime, days: int = 7) -> list[datetime]:
    """Synthetic 9:00–16:30 UTC slots, weekdays only; not production scheduling policy."""
    now = now.astimezone(timezone.utc)
    slots: list[datetime] = []
    for offset in range(days + 1):
        day = (now + timedelta(days=offset)).date()
        if day.weekday() >= 5:
            continue
        for hour in range(9, 17):
            for minute in (0, 30):
                start = datetime(day.year, day.month, day.day, hour, minute, tzinfo=timezone.utc)
                if start > now:
                    slots.append(start)
    return slots

def booking_payload_matches(existing: dict, requested: BookingRequest) -> bool:
    return all((existing[k] == getattr(requested, k)) for k in ("patient_id", "provider_id", "practice_id", "starts_at"))

@router.get("/availability")
def availability(provider_id: str, practice_id: str, days: int = Query(7, ge=1, le=14)):
    if not valid_provider(provider_id, practice_id):
        raise HTTPException(404, "Unknown provider and practice combination")
    candidates = candidate_slots(datetime.now(timezone.utc), days)
    with db() as conn:
        rows = conn.execute(
            "SELECT starts_at FROM bookings WHERE provider_id = %s AND status = 'confirmed' AND starts_at = ANY(%s)",
            (provider_id, candidates),
        ).fetchall()
    occupied = {row["starts_at"] for row in rows}
    return {"provider_id": provider_id, "practice_id": practice_id,
            "slots": [t.isoformat() for t in candidates if t not in occupied],
            "fixture_notice": "Synthetic UTC slots; not CVS scheduling policy"}

@router.post("/bookings", response_model=Booking, status_code=201)
def create_booking(request: BookingRequest, idempotency_key: str = Header(..., min_length=8, max_length=128)):
    if not valid_provider(request.provider_id, request.practice_id):
        raise HTTPException(404, "Unknown provider and practice combination")
    if request.starts_at not in candidate_slots(datetime.now(timezone.utc), 14):
        raise HTTPException(422, "Slot is not in the synthetic availability calendar")
    ends_at = request.starts_at + timedelta(minutes=SLOT_MINUTES)
    with db() as conn:
        # Serialize competing booking attempts on this provider, slot and request key.
        # PostgreSQL unique constraints remain the final concurrency protection.
        with conn.transaction():
            conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (idempotency_key,))
            existing = conn.execute("SELECT * FROM bookings WHERE request_key = %s", (idempotency_key,)).fetchone()
            if existing:
                if not booking_payload_matches(existing, request):
                    raise HTTPException(409, "Idempotency key was already used for a different request")
                return existing
            conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f'{request.provider_id}:{request.starts_at.isoformat()}',))
            conflict = conn.execute(
                "SELECT id FROM bookings WHERE provider_id = %s AND starts_at = %s AND status = 'confirmed'",
                (request.provider_id, request.starts_at),
            ).fetchone()
            if conflict:
                raise HTTPException(409, "Provider slot already booked")
            row = conn.execute(
                "INSERT INTO bookings (id, patient_id, provider_id, practice_id, starts_at, ends_at, request_key, status) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, 'confirmed') RETURNING *",
                (uuid4(), request.patient_id, request.provider_id, request.practice_id, request.starts_at, ends_at, idempotency_key),
            ).fetchone()
            return row

@router.get("/bookings/by-request/{request_key}", response_model=Booking)
def get_by_request(request_key: str):
    with db() as conn:
        row = conn.execute("SELECT * FROM bookings WHERE request_key = %s", (request_key,)).fetchone()
    if not row:
        raise HTTPException(404, "Booking request not found")
    return row

@router.get("/bookings/{booking_id}", response_model=Booking)
def get_booking(booking_id: UUID):
    with db() as conn:
        row = conn.execute("SELECT * FROM bookings WHERE id = %s", (booking_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Booking not found")
    return row
