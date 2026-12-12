# Phase 4 - React Booking Experience Product

This is an incremental frontend scaffold. It uses one shared React component in two shells. It is **not yet a complete working booking journey** because provider information is a deliberately stale synthetic snapshot and the current Scheduling fixture only supports 30-minute slots. Do not silently bypass freshness or duration validation.

## Install into your existing local repository

1. Extract the ZIP in the repository root. It adds `apps`, `products`, `packages`, root `package.json`, `tsconfig.json` and this guide. It does not overwrite Python service files.
2. In the VS Code Dev Container terminal run `node --version` and `npm --version`.
3. Run `npm install` to install React, TypeScript and Vite. Network access is required on your Mac.
4. Run `npm run build` and resolve any TypeScript or bundling errors.
5. In terminal A run `python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload`.
6. In terminal B run `npm run dev:patient`.
7. In terminal C run `npm run dev:associate`.
8. Open `http://localhost:5173` for patient and `http://localhost:5174` for associate.

## Expected results

- Both shells render the **same** `BookingExperience` component.
- The data product endpoint supplies synthetic providers using the local reference consumer header.
- The rule endpoints are called with explainable results. The provider freshness flag is deliberately false because the static fixture is stale.
- A safe message appears rather than allowing a booking from unverified decision-critical data.
- Scheduling endpoints remain independently testable through FastAPI Swagger at `http://localhost:8000/docs`.

## Known implementation gap and next integration task

We need an authoritative provider-fact validation contract and duration-aware Scheduling availability before enabling the full frontend booking flow. The existing backend can create a 30-minute synthetic booking through Swagger. Do not treat a static data-product timestamp as current provider qualification evidence. This is a deliberate fail-closed reference pattern, not a broken API.

## Git

After verifying the frontend build and shell startup, run `git add apps products packages package.json package-lock.json tsconfig.json PHASE4_SETUP.md` then `git commit -m "Add shared booking product and patient associate shells"`. Do not push upstream yet.
