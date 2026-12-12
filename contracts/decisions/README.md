# PADX Hypothetical Decision Contracts v1

These are synthetic domain-owned rule examples, not approved CVS policies.

- POST `/api/decisions/v1/provider-compatibility`
- POST `/api/decisions/v1/appointment-duration`

Both return versioned outcomes with reason codes, explanations and `hypothetical: true`. Missing or stale information returns `insufficient_information`, not a positive decision. The local `X-Reference-Consumer: padx-local-reference` header is a test fixture, not authentication.

The Python functions are a replaceable local evaluator. An eventual MIND adapter could implement the same decision contracts after governance and evidence review. Scheduling remains authoritative for live availability and appointment commit. The illustrative duration values do not change the Scheduling Service's current fixed synthetic 30-minute slot model. End-to-end duration-aware scheduling is a later integration task, not yet implemented.
