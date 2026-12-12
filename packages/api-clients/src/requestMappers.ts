import type { VerifiedFacts } from './api';

/** Map independently verified domain facts into the hypothetical decision contract. */
export function toCompatibilityRequest(facts: VerifiedFacts) {
  return {
    service_code: facts.service_code,
    provider: {
      provider_id: facts.provider_id,
      practice_id: facts.practice_id,
      supported_services: facts.supported_services,
      provenance: facts.provenance,
      freshness_confirmed: facts.outcome === 'verified' && facts.facts_current,
    },
  };
}
