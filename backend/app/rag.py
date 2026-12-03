"""RAG terminal contract: model supplies IDs and exact quotes, never URLs."""

from pydantic import Field, model_validator
from .schemas import StrictModel, LearningCard, LearningSource, Proposal
from .learning import resolve_learning_offsets


class WebSearch(StrictModel):
    query: str = Field(min_length=2, max_length=160)


class ReadSource(StrictModel):
    focus: str = Field(
        default="",
        max_length=200,
        description="可选：用原文语言填写本题关键短语，优先读取相关段落而非网页开头。",
    )
    source_id: str = Field(min_length=1, max_length=100, pattern=r"^src-[A-Za-z0-9_-]+$")


class Citation(StrictModel):
    @model_validator(mode="before")
    @classmethod
    def canonical_passage(cls, value):
        # Passage IDs select server-held text. A redundant model quote is never
        # displayed or trusted when an authoritative passage ID was selected.
        if isinstance(value, dict) and value.get("passage_id") is not None:
            value = {**value, "quote": None}
        return value

    source_note: str | None = Field(
        default=None, max_length=200, description="自然中文说明这个来源对本题的贡献；不翻译或重复引用原文"
    )
    source_id: str = Field(min_length=1, max_length=100, pattern=r"^src-[A-Za-z0-9_-]+$")
    passage_id: str | None = Field(default=None, pattern=r"^p[0-9]+$", max_length=10)
    quote: str | None = Field(default=None, min_length=10, max_length=1000)

    @model_validator(mode="after")
    def one_reference(self):
        if (self.passage_id is None) == (self.quote is None):
            raise ValueError("one_passage_or_quote_required")
        return self


class Knowledge(StrictModel):
    takeaway: str = Field(min_length=1, max_length=2400)
    interest_relevance: str = Field(default="", max_length=500)
    follow_up_question: str = Field(min_length=1, max_length=500)
    uncertainties: list[str] = Field(
        default_factory=lambda: ["本次依据为联网检索的摘要或节选，未经独立核实。"], min_length=1, max_length=5
    )
    citations: list[Citation] = Field(min_length=1, max_length=8)


class KnowledgeAnswer(StrictModel):
    """Generation-only contract. Server owns interest links and business DTO assembly."""

    answer: str = Field(
        min_length=1,
        max_length=2400,
        description="直接回答，按事实自然分段；每段贴近标明来源名称，并在citations选择直接支持该段关键结论的已读片段。没有片段支持的机制、数字、专名不扩写；不确定性不能替代证据。",
    )
    citations: list[Citation] = Field(min_length=1, max_length=8)
    follow_up_question: str = Field(min_length=1, max_length=500)
    uncertainties: list[str] = Field(
        default_factory=lambda: ["公开资料未经独立核实。"], min_length=1, max_length=5
    )


class KnowledgeTerminal(StrictModel):
    star_ids: list[str] = Field(default_factory=list, max_length=3)
    knowledge: Knowledge | None = None
    insufficient_reason: str | None = Field(default=None, min_length=1, max_length=300)


class ActivityTerminal(StrictModel):
    activity: Proposal | None = None
    creative_response: str | None = Field(default=None, min_length=1, max_length=2000)
    insufficient_reason: str | None = Field(default=None, min_length=1, max_length=300)

    @model_validator(mode="after")
    def one_result(self):
        if (
            sum(
                value is not None
                for value in (self.activity, self.creative_response, self.insufficient_reason)
            )
            != 1
        ):
            raise ValueError("one_activity_or_creation_required")
        return self


