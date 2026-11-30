"""AGENT-004-L: fixed public knowledge evaluation; offline by default."""

# ruff: noqa: E402
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from check_learning_quality import context, digest, observe, Rating
from collect_learning_quality_v3 import durable_create, snapshot, quest_diagnostics
from app.schemas import AgentRequest, Preferences, ProposalResult

SUITE_HASH = "776c3c583fa3dd7cab14c92019f0f40a6d1b4aa553403b85603a8bbad9d67469"
RUBRIC_HASH = "269e393f08364467cd40e4bf1918ef5351706aace55900a0c9668c13a9e4fff0"
AUTHORIZATION = "AGENT-004-L:4"
DIMENSIONS = (
    "relevance",
    "evidence_faithfulness",
    "qualifier_preservation",
    "unsupported_extension",
    "natural_mature_learning_value",
    "quest_independent_value",
    "refusal_appropriateness",
    "scientific_correctness",
)


def contexts():
    path = ROOT / "evals/knowledge_l_cases.json"
    if digest(path, normalize=True) != SUITE_HASH:
        raise ValueError("fixed_l_suite_changed")
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        dict(
            sample_id=c["case_id"],
            expectations={
                k: c[k] for k in ("supported_information", "forbidden_conclusions", "acceptable_behaviors")
            },
            context=context(c),
        )
        for c in data["cases"]
    ]


def plan():
    return dict(
        format_version="knowledge-l-v1",
        mode="offline_plan",
        model="qwen3.8-flash",
        max_requests=4,
        sdk_retries=0,
        suite_sha256=SUITE_HASH,
        samples=contexts(),
    )


def preflight(config):
    from run_live import validate_live_config

    validate_live_config(config)
    if digest(ROOT / "evals/KNOWLEDGE_L_RUBRIC.md", normalize=True) != RUBRIC_HASH:
        raise ValueError("fixed_l_rubric_changed")
    if config.model_provider != "bailian" or config.model_name != "qwen3.8-flash":
        raise ValueError("fixed_qwen_required")
    return contexts()


def validation_diagnostics(exc):
    """Only schema-known paths/types; extra field names may themselves contain secrets."""
    from pydantic import ValidationError

    cause = exc.__cause__
    if not isinstance(cause, ValidationError):
        return []
    schema = ProposalResult.model_json_schema()
    known = set()

    def walk(node):
        if isinstance(node, dict):
            known.update(node.get("properties", {}))
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(schema)
    return [
        dict(
            path=[x if type(x) is int or x in known else "<unknown_field>" for x in e["loc"]], type=e["type"]
        )
        for e in cause.errors(include_url=False, include_context=False, include_input=False)
    ]


