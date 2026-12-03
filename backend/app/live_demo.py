"""Local demo guard and process-local, non-refundable request budget."""

from pathlib import Path
from threading import Lock
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]


def validate_live_config(config):
    from sqlalchemy.engine import make_url

    url = make_url(config.database_url)
    target = Path(url.database or "").resolve()
    directory = (ROOT / ".cache" / "live-demo").resolve()
    personal = getattr(config, "personal_mode", False)
    if personal:
        from .personal import DATABASE, validate_personal

        validate_personal(config)
    endpoint = urlparse(config.model_api_base_url)
    required = {"model_provider", "model_name", "model_api_base_url", "model_api_key"}
    if (
        not required.issubset(config.model_fields_set)
        or (not config.mock_mode and not config.live_mode)
        or config.model_provider != "bailian"
        or not config.model_api_key.strip()
        or not config.model_name.strip()
        or endpoint.scheme != "https"
        or not endpoint.hostname
        or endpoint.username is not None
        or bool(endpoint.query or endpoint.fragment)
        or url.get_backend_name() != "sqlite"
        or (
            target != DATABASE
            if personal
            else (
                target.parent != directory or not target.name.startswith("session-") or target.suffix != ".db"
            )
        )
    ):
        raise ValueError("unsafe_or_missing_live_configuration")


class BudgetExhausted(ValueError):
    pass


class SessionBudget:
    def __init__(self, max_runs=3, max_requests=9):
        self.max_runs, self.max_requests = max_runs, max_requests
        self.runs = self.requests = 0
        self.lock = Lock()

    def reserve_run(self):
        with self.lock:
            if self.runs >= self.max_runs or self.requests >= self.max_requests:
                raise BudgetExhausted("session_budget_exhausted")
            self.runs += 1

    def invoke(self, client, messages):
        with self.lock:
            if self.requests >= self.max_requests:
                raise BudgetExhausted("session_request_limit")
            self.requests += 1
        return client.invoke(messages)

    def snapshot(self):
        with self.lock:
            return dict(
                runs=self.runs,
                requests=self.requests,
                max_runs=self.max_runs,
                max_requests=self.max_requests,
                resets_on_restart=True,
            )


class BudgetClient:
    def __init__(self, client, budget):
        self.client, self.budget = client, budget

    def invoke(self, messages):
        return self.budget.invoke(self.client, messages)