class RagTerminal(StrictModel):
    @model_validator(mode="before")
    @classmethod
    def normalize_citation_location(cls, value):
        # Known provider shape drift only; duplicate/unknown fields still reject.
        # Citation types, actual source IDs, read state and exact quote gates remain unchanged.
        if (
            isinstance(value, dict)
            and "citations" in value
            and isinstance(value.get("knowledge"), dict)
            and "citations" not in value["knowledge"]
        ):
            value = dict(value)
            value["knowledge"] = {**value["knowledge"], "citations": value.pop("citations")}
        if isinstance(value, dict) and isinstance(value.get("knowledge"), dict):
            value = dict(value)
            if value.get("direction") == "":
                value["direction"] = None
        return value

    direction: str | None = Field(default=None, min_length=1, max_length=1000)
    star_ids: list[str] = Field(default_factory=list, max_length=3)
    knowledge: Knowledge | None = None
    activity: Proposal | None = None
    creative_response: str | None = Field(default=None, min_length=1, max_length=2000)
    insufficient_reason: str | None = Field(default=None, min_length=1, max_length=300)

    @model_validator(mode="after")
    def valid_result(self):
        if self.activity and not self.direction:
            self.direction = self.activity.title
            self.star_ids = self.activity.based_on_star_ids
        if self.creative_response and not self.direction:
            self.direction = "自由创作"
        if self.knowledge is not None and not self.direction and not self.insufficient_reason:
            self.direction = self.knowledge.interest_relevance or "回答本次知识问题"
        if self.insufficient_reason:
            if self.direction or self.star_ids or self.knowledge or self.activity or self.creative_response:
                raise ValueError("exclusive_terminal_result")
        elif not self.direction or (not self.star_ids and not self.knowledge and not self.creative_response):
            raise ValueError("grounded_direction_required")
        return self


def ground_knowledge(knowledge, sources):
    citations = []
    for ref in knowledge["citations"]:
        ref = dict(ref)
        source = sources.get(ref["source_id"])
        if source and ref.get("passage_id"):
            passage = next(
                (p for p in source.get("passages", []) if p["passage_id"] == ref["passage_id"]), None
            )
            if not passage:
                raise ValueError("unknown_passage")
            ref["quote"] = passage["text"]
        if not source or not source.get("read") or not ref.get("quote") or ref["quote"] not in source["text"]:
            raise ValueError("invalid_external_evidence")
        position = passage["start"] if ref.get("passage_id") else 0
        card = LearningCard(
            evidence_quote=ref["quote"],
            quote_start=position,
            quote_end=position + len(ref["quote"]),
            takeaway=knowledge["takeaway"],
            interest_relevance=knowledge["interest_relevance"] or "本次问题的公开资料探索",
            follow_up_question=knowledge["follow_up_question"],
            uncertainties=knowledge["uncertainties"],
            source_label=source["title"],
            source_url=source["url"],
        )
        offsets = resolve_learning_offsets(LearningSource(text=source["text"]), card)
        if offsets["status"] == "rejected":
            raise ValueError("ambiguous_external_evidence")
        citations.append(
            dict(
                **ref,
                url=source["url"],
                title=source["title"],
                text_kind=source["text_kind"],
                quote_start=offsets["resolved_start"],
                quote_end=offsets["resolved_end"],
            )
        )
    first = citations[0]
    card = LearningCard(
        evidence_quote=first["quote"],
        quote_start=first["quote_start"],
        quote_end=first["quote_end"],
        takeaway=knowledge["takeaway"],
        interest_relevance=knowledge["interest_relevance"] or "本次问题的公开资料探索",
        follow_up_question=knowledge["follow_up_question"],
        uncertainties=knowledge["uncertainties"],
        source_label=first["title"],
        source_url=first["url"],
    ).model_dump()
    card["source_kind"] = "external_retrieved_unverified"
    return card, citations


def source_passages(text):
    result = []
    start = 0
    while start < len(text):
        end = min(start + 650, len(text))
        if end < len(text):
            boundary = max(text.rfind("\n", start + 150, end), text.rfind(". ", start + 150, end))
            if boundary >= start + 150:
                end = boundary + 1
        raw = text[start:end]
        body = raw.strip()
        if len(body) >= 10:
            offset = start + len(raw) - len(raw.lstrip())
            result.append(
                dict(passage_id="p" + str(len(result) + 1), text=body, start=offset, end=offset + len(body))
            )
        start = end
    return result


def select_source_passages(text, focus="", max_characters=3000):
    """Pick relevant original spans without changing IDs or exact offsets."""
    from .retrieval import tokens

    passages = source_passages(text)
    terms = tokens(focus)
    ranked = sorted(passages, key=lambda p: (-len(terms & tokens(p["text"])), p["start"]))
    chosen, used = [], 0
    for passage in ranked:
        if used + len(passage["text"]) <= max_characters:
            chosen.append(passage)
            used += len(passage["text"])
    return sorted(chosen, key=lambda p: p["start"])
