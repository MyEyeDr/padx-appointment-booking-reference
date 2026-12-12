# Phase 5B - Duration-Aware Scheduling

This is an **additive** synthetic Scheduling v2 implementation. Existing Scheduling v1, provider validation, decisioning and data product APIs remain unchanged.

## Install
1. Extract ZIP into local PADX repository root on `feature/booking-integration`.
2. Open `services/api/main.py` and add `from services.api.scheduling_duration import router as duration_router`.
3. After `app = FastAPI(...)`, add `app.include_router(duration_router)` and save. Keep all existing registrations.
4. In a regular macOS Terminal, stop the running FastAPI process if necessary, then apply the migration in the repository root using `docker compose exec -T db psql -v ON_ERROR_STOP=1 -U padx -d padx < services/api/migrations/002_duration_overlap.sql`.
5. If the migration fails because existing synthetic bookings overlap, **stop** and inspect the conflicting local records. Do not drop the database or volume automatically. If it reports the constraint already exists, do not reapply.
6. In the Dev Container run `python -m pytest services/api/tests/test_scheduling_duration.py -q` and then `python -m pytest services/api/tests -q`.
7. Start `python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload`.
8. Open `http://localhost:8000/docs` and find **Duration-Aware Scheduling**.

## Swagger verification
- GET `/api/scheduling/v2/availability` with `provider-101`, `practice-101`, `duration_minutes=45`.
- Select a returned slot and POST `/api/scheduling/v2/bookings` with header `Idempotency-Key: phase5b-demo-001` and body `{"patient_id":"synthetic-patient-001","provider_id":"provider-101","practice_id":"practice-101","starts_at":"REPLACE_WITH_RETURNED_SLOT","duration_minutes":45}`.
- Expect HTTP 201, with end time 45 minutes after start.
- Repeat the same request and key. Expect the original booking.
- Attempt an overlapping start with a different key. Expect HTTP 409.
- GET `/api/scheduling/v2/bookings/by-request/phase5b-demo-001` to verify uncertain outcome.

## Important limitations
- No production identity or real patient data. Do not expose these endpoints publicly.
- Provider and practice fixture, UTC operating hours, duration values and slot increments are synthetic, not CVS business policy.
- The exclusion constraint applies to **all** confirmed appointments in the existing bookings table, including v1 writes.
- The React booking product is **not yet integrated** with these v2 endpoints. That is Phase 5C.
- Database integration and concurrency tests must be executed in your local PostgreSQL environment before claiming the service validated.

## Git
After tests and Swagger checks pass, stage `services/api/scheduling_duration.py services/api/tests/test_scheduling_duration.py services/api/migrations/002_duration_overlap.sql services/api/main.py PHASE5B_SETUP.md` and commit locally.
