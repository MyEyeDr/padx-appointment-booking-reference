from fastapi.testclient import TestClient
from services.api.data_products import router
from fastapi import FastAPI

app = FastAPI()
app.include_router(router)
client = TestClient(app)
HEADERS = {'X-Reference-Consumer': 'padx-local-reference'}

def test_metadata_has_governance_and_no_transaction_authority():
    r = client.get('/api/data-products/provider-practice/v1/metadata', headers=HEADERS)
    assert r.status_code == 200
    value = r.json()
    assert value['contract_version'] == '1.0.0'
    assert value['transaction_authority'] is False
    assert value['provenance'] and value['freshness_policy']

def test_provider_and_practice_contracts():
    p = client.get('/api/data-products/provider-practice/v1/providers/provider-101', headers=HEADERS)
    assert p.status_code == 200
    assert p.json()['practice_id'] == 'practice-101'
    assert 'routine-exam' in p.json()['supported_services']
    practice = client.get('/api/data-products/provider-practice/v1/practices/practice-101', headers=HEADERS)
    assert practice.status_code == 200
    assert 'routine-exam' in practice.json()['service_codes']

def test_missing_provider_and_local_consumer_gate():
    assert client.get('/api/data-products/provider-practice/v1/providers/missing', headers=HEADERS).status_code == 404
    assert client.get('/api/data-products/provider-practice/v1/providers').status_code == 403

def test_read_only():
    assert client.post('/api/data-products/provider-practice/v1/providers', headers=HEADERS, json={}).status_code == 405
