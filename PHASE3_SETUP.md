# Phase 3 - Hypothetical Rules and Decisioning

## Install
Extract the ZIP into the root of the local PADX repository. It adds `services/api/decisions.py`, `services/api/tests/test_decisions.py` and `contracts/decisions/README.md`. It does not replace your existing `main.py` or Scheduling and data product modules.

## Register the router
In `services/api/main.py`, add:

    from services.api.decisions import router as decisions_router

Then add this after `app = FastAPI(...)`:

    app.include_router(decisions_router)

Keep the existing Scheduling router, data product router and health endpoint.

## Test inside VS Code Dev Container
1. Stop Uvicorn with Control+C if needed.
2. Run `python -m pytest services/api/tests/test_decisions.py -q`.
3. Run `python -m pytest services/api/tests -q`.
4. Start `python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload`.
5. Open `http://localhost:8000/docs` and look for **Hypothetical Booking Decisions**.
6. Both POST endpoints require header `X-Reference-Consumer` with value `padx-local-reference`.

## Example request bodies
Provider Compatibility

    {"service_code":"routine-exam","provider":{"provider_id":"provider-101","practice_id":"practice-101","supported_services":["routine-exam"],"provenance":"synthetic-provider-practice-v1","freshness_confirmed":true}}

Appointment Duration

    {"practice_id":"practice-101","service_code":"routine-exam","configuration_current":true}

## Commit locally after verification

    git add services/api/decisions.py services/api/tests/test_decisions.py services/api/main.py contracts/decisions PHASE3_SETUP.md
    git commit -m "Add hypothetical domain-owned decision contracts"

Do not push to GitHub yet.
