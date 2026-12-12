"""Synthetic authoritative Provider domain validation for PADX Phase 5.

This is a domain service, not a data product and not CVS production policy.
"""
from datetime import datetime, timezone
from typing import Literal
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix='/api/provider-domain/v1', tags=['Authoritative Provider Validation'])

# Independent domain-owned fixture. Do not import or trust data_products.PROVIDERS.
DOMAIN_PROVIDER_FACTS = {
    'provider-101': {'practice_id': 'practice-101', 'services': ('routine-exam', 'specialty-exam')},
    'provider-102': {'practice_id': 'practice-101', 'services': ('routine-exam',)},
}

class ProviderValidationRequest(BaseModel):
    provider_id: str = Field(min_length=1)
    practice_id: str = Field(min_length=1)
    service_code: str = Field(min_length=1)

class ProviderValidationResponse(BaseModel):
    provider_id: str
    practice_id: str
    service_code: str
    outcome: Literal['verified', 'incompatible', 'unavailable']
    reason_code: str
    supported_services: list[str]
    validated_at: datetime
    provenance: str
    facts_current: bool
    reference_only: bool = True


def validate_provider(request: ProviderValidationRequest) -> ProviderValidationResponse:
    """Validate against independent synthetic domain facts, not product snapshots."""
    now = datetime.now(timezone.utc)
    facts = DOMAIN_PROVIDER_FACTS.get(request.provider_id)
    common = dict(provider_id=request.provider_id, practice_id=request.practice_id,
                  service_code=request.service_code, validated_at=now,
                  provenance='synthetic-provider-domain-fixture-v1')
    if facts is None:
        return ProviderValidationResponse(**common, outcome='unavailable',
             reason_code='PROVIDER_NOT_FOUND', supported_services=[], facts_current=False)
    services = list(facts['services'])
    if facts['practice_id'] != request.practice_id:
        return ProviderValidationResponse(**common, outcome='incompatible',
             reason_code='PRACTICE_MISMATCH', supported_services=services, facts_current=True)
    if request.service_code not in services:
        return ProviderValidationResponse(**common, outcome='incompatible',
             reason_code='SERVICE_NOT_SUPPORTED', supported_services=services, facts_current=True)
    return ProviderValidationResponse(**common, outcome='verified',
         reason_code='CURRENT_DOMAIN_FACTS_VERIFIED', supported_services=services, facts_current=True)

@router.post('/validate-provider', response_model=ProviderValidationResponse)
def validate_endpoint(request: ProviderValidationRequest,
                      x_reference_consumer: str | None = Header(default=None)):
    """Expose current-fact validation behind the local-only consumer marker."""
    # Development-only consumer marker. NOT real authentication or authorization.
    if x_reference_consumer != 'padx-local-reference':
        raise HTTPException(status_code=403, detail='Unrecognized local reference consumer')
    return validate_provider(request)
