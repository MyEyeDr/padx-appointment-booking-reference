# Provider and Practice Information Data Product v1

Synthetic reference only. Owned by a domain-aligned information team, distinct from the authoritative Scheduling transaction service.

## Contract

- GET `/api/data-products/provider-practice/v1/metadata`
- GET `/api/data-products/provider-practice/v1/providers`
- GET `/api/data-products/provider-practice/v1/providers/{provider_id}`
- GET `/api/data-products/provider-practice/v1/practices/{practice_id}`
- Local-only header `X-Reference-Consumer: padx-local-reference`

Every response uses versioned Pydantic models. Metadata declares owner, provenance, snapshot timestamp, freshness guidance, quality checks and classification.

## Limitations

The local consumer header is a test fixture, not authentication or authorization. No production identity or real data is used. Data product snapshots must not determine live availability, provider qualification freshness, or booking commits. Scheduling v2 is authoritative for live availability and booking transactions; Scheduling v1 is a deprecated compatibility interface.

The snapshot timestamp is intentionally static to illustrate freshness checks. Current provider facts are validated independently by the Provider Domain Validation service. Hypothetical decisioning is implemented separately and must not be treated as approved policy.
