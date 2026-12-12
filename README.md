# PADX Appointment Booking Reference

PADX is a local, synthetic reference implementation for a booking journey. It demonstrates how patient and associate experiences can use domain-owned provider facts, governed provider/practice information, hypothetical decisioning, and an authoritative Scheduling API without conflating those responsibilities.

This repository is for development and architecture discussion only. It is not approved business policy, production software, authentication, or a production-readiness certification. Do not use real patient data, production credentials, or expose the local services publicly.

## Architecture at a glance

- **Experience:** patient and associate React shells share one booking experience in `products/booking`.
- **API client:** `packages/api-clients` provides the typed HTTP boundary used by the shared experience.
- **Domain services:** provider validation supplies independently sourced synthetic current facts. Hypothetical decisioning evaluates synthetic compatibility and duration rules; its outcomes are not approved policy.
- **Governed data product:** the provider/practice API is read-only and uses a deliberately static snapshot. It is descriptive information, not authority for live availability or booking commits.
- **Scheduling:** Scheduling v2 is the authoritative booking API. Deprecated v1 endpoints remain temporarily available as compatibility routes and share interval-aware booking logic.
- **Persistence:** PostgreSQL stores synthetic bookings. Migrations are applied manually; starting the database does not create the schema.

See [docs/architecture.md](./docs/architecture.md) for component boundaries and [docs/contracts.md](./docs/contracts.md) for current endpoints and behavior.

## Prerequisites

- Docker with Docker Compose
- Visual Studio Code with the Dev Containers extension (recommended)
- Node.js 22 and npm (provided by the Dev Container feature)
- Python 3.12 (provided by the Dev Container image)

## Quick start

1. Open the repository in the PADX Dev Container. The Compose setup starts the workspace and PostgreSQL services; the container setup installs the Python requirements.
2. From a host terminal at the repository root, initialize a new database volume in order:

   ```sh
   docker compose exec -T db psql -v ON_ERROR_STOP=1 -U padx -d padx < services/api/migrations/001_bookings.sql
   docker compose exec -T db psql -v ON_ERROR_STOP=1 -U padx -d padx < services/api/migrations/002_duration_overlap.sql
   ```

   These migrations are not an automatic startup step. Apply each only when needed: migration 002 adds named constraints and is not safe to reapply blindly. Do not remove the database volume to reset tests without reviewing the persistent synthetic data.
3. In the Dev Container, install the locked JavaScript dependencies:

   ```sh
   npm ci
   ```
4. Start the API and each shell in separate terminals:

   ```sh
   python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload
   npm run dev:patient
   npm run dev:associate
   ```

   The API is available at `http://localhost:8000` and its interactive schema at `http://localhost:8000/docs`. The patient and associate shells use ports 5173 and 5174.

## Tests

```sh
npm run build
npm test
python -m pytest services/api/tests -q
```

`npm test` runs only the dedicated frontend unit/component tests. Playwright covers browser and API assurance tests; see [docs/testing.md](./docs/testing.md) for service prerequisites, database gates, and isolation limitations.

Historical incremental setup notes are archived under [docs/history](./docs/history). Use the current instructions in this README and `docs/` instead.
