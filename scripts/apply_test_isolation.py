from pathlib import Path
p=Path('tests/e2e/booking.spec.ts')
if not p.is_file(): raise SystemExit('Missing tests/e2e/booking.spec.ts')
s=p.read_text()
old="await page.getByLabel('Provider').selectOption('provider-101');"
new="await page.getByLabel('Provider').selectOption(testInfo.project.name === 'patient' ? 'provider-101' : 'provider-102');"
if new in s:
 print('Already patched. No changes.');raise SystemExit(0)
if s.count(old)!=1 or "async ({page},testInfo)=>" not in s:
 raise SystemExit('Test source differs from the baseline. No changes made. Inspect the test before applying.')
p.write_text(s.replace(old,new,1))
print('Patched patient and associate booking tests to use different providers.')
