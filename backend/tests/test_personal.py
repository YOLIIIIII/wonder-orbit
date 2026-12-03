"""All personal-mode verification uses temporary SQLite and Fake SDK/Mock only."""

from contextlib import closing
import sqlite3
from types import SimpleNamespace
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app import personal, main, live_budget, web_search
from app.config import Settings
from app.db import get_session, make_engine
from app.live_demo import validate_live_config, BudgetExhausted


@pytest.fixture
def isolated_personal(tmp_path, monkeypatch):
    home = tmp_path / "personal"
    home.mkdir()
    monkeypatch.setattr(personal, "HOME", home)
    monkeypatch.setattr(personal, "DATABASE", home / "archive.sqlite3")
    monkeypatch.setattr(personal, "BACKUPS", tmp_path / "backups")
    return home


def config():
    return Settings(
        personal_mode=True,
        live_mode=True,
        autonomous_live=True,
        mock_mode=False,
        model_provider="bailian",
        model_name="fake",
        model_api_key="fake",
        model_api_base_url="https://example.invalid/v1",
        model_max_retries=0,
        database_url="sqlite:///" + personal.DATABASE.as_posix(),
    )


def test_zero_default_and_isolated_durable_fake_sdk(isolated_personal):
    c = config()
    validate_live_config(c)

    class Fake:
        calls = 0

        def invoke(self, messages):
            self.calls += 1
            return SimpleNamespace(usage_metadata=dict(input_tokens=7, output_tokens=3, total_tokens=10))

    sdk = Fake()

    def invoke(key):
        return live_budget.product_invoke(sdk, [], c, SimpleNamespace(run_id=key, state={}, events=[]))

    with pytest.raises(BudgetExhausted):
        invoke("zero")
    assert sdk.calls == 0
    (isolated_personal / "limits.json").write_text(personal.Limits(requests=3, tokens=10).model_dump_json())
    invoke("first")
    live_budget.session_budget.cache_clear()  # simulated process restart
    with pytest.raises(BudgetExhausted):
        invoke("restart")
    assert sdk.calls == 1
    assert personal.read_usage()["qwen"]["total_tokens"] == 10
    assert live_budget.development_budget(c).path.parent == isolated_personal
    assert not live_budget.BATCH_PATH.exists()
    assert web_search.SearchBudget.for_config(c).path.parent == isolated_personal
    transport_calls = []
    import httpx

    provider = web_search.TavilyProvider(
        c.model_copy(update={"web_search_enabled": True, "tavily_api_key": "fake"}),
        transport=httpx.MockTransport(lambda r: transport_calls.append(r)),
    )
    with pytest.raises(web_search.SearchUnavailable):
        provider.search("public nature")
    assert transport_calls == []
    with pytest.raises(ValueError):
        validate_live_config(
            c.model_copy(update={"database_url": "sqlite:///./.cache/live-demo/session-product.db"})
        )


