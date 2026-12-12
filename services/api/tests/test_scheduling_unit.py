from datetime import datetime, timedelta, timezone
from uuid import uuid4
from services.api.scheduling import BookingRequest, booking_payload_matches, candidate_slots, valid_provider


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
