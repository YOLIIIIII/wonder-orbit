"""Small, directly linked history; AI output is never external evidence."""

from sqlalchemy import select
from .models import AgentRun, Quest, QuestStar, Reflection


def star_history(session, star_id, limit=4):
    items = []
    # SQL bounds the scan; legacy runs without real links are not guessed.
    runs = session.scalars(select(AgentRun).order_by(AgentRun.started_at.desc()).limit(200))
    for run in runs:
        state = run.state or {}
        request = state.get("request", {})
        final = state.get("autonomous", {}).get("final") or {}
        if star_id != request.get("selected_star_id") and star_id not in final.get("star_ids", []):
            continue
        items.append(
            dict(
                kind="knowledge_discovery" if final.get("knowledge") else "ai_discussion",
                title="知识发现" if final.get("knowledge") else "探索讨论",
                created_at=run.started_at.isoformat(),
                run_id=run.run_id,
                question=request.get("text", "")[:200],
                summary="这次探索没有完成，可查看记录后重新拾起。"
                if run.status == "failed"
                else (state.get("learning_card") or {}).get(
                    "takeaway", final.get("direction", run.summary or "")
                )[:400],
                status=run.status,
            )
        )
        if len(items) >= limit:
            break
    quests = session.scalars(
        select(Quest)
        .join(QuestStar)
        .where(QuestStar.star_id == star_id)
        .order_by(Quest.created_at.desc())
        .limit(3)
    )
    for quest in quests:
        feedback = session.scalar(select(Reflection).where(Reflection.quest_id == quest.id))
        items.append(
            dict(
                kind="user_feedback" if feedback else "accepted_experience",
                quest_id=quest.id,
                created_at=(feedback.created_at if feedback else quest.created_at).isoformat(),
                title=quest.title,
                status=quest.status,
                feedback=feedback.user_feedback[:400] if feedback else None,
            )
        )
    return sorted(items, key=lambda item: item["created_at"], reverse=True)
