param([switch]$Web, [switch]$LiveEvidence)
$ErrorActionPreference = 'Stop'
$demoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $demoRoot
$nodeDir = Join-Path $demoRoot '.tools/node/node_modules/node/bin'
if (Test-Path -LiteralPath $nodeDir) { $env:PATH = "$nodeDir;$env:PATH" }
if ($Web) { Set-Location frontend; npm run dev -- --port 5173; exit $LASTEXITCODE }
$env:PYTHONPATH = Join-Path $demoRoot 'backend'
$env:DATABASE_URL = 'sqlite:///./.cache/intern-demo/demo.db'
if ($LiveEvidence) {
  if (-not (Test-Path -LiteralPath '.cache/agent007-live/viewer.db')) { throw 'Run prepare_live_demo.py first (offline audit import)' }
  $env:DATABASE_URL = 'sqlite:///./.cache/agent007-live/viewer.db'
}
$env:MOCK_MODE = 'true'
$env:MODEL_API_KEY = ''
$env:LANGSMITH_TRACING = 'false'
$env:LANGCHAIN_TRACING_V2 = 'false'
if (-not $LiveEvidence) {
New-Item -ItemType Directory -Force .cache/intern-demo | Out-Null
& .venv/Scripts/python.exe -m alembic upgrade head
if ($LASTEXITCODE -ne 0) { throw 'demo migration failed' }
& .venv/Scripts/python.exe scripts/seed_demo.py
if ($LASTEXITCODE -ne 0) { throw 'demo seed failed' }
}
& .venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
