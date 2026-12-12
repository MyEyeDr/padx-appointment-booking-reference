# Phase 6 - Automated Journey Verification Starter

This is a **test-only package**. It does not overwrite existing frontend or Python services. It adds Playwright configuration and browser/API tests. Do not mark Phase 6 complete until they pass on your Mac.

## Install in VS Code Dev Container

1. Save and extract the ZIP into your repository root on `feature/booking-integration`.
2. Run `npm install --save-dev @playwright/test`.
3. Run `npx playwright install --with-deps chromium`. This may download a browser and Linux dependencies into the container. If installation fails, share the error. Do not modify Docker volumes.
4. In separate VS Code terminals, start the existing backend, patient shell and associate shell.
5. In a fourth VS Code terminal, run `npx playwright test`.
6. View the HTML report with `npx playwright show-report` if needed.

## Expected coverage

- Both shells render the same booking product and complete a synthetic 30-minute booking.
- Unsupported provider-service combinations fail closed.
- Data product remains read-only and consumer-marker-gated.
- Stale facts cannot yield a positive compatibility decision.

## Caveats

- These browser tests create synthetic bookings in the local PostgreSQL database. They are not isolated fixtures. The tests use the first available slot and should run against a clean or sufficiently available local calendar.
- They do not yet validate a 45-minute UI booking, parallel concurrency or unknown-outcome recovery. Those need additional controlled test fixtures and API-level test harnesses before a complete Phase 6 signoff.
- The local consumer marker is not real authentication or authorization. No production data or credentials should be used.
- Do not run `docker compose down -v` to clear test state without explicitly deciding to remove your local database volume.

## Git after tests pass

`git add playwright.config.ts tests/e2e package.json package-lock.json PHASE6_SETUP.md`

`git commit -m "Add PADX automated browser and contract verification"`

Nothing is pushed upstream.
