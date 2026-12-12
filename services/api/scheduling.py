"""Deprecated compatibility routes for the shared Scheduling implementation."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from services.api import scheduling_core

router = APIRouter(
    prefix="/api/scheduling",
    tags=["Scheduling"],
    deprecated=True,
)
SLOT_MINUTES = 30
PROVIDERS = scheduling_core.PROVIDERS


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


def valid_provider(provider_id: str, practice_id: str) -> bool:
    """Retain the v1 helper contract while sharing provider fixtures."""
    return scheduling_core.valid_provider(provider_id, practice_id)


def candidate_slots(now: datetime, days: int = 7) -> list[datetime]:
    """Preserve v1's 30-minute grid using the shared calendar generator."""
    return scheduling_core.candidate_slots(
        now, days, SLOT_MINUTES, SLOT_MINUTES
    )


def booking_payload_matches(existing: dict[str, Any], requested: BookingRequest) -> bool:
    """Compare fields present in the legacy v1 request model."""
    return all(
        existing[key] == getattr(requested, key)
        for key in ("patient_id", "provider_id", "practice_id", "starts_at")
    )


@router.get("/availability")
def availability(
    provider_id: str,
    practice_id: str,
    days: int = Query(7, ge=1, le=14),
):
    """Return the legacy slot response using shared interval filtering."""
    if not valid_provider(provider_id, practice_id):
        raise HTTPException(404, "Unknown provider and practice combination")
    slots = scheduling_core.available_slots(
        provider_id, practice_id, days, SLOT_MINUTES, SLOT_MINUTES
    )
    return {
        "provider_id": provider_id,
        "practice_id": practice_id,
        "slots": [slot.isoformat() for slot in slots],
        "fixture_notice": "Synthetic UTC slots; not CVS scheduling policy",
    }


@router.post("/bookings", response_model=Booking, status_code=201)
def create_booking(
    request: BookingRequest,
    idempotency_key: str = Header(..., min_length=8, max_length=128),
):
    """Adapt v1's implicit 30-minute booking contract to the shared core."""
    if not valid_provider(request.provider_id, request.practice_id):
        raise HTTPException(404, "Unknown provider and practice combination")
    return scheduling_core.create_booking(
        patient_id=request.patient_id,
        provider_id=request.provider_id,
        practice_id=request.practice_id,
        starts_at=request.starts_at,
        duration_minutes=SLOT_MINUTES,
        idempotency_key=idempotency_key,
        increment_minutes=SLOT_MINUTES,
        slot_unavailable_detail="Slot is not in the synthetic availability calendar",
        conflict_detail="Provider slot already booked",
        idempotency_conflict_detail=(
            "Idempotency key was already used for a different request"
        ),
    )


@router.get("/bookings/by-request/{request_key}", response_model=Booking)
def get_by_request(request_key: str):
    """Retain the v1 idempotency-key lookup response contract."""
    row = scheduling_core.booking_by_request(request_key)
    if not row:
        raise HTTPException(404, "Booking request not found")
    return row


@router.get("/bookings/{booking_id}", response_model=Booking)
def get_booking(booking_id: UUID):
    """Retain the v1 booking-ID lookup response contract."""
    row = scheduling_core.booking_by_id(booking_id)
    if not row:
        raise HTTPException(404, "Booking not found")
    return row
