# PADX Final Assurance Increment

This is an additive package. It does not replace any existing Python or React code and does not change your Playwright configuration. It adds API-level tests for 45-minute bookings, idempotency, recovery, interval overlap and concurrent booking attempts.

## Installation

1. On your Mac, extract the ZIP into your repository root on `feature/booking-final-assurance`.
2. In your VS Code Dev Container, keep FastAPI and both React shells running in separate terminals.
3. In a fourth terminal run `npx playwright test tests/assurance --project=patient --workers=1`.
4. Then run `bash scripts/run-assurance.sh` for the build, npm audit, Python tests, API assurance and existing Playwright tests.
5. If a test fails, preserve the error output and Playwright trace. Do not clear the database volume.
6. After all checks pass, stage only `tests/assurance`, `scripts/run-assurance.sh` and `FINAL_ASSURANCE_SETUP.md`, then commit locally.

## Important scope and limitations

- Synthetic booking records are persisted to your existing local PostgreSQL database.
- The tests select available slots at runtime and generate unique patient IDs and idempotency keys. They do not require deleting existing bookings.
- The API tests run with one worker to reduce collisions with other test processes. The concurrent test itself submits two requests simultaneously to verify database conflict protection.
- The tests assume Scheduling v2 and its exclusion-constraint migration are installed and the synthetic practice and providers are available.
- Existing UI browser tests still use a shared provider and may require independent fixture isolation before running with multiple workers.
- This package does **not** yet implement end-to-end correlation identifiers or production-grade telemetry. Those are a separate remaining assurance task.
- Local consumer headers are not authentication. No real patient data, production credentials or public exposure.
- A successful run is evidence for the reference implementation, not a production readiness certification.
