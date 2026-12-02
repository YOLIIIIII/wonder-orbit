"""Public synthetic retrieval comparison; never connects to configured databases."""

import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["MOCK_MODE"] = "true"
import json
from pathlib import Path
from time import perf_counter
from sqlalchemy.orm import Session
from app.db import Base, make_engine
from app.models import Star
from app.retrieval import search
from app.semantic import MODEL_ID, similarities


def main():
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        for sid, title, description, tags in [
            ("ocean", "深海的微光", "海洋生物通过化学反应发光，用于交流、觅食或防御。", ["海洋", "生物发光"]),
            ("bread", "周末烤面包", "尝试酵母发酵与揉面，观察面团膨胀。", ["烘焙"]),
            ("sky", "窗边看星空", "辨认星座，观察月亮与行星。", ["天文"]),
            ("music", "陌生的旋律", "听一段从未接触过的爵士音乐。", ["音乐"]),
        ]:
            session.add(
                Star(
                    id=sid,
                    title=title,
                    original_text=description,
                    description=description,
                    tags=tags,
                    category="自然" if sid in {"ocean", "sky"} else "生活",
                    source_type="text",
                )
            )
        session.flush()
        results = []
        for kind, query, expected in [
            ("exact", "生物发光", "ocean"),
            ("synonym", "漆黑水底的动物为什么能亮起来", "ocean"),
            ("cross_language", "How do marine animals produce light?", "ocean"),
            ("unrelated", "如何申请房屋抵押贷款", None),
        ]:
            from sqlalchemy import select

            index_start = perf_counter()
            raw = similarities(session, list(session.scalars(select(Star))), query)
            row = dict(
                kind=kind,
                query=query,
                expected_top_id=expected,
                raw_cosines=raw,
                index_and_raw_cosines_ms=round((perf_counter() - index_start) * 1000, 2),
            )
            for mode in ("keyword", "hybrid"):
                start = perf_counter()
                diagnostic = {}
                matches = search(
                    session,
                    query,
                    include_archived=False,
                    keyword_only=mode == "keyword",
                    diagnostics=diagnostic,
                )
                row[mode] = dict(
                    elapsed_ms=round((perf_counter() - start) * 1000, 2),
                    diagnostics=diagnostic,
                    results=matches,
                )
            results.append(row)
        output = dict(
            model=MODEL_ID, data="four public synthetic Stars; not a statistical benchmark", cases=results
        )
        path = Path("docs/evidence/retrieval-20261202.json")
        path.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
