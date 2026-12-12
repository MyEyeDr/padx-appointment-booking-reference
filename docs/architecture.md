# PADX Architecture

PADX is a synthetic local reference implementation. Its VISTA-aligned design keeps experience, domain information, decisioning, and transaction authority separate.

## Component map

```text
Patient shell ─┐
               ├─> Shared Booking Experience ─> Typed API client
Associate shell┘                                  │
        ┌─────────────────────────────────────────┼─────────────────────┐
        v                                         v                     v
Provider domain validation              Hypothetical decisions   Scheduling v2
        │                                         │                     │
        │                               (compatibility, duration)        v
        └── independent provider facts                          PostgreSQL bookings

Provider/practice governed data product
        └── read-only descriptive snapshot; not transaction authority
```

`services/api/main.py` is the FastAPI composition root: it installs request correlation middleware and registers the API routers. The React shells are intentionally thin; both render the shared component from `products/booking`.

## Responsibilities and boundaries

### Experience and API client

- `apps/patient-shell` and `apps/associate-shell` provide separate local entry points and demo contexts.
- `products/booking` orchestrates the user journey: obtain a provider, validate current domain facts, request hypothetical decisions, fetch availability, submit a booking, and recover an uncertain result.
- `packages/api-clients` owns typed request/response shapes, correlation headers, and request mapping. It does not own domain decisions or booking persistence.

### Provider domain validation

`services/api/provider_validation.py` represents an independent domain service for validating provider, practice, and service facts. In this reference it uses synthetic fixtures and returns provenance and freshness indicators. It does not derive its answer from the governed data product.

### Governed provider/practice data product

`services/api/data_products.py` is a read-only information product. Its static synthetic snapshot can support discovery and display, but must not be used as evidence of current qualifications, live availability, or permission to commit a booking. Its local consumer header is a development marker, not authentication or authorization.

### Hypothetical decisioning

`services/api/decisions.py` models domain-owned compatibility and duration rules. The outcomes are explicitly hypothetical. Missing or stale input fails closed; these rules are neither approved policy nor a substitute for Scheduling validation.

### Scheduling and persistence

- Scheduling v2 in `services/api/scheduling_duration.py` is authoritative for current synthetic availability, interval conflict validation, idempotency, booking creation, and booking lookup.
- Deprecated v1 endpoints in `services/api/scheduling.py` preserve their legacy 30-minute request/response shape but delegate to `services/api/scheduling_core.py`, the shared interval-aware persistence and availability implementation.
- Intervals use half-open semantics: adjacent appointments do not overlap; any positive intersection does.
- The database exclusion constraint in migration 002 protects confirmed appointments even if a writer bypasses application advisory locks. Migrations 001 and 002 are manual and must be applied in order.

The static provider/practice fixture, decision policies, office hours, durations, and providers are synthetic. None describes real CVS policy or production operations.

### Correlation logging

`services/api/journey_observability.py` accepts a constrained correlation ID or generates one, returns it in the response, and logs route-template-level request outcomes. It intentionally does not log request bodies or patient/booking identifiers. This is local correlation, not a durable distributed tracing system.

## Security and deployment boundary

The repository is for local reference use only. The consumer marker is not an identity boundary, and the sample credentials are local placeholders. Do not expose these services publicly or use real patient/provider data.
