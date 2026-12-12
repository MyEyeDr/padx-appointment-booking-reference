"""PADX Phase 5B duration-aware Scheduling reference.

Additive v2 endpoints. Synthetic policy only. Does not replace Phase 1 APIs.
"""
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4
import os
import psycopg
from psycopg.rows import dict_row
from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix='/api/scheduling/v2', tags=['Duration-Aware Scheduling'])
DB_URL = os.environ.get('DATABASE_URL', 'postgresql://padx:padx_local_only@db:5432/padx')
DURATIONS = {30, 45}  # Synthetic reference, not CVS policy
PRACTICE = 'practice-101'
PROVIDERS = {'provider-101', 'provider-102'}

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
    """Synthetic UTC weekday office hours 09:00-17:00, 15-minute starts."""
    now = now.astimezone(timezone.utc)
    result = []
    for offset in range(days + 1):
        date = (now + timedelta(days=offset)).date()
        if date.weekday() >= 5:
            continue
        opening = datetime(date.year, date.month, date.day, 9, tzinfo=timezone.utc)
        closing = opening + timedelta(hours=8)
        t = opening
        while t + timedelta(minutes=duration) <= closing:
            if t > now:
                result.append(t)
            t += timedelta(minutes=15)
    return result


def validate_selection(provider_id, practice_id, duration):
    if provider_id not in PROVIDERS or practice_id != PRACTICE:
        raise HTTPException(404, 'Unknown synthetic provider or practice')
    if duration not in DURATIONS:
        raise HTTPException(422, 'Unsupported synthetic duration')


def overlaps(start1, end1, start2, end2):
    return start1 < end2 and start2 < end1

@router.get('/availability')
def availability(provider_id: str, practice_id: str, duration_minutes: int = Query(...), days: int = Query(7, ge=1, le=14)):
    validate_selection(provider_id, practice_id, duration_minutes)
    candidates = slot_candidates(datetime.now(timezone.utc), days, duration_minutes)
    if not candidates:
        return {'slots': [], 'duration_minutes': duration_minutes}
    earliest, latest = candidates[0], candidates[-1] + timedelta(minutes=duration_minutes)
    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        rows = conn.execute('''SELECT starts_at, ends_at FROM bookings
            WHERE provider_id = %s AND status = 'confirmed'
            AND starts_at < %s AND ends_at > %s''', (provider_id, latest, earliest)).fetchall()
    free = [t.isoformat() for t in candidates if not any(overlaps(t, t + timedelta(minutes=duration_minutes), r['starts_at'], r['ends_at']) for r in rows)]
    return {'provider_id': provider_id, 'practice_id': practice_id, 'duration_minutes': duration_minutes, 'slots': free,
            'fixture_notice': 'Synthetic UTC 15-minute starts and 30/45-minute durations, not CVS policy'}

@router.post('/bookings', response_model=BookingResult, status_code=201)
def create_booking(request: BookingRequest, idempotency_key: str = Header(..., min_length=8, max_length=128)):
    validate_selection(request.provider_id, request.practice_id, request.duration_minutes)
    if request.starts_at not in slot_candidates(datetime.now(timezone.utc), 14, request.duration_minutes):
        raise HTTPException(422, 'Slot not available in synthetic calendar')
    end = request.starts_at + timedelta(minutes=request.duration_minutes)
    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        with conn.transaction():
            # Lock on idempotency key before reading. Advisory locks serialize same-key retries.
            conn.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))', (idempotency_key,))
            existing = conn.execute('SELECT * FROM bookings WHERE request_key = %s', (idempotency_key,)).fetchone()
            if existing:
                same = all(existing[k] == getattr(request, k) for k in ('patient_id', 'provider_id', 'practice_id', 'starts_at')) and existing['ends_at'] == end
                if not same:
                    raise HTTPException(409, 'Idempotency key already used for another request')
                return {**existing, 'duration_minutes': int((existing['ends_at'] - existing['starts_at']).total_seconds() / 60)}
            # Lock provider, preventing concurrent writes for any overlapping interval.
            conn.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))', (request.provider_id,))
            conflict = conn.execute('''SELECT id FROM bookings WHERE provider_id = %s AND status = 'confirmed'
                AND starts_at < %s AND ends_at > %s LIMIT 1''', (request.provider_id, end, request.starts_at)).fetchone()
            if conflict:
                raise HTTPException(409, 'Provider has an overlapping appointment')
            row = conn.execute('''INSERT INTO bookings (id, patient_id, provider_id, practice_id, starts_at, ends_at, request_key, status)
                VALUES (%s,%s,%s,%s,%s,%s,%s,'confirmed') RETURNING *''',
                (uuid4(), request.patient_id, request.provider_id, request.practice_id, request.starts_at, end, idempotency_key)).fetchone()
            return {**row, 'duration_minutes': request.duration_minutes}

@router.get('/bookings/by-request/{request_key}', response_model=BookingResult)
def by_request(request_key: str):
    with psycopg.connect(DB_URL, row_factory=dict_row) as conn:
        row = conn.execute('SELECT * FROM bookings WHERE request_key = %s', (request_key,)).fetchone()
    if not row:
        raise HTTPException(404, 'Request not found')
    return {**row, 'duration_minutes': int((row['ends_at'] - row['starts_at']).total_seconds() / 60)}
