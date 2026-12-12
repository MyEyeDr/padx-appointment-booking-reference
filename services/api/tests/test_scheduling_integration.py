"""Run with PADX_RUN_DB_TESTS=1 after applying the SQL migration."""
import os
from datetime import datetime, timedelta
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from services.api.main import app

pytestmark = pytest.mark.skipif(os.getenv('PADX_RUN_DB_TESTS') != '1', reason='Set PADX_RUN_DB_TESTS=1 to run PostgreSQL tests')


def test_booking_idempotency_conflict_and_lookup():
    client = TestClient(app)
    availability = client.get('/api/scheduling/availability', params={
        'provider_id': 'provider-101', 'practice_id': 'practice-101', 'days': 14})
    assert availability.status_code == 200
    start = datetime.fromisoformat(availability.json()['slots'][0])
    payload = {'patient_id': 'synthetic-test', 'provider_id': 'provider-101', 'practice_id': 'practice-101', 'starts_at': start.isoformat()}
    key = f'test-{uuid4()}'
    first = client.post('/api/scheduling/bookings', json=payload, headers={'Idempotency-Key': key})
    assert first.status_code == 201, first.text
    assert set(first.json()) == {
        'id', 'patient_id', 'provider_id', 'practice_id', 'starts_at',
        'ends_at', 'request_key', 'status',
    }
    second = client.post('/api/scheduling/bookings', json=payload, headers={'Idempotency-Key': key})
    assert second.status_code == 201 and second.json()['id'] == first.json()['id']
    assert client.get(f'/api/scheduling/bookings/by-request/{key}').status_code == 200
    assert client.get(f"/api/scheduling/bookings/{first.json()['id']}").status_code == 200
    other = client.post('/api/scheduling/bookings', json={**payload, 'patient_id': 'synthetic-other'}, headers={'Idempotency-Key': f'test-{uuid4()}'})
    assert other.status_code == 409
    changed = client.post('/api/scheduling/bookings', json={**payload, 'patient_id': 'synthetic-other'}, headers={'Idempotency-Key': key})
    assert changed.status_code == 409


def test_v2_30_minute_booking_supports_retry_and_both_lookups():
    client = TestClient(app)
    availability = client.get('/api/scheduling/v2/availability', params={
        'provider_id': 'provider-101', 'practice_id': 'practice-101',
        'duration_minutes': 30, 'days': 14})
    assert availability.status_code == 200
    assert availability.json()['slots']
    start = availability.json()['slots'][0]
    key = f'test-v2-{uuid4()}'
    payload = {
        'patient_id': f'synthetic-{uuid4()}',
        'provider_id': 'provider-101',
        'practice_id': 'practice-101',
        'starts_at': start,
        'duration_minutes': 30,
    }

    first = client.post('/api/scheduling/v2/bookings', json=payload,
                        headers={'Idempotency-Key': key})
    assert first.status_code == 201, first.text
    created = first.json()
    assert datetime.fromisoformat(created['ends_at']) - datetime.fromisoformat(created['starts_at']) == timedelta(minutes=30)

    retry = client.post('/api/scheduling/v2/bookings', json=payload,
                        headers={'Idempotency-Key': key})
    assert retry.status_code == 201
    assert retry.json()['id'] == created['id']
    changed = client.post('/api/scheduling/v2/bookings', json={
        **payload, 'patient_id': f'synthetic-{uuid4()}'},
        headers={'Idempotency-Key': key})
    assert changed.status_code == 409
    assert client.get(f'/api/scheduling/v2/bookings/by-request/{key}').json()['id'] == created['id']
    assert client.get(f"/api/scheduling/v2/bookings/{created['id']}").json()['id'] == created['id']


def test_v1_compatibility_shares_interval_conflicts_with_v2():
    client = TestClient(app)
    v1_availability = client.get('/api/scheduling/availability', params={
        'provider_id': 'provider-101', 'practice_id': 'practice-101', 'days': 14})
    assert v1_availability.status_code == 200
    free_v1_slots = set(v1_availability.json()['slots'])

    v2_availability = client.get('/api/scheduling/v2/availability', params={
        'provider_id': 'provider-101', 'practice_id': 'practice-101',
        'duration_minutes': 45, 'days': 14})
    assert v2_availability.status_code == 200

    booking = None
    for slot in v2_availability.json()['slots']:
        start = datetime.fromisoformat(slot)
        if start.minute not in (15, 45):
            continue
        overlapping_v1_start = start - timedelta(minutes=15)
        adjacent_v1_start = start + timedelta(minutes=45)
        if (overlapping_v1_start.isoformat() in free_v1_slots
                and adjacent_v1_start.isoformat() in free_v1_slots):
            booking = (start, overlapping_v1_start, adjacent_v1_start)
            break
    assert booking is not None, 'Expected a free 45-minute slot with free adjacent v1 slots'

    start, overlapping_v1_start, adjacent_v1_start = booking
    v2_key = f'test-v2-overlap-{uuid4()}'
    v2_payload = {
        'patient_id': f'synthetic-{uuid4()}',
        'provider_id': 'provider-101',
        'practice_id': 'practice-101',
        'starts_at': start.isoformat(),
        'duration_minutes': 45,
    }
    created = client.post('/api/scheduling/v2/bookings', json=v2_payload,
                          headers={'Idempotency-Key': v2_key})
    assert created.status_code == 201, created.text
    created_body = created.json()
    assert datetime.fromisoformat(created_body['ends_at']) - datetime.fromisoformat(
        created_body['starts_at']) == timedelta(minutes=45)

    updated_v1_availability = client.get('/api/scheduling/availability', params={
        'provider_id': 'provider-101', 'practice_id': 'practice-101', 'days': 14})
    assert overlapping_v1_start.isoformat() not in updated_v1_availability.json()['slots']
    assert adjacent_v1_start.isoformat() in updated_v1_availability.json()['slots']

    conflict = client.post('/api/scheduling/bookings', json={
        **v2_payload,
        'patient_id': f'synthetic-{uuid4()}',
        'starts_at': overlapping_v1_start.isoformat(),
    }, headers={'Idempotency-Key': f'test-v1-conflict-{uuid4()}'})
    assert conflict.status_code == 409, conflict.text

    adjacent = client.post('/api/scheduling/bookings', json={
        **v2_payload,
        'patient_id': f'synthetic-{uuid4()}',
        'starts_at': adjacent_v1_start.isoformat(),
    }, headers={'Idempotency-Key': f'test-v1-adjacent-{uuid4()}'})
    assert adjacent.status_code == 201, adjacent.text
    assert datetime.fromisoformat(adjacent.json()['ends_at']) - datetime.fromisoformat(
        adjacent.json()['starts_at']) == timedelta(minutes=30)
