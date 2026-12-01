param([switch]$Web, [switch]$LiveEvidence, [switch]$Live, [switch]$Development, [switch]$Search)
$ErrorActionPreference = 'Stop'
$demoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $demoRoot
$nodeDir = Join-Path $demoRoot '.tools/node/node_modules/node/bin'
if (Test-Path -LiteralPath $nodeDir) { $env:PATH = "$nodeDir;$env:PATH" }
if ($Web) { Set-Location frontend; npm run dev -- --port 5173 --strictPort; exit $LASTEXITCODE }
$env:PYTHONPATH = Join-Path $demoRoot 'backend'
$env:DATABASE_URL = 'sqlite:///./.cache/intern-demo/demo.db'
if ($LiveEvidence) {
  if (-not (Test-Path -LiteralPath '.cache/agent007-live/viewer.db')) { throw 'Run prepare_live_demo.py first (offline audit import)' }
  $env:DATABASE_URL = 'sqlite:///./.cache/agent007-live/viewer.db'
}
$env:MOCK_MODE = 'true'
$env:AUTONOMOUS_LIVE = 'false'
$env:LIVE_MODE = 'false'
$env:LIVE_DEVELOPMENT_BATCH = 'false'
$env:WEB_SEARCH_ENABLED = 'false'
if ($Search -and -not $Live) { throw 'Search requires Live' }
if ($Development -and -not $Live) { throw 'Development requires Live' }
if ($Live -and $LiveEvidence) { throw 'Choose Live OR LiveEvidence' }
if ($Live) {
  $env:AUTONOMOUS_LIVE = 'true'
  $env:LIVE_MODE = 'true'
  $env:MOCK_MODE = 'false'
  $env:MODEL_MAX_RETRIES = '0'
  $env:LIVE_DEVELOPMENT_BATCH = if ($Development) { 'true' } else { 'false' }
  if ($Development) { $env:LIVE_BATCH_ID = 'quickfix-20261201' }
  $env:SEARCH_BATCH_REQUESTS = '10'
  $env:SEARCH_BATCH_CREDITS = '20'
  if ($Search) { $env:WEB_SEARCH_ENABLED = 'true' }
  $env:DATABASE_URL = 'sqlite:///./.cache/live-demo/session-' + [guid]::NewGuid().ToString('N') + '.db'
  & .venv/Scripts/python.exe -c "from app.config import Settings; from app.live_demo import validate_live_config; validate_live_config(Settings())"
  if ($LASTEXITCODE -ne 0) { throw 'Live needs existing local Bailian configuration; no fallback' }
  New-Item -ItemType Directory -Force .cache/live-demo | Out-Null
  Write-Host 'LIVE: model fees may apply. All generation is Live. At most 5 model requests per Run; zero retries. Session quota is configurable and resets on restart. Development mode only: independent persistent 60 Qwen requests; Search at most 10 requests / 20 credits.'
}
$env:LANGSMITH_TRACING = 'false'
$env:LANGCHAIN_TRACING_V2 = 'false'
if (-not $LiveEvidence) {
New-Item -ItemType Directory -Force .cache/intern-demo | Out-Null
& .venv/Scripts/python.exe -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'demo migration failed' }
& .venv/Scripts/python.exe scripts/seed_demo.py
if ($LASTEXITCODE -ne 0) { throw 'demo seed failed' }
}
& .venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
