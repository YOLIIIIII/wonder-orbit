"""Real local encoder integration; CI without optional assets explicitly skips."""

import pytest
from app import semantic
from app.models import Star, UserPreference
from app.retrieval import search


@pytest.fixture
def encoder(monkeypatch):
    directory = semantic.ROOT / ".cache/embedding/multilingual-e5-small"
    if not all((directory / name).is_file() for name in semantic.FILES):
        pytest.skip("optional local E5 assets not installed")
    pytest.importorskip("onnxruntime")
    pytest.importorskip("tokenizers")
    provider = semantic.load_provider(str(directory))
    monkeypatch.setattr(semantic, "get_provider", lambda: provider)
    return provider


def add(db, sid, text):
    star = Star(
        id=sid, title=text, description=text, original_text=text, category="自然", tags=[], source_type="text"
    )
    db.add(star)
    db.flush()
    return star


def test_real_cross_language_and_unrelated(db, encoder):
    add(db, "ocean", "海洋生物通过化学反应发光，用于交流、觅食或防御。")
    add(db, "bread", "尝试酵母发酵与揉面，观察面团膨胀。")
    add(db, "sky", "辨认星座，观察月亮与行星。")
    for query in ["化学反应", "漆黑水底的动物为什么能亮起来", "How do marine animals produce light?"]:
        rows = search(db, query, include_archived=False)
        assert rows and rows[0]["star_id"] == "ocean"
        assert rows[0]["retrieval_mode"] == "hybrid"
    assert search(db, "如何申请房屋抵押贷款") == []


def test_real_index_tracks_edit_delete_archive_rollback(db, encoder):
    ocean = add(db, "ocean", "深海生物发光")
    bread = add(db, "bread", "面包酵母发酵")
    db.commit()
    assert search(db, "深海生物")[0]["star_id"] == "ocean"
    ocean.title = ocean.description = ocean.original_text = "爵士音乐钢琴演奏"
    db.flush()
    rows = search(db, "钢琴演奏")
    assert rows[0]["star_id"] == "ocean"
    db.rollback()
    assert search(db, "深海生物")[0]["star_id"] == "ocean"
    ocean.status = "archived"
    db.flush()
    assert all(r["star_id"] != "ocean" for r in search(db, "深海生物", include_archived=False))
    assert search(db, "深海生物", include_archived=True)[0]["star_id"] == "ocean"
    db.delete(ocean)
    db.flush()
    assert all(r["star_id"] != "ocean" for r in search(db, "深海生物"))
    assert search(db, "发酵", category="不存在") == []
    assert db.get(Star, bread.id)


def test_keyword_fallback_and_validation(db, monkeypatch):
    add(db, "real", "海洋生物发光")

    def unavailable():
        raise semantic.EmbeddingUnavailable("test")

    monkeypatch.setattr(semantic, "get_provider", unavailable)
    diagnostic = {}
    rows = search(db, "海洋", diagnostics=diagnostic)
    assert rows[0]["star_id"] == "real"
    assert rows[0]["semantic_score"] is None
    assert rows[0]["retrieval_mode"] == "keyword"
    assert diagnostic["fallback_reason"] == "embedding_unavailable_keyword_fallback"
    with pytest.raises(ValueError):
        search(db, "a" * 12001)


def test_explicit_preference_only_affects_matching_stars(db, monkeypatch):
    monkeypatch.setattr(semantic, "get_provider", lambda: (_ for _ in ()).throw(ValueError()))
    one = add(db, "one", "海洋")
    two = add(db, "two", "海洋")
    two.category = "音乐"
    db.add(UserPreference(id=1, explicit={"categories": ["音乐"]}, candidates=[{"category": "自然"}]))
    db.flush()
    rows = search(db, "海洋")
    assert rows[0]["star_id"] == "two"
    assert next(r for r in rows if r["star_id"] == one.id)["personalization_adjustment"] == 0


