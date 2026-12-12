import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { test as base, type Page } from '@playwright/test';

type IsolatedBooking = { url: string; patientId: string };

export const test = base.extend<{ bookingApi: IsolatedBooking }>({
  bookingApi: async ({ request }, use) => {
    const child = spawn('python', ['-m', 'tests.fixtures.isolated_api'], {
      env: process.env,
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    let stdout = '';
    let stderr = '';
    child.stdout.on('data', chunk => { stdout += chunk.toString(); });
    child.stderr.on('data', chunk => { stderr += chunk.toString(); });
    const exited = new Promise<{ code: number | null; signal: NodeJS.Signals | null }>((resolve, reject) => {
      child.once('error', reject);
      child.once('exit', (code, signal) => resolve({ code, signal }));
    });

    try {
      const deadline = Date.now() + 15000;
      let url = '';
      let startupError = '';
      while (Date.now() < deadline) {
        if (child.exitCode !== null || child.signalCode !== null) {
          throw new Error(`Isolated API exited during startup: ${stderr}`);
        }
        const port = stdout.match(/PORT=(\d+)/)?.[1];
        if (port) {
          url = `http://127.0.0.1:${port}`;
          try {
            const response = await request.get(`${url}/health`, { timeout: 500 });
            if (response.ok()) break;
            startupError = `Health check returned ${response.status()}`;
          } catch (error) {
            startupError = error instanceof Error ? error.message : String(error);
          }
        }
        await new Promise(resolve => setTimeout(resolve, 100));
      }
      if (!url || Date.now() >= deadline) {
        throw new Error(`Isolated API did not become ready: ${startupError}\n${stderr}`);
      }
      await use({ url, patientId: `synthetic-${randomUUID()}` });
    } finally {
      if (child.exitCode === null && child.signalCode === null) child.stdin.end();
      const timer = setTimeout(() => child.kill('SIGTERM'), 10000);
      let result: Awaited<typeof exited>;
      try {
        result = await exited;
      } finally {
        clearTimeout(timer);
      }
      if (result.code !== 0) {
        throw new Error(`Isolated API failed to shut down (${result.code ?? result.signal}): ${stderr}`);
      }
    }
  },
});

export async function routeBookingApi(page: Page, bookingApi: IsolatedBooking) {
  await page.route('**/api/**', async route => {
    const request = route.request();
    const original = new URL(request.url());
    const target = new URL(original.pathname + original.search, bookingApi.url);
    let postData = request.postData() ?? undefined;
    if (original.pathname === '/api/scheduling/v2/bookings' && request.method() === 'POST') {
      postData = JSON.stringify({ ...request.postDataJSON(), patient_id: bookingApi.patientId });
    }
    const response = await route.fetch({ url: target.toString(), postData });
    await route.fulfill({ response });
  });
}

export { expect } from '@playwright/test';
