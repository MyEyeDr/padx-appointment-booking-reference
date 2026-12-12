"""Run with PADX_RUN_DB_TESTS=1 after applying the SQL migration."""
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from services.api.main import app
from services.api.scheduling import candidate_slots

pytestmark = pytest.mark.skipif(os.getenv('PADX_RUN_DB_TESTS') != '1', reason='Set PADX_RUN_DB_TESTS=1 to run PostgreSQL tests')


def test_booking_idempotency_conflict_and_lookup():
    client = TestClient(app)
    start = candidate_slots(datetime.now(timezone.utc), 7)[-1]
    payload = {'patient_id': 'synthetic-test', 'provider_id': 'provider-101', 'practice_id': 'practice-101', 'starts_at': start.isoformat()}
    key = f'test-{uuid4()}'
    first = client.post('/api/scheduling/bookings', json=payload, headers={'Idempotency-Key': key})
    assert first.status_code == 201, first.text
    second = client.post('/api/scheduling/bookings', json=payload, headers={'Idempotency-Key': key})
    assert second.status_code == 201 and second.json()['id'] == first.json()['id']
    assert client.get(f'/api/scheduling/bookings/by-request/{key}').status_code == 200
    assert client.get(f"/api/scheduling/bookings/{first.json()['id']}").status_code == 200
    other = client.post('/api/scheduling/bookings', json={**payload, 'patient_id': 'synthetic-other'}, headers={'Idempotency-Key': f'test-{uuid4()}'})
    assert other.status_code == 409
    changed = client.post('/api/scheduling/bookings', json={**payload, 'patient_id': 'synthetic-other'}, headers={'Idempotency-Key': key})
    assert changed.status_code == 409
