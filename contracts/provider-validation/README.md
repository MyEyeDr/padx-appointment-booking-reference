# Provider Domain Validation Contract

POST `/api/provider-domain/v1/validate-provider`

Request contains provider ID, practice ID and service code. Response contains `verified`, `incompatible` or `unavailable`, reason code, domain-sourced supported services, validation timestamp and provenance. A missing provider never yields `verified`.

This is an independent, synthetic domain-owned source of current facts. It does not call the governed data product and does not change Scheduling or booking transactions. The local `X-Reference-Consumer` header is a test marker and is **not** authentication or authorization. No real patient or provider data is used.

The current React booking flow passes facts to Provider Compatibility only after this service returns `verified` with `facts_current: true`. It must not set `freshness_confirmed` based solely on the governed data product's static snapshot. Compatibility and duration outcomes remain hypothetical.

Scheduling v2 remains authoritative for availability validation and booking commit. Scheduling v1 is retained temporarily as a deprecated compatibility interface; neither provider validation nor the data product commits bookings.