def test_backup_wal_restore_protection_and_no_budget_refund(isolated_personal):
    with closing(sqlite3.connect(personal.DATABASE)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE sample(value TEXT)")
        db.execute("INSERT INTO sample VALUES ('first')")
        db.commit()
        first = personal.backup()
        db.execute("INSERT INTO sample VALUES ('second')")
        db.commit()
    ledger = live_budget.DevelopmentBudget(isolated_personal / "qwen.sqlite3", 5, 100)
    attempt = ledger.reserve("used")
    ledger.finish(attempt, dict(total_tokens=10), "succeeded")
    with pytest.raises(ValueError):
        personal.restore(first / "archive.sqlite3", isolated_personal / "wrong.db")
    protected = personal.restore(first / "archive.sqlite3", personal.DATABASE)
    with closing(sqlite3.connect(personal.DATABASE)) as db:
        assert db.execute("SELECT * FROM sample").fetchall() == [("first",)]
    with closing(sqlite3.connect(protected / "archive.sqlite3")) as db:
        assert db.execute("SELECT COUNT(*) FROM sample").fetchone()[0] == 2
    assert ledger.snapshot()["requests"] == 1
    with personal.exclusive():
        with pytest.raises(ValueError):
            with personal.exclusive():
                pass


def test_migration_empty_api_roundtrip_and_reopen(isolated_personal, monkeypatch):
    c = config()
    monkeypatch.setattr("app.config.settings", lambda: c)
    command.upgrade(Config("alembic.ini"), "head")
    # Business persistence is exercised with the existing Mock, never a provider SDK.
    mock = Settings(database_url=c.database_url, mock_mode=True, model_api_key="")
    monkeypatch.setattr(main, "settings", lambda: mock)
    monkeypatch.setattr(main, "adapter", lambda: main.ModelAdapter(mock))
    engine = make_engine(c.database_url)

    def session_dependency():
        with Session(engine, expire_on_commit=False) as session:
            yield session

    main.app.dependency_overrides[get_session] = session_dependency
    try:
        with TestClient(main.app) as client:
            assert client.get("/api/stats").json() == dict(stars=0, quests=0, completed=0, categories=[])
            assert client.get("/api/agent/runs").json() == []
            assert client.get("/api/preferences").json()["candidates"] == []
            star = dict(
                title="海洋", original_text="我想了解海洋", description="微光", category="自然", tags=["海洋"]
            )
            result = client.post("/api/stars", json=star)
            assert result.status_code == 201, result.text
            sid = result.json()["id"]
            star["title"] = "海洋微光"
            assert client.put("/api/stars/" + sid, json=star).status_code == 200
            run = client.post(
                "/api/agent/runs",
                json=dict(
                    request_type="explore", text="海洋", available_minutes=10, budget=0, energy_level="low"
                ),
            )
            assert run.status_code == 201, run.text
            decision = client.post(
                "/api/agent/runs/" + run.json()["run_id"] + "/decision", json={"approved": True}
            )
            assert decision.status_code == 200, decision.text
            quest = decision.json()["quest_id"]
            assert (
                client.post(
                    f"/api/quests/{quest}/reflections",
                    json=dict(outcome="completed", user_feedback="喜欢观察", liked_aspects=["自然观察"]),
                ).status_code
                == 201
            )
            candidate = client.get("/api/preferences").json()["candidates"][0]
            assert client.post(f"/api/preferences/candidates/{candidate['id']}/confirm").status_code == 200
            expected = {
                p: client.get(p).json()
                for p in ("/api/stars", "/api/quests", "/api/agent/runs", "/api/preferences")
            }
        engine.dispose()
        engine = make_engine(c.database_url)
        command.upgrade(Config("alembic.ini"), "head")
        with TestClient(main.app) as client:
            assert {p: client.get(p).json() for p in expected} == expected
        assert expected["/api/stars"][0]["title"] == "海洋微光"
    finally:
        main.app.dependency_overrides.clear()
        engine.dispose()


def test_unknown_usage_stops_personal_and_read_only_usage(isolated_personal):
    before = list(isolated_personal.iterdir())
    assert personal.read_usage()["qwen"]["remaining_requests"] == 0
    assert list(isolated_personal.iterdir()) == before
    (isolated_personal / "limits.json").write_text(personal.Limits(requests=5, tokens=100).model_dump_json())
    ledger = live_budget.development_budget(config())
    ledger.reserve("unknown")
    assert ledger.snapshot()["remaining"] == 0
    with pytest.raises(BudgetExhausted):
        ledger.reserve("next")


def test_private_artifacts_ignored_and_seed_refused(isolated_personal, monkeypatch):
    import subprocess
    import importlib.util

    paths = [
        "data/personal/archive.sqlite3",
        "data/personal/archive.sqlite3-wal",
        "data/personal/archive.sqlite3-shm",
        "data/personal/limits.json",
        "data/personal/qwen.sqlite3",
        "data/personal-backups/one/archive.sqlite3",
        "data/private-evidence/feedback.png",
        ".env",
    ]
    result = subprocess.run(
        ["git", "check-ignore", "--stdin", "-z"],
        input="\0".join(paths) + "\0",
        text=True,
        capture_output=True,
        check=True,
    )
    assert result.stdout.split("\0")[:-1] == paths
    spec = importlib.util.spec_from_file_location("personal_seed_guard", "scripts/seed_demo.py")
    seed = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(seed)
    monkeypatch.setattr(seed, "Settings", config)
    with pytest.raises(RuntimeError, match="never_be_seeded"):
        seed.seed()
    assert not personal.DATABASE.exists()


def test_five_requests_per_run_and_config_validation(isolated_personal):
    (isolated_personal / "limits.json").write_text(
        personal.Limits(requests=10, tokens=1000).model_dump_json()
    )
    meter = live_budget.development_budget(config())
    for _ in range(5):
        attempt = meter.reserve("one-run")
        meter.finish(attempt, dict(total_tokens=1), "succeeded")
    with pytest.raises(BudgetExhausted):
        meter.reserve("one-run")
    meter.reserve("another-run")
    with pytest.raises(ValueError):
        personal.validate_personal(config().model_copy(update={"model_max_retries": 1}))
    (isolated_personal / "limits.json").write_text('{"requests": -1}')
    with pytest.raises(ValueError):
        live_budget.development_budget(config())
