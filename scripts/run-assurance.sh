#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo 'Checking frontend build'
npm run build
echo 'Checking dependency security'
npm audit
echo 'Checking Python tests'
python -m pytest services/api/tests -q
echo 'Running dedicated scheduling assurance tests'
npx playwright test tests/assurance --project=patient --workers=1
echo 'Running existing browser and contract tests'
npx playwright test tests/e2e --workers=1
echo 'All requested checks completed'
