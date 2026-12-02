"""Allowlisted, in-memory protocol metadata. Never serialize an SDK response."""

from importlib.metadata import version
import json

SDK_PACKAGES = ("langchain-openai", "langchain-core", "openai", "pydantic")
KNOWN_TOOLS = {
    "generate_quest_proposal",
    "create_star_draft",
    "choose_next_action",
    "submit_exploration_result",
    "finish_knowledge",
    "finish_exploration",
    "finish_activity",
    "web_search",
    "read_source",
    "ask_clarification",
}


def sdk_versions():
    return {name: version(name) for name in SDK_PACKAGES}


def safe_name(value):
    # Unknown names are untrusted model text and can themselves contain secrets.
    return value if type(value) is str and value in KNOWN_TOOLS else "<redacted>"


def value_type(value):
    return next(
        (
            n
            for t, n in (
                (dict, "object"),
                (list, "array"),
                (str, "string"),
                (int, "integer"),
                (float, "number"),
                (bool, "boolean"),
                (type(None), "null"),
            )
            if type(value) is t
        ),
        "unknown",
    )


def argument_shape(value):
    if not isinstance(value, str):
        return {"arguments_length": len(json.dumps(value, ensure_ascii=False)), "parse_status": "sdk_parsed"}
    try:
        parsed = json.loads(value)
        status = "valid_object" if isinstance(parsed, dict) else "non_object_json"
    except json.JSONDecodeError as exc:
        status = "invalid_json"
        return {
            "arguments_length": len(value),
            "parse_status": status,
            "json_error_position": exc.pos,
            "near_end": exc.pos >= len(value) - 8,
        }
    return {"arguments_length": len(value), "parse_status": status}


def protocol_diagnostics(message, expected):
    valid = getattr(message, "tool_calls", []) or []
    invalid = getattr(message, "invalid_tool_calls", []) or []
    conditions = []
    if invalid:
        conditions.append("sdk_invalid_tool_calls")
    if not valid:
        conditions.append("no_valid_tool_call")
    if len(valid) > 1:
        conditions.append("multiple_tool_calls")
    if any(c.get("name") != expected for c in valid):
        conditions.append("tool_name_mismatch")
    usage = getattr(message, "usage_metadata", None)
    counts = {
        k: usage[k]
        for k in ("input_tokens", "output_tokens", "total_tokens")
        if isinstance(usage, dict) and type(usage.get(k)) is int and usage[k] >= 0
    }
    metadata = getattr(message, "response_metadata", None)
    finish = metadata.get("finish_reason") if isinstance(metadata, dict) else None
    return dict(
        expected_tool_name=safe_name(expected),
        conditions=conditions,
        valid_tool_call_count=len(valid),
        invalid_tool_call_count=len(invalid),
        calls=[
            dict(
                group=group,
                name=safe_name(c.get("name")),
                arguments_present="args" in c,
                arguments_type=value_type(c.get("args")),
                **argument_shape(c.get("args")),
            )
            for group, calls in (("valid", valid), ("invalid", invalid))
            for c in calls
        ],
        finish_reason=finish
        if finish in ("stop", "length", "tool_calls", "function_call", "content_filter")
        else None,
        truncated=finish == "length",
        sdk_usage=counts or None,
        sdk_versions=sdk_versions(),
    )
