"""Fixed public integration session. Restart keeps both model and search ledgers."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / "backend"))
os.environ.update(
    PYTHONPATH=str(ROOT / "backend"),
    DATABASE_URL="sqlite:///./.cache/live-demo/session-integration-20261203.db",
    LIVE_MODE="true",
    AUTONOMOUS_LIVE="true",
    MOCK_MODE="false",
    LIVE_DEVELOPMENT_BATCH="true",
    LIVE_BATCH_ID="integration-20261203",
    LIVE_BATCH_REQUEST_LIMIT="20",
    LIVE_BATCH_TOKEN_LIMIT="50000",
    LIVE_SESSION_REQUESTS="20",
    LIVE_SESSION_RUNS="20",
    AGENT_MAX_REQUESTS="5",
    MODEL_MAX_RETRIES="0",
    WEB_SEARCH_ENABLED="true",
    SEARCH_BATCH_REQUESTS="5",
    SEARCH_BATCH_CREDITS="10",
    LANGSMITH_TRACING="false",
    LANGCHAIN_TRACING_V2="false",
)

if __name__ == "__main__":
    from app.config import settings
    from app.live_demo import validate_live_config

    validate_live_config(settings())
    for args in (["-m", "alembic", "upgrade", "head"], ["scripts/seed_demo.py"]):
        subprocess.run([sys.executable, *args], check=True)
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8030, workers=1)
