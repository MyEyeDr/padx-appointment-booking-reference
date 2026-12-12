import { describe, expect, it } from 'vitest';
import { toCompatibilityRequest } from './requestMappers';
import type { VerifiedFacts } from './api';

const facts: VerifiedFacts = {
  provider_id: 'provider-101',
  practice_id: 'practice-101',
  service_code: 'routine-exam',
  outcome: 'verified',
  reason_code: 'CURRENT_DOMAIN_FACTS_VERIFIED',
  supported_services: ['routine-exam'],
  validated_at: '2026-12-12T12:00:00Z',
  provenance: 'synthetic-provider-domain-fixture-v1',
  facts_current: true,
};

describe('toCompatibilityRequest', () => {
  it('marks current verified domain facts as fresh', () => {
    expect(toCompatibilityRequest(facts)).toEqual({
      service_code: 'routine-exam',
      provider: {
        provider_id: 'provider-101',
        practice_id: 'practice-101',
        supported_services: ['routine-exam'],
        provenance: 'synthetic-provider-domain-fixture-v1',
        freshness_confirmed: true,
      },
    });
  });

  it.each([
    { outcome: 'verified', facts_current: false },
    { outcome: 'unavailable', facts_current: true },
    { outcome: 'incompatible', facts_current: true },
  ] as const)('fails closed for $outcome facts with current=$facts_current', (status) => {
    expect(toCompatibilityRequest({
      ...facts,
      outcome: status.outcome,
      facts_current: status.facts_current,
    }).provider.freshness_confirmed).toBe(false);
  });
});
