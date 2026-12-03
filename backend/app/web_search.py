"""Tavily-only bounded transport. Never fetch a model supplied URL directly."""

import ipaddress
import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse
from uuid import uuid4
import httpx

SEARCH_BUDGET = Path(__file__).resolve().parents[2] / ".cache/live-development-20261201/tavily.sqlite3"


class SearchUnavailable(ValueError):
    pass


class SearchBudgetExhausted(SearchUnavailable):
    pass


def public_url(value):
    url = urlparse(value)
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.port not in (None, 443)
        or url.fragment
    ):
        return False
    host = url.hostname.lower()
    if "." not in host or host.endswith((".local", ".internal", ".localhost")):
        return False
    try:
        return ipaddress.ip_address(host).is_global
    except ValueError:
        return not host.replace(".", "").isdigit()


class SearchBudget:
    def __init__(self, path=None, max_requests=20, max_credits=40):
        self.max_requests, self.max_credits = max_requests, max_credits
        self.path = Path(path or SEARCH_BUDGET)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS calls(id INTEGER PRIMARY KEY, status TEXT, credits INTEGER)"
            )

    @classmethod
    def for_config(cls, config):
        if getattr(config, "personal_mode", False):
            from .personal import HOME, load_limits, validate_personal

            validate_personal(config)
            limits = load_limits()
            return cls(HOME / "tavily.sqlite3", limits.tavily_requests, limits.tavily_credits)
        batch = getattr(config, "live_batch_id", None)
        if not getattr(config, "live_development_batch", False) and getattr(config, "live_mode", False):
            from sqlalchemy.engine import make_url

            batch = Path(make_url(config.database_url).database).stem
        path = SEARCH_BUDGET.parent.parent / batch / "tavily.sqlite3" if batch else None
        return cls(
            path, getattr(config, "search_batch_requests", 20), getattr(config, "search_batch_credits", 40)
        )

    def connect(self):
        return sqlite3.connect(self.path, timeout=30)

    def reserve(self):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            count, credits = db.execute("SELECT COUNT(*),COALESCE(SUM(credits),0) FROM calls").fetchone()
            if count >= self.max_requests or credits + 2 > self.max_credits:
                raise SearchBudgetExhausted("tavily_budget_exhausted")
            if db.execute("SELECT 1 FROM calls WHERE status!='succeeded'").fetchone():
                raise SearchUnavailable("tavily_service_stopped")
            return db.execute("INSERT INTO calls(status,credits) VALUES('unknown',2)").lastrowid

    def finish(self, attempt, credits):
        if type(credits) is not int or not 0 <= credits <= 2:
            raise SearchUnavailable("tavily_unknown_credits_stopped")
        with self.connect() as db:
            db.execute("UPDATE calls SET status='succeeded',credits=? WHERE id=?", (credits, attempt))

    def snapshot(self):
        with self.connect() as db:
            count, credits = db.execute("SELECT COUNT(*),COALESCE(SUM(credits),0) FROM calls").fetchone()
            stopped = bool(db.execute("SELECT 1 FROM calls WHERE status!='succeeded'").fetchone())
        return dict(
            requests=count,
            credits_reserved_or_actual=credits,
            max_requests=self.max_requests,
            max_credits=self.max_credits,
            stopped=stopped or count >= self.max_requests or credits + 2 > self.max_credits,
        )


class WebSearchProvider(Protocol):
    def search(self, query: str): ...
    def extract(self, url: str): ...


class TavilyProvider:
    def __init__(self, config, transport=None, budget=None):
        self.config, self.transport = config, transport
        self.budget = budget
        self.searches = self.extracts = 0
        self.credits = 0

    @property
    def remaining_searches(self):
        if not self.config.web_search_enabled:
            return 0
        snapshot = (self.budget or SearchBudget.for_config(self.config)).snapshot()
        return (
            0
            if snapshot["stopped"]
            else max(0, min(2 - self.searches, snapshot["max_requests"] - snapshot["requests"]))
        )

    def request(self, endpoint, payload):
        if not self.config.web_search_enabled or not self.config.tavily_api_key:
            raise SearchUnavailable("web_search_unavailable")
        budget = self.budget or SearchBudget.for_config(self.config)
        attempt = budget.reserve()
        try:
            with httpx.Client(timeout=20, transport=self.transport, follow_redirects=False) as client:
                with client.stream(
                    "POST",
                    "https://api.tavily.com/" + endpoint,
                    headers={"Authorization": "Bearer " + self.config.tavily_api_key},
                    json={**payload, "include_usage": True},
                ) as response:
                    response.raise_for_status()
                    data = bytearray()
                    for chunk in response.iter_bytes():
                        data.extend(chunk)
                        if len(data) > 200000:
                            raise SearchUnavailable("source_response_too_large")
            result = json.loads(data)
            credits = result.get("usage", {}).get("credits")
            budget.finish(attempt, credits)
            self.credits += credits
            return result
        except Exception:
            # The unknown reservation is intentionally never refunded; stop service.
            raise SearchUnavailable("tavily_service_stopped") from None

    def search(self, query):
        if self.searches >= 2:
            raise SearchBudgetExhausted("run_search_limit")
        if (
            not query.strip()
            or len(query) > 160
            or re.search(r"@|https?://|sk-|tvly-|\d{7,}|api.?key|password|密码|住址|手机号", query, re.I)
        ):
            raise SearchUnavailable("unsafe_or_excessive_public_query")
        self.searches += 1
        result = self.request(
            "search",
            dict(
                query=query,
                search_depth="basic",
                max_results=3,
                include_raw_content="text",
                include_answer=False,
                auto_parameters=False,
            ),
        )
        rows = []
        for item in result.get("results", [])[:3]:
            url = item.get("url", "")
            if not public_url(url):
                continue
            text = item.get("raw_content") or item.get("content") or ""
            rows.append(
                dict(
                    source_id="src-" + uuid4().hex[:16],
                    url=url,
                    title=str(item.get("title", url))[:200],
                    summary=str(item.get("content") or "")[:1200],
                    text=str(text)[:5000],
                    text_kind="extracted_excerpt" if item.get("raw_content") else "search_summary",
                    read=False,
                    retrieved_at=datetime.now(timezone.utc).isoformat(),
                )
            )
        return rows

    def extract(self, url):
        if self.extracts >= 1 or not public_url(url):
            raise SearchUnavailable("source_read_limit")
        self.extracts += 1
        result = self.request("extract", dict(urls=[url], extract_depth="basic", include_images=False))
        rows = result.get("results", [])
        return str(rows[0].get("raw_content") or "")[:5000] if rows and rows[0].get("url") == url else ""
