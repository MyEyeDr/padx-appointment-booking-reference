"""Hypothetical domain-owned decisions for the synthetic PADX booking reference.

This is not an approved CVS business policy. MIND is an optional adapter.
"""
from typing import Literal
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix='/api/decisions/v1', tags=['Hypothetical Booking Decisions'])

# Synthetic practice policy, not production configuration.
PRACTICE_POLICIES = {
    'practice-101': {
        'services': {'routine-exam', 'specialty-exam'},
        'duration_minutes': {'routine-exam': 30, 'specialty-exam': 45},
        'slot_increment_minutes': 15,
    }
}

class ProviderFacts(BaseModel):
    provider_id: str
    practice_id: str
    supported_services: list[str]
    provenance: str = Field(min_length=1)
    freshness_confirmed: bool

class CompatibilityRequest(BaseModel):
    service_code: str
    provider: ProviderFacts

class CompatibilityDecision(BaseModel):
    rule_id: str = 'provider-compatibility'
    rule_version: str = '1.0.0'
    outcome: Literal['compatible', 'incompatible', 'insufficient_information']
    reason_code: str
    explanation: str
    hypothetical: bool = True

class DurationRequest(BaseModel):
    practice_id: str
    service_code: str
    configuration_current: bool

class DurationDecision(BaseModel):
    rule_id: str = 'appointment-duration-slot-allocation'
    rule_version: str = '1.0.0'
    outcome: Literal['determined', 'insufficient_information']
    duration_minutes: int | None = None
    slot_increment_minutes: int | None = None
    reason_code: str
    explanation: str
    hypothetical: bool = True


def evaluate_compatibility(request: CompatibilityRequest) -> CompatibilityDecision:
    """Evaluate synthetic compatibility, failing closed on stale or unknown facts."""
    facts = request.provider
    if not facts.freshness_confirmed:
        return CompatibilityDecision(outcome='insufficient_information', reason_code='STALE_PROVIDER_FACTS', explanation='Current provider facts must be verified before this decision.')
    policy = PRACTICE_POLICIES.get(facts.practice_id)
    if policy is None:
        return CompatibilityDecision(outcome='insufficient_information', reason_code='UNKNOWN_PRACTICE', explanation='Practice policy is unavailable.')
    if request.service_code not in policy['services']:
        return CompatibilityDecision(outcome='incompatible', reason_code='SERVICE_NOT_OFFERED', explanation='This synthetic practice does not offer the requested service.')
    if request.service_code not in facts.supported_services:
        return CompatibilityDecision(outcome='incompatible', reason_code='PROVIDER_NOT_QUALIFIED', explanation='Provider does not support the requested service in the supplied facts.')
    return CompatibilityDecision(outcome='compatible', reason_code='SUPPORTED', explanation='Provider and practice support the requested service in the supplied synthetic facts.')


def evaluate_duration(request: DurationRequest) -> DurationDecision:
    """Resolve the illustrative duration; Scheduling still validates availability."""
    if not request.configuration_current:
        return DurationDecision(outcome='insufficient_information', reason_code='STALE_PRACTICE_CONFIG', explanation='Current practice configuration is required.')
    policy = PRACTICE_POLICIES.get(request.practice_id)
    if not policy or request.service_code not in policy['duration_minutes']:
        return DurationDecision(outcome='insufficient_information', reason_code='UNKNOWN_SERVICE_CONFIG', explanation='No current synthetic duration configuration is available.')
    return DurationDecision(outcome='determined', duration_minutes=policy['duration_minutes'][request.service_code], slot_increment_minutes=policy['slot_increment_minutes'], reason_code='CONFIGURED_DURATION', explanation='Illustrative duration derived from synthetic practice configuration. Scheduling must validate actual availability.')


def check_consumer(consumer: str | None) -> None:
    """Require the local fixture marker, not credentials or authorization."""
    # A local test fixture, not authentication or authorization.
    if consumer != 'padx-local-reference':
        raise HTTPException(status_code=403, detail='Unrecognized local reference consumer')

@router.post('/provider-compatibility', response_model=CompatibilityDecision)
def provider_compatibility(request: CompatibilityRequest, x_reference_consumer: str | None = Header(default=None)):
    """Expose the hypothetical provider-compatibility decision contract."""
    check_consumer(x_reference_consumer)
    return evaluate_compatibility(request)

@router.post('/appointment-duration', response_model=DurationDecision)
def appointment_duration(request: DurationRequest, x_reference_consumer: str | None = Header(default=None)):
    """Expose hypothetical duration configuration for downstream Scheduling."""
    check_consumer(x_reference_consumer)
    return evaluate_duration(request)
