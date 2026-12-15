"""Preflight: confirm every provider key, model ID and request shape works.

Makes one tiny call per model (max_tokens small, one-word prompt), so the
whole check costs a fraction of a cent. Run before any live benchmark run.

    PYTHONPATH=src python3 scripts/check_apis.py

Reports, per model: HTTP outcome, the model string the provider returned
(the value logged verbatim per section 3.4), token usage and reported cost.
"""

from __future__ import annotations

import json
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from neural import live_clients as lc  # noqa: E402  (also loads .env)

PROMPT = "Reply with the single word: ok"
SYSTEM = "You are a terse assistant."


def probe(label: str, url: str, key_env: str, payload: dict) -> dict:
    import os

    key = os.environ.get(key_env, "")
    if not key:
        return {"label": label, "ok": False, "detail": f"{key_env} not set"}
    try:
        data = lc._post_json(url, {"Authorization": f"Bearer {key}"}, payload, timeout=60)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:300]
        return {"label": label, "ok": False, "detail": f"HTTP {exc.code}: {body}"}
    except Exception as exc:  # network, DNS, timeout
        return {"label": label, "ok": False, "detail": f"{type(exc).__name__}: {exc}"}

    if "error" in data and not data.get("choices"):
        return {"label": label, "ok": False, "detail": f"200 with error: {json.dumps(data['error'])[:300]}"}
    choices = data.get("choices") or []
    if not choices:
        return {"label": label, "ok": False, "detail": f"no choices: {json.dumps(data)[:300]}"}
    content = (choices[0].get("message") or {}).get("content")
    usage = data.get("usage") or {}
    finish = choices[0].get("finish_reason")
    return {
        "label": label,
        # empty content is a failure: a reasoning model can spend the whole
        # token budget on reasoning and return nothing (finish_reason="length")
        "ok": bool(content and content.strip()),
        "finish": finish,
        "model_string": data.get("model"),
        "content": (content or "")[:40].replace("\n", " "),
        "tokens": f"{usage.get('prompt_tokens', '?')}in/{usage.get('completion_tokens', '?')}out",
        "cost": usage.get("cost"),
        "gen_id": data.get("id"),
        "detail": "" if (content and content.strip())
        else f"empty content (finish_reason={finish}) — token budget consumed by reasoning",
    }


OR_URL = "https://openrouter.ai/api/v1/chat/completions"
MSG = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": PROMPT}]
PIN = dict(lc.OpenRouterClient.PROVIDER_PIN)  # the same pin the live client sends

CHECKS = [
    # OpenRouter: Sonnet 5 takes no temperature; Haiku 4.5 does.
    ("OpenRouter / Sonnet 5 (generator A)", OR_URL, "OPENROUTER_API_KEY",
     {"model": "anthropic/claude-sonnet-5", "messages": MSG, "max_tokens": 16, "provider": PIN}),
    ("OpenRouter / Haiku 4.5 (primary judge)", OR_URL, "OPENROUTER_API_KEY",
     {"model": "anthropic/claude-haiku-4.5", "messages": MSG, "max_tokens": 16,
      "temperature": 1.0, "provider": PIN}),
    # DeepSeek direct: current model name is deepseek-flash (V4.1).
    ("DeepSeek direct / deepseek-flash (generator B)",
     "https://api.deepseek.com/v1/chat/completions", "DEEPSEEK_API_KEY",
     {"model": "deepseek-flash", "messages": MSG, "max_tokens": 64,
      "thinking": {"type": "disabled"}}),
    # OpenAI direct: Luna rejects temperature and wants max_completion_tokens.
    ("OpenAI direct / gpt-5.6-luna (robustness judge)",
     "https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY",
     {"model": "gpt-5.6-luna", "messages": MSG, "max_completion_tokens": 2048,
      "reasoning_effort": "low"}),
]

# The shape the current client code actually sends to Luna, to confirm the
# reviewed defect rather than assume it.
LUNA_AS_CODED = (
    "Regression guard: the OLD request shape (must still fail)",
    "https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY",
    {"model": "gpt-5.6-luna", "messages": MSG, "max_tokens": 1024, "temperature": 1.0},
)


def main() -> int:
    results = [probe(*c) for c in CHECKS]
    print()
    for r in results:
        mark = "OK  " if r["ok"] else "FAIL"
        print(f"[{mark}] {r['label']}")
        if r["ok"]:
            print(f"        returned model: {r.get('model_string')}")
            print(f"        reply: {r.get('content')!r}  tokens: {r.get('tokens')}"
                  + f"  finish: {r.get('finish')}"
                  + (f"  cost: ${r['cost']}" if r.get("cost") is not None else ""))
            if r.get("gen_id"):
                print(f"        generation id: {r['gen_id']}")
        else:
            print(f"        {r['detail']}")
    print()
    probe_r = probe(*LUNA_AS_CODED)
    print(f"[{'OK  ' if probe_r['ok'] else 'FAIL'}] {probe_r['label']}")
    print(f"        {probe_r['detail'] or 'SUCCEEDED — the old shape no longer fails; re-check the fix'}")
    print()
    failed = [r["label"] for r in results if not r["ok"]]
    if failed:
        print(f"{len(failed)} of {len(results)} providers FAILED: {failed}")
        return 1
    print(f"All {len(results)} providers reachable with the corrected request shapes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
