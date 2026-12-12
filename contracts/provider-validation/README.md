# Provider Domain Validation Contract

POST `/api/provider-domain/v1/validate-provider`

Request contains provider ID, practice ID and service code. Response contains `verified`, `incompatible` or `unavailable`, reason code, domain-sourced supported services, validation timestamp and provenance. A missing provider never yields `verified`.

This is an independent, synthetic domain-owned source of current facts. It does not call the governed data product and does not change Scheduling or booking transactions. The local `X-Reference-Consumer` header is a test marker and is **not** authentication or authorization. No real patient or provider data is used.

In a later integration, only a `verified` result with current domain facts may be passed to Provider Compatibility. A UI must not set `freshness_confirmed` based solely on a data product snapshot.
