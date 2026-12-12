from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import psycopg
import pytest
from fastapi import HTTPException
from services.api.scheduling import BookingRequest, booking_payload_matches, candidate_slots, valid_provider
from services.api import scheduling_core
from services.api.scheduling_core import filter_available_slots, overlaps


def test_provider_practice_ownership():
    assert valid_provider('provider-101', 'practice-101')
    assert not valid_provider('provider-101', 'practice-999')


def test_synthetic_slots_are_future_weekdays_and_half_hour_aligned():
    now = datetime(2026, 12, 11, 12, 5, tzinfo=timezone.utc)
    slots = candidate_slots(now, 7)
    assert slots and all(t > now and t.weekday() < 5 and t.minute in (0, 30) for t in slots)


def test_reused_key_payload_must_match():
    dt = datetime(2026, 12, 14, 9, 0, tzinfo=timezone.utc)
    request = BookingRequest(patient_id='synthetic-1', provider_id='provider-101', practice_id='practice-101', starts_at=dt)
    existing = request.model_dump()
    assert booking_payload_matches(existing, request)
    existing['patient_id'] = 'synthetic-2'
    assert not booking_payload_matches(existing, request)


def test_shared_availability_filters_overlaps_but_allows_adjacent_slots():
    start = datetime(2026, 12, 14, 9, tzinfo=timezone.utc)
    booked_start = start + timedelta(minutes=15)
    booked_end = booked_start + timedelta(minutes=45)
    candidates = [
        start,
        start + timedelta(minutes=30),
        booked_end,
    ]

    assert filter_available_slots(
        candidates,
        30,
        [{"starts_at": booked_start, "ends_at": booked_end}],
    ) == [booked_end]
    assert overlaps(booked_start, booked_end, start, start + timedelta(minutes=30))
    assert not overlaps(booked_start, booked_end, booked_end, booked_end + timedelta(minutes=30))


def test_v1_routes_are_deprecated_in_openapi():
    from services.api.main import app

    paths = app.openapi()["paths"]
    for path in (
        "/api/scheduling/availability",
        "/api/scheduling/bookings",
        "/api/scheduling/bookings/by-request/{request_key}",
        "/api/scheduling/bookings/{booking_id}",
    ):
        for operation in paths[path].values():
            assert operation["deprecated"] is True


def test_exclusion_constraint_race_returns_conflict(monkeypatch):
    class Cursor:
        def fetchone(self):
            return None

    class Connection:
        @contextmanager
        def transaction(self):
            yield

        def execute(self, query, params=()):
            del params
            if query.lstrip().startswith("INSERT"):
                raise psycopg.errors.ExclusionViolation("overlap")
            return Cursor()

    @contextmanager
    def fake_db():
        yield Connection()

    monkeypatch.setattr(scheduling_core, "db", fake_db)
    starts_at = scheduling_core.candidate_slots(
        datetime.now(timezone.utc), 14, 30, 30
    )[0]

    with pytest.raises(HTTPException) as error:
        scheduling_core.create_booking(
            patient_id="synthetic-patient",
            provider_id="provider-101",
            practice_id="practice-101",
            starts_at=starts_at,
            duration_minutes=30,
            idempotency_key="unit-test-key",
            increment_minutes=30,
            slot_unavailable_detail="unavailable",
            conflict_detail="overlap",
            idempotency_conflict_detail="idempotency conflict",
        )

    assert error.value.status_code == 409
    assert error.value.detail == "overlap"
