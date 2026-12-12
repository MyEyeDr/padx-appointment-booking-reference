"""Apply minimal, guarded observability changes to the current local repository.

Run from repository root. Does not overwrite whole source files.
"""
from pathlib import Path

main = Path('services/api/main.py')
client = Path('packages/api-clients/src/api.ts')
for path in (main, client):
    if not path.exists():
        raise SystemExit(f'Missing {path}. No changes applied.')
mt = main.read_text()
ct = client.read_text()
if 'install_journey_observability(app)' not in mt and 'app = FastAPI(' not in mt:
    raise SystemExit('Cannot locate FastAPI initialization. No changes applied.')
if 'X-Correlation-ID' not in ct and 'async function request<T>' not in ct:
    raise SystemExit('Cannot locate expected typed API request helper. No changes applied.')
if 'install_journey_observability(app)' not in mt:
    mt = 'from services.api.journey_observability import install_journey_observability\n' + mt
    lines = mt.splitlines(keepends=True)
    index = next(i for i,line in enumerate(lines) if line.lstrip().startswith('app = FastAPI('))
    lines.insert(index+1, 'install_journey_observability(app)\n')
    mt = ''.join(lines)
if 'X-Correlation-ID' not in ct:
    anchor = 'async function request<T>(url:string, options:RequestInit={})'
    if anchor not in ct:
        raise SystemExit('API helper changed. No changes applied.')
    ct = ct.replace(anchor, "const journeyCorrelationId = `padx-${crypto.randomUUID()}`;\n" + anchor, 1)
    anchor2 = 'const response=await fetch(url,options);'
    if anchor2 not in ct:
        raise SystemExit('API fetch call changed. No changes applied.')
    ct = ct.replace(anchor2, "const headers = new Headers(options.headers);\n headers.set('X-Correlation-ID', journeyCorrelationId);\n " + anchor2.replace('fetch(url,options)', 'fetch(url,{...options,headers})'), 1)
main.write_text(mt)
client.write_text(ct)
print('Updated',main,'and',client)
