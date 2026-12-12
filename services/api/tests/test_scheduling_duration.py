from datetime import datetime, timedelta, timezone
from services.api.scheduling_duration import overlaps, slot_candidates, BookingRequest

def test_intervals_overlap_but_adjacent_do_not():
    t = datetime(2026, 12, 14, 9, tzinfo=timezone.utc)
    assert overlaps(t, t + timedelta(minutes=45), t + timedelta(minutes=30), t + timedelta(minutes=60))
    assert not overlaps(t, t + timedelta(minutes=45), t + timedelta(minutes=45), t + timedelta(minutes=75))

def test_45_minute_slots_fit_within_office_hours():
    now = datetime(2026, 12, 14, 8, tzinfo=timezone.utc)
    slots = slot_candidates(now, 1, 45)
    assert slots and all(t.minute in (0, 15, 30, 45) and t.hour >= 9 and t + timedelta(minutes=45) <= t.replace(hour=17, minute=0) for t in slots)

def test_30_minute_slots_fit_within_office_hours():
    now = datetime(2026, 12, 14, 8, tzinfo=timezone.utc)
    slots = slot_candidates(now, 1, 30)
    assert slots and all(t.minute in (0, 15, 30, 45) and t + timedelta(minutes=30) <= t.replace(hour=17, minute=0) for t in slots)

def test_booking_requires_timezone():
    from pydantic import ValidationError
    try:
        BookingRequest(patient_id='synthetic', provider_id='provider-101', practice_id='practice-101', starts_at=datetime(2026,12,14,9), duration_minutes=45)
        assert False
    except ValidationError:
        pass
