"""Authoritative v2 routes for the synthetic PADX Scheduling reference."""
from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from services.api import scheduling_core

router = APIRouter(prefix='/api/scheduling/v2', tags=['Duration-Aware Scheduling'])
DURATIONS = scheduling_core.DURATIONS
PRACTICE = 'practice-101'
PROVIDERS = set(scheduling_core.PROVIDERS)

class BookingRequest(BaseModel):
    patient_id: str = Field(min_length=1, max_length=80)
    provider_id: str
    practice_id: str
    starts_at: datetime
    duration_minutes: int

    @field_validator('starts_at')
    @classmethod
    def aware_utc(cls, value: datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError('Timezone is required')
        return value.astimezone(timezone.utc)

class BookingResult(BookingRequest):
    id: UUID
    ends_at: datetime
    request_key: str
    status: str


def slot_candidates(now: datetime, days: int, duration: int):
    """Generate v2's synthetic calendar starts at 15-minute increments."""
    return scheduling_core.candidate_slots(now, days, duration, 15)


def validate_selection(provider_id, practice_id, duration):
    """Validate the supported synthetic provider, practice, and duration."""
    if provider_id not in PROVIDERS or practice_id != PRACTICE:
        raise HTTPException(404, 'Unknown synthetic provider or practice')
    if duration not in DURATIONS:
        raise HTTPException(422, 'Unsupported synthetic duration')


def overlaps(start1, end1, start2, end2):
    """Use the shared half-open interval rule for v2 callers."""
    return scheduling_core.overlaps(start1, end1, start2, end2)

@router.get('/availability')
def availability(provider_id: str, practice_id: str, duration_minutes: int = Query(...), days: int = Query(7, ge=1, le=14)):
    """Return duration-aware v2 availability after shared interval filtering."""
    validate_selection(provider_id, practice_id, duration_minutes)
    if not slot_candidates(datetime.now(timezone.utc), days, duration_minutes):
        return {'slots': [], 'duration_minutes': duration_minutes}
    slots = scheduling_core.available_slots(
        provider_id, practice_id, days, duration_minutes, 15
    )
    return {'provider_id': provider_id, 'practice_id': practice_id, 'duration_minutes': duration_minutes, 'slots': [slot.isoformat() for slot in slots],
            'fixture_notice': 'Synthetic UTC 15-minute starts and 30/45-minute durations, not CVS policy'}

@router.post('/bookings', response_model=BookingResult, status_code=201)
def create_booking(request: BookingRequest, idempotency_key: str = Header(..., min_length=8, max_length=128)):
    """Create or safely recover a v2 booking through the shared core."""
    validate_selection(request.provider_id, request.practice_id, request.duration_minutes)
    row = scheduling_core.create_booking(
        patient_id=request.patient_id,
        provider_id=request.provider_id,
        practice_id=request.practice_id,
        starts_at=request.starts_at,
        duration_minutes=request.duration_minutes,
        idempotency_key=idempotency_key,
        increment_minutes=15,
        slot_unavailable_detail='Slot not available in synthetic calendar',
        conflict_detail='Provider has an overlapping appointment',
        idempotency_conflict_detail='Idempotency key already used for another request',
    )
    return {**row, 'duration_minutes': request.duration_minutes}

@router.get('/bookings/by-request/{request_key}', response_model=BookingResult)
def by_request(request_key: str):
    """Recover a v2 booking by its idempotency key."""
    row = scheduling_core.booking_by_request(request_key)
    if not row:
        raise HTTPException(404, 'Request not found')
    return {**row, 'duration_minutes': int((row['ends_at'] - row['starts_at']).total_seconds() / 60)}


@router.get('/bookings/{booking_id}', response_model=BookingResult)
def get_booking(booking_id: UUID):
    """Retrieve a v2 booking by UUID, including its derived duration."""
    row = scheduling_core.booking_by_id(booking_id)
    if not row:
        raise HTTPException(404, 'Booking not found')
    return {**row, 'duration_minutes': int((row['ends_at'] - row['starts_at']).total_seconds() / 60)}
