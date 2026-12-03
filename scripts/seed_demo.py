"""Idempotent public synthetic seed; refuses every database except the demo path."""

from pathlib import Path
from sqlalchemy.orm import Session
from app.config import Settings
from app.db import make_engine
from app.models import Star

ROOT = Path(__file__).resolve().parents[1]


def seed():
    config = Settings()
    if config.personal_mode:
        raise RuntimeError("personal_database_must_never_be_seeded")
    expected = "sqlite:///./.cache/intern-demo/demo.db"
    if config.effective_mock and config.database_url == "sqlite:///./.cache/live-demo/session-mock.db":
        expected = config.database_url
    if config.autonomous_live:
        from app.live_demo import validate_live_config

        validate_live_config(config)
        expected = config.database_url
    if config.database_url != expected or (not config.effective_mock and not config.live_mode):
        raise RuntimeError("dedicated_mock_demo_database_required")
    engine = make_engine(expected)
    with Session(engine) as session:
        for sid, title, category, minutes, budget, status in [
            ("demo-ocean", "海洋微光：想知道发光的用途", "自然", 10, 0, "collected"),
            ("demo-drawing", "画一张窗边的云", "创作", 5, 0, "exploring"),
            ("demo-music", "听一首陌生风格的器乐曲", "音乐", 8, 0, "collected"),
            ("demo-coffee", "去街角尝一杯手冲咖啡", "生活", 40, 35, "collected"),
            ("demo-museum", "周末看看海洋主题展", "自然", 120, 80, "collected"),
            ("demo-archived", "曾想学长笛", "音乐", 10, 0, "archived"),
            ("demo-unknown", "尚未估算的陶艺念头", "创作", None, None, "collected"),
        ]:
            if session.get(Star, sid):
                continue
            session.add(
                Star(
                    id=sid,
                    title=title,
                    original_text=f"公开合成演示兴趣：{title}，不是科学资料。",
                    description=f"合成用户希望探索：{title}",
                    category=category,
                    tags=[category],
                    source_type="manual",
                    estimated_minutes=minutes,
                    estimated_budget=budget,
                    status=status,
                )
            )
        session.commit()
    engine.dispose()
    print("Public synthetic demo data ready; personal database not accessed")


if __name__ == "__main__":
    seed()
