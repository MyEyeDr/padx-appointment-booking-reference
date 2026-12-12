from fastapi import FastAPI
from fastapi.testclient import TestClient
from services.api.decisions import router, evaluate_compatibility, evaluate_duration, CompatibilityRequest, DurationRequest

app = FastAPI()
app.include_router(router)
client = TestClient(app)
HEADERS = {'X-Reference-Consumer': 'padx-local-reference'}
FACTS = {'provider_id': 'provider-101', 'practice_id': 'practice-101', 'supported_services': ['routine-exam'], 'provenance': 'synthetic-provider-practice-v1', 'freshness_confirmed': True}

def test_compatible_and_incompatible_provider():
    ok = client.post('/api/decisions/v1/provider-compatibility', headers=HEADERS, json={'service_code':'routine-exam','provider':FACTS})
    assert ok.status_code == 200 and ok.json()['outcome'] == 'compatible'
    no = client.post('/api/decisions/v1/provider-compatibility', headers=HEADERS, json={'service_code':'specialty-exam','provider':FACTS})
    assert no.status_code == 200 and no.json()['reason_code'] == 'PROVIDER_NOT_QUALIFIED'

def test_stale_provider_facts_fail_closed():
    response = client.post('/api/decisions/v1/provider-compatibility', headers=HEADERS, json={'service_code':'routine-exam','provider':{**FACTS,'freshness_confirmed':False}})
    assert response.json()['outcome'] == 'insufficient_information'

def test_duration_and_stale_config():
    path='/api/decisions/v1/appointment-duration'
    ok=client.post(path,headers=HEADERS,json={'practice_id':'practice-101','service_code':'routine-exam','configuration_current':True})
    assert ok.status_code==200 and ok.json()['duration_minutes']==30 and ok.json()['hypothetical']
    stale=client.post(path,headers=HEADERS,json={'practice_id':'practice-101','service_code':'routine-exam','configuration_current':False})
    assert stale.json()['outcome']=='insufficient_information' and stale.json()['duration_minutes'] is None

def test_local_consumer_gate():
    response=client.post('/api/decisions/v1/appointment-duration',json={'practice_id':'practice-101','service_code':'routine-exam','configuration_current':True})
    assert response.status_code==403
