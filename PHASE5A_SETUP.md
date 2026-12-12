# Phase 5A - Authoritative Provider-Fact Validation

This is the **first** Phase 5 implementation increment, not the complete booking integration.

1. Extract this ZIP into the root of the PADX repository on the `feature/booking-integration` branch.
2. In `services/api/main.py`, add `from services.api.provider_validation import router as provider_validation_router`.
3. After `app = FastAPI(...)`, add `app.include_router(provider_validation_router)`. Keep all existing routes.
4. In the VS Code Dev Container terminal run `python -m pytest services/api/tests/test_provider_validation.py -q`.
5. Run `python -m pytest services/api/tests -q`. PostgreSQL tests remain gated by `PADX_RUN_DB_TESTS=1`.
6. Start `python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload`.
7. In `http://localhost:8000/docs`, find **Authoritative Provider Validation** and POST to `/api/provider-domain/v1/validate-provider`. Set `X-Reference-Consumer` to `padx-local-reference`.
8. Try `{"provider_id":"provider-101","practice_id":"practice-101","service_code":"routine-exam"}`. Expect `outcome: verified` and `facts_current: true`.
9. Try a missing provider. Expect `outcome: unavailable`.
10. Stop Uvicorn, review `git diff`, then stage `services/api/provider_validation.py services/api/tests/test_provider_validation.py services/api/main.py contracts/provider-validation PHASE5A_SETUP.md` and commit locally.

## Architectural safeguards

This reference is deliberately synthetic and unauthenticated. It is not production-ready and should not be publicly exposed. It does not modify the governed data product, decision evaluator, Scheduling schema or frontend. The next increment will make Scheduling duration-aware with PostgreSQL interval-overlap protection before the React booking flow is enabled.
