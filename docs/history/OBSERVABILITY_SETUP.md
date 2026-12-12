# PADX Journey Correlation Increment

This is a targeted implementation increment, not a complete production observability solution. It adds a correlation header and safe request logging without changing booking behavior.

1. Extract this package into your local repository on `feature/booking-final-assurance`.
2. Review `scripts/apply_observability.py`. It checks expected source patterns and changes only `services/api/main.py` and `packages/api-clients/src/api.ts`.
3. From the VS Code Dev Container, run `python scripts/apply_observability.py`.
4. Run `python -m pytest services/api/tests/test_journey_observability.py -q`, then `python -m pytest services/api/tests -q`.
5. Run `npm run build` and `npm audit`.
6. Restart FastAPI and both React development servers, then run `npm run test:e2e`.
7. Inspect a booking response in browser Network tools. Confirm `X-Correlation-ID` is returned and Python logs show the same identifier without patient data.
8. Review `git diff --check` and `git diff` before committing. Do not commit until tests and local journey checks pass.

## Boundaries

The example uses one correlation ID per page session for requests issued through the shared API client. It is not a durable distributed trace, and it does not yet emit a business-completion event. Real identity, structured tracing, trace propagation through downstream services, retention and redaction policy remain future engineering standards work. No real patient data should be used.
