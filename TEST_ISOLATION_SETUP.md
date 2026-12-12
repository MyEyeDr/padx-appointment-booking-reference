# PADX Browser Test Isolation Increment

This is a narrow, guarded update to the existing booking test. It does not overwrite React or Python services. The patient test uses synthetic provider-101 and the associate test uses synthetic provider-102. Both support routine exams. The unsupported-service test remains unchanged.

## Apply
1. Extract ZIP to your local PADX repository root on feature/booking-final-assurance.
2. In VS Code Dev Container, run `python scripts/apply_test_isolation.py`.
3. In `playwright.config.ts`, remove the temporary `workers: 1` line or change it to `workers: 2`. Keep the patient and associate projects.
4. With backend and both React shells running, run `npx playwright test tests/e2e/booking.spec.ts --grep "shared booking journey" --workers=2`.
5. Run `npm run test:e2e`, then `bash scripts/run-assurance.sh`.
6. Review `git diff --check` and `git diff`. Commit only after passing tests.

## Scope
This prevents the previously observed patient and associate booking collision within one test run. It is not complete test isolation across repeated runs, independent test suites or concurrent CI jobs. Durable isolation requires seeded per-test providers, unique scheduling fixtures and database lifecycle management. The test creates synthetic local bookings. Do not delete the PostgreSQL volume to reset it without reviewing the data.
