"""Repeatable public sessions. Starting a server never calls a model."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mode",
        choices=["live", "mock", "development", "evidence", "candidate", "stability", "content", "personal"],
        default="mock",
    )
    parser.add_argument("--web", action="store_true")
    args = parser.parse_args()
    os.chdir(ROOT)
    personal = args.mode == "personal"
    candidate = args.mode == "candidate"
    stability = args.mode == "stability"
    content = args.mode == "content"
    live = args.mode != "mock"
    dev = args.mode in {"development", "evidence", "candidate", "stability", "content"}
    port = (
        8050
        if personal
        else 8044
        if content
        else 8043
        if stability
        else 8042
        if candidate
        else 8040
        if dev
        else 8041
        if not live
        else 8000
    )
    web_port = (
        5180
        if personal
        else 5197
        if content
        else 5196
        if stability
        else 5195
        if candidate
        else 5194
        if dev
        else 5193
        if not live
        else 5173
    )
    if args.web:
        env = {**os.environ, "WONDER_API_TARGET": f"http://127.0.0.1:{port}"}
        node = ROOT / ".tools/node/node_modules/node/bin/node.exe"
        subprocess.run(
            [
                str(node) if node.exists() else "node",
                "node_modules/vite/bin/vite.js",
                "--host",
                "127.0.0.1",
                "--port",
                str(web_port),
                "--strictPort",
            ],
            cwd=ROOT / "frontend",
            env=env,
            check=True,
        )
        return
    os.environ.update(
        PYTHONPATH=str(ROOT / "backend"),
        DATABASE_URL=f"sqlite:///./.cache/live-demo/session-{'content-20261203' if content else 'stability-20261203' if stability else 'rc-20261203' if candidate else 'closure-20261203' if dev else 'product' if live else 'mock'}.db",
        LIVE_MODE=str(live).lower(),
        AUTONOMOUS_LIVE=str(live).lower(),
        MOCK_MODE=str(not live).lower(),
        LIVE_DEVELOPMENT_BATCH=str(dev).lower(),
        LIVE_PRODUCT_LEDGER=str(live and not dev).lower(),
        LIVE_BATCH_ID="content-20261203"
        if content
        else "stability-20261203"
        if stability
        else "rc-20261203"
        if candidate
        else "closure-20261203"
        if dev
        else "",
        LIVE_BATCH_REQUEST_LIMIT="6" if content else "8" if stability else "12" if candidate else "20",
        LIVE_BATCH_TOKEN_LIMIT="15000"
        if content
        else "20000"
        if stability
        else "30000"
        if candidate
        else "50000",
        LIVE_SESSION_REQUESTS="20",
        LIVE_SESSION_RUNS="20",
        AGENT_MAX_REQUESTS="5",
        MODEL_MAX_RETRIES="0",
        WEB_SEARCH_ENABLED=str(live).lower(),
        SEARCH_BATCH_REQUESTS="2" if content or stability else "3" if candidate else "5",
        SEARCH_BATCH_CREDITS="4" if content or stability else "6" if candidate else "10",
        LANGSMITH_TRACING="false",
        LANGCHAIN_TRACING_V2="false",
    )
    sys.path.insert(0, str(ROOT / "backend"))
    if personal:
        from app.personal import DATABASE

        from app.personal import exclusive

        personal_lock = exclusive()
        personal_lock.__enter__()  # held until process exit, including migration
        os.environ.update(
            PERSONAL_MODE="true",
            DATABASE_URL="sqlite:///" + DATABASE.as_posix(),
            LIVE_PRODUCT_LEDGER="false",
            LIVE_DEVELOPMENT_BATCH="false",
            LIVE_SESSION_REQUESTS="10000",
            LIVE_SESSION_RUNS="1000",
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
        )
    else:
        os.environ["PERSONAL_MODE"] = "false"
    from app.config import settings
    from app.live_demo import validate_live_config

    if live:
        try:
            validate_live_config(settings())
        except ValueError:
            raise SystemExit(
                "Live配置缺失或不安全：请检查.env中MODEL_PROVIDER=bailian、MODEL_NAME、MODEL_API_BASE_URL（HTTPS）及MODEL_API_KEY；不会切换Mock。"
            ) from None
    (ROOT / ".cache/live-demo").mkdir(parents=True, exist_ok=True)
    if args.mode != "evidence":
        subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)
        if not personal:
            subprocess.run([sys.executable, "scripts/seed_demo.py"], check=True)
    import uvicorn

    print(f"{args.mode}: http://127.0.0.1:{web_port}; API {port}; generation only on submission")
    uvicorn.run("app.main:app", host="127.0.0.1", port=port, workers=1)


if __name__ == "__main__":
    main()
