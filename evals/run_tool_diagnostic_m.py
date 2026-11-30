"""M single public diagnostic window. Default offline; never reuses L slots."""

# ruff: noqa: E402
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from run_knowledge_quality_l import contexts, preflight, validation_diagnostics
from collect_learning_quality_v3 import durable_create, snapshot
from app import model_adapter as module
from app.model_adapter import ModelAdapter, ModelFailure
from app.schemas import AgentRequest, Preferences, ProposalResult
from app.tool_diagnostics import protocol_diagnostics, sdk_versions

AUTHORIZATION = "AGENT-004-M:1"
FREEZE = ".cache/knowledge-diagnostic-m-freeze"
LEDGER = ".cache/knowledge-diagnostic-m-budget"
OUTPUT = ".cache/knowledge-diagnostic-m/raw.json"
FILES = tuple(
    sorted(
        {
            *(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "backend/app").glob("*.py")),
            "pyproject.toml",
            "uv.lock",
            "evals/run_tool_diagnostic_m.py",
            "evals/run_knowledge_quality_l.py",
            "evals/knowledge_l_cases.json",
            "evals/KNOWLEDGE_L_RUBRIC.md",
            "evals/check_learning_quality.py",
            "evals/collect_learning_quality_v3.py",
            "evals/run_live.py",
        }
    )
)


def hashes(root):
    return {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in FILES}


def freeze(root=ROOT):
    folder = root / FREEZE
    folder.mkdir(parents=True, exist_ok=False)
    source = hashes(root)
    for name in FILES:
        dest = folder / "snapshot" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes((root / name).read_bytes())
    manifest = dict(
        frozen_at=datetime.now(timezone.utc).isoformat(), files=source, sdk_versions=sdk_versions()
    )
    durable_create(folder / "manifest.json", manifest)
    (folder / "manifest.sha256").write_text(
        hashlib.sha256((folder / "manifest.json").read_bytes()).hexdigest(), encoding="ascii"
    )
    return manifest


def verify_freeze(root=ROOT):
    folder = root / FREEZE
    raw = (folder / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != (folder / "manifest.sha256").read_text("ascii"):
        raise ValueError("manifest_changed")
    manifest = json.loads(raw)
    if manifest["files"] != hashes(root) or manifest["sdk_versions"] != sdk_versions():
        raise ValueError("source_or_sdk_changed")
    for name in FILES:
        if hashlib.sha256((folder / "snapshot" / name).read_bytes()).hexdigest() != manifest["files"][name]:
            raise ValueError("snapshot_changed")
    return manifest


def plan():
    return dict(
        mode="offline_plan",
        window="AGENT-004-M",
        max_requests=1,
        public_materials_only=True,
        sample=contexts()[0],
        parameters=dict(
            model="qwen3.8-flash",
            timeout=30,
            max_retries=0,
            max_tokens=2048,
            use_responses_api=False,
            extra_body={"enable_thinking": False},
            temperature="unset",
            tool_choice="generate_quest_proposal",
        ),
    )


def public_evidence(message):
    """Public fixture only. No raw SDK objects, hidden blocks, errors or raw malformed JSON.

    Malformed argument evidence is parser position/length, never its unreviewed body.
    Parsed arguments retain only recursively schema-known keys. Text blocks are excluded;
    only SDK's plain user-visible content string is eligible for this public experiment.
    """
    schema = ProposalResult.model_json_schema()
    known = set()

    def walk(node):
        if isinstance(node, dict):
            known.update(node.get("properties", {}))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(schema)

    def clean(value):
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items() if k in known}
        if isinstance(value, list):
            return [clean(v) for v in value[:100]]
        if type(value) in (str, int, float, bool, type(None)):
            # Do not retain secret-like output or embedded forbidden SDK fields.
            if isinstance(value, str):
                if any(
                    s in value.lower()
                    for s in (
                        "reasoning_content",
                        "api_key",
                        "authorization",
                        "sk-",
                        "bearer ",
                        "response_headers",
                    )
                ):
                    return "<redacted>"
                return value[:16000]
            return value
        return "<unsupported>"

    evidence = []
    for group in ("tool_calls", "invalid_tool_calls"):
        for call in getattr(message, group, []) or []:
            args = call.get("args")
            item = dict(group=group)
            if isinstance(args, str):
                item["argument_characters"] = len(args)
                try:
                    args = json.loads(args)
                    item["json_parse"] = "parsed"
                except json.JSONDecodeError as exc:
                    item.update(json_parse="failed", position=exc.pos, line=exc.lineno, column=exc.colno)
                    args = None
            else:
                item["json_parse"] = "sdk_parsed_or_missing"
            item["schema_known_arguments"] = clean(args)
            evidence.append(item)
    content = getattr(message, "content", None)
    return dict(
        arguments=evidence,
        user_visible_text=clean(content) if type(content) is str else None,
        content_blocks_saved=False,
    )


