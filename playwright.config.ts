import { defineConfig } from '@playwright/test';
export default defineConfig({
 testDir: './tests',
 testMatch: ['**/e2e/**/*.spec.ts', '**/assurance/**/*.spec.ts'],
 timeout: 45000,
 retries: 0,
 workers: 2,
 use: { headless: true, trace: 'retain-on-failure' },
 projects: [
  {name:'patient', use:{baseURL:'http://127.0.0.1:5173'}},
  {name:'associate', use:{baseURL:'http://127.0.0.1:5174'}}
 ],
 reporter: [['list'], ['html',{open:'never',outputFolder:'playwright-report'}]]
});
