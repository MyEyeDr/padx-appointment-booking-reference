# PADX API Contracts

All data and policy in this repository is synthetic. The local `X-Reference-Consumer: padx-local-reference` header is a development contract marker, not authentication or authorization. It is required by the provider/practice data product, provider validation, and decisioning APIs; Scheduling routes do not use it as an authorization control.

The API is served by FastAPI at `http://localhost:8000`; `/docs` exposes the generated OpenAPI document. The descriptions below reflect the current local implementation.

## Request correlation

Requests may include `X-Correlation-ID` containing 8–80 ASCII letters, digits, underscores, or hyphens. Otherwise the middleware generates an ID. The API returns the chosen value in the response header and logs it with the HTTP method, route template, status, and elapsed time. Request bodies and patient/booking identifiers are not logged.

## Health

- `GET /health`
- Returns a small service liveness response. It does not establish that PostgreSQL is ready or that migrations have been applied.

## Provider/practice governed data product

Base path: `/api/data-products/provider-practice/v1`

| Method and path | Purpose |
|---|---|
| `GET /metadata` | Product owner, provenance, snapshot time, freshness guidance, quality checks, classification, and transaction-authority declaration. |
| `GET /providers` | List synthetic provider snapshots. |
| `GET /providers/{provider_id}` | Retrieve a provider snapshot. |
| `GET /practices/{practice_id}` | Retrieve a practice snapshot. |

Responses use versioned Pydantic models. The snapshot is static and read-only; it is not current qualification evidence and cannot authorize or commit a booking. Unknown IDs return 404; an unrecognized or missing local consumer marker returns 403.

See the [provider/practice product contract](../contracts/provider-practice/README.md).

## Provider domain validation

- `POST /api/provider-domain/v1/validate-provider`
- Request: `provider_id`, `practice_id`, `service_code`.
- Outcomes: `verified`, `incompatible`, or `unavailable`, with a reason code, supported services, validation timestamp, provenance, and `facts_current`.
- A missing provider does not verify. A caller may pass facts to compatibility decisioning only when this independent validation says `verified` and `facts_current` is true.

The implementation is a synthetic domain service independent from the governed data product. It is not production identity or provider validation. The response also marks itself `reference_only: true`.

See the [provider validation contract](../contracts/provider-validation/README.md).

## Hypothetical decisions

Base path: `/api/decisions/v1`

| Method and path | Request | Outcomes |
|---|---|---|
| `POST /provider-compatibility` | `service_code` and provider facts including provenance and `freshness_confirmed` | `compatible`, `incompatible`, or `insufficient_information` |
| `POST /appointment-duration` | `practice_id`, `service_code`, and `configuration_current` | `determined` or `insufficient_information` |

Responses include a rule ID/version, reason code, explanation, and `hypothetical: true`; duration results also include duration and slot increment when determined. Stale or missing decision-critical input must not yield a positive result. The sample policy supports routine 30-minute and specialty 45-minute durations; these are illustrative values, not approved policy.

See the [decision contract](../contracts/decisions/README.md).

## Scheduling v2 — authoritative

Base path: `/api/scheduling/v2`. V2 owns availability and booking decisions against the shared PostgreSQL bookings table.

| Method and path | Behavior |
|---|---|
| `GET /availability` | Requires provider, practice, and `duration_minutes` (30 or 45); `days` is 1–14. Returns provider/practice IDs, duration, synthetic future weekday UTC slots with 15-minute start increments, and a fixture notice. Slots exclude intervals that overlap confirmed bookings. |
| `POST /bookings` | Requires an `Idempotency-Key` header (8–128 characters) and patient, provider, practice, timezone-aware `starts_at`, and `duration_minutes`. Returns 201 with booking ID, patient/provider/practice IDs, start/end, duration, request key, and status. |
| `GET /bookings/by-request/{request_key}` | Retrieves a booking by idempotency/request key for retry recovery. |
| `GET /bookings/{booking_id}` | Retrieves a booking by UUID. |

The POST checks the request key before validating a new slot, so a matching retry can recover the original result. Reusing the key for a different payload returns 409. Overlapping confirmed intervals return 409; a half-open adjacent interval is allowed. Invalid provider/practice selections return 404; unsupported durations or starts outside the synthetic calendar return 422.

The sample calendar is weekday UTC, 09:00–17:00, with 15-minute starts. It is not real operating policy.

## Scheduling v1 — deprecated compatibility interface

Base path: `/api/scheduling`. These routes are marked deprecated in OpenAPI and must not be used for new clients. They remain temporarily available while consumers are identified.

| Method and path | Preserved v1 behavior |
|---|---|
| `GET /availability` | Provider, practice, and optional `days` (1–14); returns provider/practice IDs, 30-minute-grid slots, and the fixture notice in the legacy response shape. Availability is interval-aware through the shared Scheduling implementation. |
| `POST /bookings` | Legacy request with patient/provider/practice IDs and timezone-aware `starts_at`, but no duration field; commits a synthetic 30-minute booking. Returns the legacy booking fields (ID, patient/provider/practice IDs, start/end, request key, status). Requires the same idempotency-key header constraints. |
| `GET /bookings/by-request/{request_key}` | Retrieves by request key. |
| `GET /bookings/{booking_id}` | Retrieves by booking UUID. |

V1 retains its legacy request and response models, but shares interval checks, locking, persistence, idempotency, and retrieval with v2. Both interfaces are constrained by the database exclusion constraint in migration 002.
