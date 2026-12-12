# PADX Appointment Booking Reference

PADX Appointment Booking Reference is a local, synthetic reference implementation for a booking journey. It demonstrates how patient and associate experiences can use domain-owned provider facts, governed provider/practice information, hypothetical decisioning, and an authoritative Scheduling API without conflating those responsibilities.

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

Install these on the machine that runs Docker and hosts the repository checkout:

- Git ([official downloads](https://git-scm.com/install/)).
- Visual Studio Code ([official download](https://code.visualstudio.com/download)).
- Docker:
  - macOS: [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/).
  - Windows 11: [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) with its WSL 2 engine enabled.
  - Azure VDI: Docker Engine and the Compose plugin on the remote Linux host; follow the [official Engine installation instructions](https://docs.docker.com/engine/install/) for its Linux distribution.
- The [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) in VS Code. For Azure VDI, also install [Remote - SSH](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-ssh) in VS Code.

The host does **not** need Node.js or Python for this project. The Dev Container provides Node.js 22 and Python 3.12. On Azure VDI, the remote Linux host needs a running Docker service, Docker Compose v2, and permission for your SSH user to use Docker; ask the VDI administrator to provision these if you do not have administrator access. Docker access is highly privileged, so use only an approved development host.

## Installation and execution

Use the platform-specific host setup below, then follow the shared Dev Container, database, and application steps. All application code and services are synthetic and intended for local development.

### macOS

1. Install Git, VS Code, Docker Desktop, and the Dev Containers extension using the official links above. Start Docker Desktop and wait until it reports that the engine is running.
2. In the **macOS Terminal** (host), clone the repository:

   ```sh
   mkdir -p ~/src
   cd ~/src
   git clone https://github.com/MyEyeDr/padx-appointment-booking-reference.git
   cd padx-appointment-booking-reference
   ```

3. Open this folder in VS Code. Select **Dev Containers: Reopen in Container** from the Command Palette (`Cmd+Shift+P`) and wait for the first build and post-create setup to finish.

### Windows 11 with WSL2

1. Install WSL2 with Ubuntu. Run this in **PowerShell as Administrator**; restart Windows if prompted, then complete Ubuntu's first-run username setup:

   ```powershell
   wsl --install -d Ubuntu
   ```

   See Microsoft's [official WSL installation instructions](https://learn.microsoft.com/windows/wsl/install) if WSL is already installed or the command needs troubleshooting.
2. Install VS Code and Docker Desktop for Windows using the official links above. In Docker Desktop, enable **Use the WSL 2 based engine**, then enable integration for the Ubuntu distribution under **Settings > Resources > WSL Integration**. Start Docker Desktop.
3. Open an **Ubuntu/WSL terminal** (not PowerShell). If `git --version` reports that Git is missing, install it in Ubuntu:

   ```sh
   sudo apt update
   sudo apt install -y git
   ```

   Then clone the repository from the same **Ubuntu/WSL terminal**:

   ```sh
   mkdir -p ~/src
   cd ~/src
   git clone https://github.com/MyEyeDr/padx-appointment-booking-reference.git
   cd padx-appointment-booking-reference
   code .
   ```

   Keep the checkout in the WSL Linux filesystem (for example, `~/src`), not under `/mnt/c`, for reliable file watching and container performance. Install the [WSL extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-wsl) if VS Code does not open the folder in WSL.
4. In the VS Code window connected to WSL, choose **Dev Containers: Reopen in Container** from the Command Palette and wait for setup to finish.

### Azure VDI with remote Linux development

This setup keeps the checkout and Docker Engine on the remote Linux host; VS Code on the VDI connects over SSH. Confirm that your organization permits Docker-based development on the host. The remote host must have Git, Docker Engine, the Docker Compose v2 plugin, an SSH server, and enough resources for the Dev Container and PostgreSQL; at least 2 GB of RAM and 2 CPU cores are recommended. Install Docker by the [official instructions for the host's Linux distribution](https://docs.docker.com/engine/install/) and arrange Docker access for your SSH account with the administrator.

1. Install VS Code on the **VDI desktop**. Install the [Remote - SSH](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-ssh) and [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extensions.
2. Use **Remote-SSH: Connect to Host** from the Command Palette to connect to the approved Linux host. In the VS Code window marked `SSH: <host>`, open a **remote integrated terminal** and clone the repository there:

   ```sh
   mkdir -p ~/src
   cd ~/src
   git clone https://github.com/MyEyeDr/padx-appointment-booking-reference.git
   cd padx-appointment-booking-reference
   ```

3. In that remote VS Code window, choose **File > Open Folder** and open `~/src/padx-appointment-booking-reference` on the remote host. Then choose **Dev Containers: Reopen in Container** and wait for setup to finish. Run Docker/Compose host commands later in a **remote-host terminal outside the Dev Container**; run application and test commands in the **Dev Container terminal**. Use the VS Code forwarded-port links to open the applications on the VDI. Do not open firewall rules or publish the services publicly.

### Shared Dev Container and automatic dependencies

The `.devcontainer/devcontainer.json` configuration uses `compose.yaml` to start the `workspace` and PostgreSQL `db` services. The Dev Container feature installs Node.js 22. Its `postCreateCommand` automatically installs `services/api/requirements.txt`, runs `npm ci` from the lockfile, and installs Playwright Chromium with its Linux dependencies. No separate host-side Node, Python, npm, or browser setup is needed. This runs when the container is first created, not on every reopen.

When VS Code finishes **Reopen in Container**, PostgreSQL is running and the workspace is ready. The database starts with an empty named volume on a fresh setup; PostgreSQL startup does **not** apply the application migrations.

### Apply PostgreSQL migrations

Apply migrations once to a new database volume and in numeric order. Skip this step if the same local database volume has already been migrated. These commands must run in a **host terminal at the repository root**, outside the Dev Container. On macOS use Terminal, on Windows use the Ubuntu/WSL terminal, and on Azure use a remote-host terminal connected to the SSH host. The Docker Compose service is named `db`.

```sh
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U padx -d padx < services/api/migrations/001_bookings.sql
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U padx -d padx < services/api/migrations/002_duration_overlap.sql
```

Migration 002 installs `btree_gist` and adds the interval-overlap constraint. It is **not safe to apply repeatedly**; do not rerun it against an already-migrated volume. Do not delete the database volume as a routine reset: it contains synthetic bookings and may be shared by checkouts using the configured Compose project name.

### Start the three applications

In the VS Code **Dev Container**, open three separate integrated terminals at the repository root and run one command in each:

**Terminal 1 — FastAPI:**

```sh
python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — patient experience:**

```sh
npm run dev:patient
```

**Terminal 3 — associate experience:**

```sh
npm run dev:associate
```

The API listens on port 8000, the patient experience on port 5173, and the associate experience on port 5174. Open the forwarded links shown by VS Code, normally:

- Patient: [http://localhost:5173](http://localhost:5173)
- Associate: [http://localhost:5174](http://localhost:5174)
- API health: [http://localhost:8000/health](http://localhost:8000/health)
- Interactive API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

The health endpoint should return `{"status":"ok","service":"padx-reference-api"}`. It indicates API liveness only; it does not check database readiness or migration state. The browser applications should render the booking experience and use synthetic provider, practice, and booking data.

## Automated validation

Run these commands in a **Dev Container terminal at the repository root**. The first three are local build/unit/service checks and do not require the web applications to be running:

```sh
npm run build
npm test
python -m pytest services/api/tests -q
```

Expected results: both UI shells build, Vitest completes successfully, and Pytest reports passing Python tests. The PostgreSQL-backed scheduling integration test is skipped by default. To run it explicitly, start the database, apply both migrations, then run in the **Dev Container terminal**:

```sh
PADX_RUN_DB_TESTS=1 python -m pytest services/api/tests/test_scheduling_integration.py -q
```

This optional test writes synthetic bookings to the shared database and does not clean them up.

For browser/API end-to-end coverage, first apply both migrations and start the standalone FastAPI server and both UI shells as described above. The full suite includes API tests that call the standalone server on port 8000; tests using the isolated booking fixture instead launch a separate FastAPI process for each test. Then, in another **Dev Container terminal** at the repository root, run:

```sh
npm run test:e2e
```

Playwright runs the patient and associate browser projects and API assurance tests. Tests using the isolated booking fixture create temporary PostgreSQL schemas and remove them when they shut down normally; they require database permission to create schemas and the `btree_gist` extension installed by migration 002. A successful run finishes with all selected tests passing and writes an HTML report under `playwright-report/`. For the complete test scope, caveats, or test discovery help, see [docs/testing.md](./docs/testing.md).

## Troubleshooting

- **Dev Container cannot start:** Start Docker Desktop on macOS/Windows, check that Docker Engine and Compose v2 are available on the Azure host, and confirm the Dev Containers extension is installed. On Windows, confirm Docker Desktop WSL integration is enabled for Ubuntu. Retry **Dev Containers: Rebuild and Reopen in Container** after correcting the issue.
- **WSL reports that Docker is unavailable:** Use the Ubuntu/WSL terminal, start Docker Desktop in Windows, and enable its WSL integration for that same Ubuntu distribution. Do not install a second Docker Engine inside WSL when using Docker Desktop.
- **Dependency provisioning fails:** Reopen the container and inspect the Dev Container creation log. Provisioning depends on network access to the configured package registries and Playwright's browser download. Rebuild the container after connectivity is restored.
- **Database commands cannot find `db` or the migration files:** Run them from the host terminal at the checkout root, not from an arbitrary directory or the Dev Container terminal. Confirm Compose is running with `docker compose ps`.
- **Database connection or booking errors:** Confirm the `db` service is healthy with `docker compose ps`; apply migrations 001 then 002 only if this is a new, unmigrated volume. The API's `/health` endpoint alone does not prove that the database schema exists.
- **Migration 002 reports an existing constraint or extension:** The volume has likely already been migrated. Do not rerun migration 002 or remove the volume to silence the error; retain the existing schema and data.
- **A port is busy or a forwarded link is missing:** Stop the other process using port 8000, 5173, or 5174, then restart its application. In VS Code, check the **Ports** view and forward the relevant port if needed.
- **Playwright cannot connect or initialize its isolated API:** Ensure PostgreSQL is healthy, both migrations were applied, the Dev Container's `DATABASE_URL` can reach service `db`, and the user can create/drop schemas. Rerun `npm run test:e2e` after fixing the reported prerequisite.
- **Remote Azure SSH session cannot use Docker:** Docker permissions are controlled by the remote host. Ask the administrator to configure approved access for your account, then reconnect; do not weaken host security or expose container ports to the network.

For a concise platform index, see the [Cross-Platform Development Runbook](./docs/cross-platform-development-runbook.md). This README contains the complete setup and execution procedure and does not require the runbook.
