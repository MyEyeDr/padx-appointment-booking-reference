# Cross-Platform Development Runbook

The [repository README](../README.md#installation-and-execution) is the canonical, self-contained procedure for installing prerequisites, cloning the repository, opening the Dev Container, applying database migrations, starting the applications, and validating the setup. Use its platform section for the machine that hosts Docker and the checkout:

- [macOS](../README.md#macos)
- [Windows 11 with WSL2](../README.md#windows-11-with-wsl2)
- [Azure VDI with remote Linux development](../README.md#azure-vdi-with-remote-linux-development)

## Operating model

In all three environments, run the applications and project tests inside the VS Code Dev Container. The Dev Container provisions Node.js, Python dependencies, npm packages, and Playwright Chromium automatically. PostgreSQL runs as the Compose `db` service; apply its two migrations manually, in order, from the host-side repository terminal before database-backed validation.

The platform-specific distinction is where that host terminal runs:

| Environment | Checkout and Docker host |
| --- | --- |
| macOS | The Mac running Docker Desktop |
| Windows 11 | Ubuntu under WSL2, integrated with Docker Desktop |
| Azure VDI | The remote Linux host reached through VS Code Remote - SSH |

Keep the checkout on the Linux filesystem for WSL2 and on the remote Linux host for Azure VDI. Use VS Code's forwarded ports to access the three local applications; do not expose them publicly.

## Validation and maintenance

Use the [README automated validation steps](../README.md#automated-validation) for the standard build, unit/service tests, optional database integration test, and Playwright run. The [testing guide](./testing.md) contains test discovery, isolation behavior, and additional coverage details.

When setup prerequisites, Dev Container provisioning, migration requirements, or application commands change, update the README first. Keep this runbook as a short platform index rather than duplicating the full procedure.
