"""Usage logger for the claude-free translator (LiteLLM).

Writes one JSON line per model attempt to ~/.claude-free/usage.log:
time, model asked for (group), provider, real model, tokens, ok/failed, short error.
No keys and no message contents are recorded.
"""
import datetime as dt
import json
import os
import re
import time
from zoneinfo import ZoneInfo

from litellm.integrations.custom_logger import CustomLogger

LOG_PATH = os.path.expanduser("~/.claude-free/usage.log")
MAX_BYTES = 5 * 1024 * 1024  # rotate at 5 MB (keeps one old file)


def _cached(slo, response_obj):
    """Prompt tokens the provider served from its cache (0 if it doesn't report caching)."""
    try:
        u = getattr(response_obj, "usage", None) or ((slo.get("metadata") or {}).get("usage_object") or {})
        get = (lambda o, k: o.get(k) if isinstance(o, dict) else getattr(o, k, None))
        d = get(u, "prompt_tokens_details")
        return int((d and get(d, "cached_tokens")) or get(u, "cache_read_input_tokens") or 0)
    except Exception:
        return 0


def _write(kwargs, ok, response_obj=None):
    try:
        slo = kwargs.get("standard_logging_object") or {}
        err = ""
        if not ok:
            info = slo.get("error_information") or {}
            code = info.get("error_code") or ""
            err = f"{code} {info.get('error_class') or ''}".strip()[:60]
            msg = str(slo.get("error_str") or info.get("error_message") or "")
            if "CachedContent" in msg or "cachedContents" in msg:
                err = "cache-not-allowed (free tier)"
            elif any(x in msg for x in ("PerDay", "per-day", "per day", "1113", "daily_limit", "daily limit", "neurons")):
                err = err + " daily-limit"
                _mark_used_up(slo.get("custom_llm_provider") or "", slo.get("model_group") or "")
        line = {
            "t": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "group": slo.get("model_group") or "",
            "provider": PROVIDER.get(slo.get("model_group") or "", "") if slo.get("custom_llm_provider") == "hosted_vllm" else (slo.get("custom_llm_provider") or ""),
            "model": slo.get("model") or kwargs.get("model") or "",
            "in": slo.get("prompt_tokens") or 0,
            "out": slo.get("completion_tokens") or 0,
            "cached": _cached(slo, response_obj) if ok else 0,
            "ok": ok,
            "err": err,
        }
        try:
            if "You are a security monitor" in str(kwargs.get("input") or "")[:20000]:
                line["kind"] = "check"      # auto mode's safety check (see _is_safety_check)
        except Exception:
            pass
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > MAX_BYTES:
            os.replace(LOG_PATH, LOG_PATH + ".1")
        fd = os.open(LOG_PATH, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as f:
            f.write(json.dumps(line) + "\n")
    except Exception:
        pass  # logging must never break a request


# ---------------- automatic model choice ("auto" / "auto-fast") ----------------
# Order = best first. A model whose provider said "daily limit reached" is skipped
# until that provider's reset; a busy model is skipped by LiteLLM's 60 s cooldown and the
# fallbacks in config.yaml. Edit these lists to change the preference.
ORDER = {
    "main":   ["munito-deepseek", "munito-glm", "gemini-lite", "glm-flash", "munito-deepseek-v4",
               "nemotron-ultra", "cf-oss-120b", "openrouter-free", "nemotron-fast"],
    "vision": ["vision-gemini", "munito-qwen", "gemma", "openrouter-free"],    # request contains an image
    "long":   ["gemini-lite", "munito-deepseek", "munito-glm", "glm-flash"],   # very long conversation
    # Claude Code background jobs (titles, summaries). Groq last: it rejects some of these requests (400).
    "fast":   ["munito-glm", "glm-flash-quick", "gemini-lite", "groq-oss-20b"],
    # auto mode's safety check before a command runs: a big prompt but a yes/no answer, so a capable
    # mid-tier model (not Groq: its free tier takes only small requests). Keeps the main model's quota.
    "check":  ["munito-glm", "gemini-lite", "munito-deepseek-v4", "glm-flash", "munito-deepseek", "cf-oss-120b"],
    # sub-agents (e.g. the explorer): good mid-tier models, so the main model's quota lasts longer
    "agent":  ["munito-glm", "munito-deepseek-v4", "gemini-lite", "glm-flash", "munito-deepseek",
               "nemotron-ultra", "cf-oss-120b", "openrouter-free"],
}
PROVIDER = {"gemini-lite": "gemini", "vision-gemini": "gemini", "gemma": "gemini", "gemini-flash": "gemini",
            "glm-flash": "zai", "glm-flash-quick": "zai", "glm-flash-old": "zai",
            "nemotron-ultra": "openrouter", "nemotron-fast": "openrouter", "openrouter-free": "openrouter",
            "groq-oss-20b": "groq", "groq-oss-120b": "groq",
            "munito-deepseek": "munito", "munito-deepseek-v4": "munito", "munito-glm": "munito", "munito-qwen": "munito",
            "cf-oss-120b": "cloudflare", "cf-glm-flash": "cloudflare"}
ACCOUNT_WIDE = {"openrouter", "cloudflare"}   # one daily limit for the whole account
USED_UP_FILE = os.path.expanduser("~/.claude-free/used-up.json")
LONG_CHARS = 120_000 * 4      # about 120K tokens


def _next_reset(provider):
    now = dt.datetime.now(dt.timezone.utc)
    if provider == "gemini":      # midnight Pacific
        pt = now.astimezone(ZoneInfo("America/Los_Angeles"))
        return (pt + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    if provider in ("openrouter", "munito", "cloudflare"):  # midnight UTC
        return (now + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    return time.time() + 3600     # others (Z.ai, Groq): look again in 1 hour


def _load_used_up():
    try:
        d = json.load(open(USED_UP_FILE))
        return {k: v for k, v in d.items() if v > time.time()}
    except Exception:
        return {}


def _mark_used_up(provider, group):
    """provider for account-wide limits (Gemini per model, OpenRouter whole account)."""
    try:
        d = _load_used_up()
        provider = PROVIDER.get(group, provider)
        key = provider if provider in ACCOUNT_WIDE else (group or provider)
        d[key] = _next_reset(provider)
        fd = os.open(USED_UP_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(d, f)
    except Exception:
        pass


def _available(name, used_up):
    base = name.replace("-quick", "")
    return name not in used_up and base not in used_up and PROVIDER.get(name) not in used_up


def _has_image(messages):
    for m in messages or []:
        c = m.get("content") if isinstance(m, dict) else None
        if isinstance(c, list):
            for part in c:
                if isinstance(part, dict):
                    if part.get("type") in ("image", "image_url"):
                        return True
                    if part.get("type") == "tool_result" and _has_image([{"content": part.get("content")}]):
                        return True
    return False


def _is_safety_check(data):
    """Claude Code's auto-mode classifier: no tools and a system prompt starting 'You are a security monitor'."""
    if data.get("tools"):
        return False
    sysp = data.get("system")
    text = sysp if isinstance(sysp, str) else " ".join(p.get("text", "") for p in sysp or [] if isinstance(p, dict))
    return "You are a security monitor" in text[:3000]


def _kind(data):
    kind = {"auto-fast": "fast", "auto-agent": "agent"}.get(data.get("model"), "main")
    if kind == "main" and _is_safety_check(data):
        return "check"
    if _has_image(data.get("messages")):
        return "vision"
    if kind in ("main", "agent") and len(json.dumps(data.get("messages", ""))) + len(json.dumps(data.get("system", ""))) > LONG_CHARS:
        return "long"
    return kind


def _choose(data, kind=None):
    kind = kind or _kind(data)
    used_up = _load_used_up()
    for name in ORDER[kind]:
        if _available(name, used_up):
            return name
    return ORDER[kind][0]   # everything used up: try the first one anyway (it will say so)


# ---------------- token saving ----------------
# Claude Code re-sends the WHOLE conversation on every step. Old file contents,
# command output and images are the bulk of it, and the model has already seen
# and used them. So in older messages (all but the last KEEP_RECENT) we:
#   - replace images with a short note (the model already described them)
#   - shorten long tool outputs to their start and end
# The model can always read the file / run the command again if it needs it.
KEEP_RECENT = 6
OLD_OUTPUT_MAX = 4000      # characters kept from an old tool output (about 1,000 tokens)


def _shorten(text):
    if len(text) <= OLD_OUTPUT_MAX:
        return text
    head, tail = text[:OLD_OUTPUT_MAX - 800], text[-600:]
    cut = len(text) - len(head) - len(tail)
    return f"{head}\n[... {cut:,} characters of this old output hidden to save tokens; read/run again if needed ...]\n{tail}"


def _trim_block(block):
    if not isinstance(block, dict):
        return block
    t = block.get("type")
    if t in ("image", "image_url", "document"):
        return {"type": "text", "text": "[image/document shown earlier in the conversation; removed to save tokens]"}
    if t == "text" and isinstance(block.get("text"), str):
        block["text"] = _shorten(block["text"])
    if t == "tool_result":
        c = block.get("content")
        if isinstance(c, str):
            block["content"] = _shorten(c)
        elif isinstance(c, list):
            block["content"] = [_trim_block(x) for x in c]
    return block


def _trim_history(messages):
    if not isinstance(messages, list) or len(messages) <= KEEP_RECENT:
        return
    for m in messages[:-KEEP_RECENT]:
        if isinstance(m, dict) and isinstance(m.get("content"), list):
            m["content"] = [_trim_block(b) for b in m["content"]]
        elif isinstance(m, dict) and m.get("role") != "user" and isinstance(m.get("content"), str):
            m["content"] = _shorten(m["content"])


def _strip_cache_control(obj):
    """Remove Anthropic 'cache_control' marks everywhere in the request.
    LiteLLM turns them into Google context caching, which the Gemini free tier
    doesn't include (error: TotalCachedContentStorageTokensPerModelFreeTier, limit=0).
    Free providers don't bill tokens, so caching saves nothing here anyway."""
    if isinstance(obj, dict):
        obj.pop("cache_control", None)
        for v in obj.values():
            _strip_cache_control(v)
    elif isinstance(obj, list):
        for v in obj:
            _strip_cache_control(v)


# ---------------- privacy ----------------
# Claude Code adds your account e-mail to its background context. Free providers don't
# need it, so it is removed before a request leaves this computer.
_EMAIL_SECTION = re.compile(r"# userEmail\n.*?(?=\n# |\n</system-reminder>|\Z)", re.S)


def _strip_private(messages):
    for m in messages or []:
        c = m.get("content") if isinstance(m, dict) else None
        if isinstance(c, str) and "# userEmail" in c:
            m["content"] = _EMAIL_SECTION.sub("", c)
        elif isinstance(c, list):
            for part in c:
                if isinstance(part, dict) and isinstance(part.get("text"), str) and "# userEmail" in part["text"]:
                    part["text"] = _EMAIL_SECTION.sub("", part["text"])


class UsageLogger(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        try:
            for k in ("system", "messages", "tools"):
                if k in data:
                    _strip_cache_control(data[k])
            _strip_private(data.get("messages"))
            if data.get("model") in ("auto", "auto-fast", "auto-agent"):
                _trim_history(data.get("messages"))
                data["model"] = _choose(data)
            if str(data.get("model", "")).startswith("local-"):
                # Offline models on this CPU: hidden thinking takes minutes, so switch it off.
                data["thinking"] = {"type": "disabled"}
                data.pop("output_config", None)
        except Exception:
            pass
        return data

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, True, response_obj)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, False)


usage_logger_instance = UsageLogger()
