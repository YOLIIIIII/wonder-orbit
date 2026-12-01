"""Offline reviewed audit import into a disposable viewer; never calls a model."""

import hashlib
import json
import os
import argparse
from pathlib import Path
from datetime import datetime, timedelta

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / ".cache/agent007-live"
TARGET = BASE / "viewer.db"


def prepare(final=False):
    artifact = "agent007-final-v1.json" if final else "agent007-live.json"
    public = json.loads((ROOT / "docs/evidence" / artifact).read_text("utf8"))
    report = public["results"]
    window = public.get("window", "agent007-live")
    assert report["source_database_unchanged"] and report["attempts"] <= 6
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    os.environ["DATABASE_URL"] = "sqlite:///" + TARGET.as_posix()
    os.environ["MOCK_MODE"] = "true"
    os.environ["MODEL_API_KEY"] = ""
    from sqlalchemy.orm import Session
    from app.db import make_engine
    from app.models import AgentRun, Star, UserPreference

    if not TARGET.exists():
        from alembic.config import Config
        from alembic import command

        command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    engine = make_engine(os.environ["DATABASE_URL"])
    with Session(engine) as session:
        for model in (Star, UserPreference):
            for record in public["initial_database"][model.__tablename__]:
                record = dict(record)
                if session.get(model, record["id"]):
                    continue
                for field in ("created_at", "updated_at"):
                    if record.get(field):
                        record[field] = datetime.fromisoformat(record[field])
                session.add(model(**record))
        for cid, row in report["cases"].items():
            if not row.get("state") or session.get(AgentRun, row["run_id"]):
                continue
            payload = row["goal"]
            first = public["attempt_ledger"][f"{cid}-1"]
            started = datetime.fromisoformat(first["attempted_at"])
            state = row["state"]
            session.add(
                AgentRun(
                    run_id=row["run_id"],
                    request_key=f"{window}-{cid}",
                    request_hash=hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
                    request_type="autonomous",
                    model_name=row["model_name"],
                    mode="live",
                    status="failed" if state.get("safe_error") else "succeeded",
                    error_type=state.get("safe_error"),
                    summary=f"真实场景{cid} · {state['stop_reason']}",
                    state={
                        "request": payload,
                        "autonomous": state,
                        "evidence_source": "historical_live_audit",
                    },
                    events=row["events"],
                    decisions={},
                    elapsed_ms=row["elapsed_ms"],
                    started_at=started,
                    ended_at=started + timedelta(milliseconds=row["elapsed_ms"]),
                )
            )
        session.commit()
    engine.dispose()
    print("Reviewed Live audit imported; viewer remains Mock for new requests; source unchanged")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--final-evidence", action="store_true", help="Import reviewed final-v1 audit; no model call"
    )
    args = parser.parse_args()
    previous = {k: os.environ.get(k) for k in ("DATABASE_URL", "MOCK_MODE", "MODEL_API_KEY")}
    try:
        prepare(final=args.final_evidence)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
