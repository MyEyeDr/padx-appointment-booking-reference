from fastapi import FastAPI
from fastapi.testclient import TestClient
from services.api.provider_validation import router, validate_provider, ProviderValidationRequest

app = FastAPI()
app.include_router(router)
client = TestClient(app)
PATH = '/api/provider-domain/v1/validate-provider'
HEADERS = {'X-Reference-Consumer': 'padx-local-reference'}


def test_verified_facts_have_domain_provenance_and_timestamp():
    r = client.post(PATH, headers=HEADERS, json={
        'provider_id': 'provider-101', 'practice_id': 'practice-101', 'service_code': 'routine-exam'})
    assert r.status_code == 200
    data = r.json()
    assert data['outcome'] == 'verified' and data['facts_current'] is True
    assert data['provenance'].startswith('synthetic-provider-domain')
    assert data['validated_at']


def test_invalid_practice_and_service_fail_closed():
    for practice, service, reason in [
        ('practice-999', 'routine-exam', 'PRACTICE_MISMATCH'),
        ('practice-101', 'specialty-exam', 'SERVICE_NOT_SUPPORTED')]:
        r = client.post(PATH, headers=HEADERS, json={
            'provider_id': 'provider-102', 'practice_id': practice, 'service_code': service})
        assert r.status_code == 200 and r.json()['reason_code'] == reason
        assert r.json()['outcome'] != 'verified'


def test_unknown_provider_is_unavailable():
    r = client.post(PATH, headers=HEADERS, json={
        'provider_id': 'missing', 'practice_id': 'practice-101', 'service_code': 'routine-exam'})
    assert r.json()['outcome'] == 'unavailable'
    assert r.json()['facts_current'] is False


def test_consumer_marker_required():
    r = client.post(PATH, json={
        'provider_id': 'provider-101', 'practice_id': 'practice-101', 'service_code': 'routine-exam'})
    assert r.status_code == 403


def test_domain_validation_does_not_depend_on_data_product_fixture():
    from services.api import data_products
    original = data_products.PROVIDERS.copy()
    try:
        data_products.PROVIDERS.clear()
        result = validate_provider(ProviderValidationRequest(
            provider_id='provider-101', practice_id='practice-101', service_code='routine-exam'))
        assert result.outcome == 'verified'
    finally:
        data_products.PROVIDERS.update(original)
