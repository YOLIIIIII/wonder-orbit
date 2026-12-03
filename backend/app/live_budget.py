"""Shared product meter; optional fixed development batch survives process restarts."""

import sqlite3
from pathlib import Path
from time import perf_counter
from functools import lru_cache
from .live_demo import SessionBudget, BudgetExhausted

BATCH_PATH = Path(__file__).resolve().parents[2] / ".cache/live-development-20261201/budget.sqlite3"


class DevelopmentBudget:
    def __init__(self, path=None, request_limit=60, token_limit=50000, stop_unknown=False):
        self.stop_unknown = stop_unknown
        self.request_limit, self.token_limit = request_limit, token_limit
        self.path = Path(path or BATCH_PATH)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, run_id TEXT NOT NULL, status TEXT NOT NULL, input_tokens INTEGER, output_tokens INTEGER, total_tokens INTEGER)"
            )

    def connect(self):
        return sqlite3.connect(self.path, timeout=30)

    def reserve(self, run_id):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            count = db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
            per_run = db.execute("SELECT COUNT(*) FROM attempts WHERE run_id=?", (run_id,)).fetchone()[0]
            tokens = db.execute("SELECT COALESCE(SUM(total_tokens),0) FROM attempts").fetchone()[0]
            unknown = db.execute("SELECT COUNT(*) FROM attempts WHERE total_tokens IS NULL").fetchone()[0]
            if (
                (self.stop_unknown and unknown)
                or count >= self.request_limit
                or per_run >= 5
                or tokens >= self.token_limit
            ):
                raise BudgetExhausted("development_batch_or_run_limit")
            return db.execute(
                "INSERT INTO attempts(run_id,status) VALUES (?, 'unknown')", (run_id,)
            ).lastrowid

    def finish(self, attempt, usage, status):
        counts = [
            usage.get(k) if isinstance(usage, dict) and type(usage.get(k)) is int and usage[k] >= 0 else None
            for k in ("input_tokens", "output_tokens", "total_tokens")
        ]
        with self.connect() as db:
            db.execute(
                "UPDATE attempts SET status=?, input_tokens=?, output_tokens=?, total_tokens=? WHERE id=?",
                (status, *counts, attempt),
            )

    def snapshot(self):
        with self.connect() as db:
            row = db.execute(
                "SELECT COUNT(*),SUM(input_tokens),SUM(output_tokens),SUM(total_tokens),SUM(CASE WHEN total_tokens IS NULL THEN 1 ELSE 0 END) FROM attempts"
            ).fetchone()
        return dict(
            limit=self.request_limit,
            token_limit=self.token_limit,
            requests=row[0],
            remaining=max(0, self.request_limit - row[0])
            if (row[3] or 0) < self.token_limit and not (self.stop_unknown and row[4])
            else 0,
            input_tokens=row[1] or 0,
            output_tokens=row[2] or 0,
            total_tokens=row[3] or 0,
            unknown_usage_requests=row[4] or 0,
            resets_on_restart=False,
        )


@lru_cache
def session_budget(runs, requests):
    return SessionBudget(runs, requests)


def development_budget(config):
    if getattr(config, "personal_mode", False):
        from .personal import HOME, load_limits, validate_personal

        validate_personal(config)
        limits = load_limits()
        return DevelopmentBudget(HOME / "qwen.sqlite3", limits.requests, limits.tokens, stop_unknown=True)
    if getattr(config, "live_product_ledger", False):
        from sqlalchemy.engine import make_url

        batch = Path(make_url(config.database_url).database).stem
        return DevelopmentBudget(
            BATCH_PATH.parent.parent / batch / "product-budget.sqlite3",
            config.live_session_requests,
            config.live_batch_token_limit,
        )
    if not getattr(config, "live_development_batch", False):
        return None
    batch = getattr(config, "live_batch_id", None)
    return DevelopmentBudget(
        BATCH_PATH.parent.parent / batch / "budget.sqlite3" if batch else None,
        getattr(config, "live_batch_request_limit", 60),
        getattr(config, "live_batch_token_limit", 50000),
    )


def available_product_requests(config):
    meter = session_budget(
        getattr(config, "live_session_runs", 20), getattr(config, "live_session_requests", 60)
    ).snapshot()
    if meter["runs"] >= meter["max_runs"]:
        return 0
    ledger = development_budget(config)
    return max(
        0, min(5, meter["max_requests"] - meter["requests"], ledger.snapshot()["remaining"] if ledger else 5)
    )


def product_invoke(client, messages, config, run):
    meter = session_budget(
        getattr(config, "live_session_runs", 20), getattr(config, "live_session_requests", 60)
    )
    count = run.state.get("model_requests", 0)
    if count >= min(5, run.state.get("request_limit", 5)):
        raise BudgetExhausted("run_request_limit")
    if count == 0:
        meter.reserve_run()

    # Session reservation and durable reservation both precede the only SDK call.
    # Reservations never refund, including crash/unknown outcomes.
    class Invoke:
        def invoke(self, _):
            ledger = development_budget(config)
            attempt = ledger.reserve(run.run_id) if ledger else None
            run.state = {
                **run.state,
                "model_requests": count + 1,
                "request_limit": run.state.get("request_limit", 5),
            }
            start = perf_counter()
            usage = None
            status = "failed"
            try:
                response = client.invoke(messages)
                raw = getattr(response, "usage_metadata", None)
                usage = (
                    {
                        k: raw[k]
                        for k in ("input_tokens", "output_tokens", "total_tokens")
                        if type(raw.get(k)) is int and raw[k] >= 0
                    }
                    if isinstance(raw, dict)
                    else None
                )
                status = "succeeded"
                return response
            finally:
                if ledger:
                    ledger.finish(attempt, usage, status)
                run.events = [
                    *run.events,
                    dict(
                        kind="model",
                        name="qwen_request",
                        status=status,
                        usage=usage,
                        elapsed_ms=round((perf_counter() - start) * 1000),
                    ),
                ]
                previous = run.state.get("usage")
                valid = isinstance(usage, dict) and all(
                    type(usage.get(k)) is int and usage[k] >= 0
                    for k in ("input_tokens", "output_tokens", "total_tokens")
                )
                total = (
                    {
                        k: (previous[k] if previous else 0) + usage[k]
                        for k in ("input_tokens", "output_tokens", "total_tokens")
                    }
                    if valid and (count == 0 or previous)
                    else None
                )
                run.state = {**run.state, "usage": total}

    return meter.invoke(Invoke(), messages)


class ProductClient:
    def __init__(self, client, config, run):
        self.client, self.config, self.run = client, config, run

    def invoke(self, messages):
        return product_invoke(self.client, messages, self.config, self.run)
