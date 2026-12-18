"""LLM access through the Deploy gateway (OpenAI chat completions).

Configuration (`.env`; Cline gateway replaced by Deploy on 2026-12-19):

* ``LLM_BASE_URL=https://api.deploy.com/api/v1``
* ``LLM_MODEL=deepseek-ai/deepseek-v4.1-flash-1214``
* key: ``data/api.key`` (DPAPI, gitignored) - see ``core.config``

The old Cline gateway wrapped the response body; :func:`unwrap` still accepts
both that shape and a plain OpenAI body:

.. code-block:: json

    {"success": true, "data": {"choices": [...], "usage": {...}}}

so :func:`unwrap` lifts ``data`` out before the content is read. Tiny token
budgets also fail (``500 empty response content``); ``max_tokens`` is floored at
:data:`MIN_MAX_TOKENS`.

Phase 3 builds on :func:`chat` (and will add strict JSON calls); nothing here
talks to the network at import time.
"""

from __future__ import annotations

import json
import logging
import re
import time
from typing import Any, Dict, Iterable, List, Mapping, Optional

from core.config import settings

logger = logging.getLogger(__name__)

#: The gateway answers ``500 empty response content`` when the budget is tiny.
MIN_MAX_TOKENS = 64

#: The model is a reasoning model: hidden thinking shares ``max_tokens`` with the
#: answer and even ``"low"`` used 65-80% of it on long outputs (``finish_reason=
#: length`` with a cut-off or empty answer). ``"none"`` turns it off (measured:
#: 0 reasoning tokens, ~2x faster, complete output). Callers that want visible
#: reasoning ask for it in the JSON schema (see ``services.grading``).
DEFAULT_REASONING_EFFORT = "none"

#: Default per-request timeout (seconds). The gateway occasionally hangs on
#: long prompts, so we fail fast and let :func:`json_call` retry.
DEFAULT_TIMEOUT = 45.0

_client: Optional[Any] = None

#: Minimum gap between gateway calls; bursty traffic makes it answer 500.
_THROTTLE_SECONDS = 0.8
_last_call_at = 0.0


class LLMError(RuntimeError):
    """The gateway answered, but without usable content."""


class LLMNotConfigured(LLMError):
    """No key / model / base URL: the caller should degrade gracefully."""


class LLMJSONError(LLMError):
    """The model answered, but not with JSON matching the requested schema."""


def is_configured() -> bool:
    """True when a key, a base URL and a model name are all available."""
    if getattr(settings, "LLM_DISABLED", False):
        return False
    return bool(settings.LLM_API_KEY and settings.LLM_BASE_URL and settings.LLM_MODEL)


def client_info() -> Dict[str, Any]:
    """Safe-to-expose configuration summary (never includes the key)."""
    return {
        "configured": is_configured(),
        "base_url": settings.LLM_BASE_URL,
        "model": settings.LLM_MODEL,
        "method": "chat.completions",
        "api_key_source": settings.LLM_API_KEY_SOURCE,
    }


def get_client() -> Any:
    """Return a lazily created ``openai.OpenAI`` client for the gateway."""
    global _client
    if not is_configured():
        # A key deleted or disabled at runtime must not keep a stale client alive.
        _client = None
        raise LLMNotConfigured(
            "LLM is not configured: set LLM_API_KEY or put the key in data/api.key"
        )
    if _client is None:
        from openai import OpenAI  # imported lazily so tests stay offline

        _client = OpenAI(
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            timeout=DEFAULT_TIMEOUT,
            # our own retry policy is in json_call; the SDK's would multiply it
            max_retries=0,
        )
    return _client


def reset_client() -> None:
    """Drop the cached client (used by tests and after a key change)."""
    global _client
    _client = None


def unwrap(payload: Mapping[str, Any]) -> Dict[str, Any]:
    """Return the OpenAI body, lifting it out of the gateway's ``data`` wrapper."""
    body = dict(payload or {})
    if not body.get("choices"):
        inner = body.get("data")
        if isinstance(inner, Mapping) and inner.get("choices") is not None:
            return dict(inner)
    return body


