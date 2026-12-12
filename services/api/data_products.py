"""Synthetic, read-only Provider and Practice Information data product.

This is a domain-aligned information offering, not a Scheduling transaction API.
No real patient, provider or CVS information is included.
"""
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field

router = APIRouter(prefix='/api/data-products/provider-practice/v1', tags=['Provider and Practice Data Product'])
AS_OF = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
OWNER = 'Synthetic Provider Information Domain'
SOURCE = 'Synthetic reference fixture v1'

class Provider(BaseModel):
    """Versioned provider snapshot; not authoritative current qualification evidence."""

    id: str
    practice_id: str
    display_name: str
    supported_services: list[str]
    qualifications: list[str]
    as_of: datetime

class Practice(BaseModel):
    """Versioned descriptive practice snapshot from the synthetic product."""

    id: str
    display_name: str
    service_codes: list[str]
    as_of: datetime

class ProductMetadata(BaseModel):
    """Governance and freshness metadata for the read-only information product."""

    product_id: str
    contract_version: str
    domain_owner: str
    provenance: str
    as_of: datetime
    freshness_policy: str
    quality_checks: list[str]
    classification: str
    consumer_policy: str
    transaction_authority: bool

PROVIDERS = {
    'provider-101': Provider(id='provider-101', practice_id='practice-101', display_name='Synthetic Provider One', supported_services=['routine-exam', 'specialty-exam'], qualifications=['routine-care', 'specialty-care'], as_of=AS_OF),
    'provider-102': Provider(id='provider-102', practice_id='practice-101', display_name='Synthetic Provider Two', supported_services=['routine-exam'], qualifications=['routine-care'], as_of=AS_OF),
}
PRACTICES = {
    'practice-101': Practice(id='practice-101', display_name='Synthetic Practice One', service_codes=['routine-exam', 'specialty-exam'], as_of=AS_OF)
}

def check_consumer(consumer: str | None) -> None:
    """Enforce the local test marker; this is not an authorization check."""
    # Development-only contract check, NOT authentication or authorization.
    if consumer != 'padx-local-reference':
        raise HTTPException(status_code=403, detail='Unrecognized local reference consumer')

@router.get('/metadata', response_model=ProductMetadata)
def metadata(x_reference_consumer: str | None = Header(default=None)):
    """Return the product contract and its static-snapshot limitations."""
    check_consumer(x_reference_consumer)
    return ProductMetadata(product_id='provider-practice-information', contract_version='1.0.0', domain_owner=OWNER,
        provenance=SOURCE, as_of=AS_OF, freshness_policy='Illustrative snapshot only. Do not use for live scheduling decisions.',
        quality_checks=['unique identifiers', 'practice association', 'supported service codes'],
        classification='Synthetic public test data', consumer_policy='Local reference consumer only', transaction_authority=False)

@router.get('/providers', response_model=list[Provider])
def list_providers(x_reference_consumer: str | None = Header(default=None)):
    """List synthetic provider snapshots without granting transaction authority."""
    check_consumer(x_reference_consumer)
    return list(PROVIDERS.values())

@router.get('/providers/{provider_id}', response_model=Provider)
def get_provider(provider_id: str, x_reference_consumer: str | None = Header(default=None)):
    """Return one provider snapshot or 404 when it is absent."""
    check_consumer(x_reference_consumer)
    if provider_id not in PROVIDERS:
        raise HTTPException(status_code=404, detail='Provider not found')
    return PROVIDERS[provider_id]

@router.get('/practices/{practice_id}', response_model=Practice)
def get_practice(practice_id: str, x_reference_consumer: str | None = Header(default=None)):
    """Return one practice snapshot or 404 when it is absent."""
    check_consumer(x_reference_consumer)
    if practice_id not in PRACTICES:
        raise HTTPException(status_code=404, detail='Practice not found')
    return PRACTICES[practice_id]
