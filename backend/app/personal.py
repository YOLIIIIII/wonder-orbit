"""Local personal storage and explicit cumulative provider limits. No network calls."""

from contextlib import contextmanager, closing
from pathlib import Path
import os
import sqlite3
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[2]
HOME = ROOT / "data/personal"
DATABASE = HOME / "archive.sqlite3"
BACKUPS = ROOT / "data/personal-backups"


class Limits(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    requests: int = Field(default=0, ge=0, le=10000)
    tokens: int = Field(default=0, ge=0, le=100000000)
    tavily_requests: int = Field(default=0, ge=0, le=10000)
    tavily_credits: int = Field(default=0, ge=0, le=100000)


def load_limits():
    path = HOME / "limits.json"
    return Limits.model_validate_json(path.read_text(encoding="utf-8")) if path.exists() else Limits()


def validate_personal(config):
    from sqlalchemy.engine import make_url

    url = make_url(config.database_url)
    if (
        url.get_backend_name() != "sqlite"
        or Path(url.database or "").resolve() != DATABASE
        or not config.live_mode
        or not config.autonomous_live
        or config.mock_mode
        or config.live_development_batch
        or config.live_product_ledger
        or config.model_max_retries != 0
        or config.agent_max_requests > 5
    ):
        raise ValueError("unsafe_personal_configuration")
    load_limits()  # malformed authorization fails closed


@contextmanager
def exclusive():
    """OS lock shared by server, backup, restore and budget configuration."""
    HOME.mkdir(parents=True, exist_ok=True)
    with (HOME / "operation.lock").open("a+b") as handle:
        handle.seek(0)
        handle.write(b"0")
        handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ValueError("请先停止个人服务，再配置预算、备份或恢复") from None
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def consistent_copy(source, target):
    """SQLite online backup handles committed WAL pages; never raw-copy a DB."""
    if target.exists():
        raise ValueError("备份目标已存在")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as src:
        if src.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("数据库完整性检查失败")
        with closing(sqlite3.connect(target)) as dst:
            src.backup(dst)
            if dst.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("备份完整性检查失败")


def backup():
    from datetime import datetime, timezone

    destination = BACKUPS / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    destination.mkdir(parents=True)
    for name in ("archive.sqlite3", "qwen.sqlite3", "tavily.sqlite3"):
        if (HOME / name).exists():
            consistent_copy(HOME / name, destination / name)
    (destination / "limits.json").write_text(load_limits().model_dump_json(indent=2), encoding="utf-8")
    return destination


def restore(source, confirmed_target):
    if Path(confirmed_target).resolve() != DATABASE:
        raise ValueError("必须明确确认完整个人数据库目标路径")
    source = Path(source).resolve()
    if source.name != "archive.sqlite3" or BACKUPS.resolve() not in source.parents:
        raise ValueError("仅接受个人备份目录中的archive.sqlite3")
    from uuid import uuid4

    staged = HOME / ("restore-" + uuid4().hex + ".sqlite3")
    try:
        consistent_copy(source, staged)  # validate before touching existing archive
        protected = backup()
        # Keep live provider ledgers and limits: restoring history never refunds usage.
        if DATABASE.exists():
            with closing(sqlite3.connect(DATABASE)) as db:
                if db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] != 0:
                    raise ValueError("数据库仍被占用，恢复已停止")
        for suffix in ("-wal", "-shm"):
            DATABASE.with_name(DATABASE.name + suffix).unlink(missing_ok=True)
        os.replace(staged, DATABASE)
        return protected
    finally:
        staged.unlink(missing_ok=True)


def read_usage():
    limits = load_limits()
    result = {
        "limits": limits.model_dump(),
        "qwen": {"requests": 0, "total_tokens": 0, "unknown_usage_requests": 0},
        "tavily": {"requests": 0, "credits": 0},
    }
    for name, key, query in [
        (
            "qwen.sqlite3",
            "qwen",
            "SELECT COUNT(*),COALESCE(SUM(total_tokens),0),COUNT(*)-COUNT(total_tokens) FROM attempts",
        ),
        ("tavily.sqlite3", "tavily", "SELECT COUNT(*),COALESCE(SUM(credits),0) FROM calls"),
    ]:
        path = HOME / name
        if path.exists():
            with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
                values = db.execute(query).fetchone()
                result[key] = dict(zip(result[key], values))
    qwen, tavily = result["qwen"], result["tavily"]
    qwen["remaining_tokens"] = max(0, limits.tokens - qwen["total_tokens"])
    qwen["remaining_requests"] = (
        max(0, limits.requests - qwen["requests"])
        if qwen["remaining_tokens"] and not qwen["unknown_usage_requests"]
        else 0
    )
    tavily["remaining_requests"] = max(0, limits.tavily_requests - tavily["requests"])
    tavily["remaining_credits"] = max(0, limits.tavily_credits - tavily["credits"])
    return result