def _messages(messages: Iterable[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    prepared = []
    for message in messages:
        role = str(message.get("role") or "user")
        content = message.get("content") or ""
        prepared.append({"role": role, "content": content})
    if not prepared:
        raise ValueError("at least one message is required")
    return prepared


def _stream_body(chunks: Iterable[Any]) -> Dict[str, Any]:
    """Fold a stream of chat-completion chunks into one OpenAI-shaped body.

    The model is a reasoning model: deltas may carry ``reasoning`` text before
    any ``content``. Only ``content`` is accumulated, and a stream that ends
    without visible text raises :class:`LLMError` so the retry logic can act.
    """
    parts: List[str] = []
    finish_reason: Optional[str] = None
    usage: Any = None
    model_name: Optional[str] = None
    chunk_id: Optional[str] = None

    for chunk in chunks:
        if hasattr(chunk, "model_dump"):
            raw = chunk.model_dump()
        elif isinstance(chunk, Mapping):  # pragma: no cover - defensive
            raw = dict(chunk)
        else:  # pragma: no cover - defensive
            continue
        if not raw.get("choices") and isinstance(raw.get("data"), Mapping):
            raw = dict(raw["data"])

        usage = raw.get("usage") or usage
        model_name = raw.get("model") or model_name
        chunk_id = raw.get("id") or chunk_id

        for choice in raw.get("choices") or []:
            delta = choice.get("delta") or {}
            piece = delta.get("content")
            if piece:
                parts.append(piece)
            if choice.get("finish_reason"):
                finish_reason = choice["finish_reason"]

    text = "".join(parts)
    if not text.strip():
        reason = f" (finish_reason={finish_reason})" if finish_reason else ""
        raise LLMError(f"empty response content{reason}")

    return {
        "id": chunk_id,
        "model": model_name,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": text},
                "finish_reason": finish_reason,
            }
        ],
        "usage": usage,
    }


def complete(
    messages: Iterable[Mapping[str, Any]],
    *,
    model: Optional[str] = None,
    temperature: float = 0.4,
    max_tokens: int = 800,
    response_format: Optional[Mapping[str, Any]] = None,
    stream: Optional[bool] = None,
    reasoning_effort: Optional[str] = DEFAULT_REASONING_EFFORT,
    client: Any = None,
) -> Dict[str, Any]:
    """Run one chat completion and return the unwrapped OpenAI body.

    Streaming is the default for the real gateway (``stream=None``): the model
    thinks before answering, and a non-streamed request that spends its whole
    budget on reasoning comes back as ``500 empty response content``. Injected
    test clients keep the non-streaming path. ``client`` is injectable so tests
    never hit the network.
    """
    active_client = client if client is not None else get_client()
    use_stream = (client is None) if stream is None else stream
    request: Dict[str, Any] = {
        "model": model or settings.LLM_MODEL,
        "messages": _messages(messages),
        "temperature": temperature,
        "max_tokens": max(int(max_tokens), MIN_MAX_TOKENS),
    }
    if response_format is not None:
        request["response_format"] = dict(response_format)
    if use_stream:
        request["stream"] = True
    if reasoning_effort:
        request["reasoning_effort"] = reasoning_effort

    global _last_call_at
    if client is None:  # never slow down injected (test) clients
        wait = _THROTTLE_SECONDS - (time.monotonic() - _last_call_at)
        if wait > 0:
            time.sleep(wait)
        _last_call_at = time.monotonic()

    try:
        completion = active_client.chat.completions.create(**request)
    except Exception as exc:  # noqa: BLE001 - the SDK raises its own hierarchy
        raise LLMError(f"gateway error: {type(exc).__name__}: {exc}") from exc

    if use_stream:
        return _stream_body(completion)

    if hasattr(completion, "model_dump"):
        raw = completion.model_dump()
    elif isinstance(completion, Mapping):  # pragma: no cover - defensive
        raw = dict(completion)
    else:  # pragma: no cover - defensive
        raise LLMError("unexpected completion object from the gateway")

    body = unwrap(raw)
    if not body.get("choices"):
        raise LLMError("gateway returned no choices")
    return body


