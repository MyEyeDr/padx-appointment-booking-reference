# PADX Hypothetical Decision Contracts v1

These are synthetic domain-owned rule examples, not approved CVS policies.

- POST `/api/decisions/v1/provider-compatibility`
- POST `/api/decisions/v1/appointment-duration`

Both return versioned outcomes with reason codes, explanations and `hypothetical: true`. Missing or stale information returns `insufficient_information`, not a positive decision. The local `X-Reference-Consumer: padx-local-reference` header is a test fixture, not authentication.

The Python functions are a replaceable local evaluator. An eventual MIND adapter could implement the same decision contracts after governance and evidence review. These decisions are hypothetical and do not reserve availability or commit bookings.

Scheduling v2 is the authoritative booking API. It supports the illustrative 30- and 45-minute durations and validates actual availability and interval conflicts before committing. Scheduling v1 remains temporarily available as a deprecated compatibility interface; both versions use the shared interval-aware implementation. None of the example durations or rules are approved business policy.