def test_invalid_vectors_fail_closed():
    for value in [[0.0] * 384, [float("nan")] * 384, [1.0] * 383]:
        with pytest.raises(semantic.EmbeddingUnavailable):
            semantic.normalize(value)


def test_focused_passages_preserve_original_offsets():
    from app.rag import select_source_passages

    text = (
        "General background. " * 180
    ) + "\nCounterillumination masks a silhouette from predators below. " * 20
    passages = select_source_passages(text, "Counterillumination silhouette")
    assert any("silhouette" in p["text"] for p in passages)
    assert sum(len(p["text"]) for p in passages) <= 3000
    assert all(text[p["start"] : p["end"]] == p["text"] for p in passages)


def test_unavailable_encoder_with_no_matches_reports_fallback(db, monkeypatch):
    add(db, "one", "面包")
    monkeypatch.setattr(semantic, "get_provider", lambda: (_ for _ in ()).throw(ValueError()))
    status = {}
    assert search(db, "深海", diagnostics=status) == []
    assert status["mode"] == "keyword" and status["fallback_reason"]


def test_index_reuses_unchanged_content_and_refreshes_new_star(db, encoder, monkeypatch):
    original = encoder.embed
    calls = []

    def counting(texts):
        calls.extend(texts)
        return original(texts)

    monkeypatch.setattr(encoder, "embed", counting)
    add(db, "first", "海洋生物发光")
    search(db, "海洋")
    assert any(t.startswith("passage: ") for t in calls)
    calls.clear()
    search(db, "海洋")
    assert calls == ["query: 海洋"]
    add(db, "second", "面包酵母发酵")
    calls.clear()
    search(db, "发酵")
    assert any("面包" in t for t in calls if t.startswith("passage: "))
    assert not any("海洋" in t for t in calls if t.startswith("passage: "))


def test_real_api_create_edit_delete_and_contract(client, encoder):
    payload = dict(
        title="海洋微光",
        original_text="深海生物发光",
        description="海洋生物发光",
        category="自然",
        tags=["海洋"],
    )
    response = client.post("/api/stars", json=payload)
    assert response.status_code == 201
    sid = response.json()["id"]
    rows = client.get("/api/search", params={"q": "海洋"}).json()
    assert rows[0]["star_id"] == sid and rows[0]["retrieval_mode"] == "hybrid"
    payload.update(title="面包发酵", original_text="酵母发酵", description="酵母与面团", tags=["烘焙"])
    assert client.put(f"/api/stars/{sid}", json=payload).status_code == 200
    assert client.get("/api/search", params={"q": "面包发酵"}).json()[0]["star_id"] == sid
    assert client.delete(f"/api/stars/{sid}").status_code == 204
    assert client.get("/api/search", params={"q": "面包发酵"}).json() == []


def test_feedback_is_bounded_and_candidates_are_ignored(db, monkeypatch):
    from app.models import Quest, QuestStar, Reflection

    monkeypatch.setattr(semantic, "get_provider", lambda: (_ for _ in ()).throw(ValueError()))
    add(db, "a", "海洋")
    add(db, "b", "海洋")
    quest = Quest(
        id="q",
        proposal_key="q",
        title="观察",
        description="观察海洋",
        estimated_minutes=5,
        estimated_budget=0,
        energy_level="low",
        steps=["观察"],
        rationale="兴趣",
        status="completed",
    )
    db.add(quest)
    db.flush()
    db.add(QuestStar(quest_id="q", star_id="b"))
    db.add(
        Reflection(
            quest_id="q",
            outcome="completed",
            user_feedback="喜欢这个体验",
            liked_aspects=["观察"],
            disliked_aspects=[],
        )
    )
    db.flush()
    rows = search(db, "海洋")
    assert rows[0]["star_id"] == "b"
    assert rows[0]["personalization_adjustment"] == 0.015
    assert db.get(UserPreference, 1) is None