def chat(
    messages: Iterable[Mapping[str, Any]],
    *,
    model: Optional[str] = None,
    temperature: float = 0.4,
    max_tokens: int = 800,
    response_format: Optional[Mapping[str, Any]] = None,
    reasoning_effort: Optional[str] = DEFAULT_REASONING_EFFORT,
    client: Any = None,
) -> str:
    """Return the assistant text of one completion (raises :class:`LLMError`)."""
    body = complete(
        messages,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format=response_format,
        reasoning_effort=reasoning_effort,
        client=client,
    )
    choice = body["choices"][0] or {}
    message = choice.get("message") or {}
    content = (message.get("content") or "").strip()
    if not content:
        raise LLMError("empty response content")
    return content


# ---------------------------------------------------------------------------
# Strict JSON calls (IS_PLANI.md Faz 3)
# ---------------------------------------------------------------------------

JSON_INSTRUCTION = (
    "Reply with ONE JSON object and nothing else: no prose, no markdown fences. "
    "Every value must respect the JSON schema below (types, ranges, required keys). "
    "Use straight ASCII quotes inside strings."
)

#: Property names the mini-validator understands (a JSON-Schema subset).
_SCHEMA_KEYS = {
    "type", "properties", "required", "additionalProperties", "items",
    "enum", "const", "minimum", "maximum", "minItems", "maxItems",
}


def schema_hint(schema: Mapping[str, Any]) -> str:
    """Render a schema for the prompt, compactly (fewer prompt tokens)."""
    return json.dumps(schema, ensure_ascii=False, separators=(",", ":"))


