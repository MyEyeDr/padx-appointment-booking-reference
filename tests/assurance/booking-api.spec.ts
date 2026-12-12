import { test, expect } from '../fixtures/isolated-booking';
import { randomUUID } from 'node:crypto';

const provider = 'provider-101';
const practice = 'practice-101';

test('45-minute booking reserves its interval, prevents overlap and supports idempotent recovery', async ({ request, bookingApi }) => {
  const BASE = bookingApi.url;
  const availability = await request.get(`${BASE}/api/scheduling/v2/availability`, {
    params: { provider_id: provider, practice_id: practice, duration_minutes: '45', days: '14' }
  });
  expect(availability.status()).toBe(200);
  const slots: string[] = (await availability.json()).slots;
  expect(slots.length, 'A synthetic 45-minute slot must be available').toBeGreaterThan(0);
  const start = slots[0];
  const key = `assurance-${randomUUID()}`;
  const body = { patient_id: `synthetic-${randomUUID()}`, provider_id: provider,
    practice_id: practice, starts_at: start, duration_minutes: 45 };
  const first = await request.post(`${BASE}/api/scheduling/v2/bookings`, {
    headers: { 'Idempotency-Key': key }, data: body
  });
  expect(first.status()).toBe(201);
  const created = await first.json();
  expect(new Date(created.ends_at).getTime() - new Date(created.starts_at).getTime()).toBe(45 * 60000);
  const repeat = await request.post(`${BASE}/api/scheduling/v2/bookings`, {
    headers: { 'Idempotency-Key': key }, data: body
  });
  expect(repeat.status()).toBe(201);
  expect((await repeat.json()).id).toBe(created.id);
  const recovered = await request.get(`${BASE}/api/scheduling/v2/bookings/by-request/${encodeURIComponent(key)}`);
  expect(recovered.status()).toBe(200);
  expect((await recovered.json()).id).toBe(created.id);
  const overlap = await request.post(`${BASE}/api/scheduling/v2/bookings`, {
    headers: { 'Idempotency-Key': `assurance-${randomUUID()}` },
    data: { ...body, patient_id: `synthetic-${randomUUID()}`,
      starts_at: new Date(new Date(start).getTime() + 15 * 60000).toISOString(), duration_minutes: 30 }
  });
  expect(overlap.status()).toBe(409);
});

test('concurrent attempts for one provider and slot admit only one booking', async ({ request, bookingApi }) => {
  const BASE = bookingApi.url;
  const response = await request.get(`${BASE}/api/scheduling/v2/availability`, {
    params: { provider_id: 'provider-102', practice_id: practice, duration_minutes: '30', days: '14' }
  });
  expect(response.status()).toBe(200);
  const slots: string[] = (await response.json()).slots;
  expect(slots.length).toBeGreaterThan(0);
  const start = slots[slots.length - 1];
  const make = () => request.post(`${BASE}/api/scheduling/v2/bookings`, {
    headers: { 'Idempotency-Key': `concurrent-${randomUUID()}` },
    data: { patient_id: `synthetic-${randomUUID()}`, provider_id: 'provider-102',
      practice_id: practice, starts_at: start, duration_minutes: 30 }
  });
  const results = await Promise.all([make(), make()]);
  expect(results.map(r => r.status()).sort()).toEqual([201, 409]);
});