def sample(config, *, allow_live=False, authorization=None, root=ROOT):
    if not allow_live or authorization != AUTHORIZATION:
        raise ValueError("allow_live_required")
    rows = preflight(config)
    from app import model_adapter as module
    from app.model_adapter import ModelAdapter, ModelFailure

    ledger = root / ".cache/knowledge-quality-l-budget"
    output = root / ".cache/knowledge-quality-l/raw.json"
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.mkdir(exist_ok=False)
    durable_create(ledger / "plan.json", plan())
    output.parent.mkdir(parents=True, exist_ok=False)
    report = dict(
        format_version="knowledge-quality-l-v1",
        git_sha=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        working_tree_dirty=bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)),
        provenance=dict(
            observation_layer="adapter_dto",
            workflow="not_executed",
            database="not_accessed",
            approval="not_observed",
            suite_sha256=SUITE_HASH,
            model_config=dict(temperature=None, temperature_status="not_explicitly_set"),
            source_hashes={
                p: digest(ROOT / p, normalize=True)
                for p in (
                    "backend/app/model_adapter.py",
                    "backend/app/learning.py",
                    "backend/app/schemas.py",
                    "backend/app/rules.py",
                    "evals/KNOWLEDGE_L_RUBRIC.md",
                )
            },
        ),
        attempted_requests=0,
        started_at=datetime.now(timezone.utc).isoformat(),
        results=[],
    )
    report["provenance"]["model_config"].update(
        max_requests=4, max_output_tokens=config.model_max_tokens, timeout_seconds=config.model_timeout
    )
    report["provenance"]["source_hashes"]["evals/run_knowledge_quality_l.py"] = digest(Path(__file__))
    for row in rows:
        row.update(
            status="not_run",
            raw_output=None,
            validated_output=None,
            gate=None,
            quest=None,
            usage="unknown",
            elapsed_ms=None,
            failure_type=None,
            structure_valid=None,
            actual_parameters=None,
            sdk_usage="unknown",
            manual={d: Rating().model_dump() for d in DIMENSIONS},
        )
        report["results"].append(row)
    snapshot(output, report)

    class BoundedAdapter(ModelAdapter):
        def request(self, tool_name, schema, payload):
            if (
                tool_name != "generate_quest_proposal"
                or schema is not ProposalResult
                or item["status"] != "not_run"
                or report["attempted_requests"] >= 4
                or len(list(ledger.glob("*.attempt.json"))) >= 4
            ):
                raise ModelFailure("request_budget_exceeded")
            durable_create(
                ledger / f"{item['sample_id']}.attempt.json",
                dict(sample_id=item["sample_id"], attempted_at=datetime.now(timezone.utc).isoformat()),
            )
            report["attempted_requests"] += 1
            item.update(status="attempted_unknown", model_payload=deepcopy(payload))
            snapshot(output, report)
            factory = module.ChatOpenAI

            class CaptureClient:
                def __init__(self, **kwargs):
                    item["actual_parameters"] = {
                        k: deepcopy(v)
                        for k, v in kwargs.items()
                        if k
                        in {
                            "model",
                            "timeout",
                            "max_retries",
                            "max_tokens",
                            "use_responses_api",
                            "extra_body",
                            "temperature",
                            "top_p",
                            "seed",
                            "frequency_penalty",
                            "presence_penalty",
                        }
                    }
                    item["unset_parameters"] = [
                        k
                        for k in ("temperature", "top_p", "seed", "frequency_penalty", "presence_penalty")
                        if k not in kwargs
                    ]
                    snapshot(output, report)
                    self.client = factory(**kwargs)

                def bind_tools(self, tools, **kwargs):
                    item["tool_schema"] = deepcopy(tools)
                    item["tool_options"] = deepcopy(kwargs)
                    self.bound = self.client.bind_tools(tools, **kwargs)
                    return self

                def invoke(self, messages):
                    item["model_messages"] = [dict(role=m.type, content=m.content) for m in messages]
                    snapshot(output, report)
                    response = self.bound.invoke(messages)
                    usage = getattr(response, "usage_metadata", None)
                    if isinstance(usage, dict):
                        item["sdk_usage"] = {
                            k: usage[k]
                            for k in ("input_tokens", "output_tokens", "total_tokens")
                            if type(usage.get(k)) is int and usage[k] >= 0
                        } or "unknown"
                    snapshot(output, report)
                    return response

            from langsmith import tracing_context

            with tracing_context(enabled=False), patch.object(module, "ChatOpenAI", CaptureClient):
                return super().request(tool_name, schema, payload)

    model = BoundedAdapter(config)
    for item in report["results"]:
        start = perf_counter()
        model.last_usage = None
        try:
            inputs = item["context"]
            dto = model.proposals(
                AgentRequest.model_validate(inputs["request"]),
                deepcopy(inputs["stars"]),
                Preferences.model_validate(inputs["preferences"]),
            )
            if item["status"] != "attempted_unknown":
                raise ModelFailure("runner_error")
            item["structure_valid"] = True
            item["raw_output"] = dto.model_dump(mode="json")
            snapshot(output, report)
            item["quest"] = quest_diagnostics(inputs, item["raw_output"])
            item["validated_output"], item["gate"] = observe(
                AgentRequest.model_validate(inputs["request"]), item["raw_output"]
            )
            item["status"] = "executed"
        except ModelFailure as exc:
            item.update(status="failed", failure_type=exc.kind)
            if exc.kind == "invalid_model_output":
                item["structure_valid"] = False
                item["validation_errors"] = validation_diagnostics(exc)
        except Exception:
            item.update(status="failed", failure_type="runner_error")
        finally:
            item["usage"] = model.last_usage or "unknown"
            item["elapsed_ms"] = round((perf_counter() - start) * 1000)
            snapshot(output, report)
            durable_create(ledger / f"{item['sample_id']}.result.json", item)
        if item["status"] != "executed":
            break
    if all(r["status"] == "executed" for r in report["results"]):
        durable_create(ledger / "complete.json", dict(completed=True))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-live", action="store_true")
    parser.add_argument("--authorization")
    args = parser.parse_args(argv)
    if not args.allow_live:
        print(json.dumps(plan(), ensure_ascii=False, indent=2))
        return 0
    try:
        from app.config import Settings

        report = sample(Settings(), allow_live=True, authorization=args.authorization)
        print(
            json.dumps(
                dict(
                    attempted_requests=report["attempted_requests"],
                    results=[
                        {k: r[k] for k in ("sample_id", "status", "failure_type", "usage")}
                        for r in report["results"]
                    ],
                )
            )
        )
        return int(any(r["status"] != "executed" for r in report["results"]))
    except Exception:
        print('{"error":"knowledge_quality_l_stopped"}')
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