def extract_json(text: Any) -> Any:
    """Pull the first JSON value out of a model reply (tolerates fences/prose)."""
    if text is None:
        raise LLMJSONError("empty model reply")
    raw = str(text).strip()
    if not raw:
        raise LLMJSONError("empty model reply")

    fenced = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    if fenced:
        raw = fenced.group(1).strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    for opener, closer in (("{", "}"), ("[", "]")):
        start = raw.find(opener)
        if start < 0:
            continue
        depth = 0
        in_string = False
        escaped = False
        for index in range(start, len(raw)):
            char = raw[index]
            if in_string:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    in_string = False
                continue
            if char == '"':
                in_string = True
            elif char == opener:
                depth += 1
            elif char == closer:
                depth -= 1
                if depth == 0:
                    candidate = raw[start:index + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break
    raise LLMJSONError("reply is not valid JSON")


def _type_ok(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, Mapping)
    if expected == "array":
        return isinstance(value, (list, tuple))
    if expected == "string":
        return isinstance(value, str)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def validate_json(value: Any, schema: Mapping[str, Any], path: str = "reply") -> List[str]:
    """Validate ``value`` against the supported JSON-Schema subset.

    Returns a list of human-readable problems (empty means valid).
    """
    if not isinstance(schema, Mapping):
        return []
    problems: List[str] = []

    expected_type = schema.get("type")
    if expected_type and not _type_ok(value, str(expected_type)):
        return [f"{path} must be {expected_type}, got {type(value).__name__}"]

    if "const" in schema and value != schema["const"]:
        problems.append(f"{path} must equal {schema['const']!r}")
    if schema.get("enum") is not None and value not in schema["enum"]:
        problems.append(f"{path} must be one of {schema['enum']}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if minimum is not None and value < minimum:
            problems.append(f"{path} must be >= {minimum}, got {value}")
        if maximum is not None and value > maximum:
            problems.append(f"{path} must be <= {maximum}, got {value}")

    if isinstance(value, Mapping):
        properties = schema.get("properties") or {}
        for key in schema.get("required") or []:
            if key not in value:
                problems.append(f"{path}.{key} is required")
        extra_policy = schema.get("additionalProperties")
        if extra_policy is False:
            for key in value:
                if key not in properties:
                    problems.append(f"{path}.{key} is not allowed")
        for key, child in properties.items():
            if key in value:
                problems.extend(validate_json(value[key], child, f"{path}.{key}"))

    if isinstance(value, (list, tuple)):
        if schema.get("minItems") is not None and len(value) < int(schema["minItems"]):
            problems.append(f"{path} needs at least {schema['minItems']} items")
        if schema.get("maxItems") is not None and len(value) > int(schema["maxItems"]):
            problems.append(f"{path} allows at most {schema['maxItems']} items")
        child = schema.get("items")
        if isinstance(child, Mapping):
            for index, entry in enumerate(value):
                problems.extend(validate_json(entry, child, f"{path}[{index}]"))

    return problems


def json_call(
    messages: Iterable[Mapping[str, Any]],
    *,
    schema: Optional[Mapping[str, Any]] = None,
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 1200,
    retries: int = 3,
    json_mode: bool = True,
    reasoning_effort: Optional[str] = DEFAULT_REASONING_EFFORT,
    client: Any = None,
) -> Dict[str, Any]:
    """Run a completion and return the parsed, schema-validated JSON object.

    ``json_mode`` asks the gateway for ``response_format={"type": "json_object"}``
    (OpenAI-compatible gateways support it), which all but removes prose replies; if the
    gateway rejects the parameter the call silently falls back to prompt-only
    JSON. A failed parse or schema violation is fed back to the model once (or
    twice, ``retries``) before :class:`LLMJSONError` is raised.
    """
    conversation = _messages(messages)
    if schema is not None:
        conversation = [
            {"role": "system", "content": JSON_INSTRUCTION + "\n\n" + schema_hint(schema)}
        ] + conversation

    attempts = max(1, int(retries))
    last_error: Optional[Exception] = None

    use_json_mode = bool(json_mode)
    for attempt in range(attempts):
        try:
            text = chat(
                conversation,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"} if use_json_mode else None,
                reasoning_effort=reasoning_effort,
                client=client,
            )
        except LLMNotConfigured:
            raise
        except LLMError as exc:
            message = str(exc)
            if reasoning_effort and "reasoning_effort" in message.lower():
                logger.warning("Gateway rejected reasoning_effort, retrying without it")
                reasoning_effort = None
                continue
            if use_json_mode and ("400" in message or "invalid" in message.lower()):
                # Older gateway builds reject ``response_format``; retry without it.
                logger.warning("Gateway rejected json_object mode, falling back: %s", message[:160])
                use_json_mode = False
                continue
            # Transient gateway trouble (500 "empty response content", timeouts):
            # give the model another chance instead of failing the whole grade.
            last_error = exc
            logger.warning("JSON call attempt %s/%s transport error: %s", attempt + 1, attempts, exc)
            if attempt + 1 < attempts:
                if client is None:  # injected clients are never throttled
                    time.sleep(min(2.0 * (2 ** attempt), 10.0))
                continue
            raise

        try:
            data = extract_json(text)
            if not isinstance(data, Mapping):
                raise LLMJSONError("reply must be a JSON object")
            if schema is not None:
                problems = validate_json(data, schema)
                if problems:
                    raise LLMJSONError("; ".join(problems[:6]))
            return dict(data)
        except LLMJSONError as exc:
            last_error = exc
            logger.warning("JSON call attempt %s/%s failed: %s", attempt + 1, attempts, exc)
            if attempt + 1 < attempts:
                conversation = conversation + [
                    {"role": "assistant", "content": str(text)[:2000]},
                    {
                        "role": "user",
                        "content": (
                            f"That reply could not be used: {exc}. "
                            "Reply again with ONLY one JSON object that fits the schema."
                        ),
                    },
                ]

    raise LLMJSONError(str(last_error or "no JSON reply"))