def sample(config, *, allow_live=False, authorization=None, public_materials_only=False, root=ROOT):
    if not allow_live or authorization != AUTHORIZATION or not public_materials_only:
        raise ValueError("new_explicit_public_authorization_required")
    preflight(config)
    if config.model_max_tokens != 2048 or config.model_timeout != 30:
        raise ValueError("l01_generation_config_required")
    manifest = verify_freeze(root)
    ledger = root / LEDGER
    ledger.mkdir(parents=True, exist_ok=False)
    durable_create(ledger / "plan.json", plan())
    output = root / OUTPUT
    output.parent.mkdir(parents=True, exist_ok=False)
    row = contexts()[0]["context"]
    report = dict(
        window="M-01",
        status="not_run",
        failure_type=None,
        usage=None,
        source_manifest=manifest,
        context=row,
        observation_layer="adapter_dto",
        database="not_accessed",
        workflow="not_executed",
    )
    snapshot(output, report)
    factory = module.ChatOpenAI

    class Capture:
        def __init__(self, **kwargs):
            report["parameters"] = {k: deepcopy(kwargs[k]) for k in plan()["parameters"] if k in kwargs}
            self.client = factory(**kwargs)

        def bind_tools(self, tools, **kwargs):
            report.update(tool_schema=tools, tool_options=kwargs)
            self.bound = self.client.bind_tools(tools, **kwargs)
            return self

        def invoke(self, messages):
            verify_freeze(root)
            report["messages"] = [dict(role=m.type, content=m.content) for m in messages]
            durable_create(
                ledger / "M-01.attempt.json", dict(attempted_at=datetime.now(timezone.utc).isoformat())
            )
            report["status"] = "attempted_unknown"
            snapshot(output, report)
            response = self.bound.invoke(messages)
            # Failure here stops this window; it never bypasses adapter validation.
            report["protocol"] = protocol_diagnostics(response, "generate_quest_proposal")
            report["public_evidence"] = public_evidence(response)
            snapshot(output, report)
            return response

    adapter = ModelAdapter(config)
    try:
        from langsmith import tracing_context

        with tracing_context(enabled=False), patch.object(module, "ChatOpenAI", Capture):
            dto = adapter.proposals(
                AgentRequest.model_validate(row["request"]),
                deepcopy(row["stars"]),
                Preferences.model_validate(row["preferences"]),
            )
        report.update(status="executed", structure_valid=isinstance(dto, ProposalResult))
    except ModelFailure as exc:
        report.update(status="failed", failure_type=exc.kind, validation_errors=validation_diagnostics(exc))
    except Exception:
        report.update(status="failed", failure_type="runner_error")
    finally:
        report["usage"] = adapter.last_usage
        snapshot(output, report)
        durable_create(ledger / "M-01.result.json", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--allow-live", action="store_true")
    parser.add_argument("--authorization")
    parser.add_argument("--public-materials-only", action="store_true")
    args = parser.parse_args(argv)
    if args.freeze:
        if args.allow_live:
            parser.error("freeze and sampling must be separate")
        freeze()
        print('{"frozen":true,"requests":0}')
        return 0
    if not args.allow_live:
        print(json.dumps(plan(), ensure_ascii=False))
        return 0
    if args.authorization != AUTHORIZATION or not args.public_materials_only:
        parser.error("new explicit public authorization required")
    from app.config import Settings

    try:
        report = sample(
            Settings(),
            allow_live=True,
            authorization=args.authorization,
            public_materials_only=args.public_materials_only,
        )
        print(json.dumps({k: report[k] for k in ("status", "failure_type", "usage")}))
        return int(report["status"] != "executed")
    except Exception:
        print('{"error":"diagnostic_window_stopped"}')
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
