"""Small local hybrid retrieval; current database rows remain authoritative."""

import re
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Star, UserPreference, Reflection, QuestStar
from . import semantic


def tokens(text: str) -> set[str]:
    chunks = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", text.lower())
    result = set()
    for chunk in chunks:
        if re.fullmatch(r"[\u4e00-\u9fff]+", chunk):
            result.update(chunk[i : i + 2] for i in range(len(chunk) - 1))
            if len(chunk) == 1:
                result.add(chunk)
        else:
            result.add(chunk)
    return result


def record_dict(record) -> dict:
    data = {c.name: getattr(record, c.name) for c in record.__table__.columns}
    # SQLite 会丢弃 DateTime 时区；数据库内所有时间统一按 UTC 写入。
    return {
        key: value.replace(tzinfo=timezone.utc)
        if isinstance(value, datetime) and value.tzinfo is None
        else value
        for key, value in data.items()
    }


def star_dict(star: Star) -> dict:
    return record_dict(star)


def search(
    session: Session,
    query: str,
    category: str | None = None,
    include_archived: bool = True,
    *,
    diagnostics: dict | None = None,
    keyword_only: bool = False,
) -> list[dict]:
    if not isinstance(query, str) or len(query) > 12000:
        raise ValueError("invalid_search_query")
    statement = select(Star)
    if category:
        statement = statement.where(Star.category == category)
    if not include_archived:
        statement = statement.where(Star.status != "archived")
    stars = list(session.scalars(statement))
    query_tokens = tokens(query)
    similarities = {}
    mode, reason = "keyword", "empty_query" if not query.strip() else "keyword_only"
    if stars and query.strip() and not keyword_only:
        try:
            similarities = semantic.similarities(session, stars, query)
            mode, reason = "hybrid", None
        except Exception:
            reason = "embedding_unavailable_keyword_fallback"
    if diagnostics is not None:
        diagnostics.update(
            mode=mode, fallback_reason=reason, embedding_model=semantic.MODEL_ID if mode == "hybrid" else None
        )
    pref = session.get(UserPreference, 1)
    categories = (pref.explicit or {}).get("categories", []) if pref else []
    feedback = {}
    for sid, liked, disliked in session.execute(
        select(QuestStar.star_id, Reflection.liked_aspects, Reflection.disliked_aspects).join(
            Reflection, Reflection.quest_id == QuestStar.quest_id
        )
    ):
        feedback[sid] = feedback.get(sid, 0) + (bool(liked) - bool(disliked)) * 0.015
    ordered_cosines = sorted(similarities.values(), reverse=True)
    best = ordered_cosines[0] if ordered_cosines else 0
    # E5 has language-dependent high background cosine. For pure semantic
    # candidates require separation from the corpus, or strong absolute support.
    separated = len(ordered_cosines) > 1 and best - ordered_cosines[1] >= 0.015
    semantic_confident = best >= 0.86 or (best >= 0.78 and separated)
    matches = []
    for star in stars:
        searchable = " ".join([star.title, star.description, star.original_text, star.category, *star.tags])
        shared = sorted(query_tokens & tokens(searchable))
        cosine = similarities.get(star.id)
        # E5 cosine is compressed towards 1; this is a conservative small-corpus
        # cutoff, not a calibrated probability or universal relevance guarantee.
        if (
            query_tokens
            and not shared
            and (cosine is None or not semantic_confident or cosine < max(0.78, best - 0.02))
        ):
            continue
        lexical = len(shared) / max(1, len(query_tokens))
        exact = bool(query.strip() and query.lower() in searchable.lower())
        profile = min(0.03, max(-0.03, feedback.get(star.id, 0)))
        profile += 0.02 if star.category in categories else 0
        score = (
            0.4 * lexical + 0.6 * max(0, (cosine - 0.7) / 0.3) + 0.15 * exact
            if cosine is not None
            else len(shared)
        )
        basis = shared if query_tokens else ["全部档案"]
        if cosine is not None:
            basis = [*basis, "本地多语言语义相似"]
        matches.append(
            {
                "star_id": star.id,
                "title": star.title,
                "text": star.description or star.original_text,
                "tags": star.tags,
                "category": star.category,
                "score": score + profile,
                "match_basis": basis,
                "retrieval_mode": mode,
                "semantic_score": cosine,
                "fallback_reason": reason,
                "personalization_adjustment": profile,
            }
        )
    return sorted(matches, key=lambda item: (-item["score"], item["star_id"]))[:20]


def relations(session: Session) -> list[dict]:
    stars = list(session.scalars(select(Star)))
    edges = []
    for i, left in enumerate(stars):
        for right in stars[i + 1 :]:
            tags = sorted(set(left.tags) & set(right.tags))
            reasons = [f"共同标签：{tag}" for tag in tags]
            if left.category == right.category and left.category != "未分类":
                reasons.append(f"共同类别：{left.category}")
            if reasons:
                edges.append(
                    {
                        "from_id": left.id,
                        "to_id": right.id,
                        "from_title": left.title,
                        "to_title": right.title,
                        "reasons": reasons,
                    }
                )
    return edges
