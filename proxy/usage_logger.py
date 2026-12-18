"""Usage logger for the claude-free translator (LiteLLM).

Writes one JSON line per model attempt to ~/.claude-free/usage.log:
time, model asked for (group), provider, real model, tokens, ok/failed, short error.
No keys and no message contents are recorded.
"""
import asyncio
import base64
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from zoneinfo import ZoneInfo

try:
    from litellm.integrations.custom_logger import CustomLogger
except ImportError:          # the unit tests (tests/) run without LiteLLM
    class CustomLogger:      # noqa: D101
        pass

# CLAUDE_FREE_DIR: the folder for keys and records. TokenQuest uses ~/.claude-free. A second translator that
# shares this program (TokenQuest: Codex Edition, port 4001) sets its own folder, so the two never mix quotas.
STATE_DIR = os.environ.get("CLAUDE_FREE_DIR") or os.path.expanduser("~/.claude-free")
LOG_PATH = os.path.join(STATE_DIR, "usage.log")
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


# What a provider's "limit reached" message looks like. Z.ai's code 1113 only counts when quoted as a code
# ("1113" / '1113'), so a size such as "211130 tokens" in another error is never read as a daily limit.
_DAILY_SIGNS = re.compile(r"PerDay|per-day|per day|daily_limit|daily limit|neurons|[\"']1113[\"']")
_HOURLY_SIGNS = re.compile(r"Rate limit exceeded for free models")   # Kilo: 200 free requests/hour per internet address


def _error_text(code, cls, msg, provider, group):
    """The short error kept in usage.log ("503 ServiceUnavailableError daily-limit"); notes a used-up provider."""
    err = f"{code} {cls or ''}".strip()[:60]
    msg = str(msg or "")
    if "CachedContent" in msg or "cachedContents" in msg:
        return "cache-not-allowed (free tier)"
    if _DAILY_SIGNS.search(msg):
        _mark_used_up(provider or "", group or "")
        return err + " daily-limit"
    if _HOURLY_SIGNS.search(msg):
        _mark_used_up(provider or "", group or "")
        return err + " hourly-limit"
    return err


def _append_log(line):
    if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > MAX_BYTES:
        os.replace(LOG_PATH, LOG_PATH + ".1")
    fd = os.open(LOG_PATH, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(fd, "a") as f:
        f.write(json.dumps(line) + "\n")


def _write(kwargs, ok, response_obj=None, secs=None):
    try:
        slo = kwargs.get("standard_logging_object") or {}
        call_id = kwargs.get("litellm_call_id") or slo.get("id") or ""
        group = slo.get("model_group") or ""
        err = ""
        if not ok:
            info = slo.get("error_information") or {}
            err = _error_text(info.get("error_code") or "", info.get("error_class"),
                              slo.get("error_str") or info.get("error_message"), slo.get("custom_llm_provider"), group)
            if not _first_report(call_id, group):
                return                     # this attempt was already logged from the fallback walk
        if not ok:
            _mark_busy(group, err)
        else:
            _mark_ok(group)
        _remember_good(call_id, group, ok)
        _learn_request(_JOB_BY_CALL.get(call_id), group, ok, err, secs, slo.get("completion_tokens") or 0)
        line = {
            "t": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "group": group,
            "provider": PROVIDER.get(group, "") if slo.get("custom_llm_provider") == "hosted_vllm" else (slo.get("custom_llm_provider") or ""),
            "model": slo.get("model") or kwargs.get("model") or "",
            "in": slo.get("prompt_tokens") or 0,
            "out": slo.get("completion_tokens") or 0,
            "cached": _cached(slo, response_obj) if ok else 0,
            "ok": ok,
            "err": err,
        }
        try:
            job = _JOB_BY_CALL.get(call_id)
            if job and job != "main":
                line["kind"] = job          # which job the translator chose this model for
            elif "You are a security monitor" in str(kwargs.get("input") or "")[:20000]:
                line["kind"] = "check"      # auto mode's safety check (see _is_safety_check)
        except Exception:
            pass
        if ok:
            _HOPS.pop(call_id, None)        # the request is answered: nothing left to track
        _append_log(line)
    except Exception:
        pass  # logging must never break a request


# ---------------- every fallback attempt is counted ----------------
# LiteLLM tells the logger only about the FIRST failed model of a request. When the next ones fail too, nobody
# heard of it: they were not skipped as busy, not learned from, and missing from usage.log. Before each attempt
# LiteLLM lists the attempts that failed so far (litellm_metadata.previous_models), so they are recorded there;
# models still unaccounted for when the whole request fails are recorded at the end.
_HOPS = {}          # request id -> {"tried": [groups in order], "logged": {groups already recorded}}
_EXC_CODE = {"ServiceUnavailableError": 503, "RateLimitError": 429, "Timeout": 408, "APIConnectionError": 500,
             "InternalServerError": 500, "BadGatewayError": 502, "APIError": 500, "BadRequestError": 400,
             "ContextWindowExceededError": 400, "ContentPolicyViolationError": 400, "NotFoundError": 404,
             "AuthenticationError": 401, "PermissionDeniedError": 403, "UnprocessableEntityError": 422,
             "RouterRateLimitError": 429}


def _hops(call_id):
    if len(_HOPS) > 500:
        _HOPS.clear()
    return _HOPS.setdefault(call_id, {"tried": [], "logged": set()})


def _first_report(call_id, group):
    """True the first time a failed attempt of this request on this model is reported (no double lines)."""
    if not call_id or not group:
        return True
    st = _hops(call_id)
    if group in st["logged"]:
        return False
    st["logged"].add(group)
    return True


def _hop_failed(call_id, group, exc_type, exc_text, model=""):
    """A fallback attempt failed and LiteLLM did not report it: record it like any other failure."""
    if not group or not _first_report(call_id, group):
        return
    code = _EXC_CODE.get(exc_type or "", "")
    if not code:
        m = re.search(r"\b([45]\d\d)\b", str(exc_text or "")[:300])
        code = m.group(1) if m else 500
    err = _error_text(code, exc_type or "FallbackFailed", exc_text, PROVIDER.get(group, ""), group)
    _mark_busy(group, err)
    _remember_good(call_id, group, False)
    _learn_request(_JOB_BY_CALL.get(call_id), group, False, err, None, 0)
    line = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "group": group, "provider": PROVIDER.get(group, ""),
            "model": model or group, "in": 0, "out": 0, "cached": 0, "ok": False, "err": err}
    job = _JOB_BY_CALL.get(call_id)
    if job and job != "main":
        line["kind"] = job
    try:
        _append_log(line)
    except Exception:
        pass


def _note_attempt(kwargs):
    """Called by LiteLLM before every attempt (first model and each fallback)."""
    md = kwargs.get("litellm_metadata") or kwargs.get("metadata") or {}
    call_id = kwargs.get("litellm_call_id") or ""
    if not call_id or not isinstance(md, dict):
        return
    st = _hops(call_id)
    group = md.get("model_group")
    if group and group not in st["tried"]:
        st["tried"].append(group)
    for prev in md.get("previous_models") or []:
        if isinstance(prev, dict):
            _hop_failed(call_id, prev.get("model_group"), prev.get("exception_type"),
                        prev.get("exception_string"), prev.get("model") or "")


def _request_failed(call_id, exc=None):
    """Every model of the request failed: the ones LiteLLM never reported count as failed too (the last one
    with the error the request ended with)."""
    st = _HOPS.get(call_id) if call_id else None
    tried = list((st or {}).get("tried", []))
    for i, group in enumerate(tried):
        if group not in st["logged"]:
            last = exc is not None and i == len(tried) - 1
            _hop_failed(call_id, group, type(exc).__name__ if last else "FallbackFailed", str(exc)[:500] if last else "")
    _HOPS.pop(call_id, None)


# ---------------- automatic model choice: the suitable AI for each job ----------------
# Every free model has a strengths profile (estimates, 1-5; edit them if you learn better). For each
# request the translator works out the JOB, scores every model that can do it, and takes the best one
# that isn't used up or busy. A model whose provider said "daily limit reached" is skipped until that
# provider's reset; a failing one is skipped for 1-15 minutes (see _mark_busy).
#   code   how well it writes and fixes code        see    reads pictures (0 = can't)
#   speed  how fast it answers                      prose  how well it writes documents
#   supply how much free quota it has (3 plenty, 2 some, 1 scarce)
#   ctx    how much it can read at once, thousands of tokens
#   limit  what its free quota counts: "tokens" (Munito: best for tiny jobs) or "requests" (Gemini, Nova,
#          Kilo, OpenRouter: best for jobs that send a lot and get a short answer, like safety checks)
#   jobs   jobs it may do at all (Groq only takes small requests; Kilo's mix and OpenRouter's are last resorts)
STRENGTHS = {
    "munito-deepseek":    dict(code=5, see=0, speed=4, prose=4, supply=3, ctx=256,  limit="tokens", jobs="main fix long write plan"),
    "munito-glm":         dict(code=4, see=0, speed=4, prose=4, supply=3, ctx=200,  limit="tokens", jobs="main fix long write fast check agent explore plan"),
    "munito-deepseek-v4": dict(code=4, see=0, speed=4, prose=4, supply=3, ctx=256,  limit="tokens", jobs="main fix long write check agent explore plan"),
    "munito-qwen":        dict(code=3, see=4, speed=3, prose=3, supply=3, ctx=128,  limit="tokens", jobs="vision"),
    "gemini-lite":        dict(code=3, see=0, speed=5, prose=4, supply=3, ctx=1000, limit="requests", jobs="main fix long write fast check agent explore plan"),
    "vision-gemini":      dict(code=3, see=5, speed=5, prose=4, supply=3, ctx=1000, limit="requests", jobs="vision"),
    "gemma":              dict(code=2, see=3, speed=3, prose=3, supply=2, ctx=128,  limit="requests", jobs="vision"),
    "glm-flash":          dict(code=3, see=0, speed=3, prose=3, supply=2, ctx=200,  limit="none", jobs="main fix long write check agent explore plan"),
    "glm-flash-quick":    dict(code=2, see=0, speed=4, prose=3, supply=2, ctx=200,  limit="none", jobs="fast"),
    "nova-lite":          dict(code=3, see=0, speed=5, prose=3, supply=2, ctx=1000, limit="requests", jobs="main fix long write fast check agent explore plan"),
    "nova-pro":           dict(code=2, see=4, speed=3, prose=3, supply=1, ctx=300,  limit="requests", jobs="vision"),
    "nemotron-ultra":     dict(code=5, see=0, speed=2, prose=4, supply=1, ctx=1000, limit="requests", jobs="main fix agent plan"),
    "kilo-nemotron":      dict(code=5, see=0, speed=2, prose=4, supply=2, ctx=1000, limit="requests", jobs="main fix agent plan"),
    "kilo-muse":          dict(code=3, see=3, speed=4, prose=3, supply=2, ctx=1000, limit="requests", jobs="main long vision check agent explore plan"),
    "cf-oss-120b":        dict(code=3, see=0, speed=3, prose=3, supply=1, ctx=128,  limit="tokens", jobs="main check agent plan"),
    "nemotron-fast":      dict(code=2, see=0, speed=5, prose=2, supply=1, ctx=1000, limit="requests", jobs="main"),
    "groq-oss-20b":       dict(code=2, see=0, speed=5, prose=2, supply=1, ctx=8,    limit="requests", jobs="fast"),
    "openrouter-free":    dict(code=1, see=0, speed=3, prose=2, supply=1, ctx=200,  limit="requests", jobs="main agent"),   # a random free model: may not see
    "kilo-auto":          dict(code=1, see=0, speed=2, prose=2, supply=2, ctx=256,  limit="requests", jobs="main"),
}
# How each job weighs the strengths. "spare_best" keeps the top coders (code 5) for the main work.
JOBS = {
    "main":    dict(code=3, speed=2, supply=2),           # a normal coding step: good coder with plenty of quota
    "fix":     dict(code=4, speed=1),                     # the step after a failed command/test: strongest coder
    "vision":  dict(see=4, speed=1, supply=1),            # the request contains a picture
    "long":    dict(code=2, supply=2, speed=1),           # very long conversation (only models that can hold it)
    "write":   dict(prose=3, speed=1, supply=1),          # a document with no tools (claude-write, summaries)
    "fast":    dict(speed=3, supply=2, code=1, tokens=2),           # Claude Code's small background jobs (titles)
    "check":   dict(speed=2, supply=2, code=1, spare_best=5, requests=2),   # auto mode's safety check: yes/no answer
    "agent":   dict(code=2, supply=2, speed=1, spare_best=3),   # sub-agents
    "plan":    dict(code=4, prose=1, supply=1, speed=1),   # the architect sub-agent: strongest coder, one request
    "explore": dict(speed=2, supply=2, code=1, spare_best=5, requests=2),   # the explorer sub-agent: reads a lot, fast
}


def _ranked(job, tokens=0):
    """Models that can do this job, best first (fixed strengths + what was learned on this computer)."""
    w = JOBS[job]
    out = []
    for i, (name, s) in enumerate(STRENGTHS.items()):
        if job not in s["jobs"].split() or (tokens and s["ctx"] * 1000 < tokens * 1.2):
            continue
        score = sum(s.get(k, 0) * v for k, v in w.items() if k in ("code", "see", "speed", "prose", "supply"))
        score += _learned_bonus(job, name)
        score += w.get(s["limit"], 0)      # quota that counts requests or tokens, whichever suits the job
        if s["code"] >= 5:
            score -= w.get("spare_best", 0)
        out.append((-score, i, name))     # ties: the order in STRENGTHS
    return [n for _, _, n in sorted(out)]


PROVIDER = {"gemini-lite": "gemini", "vision-gemini": "gemini", "gemma": "gemini", "gemini-flash": "gemini",
            "glm-flash": "zai", "glm-flash-quick": "zai", "glm-flash-old": "zai",
            "nemotron-ultra": "openrouter", "nemotron-fast": "openrouter", "openrouter-free": "openrouter",
            "groq-oss-20b": "groq", "groq-oss-120b": "groq",
            "munito-deepseek": "munito", "munito-deepseek-v4": "munito", "munito-glm": "munito", "munito-qwen": "munito",
            "cf-oss-120b": "cloudflare", "cf-glm-flash": "cloudflare",
            "kilo-nemotron": "kilo", "kilo-muse": "kilo", "kilo-auto": "kilo",
            "nova-lite": "nova", "nova-pro": "nova"}
ACCOUNT_WIDE = {"openrouter", "cloudflare", "kilo"}   # one limit for the whole account (Kilo: per internet address)
USED_UP_FILE = os.path.join(STATE_DIR, "used-up.json")


def _next_reset(provider):
    now = dt.datetime.now(dt.timezone.utc)
    if provider == "gemini":      # midnight Pacific
        pt = now.astimezone(ZoneInfo("America/Los_Angeles"))
        return (pt + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    if provider in ("openrouter", "munito", "cloudflare"):  # midnight UTC
        return (now + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    return time.time() + 3600     # others (Z.ai, Groq, Kilo's hourly limit): look again in 1 hour


def _load_used_up():
    try:
        with open(USED_UP_FILE) as f:
            d = json.load(f)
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


# A model that fails (busy, overloaded, server error, timeout) is skipped by "auto" for a while: 1 minute after
# the first failure, then 2, 4, 8, up to 15 minutes while it keeps failing. Its first success resets this.
# Staying on the stand-in model also keeps that model's prompt cache warm.
BUSY_FIRST, BUSY_MAX = 60, 15 * 60
_busy_until = {}            # model group -> time it may be tried again
_strikes = {}               # model group -> failures in a row
_FAIL_SIGNS = ("500", "502", "503", "504", "529", "408", "429", "Timeout", "ServiceUnavailable", "Overloaded", "InternalServerError")


# When a whole PROVIDER is down (server errors from 2 of its models within 2 minutes), all its models are
# skipped for a while too (OmniRoute's "circuit breaker"), instead of trying them one after another. For
# account-wide limits (OpenRouter, Cloudflare, Kilo) one "too many requests" already means every model there.
PROVIDER_WINDOW = 120
_provider_fails = {}        # provider -> [(time, group)]
_provider_busy = {}         # provider -> time it may be tried again
_provider_strikes = {}


def _bench_provider(prov):
    _provider_strikes[prov] = _provider_strikes.get(prov, 0) + 1
    _provider_busy[prov] = time.time() + min(BUSY_MAX, BUSY_FIRST * 2 ** (_provider_strikes[prov] - 1))
    _provider_fails.pop(prov, None)


def _mark_busy(group, err):
    if not group or "daily-limit" in err or "hourly-limit" in err or "RouterRateLimitError" in err:   # the router's own cooldown is not a new failure
        return
    if any(x in err for x in _FAIL_SIGNS):
        _strikes[group] = _strikes.get(group, 0) + 1
        _busy_until[group] = time.time() + min(BUSY_MAX, BUSY_FIRST * 2 ** (_strikes[group] - 1))
        prov = PROVIDER.get(group)
        if not prov:
            return
        if "429" in err:
            if prov in ACCOUNT_WIDE:
                _bench_provider(prov)
            return                  # elsewhere a rate limit is per model (Gemini, Munito): the other models are fine
        now = time.time()
        recent = [(t, g) for t, g in _provider_fails.get(prov, []) if now - t < PROVIDER_WINDOW] + [(now, group)]
        _provider_fails[prov] = recent
        if len({g for _, g in recent}) >= 2:
            _bench_provider(prov)


def _mark_ok(group):
    _strikes.pop(group, None)
    _busy_until.pop(group, None)
    prov = PROVIDER.get(group)
    if prov:
        _provider_strikes.pop(prov, None)
        _provider_busy.pop(prov, None)
        _provider_fails.pop(prov, None)


# providers you have no key for are never chosen (Kilo's free models work without one)
_KEY_ENV = {"munito": "MUNITO_API_KEY", "gemini": "GEMINI_API_KEY", "zai": "ZAI_API_KEY", "openrouter": "OPENROUTER_API_KEY",
            "groq": "GROQ_API_KEY", "cloudflare": "CLOUDFLARE_API_KEY", "nova": "NOVA_API_KEY"}
_NO_KEY = {p for p, env in _KEY_ENV.items() if not os.environ.get(env, "").strip()}
if not os.environ.get("CF_AI_BASE", "").rstrip("/").split("/accounts/")[-1].split("/")[0]:
    _NO_KEY.add("cloudflare")


def _available(name, used_up):
    base = name.replace("-quick", "")
    if PROVIDER.get(name) in _NO_KEY:
        return False
    if _busy_until.get(name, 0) > time.time() or _provider_busy.get(PROVIDER.get(name), 0) > time.time():
        return False
    return name not in used_up and base not in used_up and PROVIDER.get(name) not in used_up


def _has_image(messages):
    for m in messages or []:
        c = m.get("content") if isinstance(m, dict) else None
        if isinstance(c, list):
            for part in c:
                if isinstance(part, dict):
                    if part.get("type") in ("image", "image_url", "document"):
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


_FAIL_TEXT = re.compile(r"Traceback \(most recent call last\)|^\S*(Error|Exception)\b.*:|\bFAILED\b|\b[1-9]\d* (failed|errors?)\b|\btests? failed\b"
                        r"|command not found|No such file or directory|exit code [1-9]|Exit code [1-9]|error(\[E\d+\])?:", re.M)


def _text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and isinstance(p.get("text"), str))
    return ""


def _last_step_failed(messages):
    """True when the newest message gives back a failed tool run (error flag, or error text in the output)."""
    last = (messages or [None])[-1]
    if not isinstance(last, dict) or last.get("role") != "user" or not isinstance(last.get("content"), list):
        return False
    for part in last["content"]:
        if isinstance(part, dict) and part.get("type") == "tool_result":
            if part.get("is_error"):
                return True
            if _FAIL_TEXT.search(_text_of(part.get("content"))[-4000:]):
                return True
    return False


def _system_text(data):
    sysp = data.get("system")
    return sysp if isinstance(sysp, str) else " ".join(p.get("text", "") for p in sysp or [] if isinstance(p, dict))


# ---------------- how big a request is ----------------
# Pictures and PDFs travel as base64 text: a 1 MB screenshot is 1.3 million characters but costs a vision model
# about 1,600 tokens, so media is counted by kind, not by length. Text in other scripts (Bengali, Hindi, Chinese...)
# needs more tokens per character than English, and JSON would hide it behind \uXXXX escapes, so it is measured
# from the real characters.
IMAGE_TOKENS = 1600
LONG_TOKENS = 120_000         # "long": only models that can hold a very long conversation


def _media_chars(obj):
    """(base64 characters in pictures/PDFs, picture tokens) anywhere in a request part."""
    chars = toks = 0
    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            src = o.get("source")
            if o.get("type") in ("image", "document") and isinstance(src, dict) and isinstance(src.get("data"), str):
                n = len(src["data"])
                chars += n
                toks += IMAGE_TOKENS if o["type"] == "image" else n // 33    # PDFs: ~1,500-3,000 tokens a page
                continue
            if o.get("type") == "image_url":
                url = (o.get("image_url") or {}).get("url", "") if isinstance(o.get("image_url"), dict) else str(o.get("image_url") or "")
                chars += len(url)
                toks += IMAGE_TOKENS
                continue
            stack.extend(o.values())
        elif isinstance(o, list):
            stack.extend(o)
    return chars, toks


def _estimate_tokens(data):
    """About how many tokens the request sends (messages, system prompt and tool list)."""
    total = 0
    for key in ("messages", "system", "tools"):
        part = data.get(key)
        if not part:
            continue
        text = json.dumps(part, ensure_ascii=False)
        media, media_toks = _media_chars(part)
        n = max(0, len(text) - media)
        extra = len(text.encode("utf-8", "replace")) - len(text)      # extra bytes of non-English letters
        other = min(n, int(extra / 1.5))                                # ~ how many such letters
        total += (n - other) // 4 + int(other / 1.5) + media_toks
    return total


def _job(data, tokens=None):
    """What this request is for: main, fix, vision, long, write, fast, check, agent or explore."""
    asked = data.get("model")
    if asked == "auto-fast":
        return "fast"
    if asked == "auto-plan":
        return "plan"
    if asked != "auto-agent" and _is_safety_check(data):
        return "check"
    if _has_image(data.get("messages")):
        return "vision"
    if asked == "auto-agent":
        return "explore" if "You are a fast code explorer" in _system_text(data)[:20000] else "agent"
    if (tokens if tokens is not None else _estimate_tokens(data)) > LONG_TOKENS:
        return "long"
    if not data.get("tools"):
        return "write"
    if _last_step_failed(data.get("messages")):
        return "fix"
    return "main"


_JOB_BY_CALL = {}   # request id -> job, so usage.log can say what each model was picked for
_TASK_BY_CALL = {}  # request id -> task, so a success can make its model the task's "last good" model


def _remember_job(call_id, job, task=None):
    if call_id:
        if len(_JOB_BY_CALL) > 500:
            _JOB_BY_CALL.clear()
            _TASK_BY_CALL.clear()
        _JOB_BY_CALL[call_id] = job
        if task:
            _TASK_BY_CALL[call_id] = task


# ---------------- stay on one model for a task (OmniRoute's "last-known-good" routing) ----------------
# Switching models mid-task throws away the provider's cache (cached input is faster, and on some
# providers counts less) and makes the new model re-read everything. So once a model has answered a step
# of a task, the next steps of that task stay on it while it is free to use and still good enough for
# the job; it is left as soon as it fails, runs out, or a clearly better coder is needed.
STICKY_JOBS = {"main", "fix", "long", "agent", "explore"}
_last_good = {}     # task -> model that answered its last step


def _task_key(data):
    """A task is one conversation: its first user message (sub-agents have their own) plus its job family.
    The WHOLE first message counts: it starts with the same project notes (CLAUDE.md) in every conversation
    of a project, so its first few thousand characters alone could not tell two conversations apart."""
    msgs = data.get("messages") or []
    first = next((m for m in msgs if isinstance(m, dict) and m.get("role") == "user"), None)
    if not first:
        return None
    raw = _text_of(first.get("content")) + "|" + _system_text(data)[:300]
    return hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()[:16]


def _remember_good(call_id, group, ok):
    task = _TASK_BY_CALL.get(call_id or "")
    if not task or not group:
        return
    if ok and _JOB_BY_CALL.get(call_id) in STICKY_JOBS:
        if len(_last_good) > 300:
            _last_good.clear()
            _pending_step.clear()
        _last_good[task] = group
        _pending_step[task] = (_JOB_BY_CALL.get(call_id), group)   # judged when the task's next step arrives
    elif not ok and _last_good.get(task) == group:
        _last_good.pop(task, None)


def _sticky_ok(name, job, names, used_up):
    """The task's last model may stay if it can still do this job and is nearly as good a coder as the best choice."""
    if job not in STICKY_JOBS or name not in names or not _available(name, used_up):
        return False
    best = next((n for n in names if _available(n, used_up)), name)
    return STRENGTHS[name]["code"] >= STRENGTHS[best]["code"] - (0 if job == "fix" else 1)


def _candidates(job, tokens):
    """Models that may do this job, best first. A job with no usable model of its own borrows the normal coding
    models, except pictures: a model that can't see would only fail on them."""
    names = _ranked(job, tokens) or _ranked(job)
    if job not in ("main", "vision"):
        names += [n for n in (_ranked("main", tokens) or _ranked("main")) if n not in names]
    return names or _ranked("main")


def _choose(data, job=None, task=None, tokens=None):
    tokens = _estimate_tokens(data) if tokens is None else tokens
    job = job or _job(data, tokens)
    names = _candidates(job, tokens)
    used_up = _load_used_up()
    last = _last_good.get(task) if task else None
    if last and _sticky_ok(last, job, names, used_up):
        return last
    for name in names:
        if _available(name, used_up):
            return name
    keyed = [n for n in names if PROVIDER.get(n) not in _NO_KEY]
    return (keyed or names)[0]   # everything used up: try the best one anyway (it will say so)


# ---------------- smart fallbacks: the next models to try, chosen for THIS request ----------------
# LiteLLM's fallback lists in config.yaml are fixed. They tried models with no key, models known to be busy or
# used up for the day, text-only models for pictures and 8K-token models for 60K-token requests, one failed
# request after another (the 400/401/404 errors in old usage logs). So every "auto" request now carries its own
# list (LiteLLM uses it instead of config.yaml's): the next best models for the same job that can take this
# request right now, at most MAX_FALLBACKS, and at most two per provider (when a provider is down, all its
# models usually are). The lists in config.yaml stay as the safety net for models asked for by name.
MAX_FALLBACKS = 4


def _fallbacks(job, chosen, tokens, used_up=None):
    used_up = _load_used_up() if used_up is None else used_up
    names = _candidates(job, tokens)
    per_provider = {PROVIDER.get(chosen, chosen): 1}
    out, spare = [], []
    for n in names:
        if n == chosen or PROVIDER.get(n) in _NO_KEY:
            continue
        prov = PROVIDER.get(n, n)
        if not _available(n, used_up) or per_provider.get(prov, 0) >= 2:
            spare.append(n)
            continue
        per_provider[prov] = per_provider.get(prov, 0) + 1
        out.append(n)
    if len(out) < 2:    # hardly anything free right now: "busy" is a guess, so try the best of the rest too
        out += [n for n in spare if n not in used_up and PROVIDER.get(n) not in used_up][:2 - len(out)]
    return out[:MAX_FALLBACKS]


# ---------------- learning: which AI does each job best on THIS computer ----------------
# The strengths above are fixed estimates. On top of them the translator learns from real use and keeps it in
# ~/.claude-free/learned.json (only model names and numbers), so it is still known after a restart:
#   steps   after a model's step, did the command/test it ran work? (judged when the task's next step arrives:
#           a failed tool result counts against the model that asked for it)
#   ok      did the model answer at all, or fail with a server error/timeout? (daily limits don't count)
#   speed   seconds per answer
# Each is a moving average (recent use counts most). The bonus is small next to the fixed scores (at most
# LEARN_MAX points), grows with the number of samples, and fades if a model is not used for a while
# (half-life LEARN_HALF_LIFE days), so a bad day cannot lock a model out for good. Delete the file to start over.
LEARN_FILE = os.path.join(STATE_DIR, "learned.json")
LEARN_MAX = 5.0
LEARN_RATE = 0.08               # weight of the newest sample in the moving averages
LEARN_HALF_LIFE = 7 * 86400
LEARN_SAVE_EVERY = 20           # seconds between saves
STEP_JOBS = {"main", "fix", "agent", "long"}   # jobs whose next step shows whether they went well


_NOT_MODELS_FAULT = re.compile(r"requires approval|Permission to use .* (has been )?denied|doesn't want to (proceed|take this action)"
                               r"|was rejected|interrupted by user|denied by the user", re.I)


def _learn_load():
    try:
        with open(LEARN_FILE) as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get("models"), dict) else {"models": {}}
    except Exception:
        return {"models": {}}


_learned = _learn_load()
_learn_saved = 0.0
_pending_step = {}   # task -> (job, model) of its last answered step, not judged yet


def _learn_save(force=False):
    global _learn_saved
    if not force and time.time() - _learn_saved < LEARN_SAVE_EVERY:
        return
    _learn_saved = time.time()
    try:
        tmp = LEARN_FILE + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(_learned, f, indent=0)
        os.replace(tmp, LEARN_FILE)
    except Exception:
        pass


def _learn_entry(job, model):
    return _learned["models"].setdefault(f"{job}|{model}", {})


def _ema(e, key, value):
    e[key] = value if key not in e else e[key] + LEARN_RATE * (value - e[key])
    e["n_" + key] = e.get("n_" + key, 0) + 1
    e["t"] = int(time.time())


def _learn_request(job, model, ok, err, secs, out_tokens):
    """Every answer (or server failure) of a model chosen by auto."""
    if not job or not model or model not in STRENGTHS:
        return
    if not ok and not any(x in (err or "") for x in _FAIL_SIGNS):
        return                      # e.g. a bad request: not the model's fault
    if not ok and any(x in (err or "") for x in ("daily-limit", "hourly-limit", "RouterRateLimitError")):
        return                      # running out of free quota is handled elsewhere
    e = _learn_entry(job, model)
    _ema(e, "ok", 1.0 if ok else 0.0)
    if ok and secs:
        _ema(e, "secs", secs / (1 + out_tokens / 1000))   # long answers may take longer
    _learn_save()


def _learn_from_last_step(task, messages):
    """The task's next step has arrived: did the command its last model asked for work?"""
    job_model = _pending_step.pop(task, None) if task else None
    last = (messages or [None])[-1]
    if not job_model or not isinstance(last, dict) or last.get("role") != "user" or not isinstance(last.get("content"), list):
        return
    results = [p for p in last["content"] if isinstance(p, dict) and p.get("type") == "tool_result"]
    if not results:
        return                      # a new message from the person, not the result of the model's step
    if any(_NOT_MODELS_FAULT.search(_text_of(p.get("content"))[:600]) for p in results):
        return                      # blocked by a permission prompt or the person: says nothing about the model
    job, model = job_model
    if job not in STEP_JOBS or model not in STRENGTHS:
        return
    _ema(_learn_entry(job, model), "step", 0.0 if _last_step_failed(messages) else 1.0)
    _learn_save()


def _confidence(e, key):
    n = e.get("n_" + key, 0)
    age = max(0.0, time.time() - e.get("t", 0))
    return n / (n + 12.0) * 0.5 ** (age / LEARN_HALF_LIFE)


def _learned_bonus(job, model):
    """Extra score for this model on this job from what was learned here (0 when nothing is known)."""
    try:
        models = _learned["models"]
        e = models.get(f"{job}|{model}")
        if not e:
            return 0.0
        bonus = 0.0
        if "step" in e:             # better or worse than the other models doing this job here
            others = [v["step"] for k, v in models.items() if k.startswith(job + "|") and "step" in v and v.get("n_step", 0) >= 3]
            base = sum(others) / len(others) if len(others) >= 2 else 0.8
            bonus += max(-4.0, min(4.0, (e["step"] - base) * 20)) * _confidence(e, "step")
        if "ok" in e:               # only a penalty: answering is expected
            bonus += max(-7.0, min(0.0, (e["ok"] - 0.95) * 25)) * _confidence(e, "ok")
        if "secs" in e and JOBS[job].get("speed"):
            times = sorted(v["secs"] for k, v in models.items() if k.startswith(job + "|") and "secs" in v and v.get("n_secs", 0) >= 3)
            if len(times) >= 2 and e["secs"] > 0:
                ratio = times[len(times) // 2] / e["secs"]          # >1: faster than the middle model
                bonus += max(-1.0, min(1.0, (ratio - 1) * 2)) * JOBS[job]["speed"] / 2 * _confidence(e, "secs")
        return max(-LEARN_MAX, min(LEARN_MAX, bonus))
    except Exception:
        return 0.0


# ---------------- token saving ----------------
# Claude Code re-sends the WHOLE conversation on every step, and free providers count every token sent
# (also the ones they serve from cache) against the daily limit. Old command output and file contents
# are the bulk of it, and the model has already used them. So:
#   - the last KEEP_RESULTS tool outputs stay whole;
#   - older ones become a one-line note (first line + size): the model can run/read again if needed;
#   - big Write/Edit inputs that belong to those old steps become a short note too;
#   - old images/documents become a note.
# The trim point only moves every TRIM_CHUNK outputs, so for several steps in a row the start of the
# conversation stays byte-for-byte the same and the provider's cache keeps working.
KEEP_RESULTS = 6
TRIM_CHUNK = 8
SMALL_OUTPUT = 400        # outputs shorter than this are kept: a note would save almost nothing
OLD_OUTPUT_MAX = 4000     # last-resort cap for old plain text (e.g. long old answers)


def _shorten(text):
    if len(text) <= OLD_OUTPUT_MAX:
        return text
    head, tail = text[:OLD_OUTPUT_MAX - 800], text[-600:]
    cut = len(text) - len(head) - len(tail)
    return f"{head}\n[... {cut:,} characters of this old output hidden to save tokens; read/run again if needed ...]\n{tail}"


def _result_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(x.get("text", "") for x in content if isinstance(x, dict) and x.get("type") == "text")
    return ""


def _note(text, had_media=False):
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")[:100]
    what = "picture/document and " if had_media else ""
    return (f"[old {what}output removed to save tokens ({len(text):,} characters). It began: {first!r}. "
            f"Run the command or read the file again if you need it.]")


def _trim_history(messages):
    if not isinstance(messages, list):
        return
    results = [(mi, bi) for mi, m in enumerate(messages) if isinstance(m, dict) and isinstance(m.get("content"), list)
               for bi, b in enumerate(m["content"]) if isinstance(b, dict) and b.get("type") == "tool_result"]
    n_trim = max(0, (len(results) - KEEP_RESULTS) // TRIM_CHUNK * TRIM_CHUNK)
    trimmed_ids = set()
    for mi, bi in results[:n_trim]:
        block = messages[mi]["content"][bi]
        c = block.get("content")
        had_media = isinstance(c, list) and any(isinstance(x, dict) and x.get("type") in ("image", "document") for x in c)
        text = _result_text(c)
        if len(text) >= SMALL_OUTPUT or had_media:
            block["content"] = _note(text, had_media)
        trimmed_ids.add(block.get("tool_use_id"))
    if not trimmed_ids:
        return
    for m in messages:
        if not (isinstance(m, dict) and m.get("role") == "assistant" and isinstance(m.get("content"), list)):
            continue
        for b in m["content"]:
            if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") in trimmed_ids:
                inp = b.get("input")
                if isinstance(inp, dict):
                    for k in ("content", "new_string", "old_string"):
                        v = inp.get(k)
                        if isinstance(v, str) and len(v) > 600:
                            inp[k] = v[:200] + f"\n[... {len(v) - 200:,} more characters, already applied to the file ...]"


# ---------------- command-aware output filters ----------------
# Ideas from OmniRoute's "RTK" engine, rtk (github.com/rtk-ai/rtk), token-saver (github.com/ppgranger/token-saver)
# and Tamp (github.com/sliday/tamp). Most of what a coding task sends is command output, and much of it is noise:
# passing tests, download progress, "Requirement already satisfied", colour codes, a line repeated 500 times, the
# same folder name in front of 300 file names, 40 stack frames inside installed libraries. For long outputs that
# noise is dropped or written shorter (with a note saying so). Errors, warnings, failures, summaries and anything
# unknown are kept, and error lines that a filter would have hidden are put back at the end (token-saver's
# "critical-line recovery"). The result only depends on the output itself, so the same conversation stays
# byte-for-byte the same on every step and the provider's cache keeps working.
FILTER_MIN = 1500           # shorter outputs are left alone (secrets are hidden in every output, see _redact)
_ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
_KEEP = re.compile(r"error|fail|warn|exception|traceback|panic|fatal|denied|not found|cannot|can't|unable|missing|"
                   r"conflict|vulnerab|deprecat.*removed|assert|expected|summary|passed|total|\d+ (tests?|passing|failing)", re.I)
_CMD_KINDS = [
    ("test", re.compile(r"\b(pytest|py\.test|unittest|jest|vitest|mocha|go test|cargo test|npm (run )?test|pnpm (run )?test|"
                        r"yarn test|mvn (\S+ )*test|gradlew? (\S+ )*test|flutter test|dotnet test|phpunit|rspec|ctest)\b")),
    ("install", re.compile(r"\b(pip3? install|python3? -m pip install|uv (pip install|sync|add)|poetry (install|add)|"
                           r"npm (i|install|ci|add)|pnpm (i|install|add)|yarn( install| add|$)|bun (i|install|add)|"
                           r"apt(-get)? install|brew install|cargo (install|fetch)|go (get|mod download)|composer install|bundle install)\b")),
    ("build", re.compile(r"\b(npm run build|pnpm (run )?build|yarn build|vite build|webpack|tsc|next build|cargo (build|check|clippy)|"
                         r"mvn|gradlew?|make\b|cmake --build|go build|dotnet build|flutter build|docker (build|compose build))")),
    ("git", re.compile(r"\bgit (clone|fetch|pull|push|submodule|lfs)\b")),
    ("download", re.compile(r"(^|[;&|(]\s*)(curl|wget)\s")),
]
_NOISE = {
    "test": re.compile(r"(\bPASSED\b|^\s*(✓|✔|√|ok\b)|^ok\s|^--- PASS|^=== RUN|^PASS\s|\.\.\. ok$|^\s*\S+::\S+ PASSED|"
                       r"^\s*\S+\.py [.sx]+\s*(\[\s*\d+%\])?$|^test \S+ \.\.\. ok$)"),
    "install": re.compile(r"^\s*(Collecting|Downloading|Using cached|Requirement already satisfied|Installing collected|"
                          r"Obtaining|Preparing metadata|Building wheel|Created wheel|Stored in directory|Looking in indexes|"
                          r"Get:\d|Hit:\d|Ign:\d|Unpacking|Selecting previously|Preparing to unpack|Setting up|Processing triggers|"
                          r"Reading (package|state)|Building dependency|npm (warn|WARN) deprecated|Downloaded|Fetching|Resolving|"
                          r"Progress:|Already up to date|Compiling \S+ v|Fresh \S+|Updating crates|Locking|Adding \S+ v|"
                          r"[|/\\-]\s*$|[\d.]+\s*[kMG]?B\s*/\s*[\d.]+|\s*━)", re.I),
    "build": re.compile(r"^\s*(\[INFO\] (Download|Copying|Building|---|Compiling|Nothing to compile|Using)|Downloading from|Downloaded from|"
                        r"Compiling \S+ v|Fresh \S+|> Task :\S+( UP-TO-DATE| NO-SOURCE| FROM-CACHE)?$|transforming|rendering chunks|"
                        r"computing gzip|\[\s*\d+%\] (Building|Linking)|#\d+ (\[|sha256|DONE|CACHED|extracting|resolve)|"
                        r"\S+\.(js|css|mjs|map)\s+[\d.]+ kB)", re.I),
    "git": re.compile(r"^\s*(remote: )?(Enumerating|Counting|Compressing|Receiving|Resolving|Writing|Unpacking|Updating files|"
                      r"Checking out files|Filtering content|Delta compression|Total \d+ \(delta)\b|^\s*remote:\s*$", re.I),
    "download": re.compile(r"^\s*(% Total|Dload\s+Upload|\d+\s+[\d.]+[kMG]?\s+\d+\s+[\d.]+[kMG]?\s+\d+|"
                           r"[\d.]+[KMG]? [ .]{5,}|\s*\d+K[ .]{5,}|Resolving \S+|Connecting to \S+|Length: |Saving to: |"
                           r"HTTP request sent)", re.I),
}
_HID = {"test": "passing-test", "install": "download/progress", "build": "progress", "git": "transfer-progress",
        "download": "download-progress"}


def _command_kind(cmd):
    for kind, rx in _CMD_KINDS:
        if rx.search(cmd):
            return kind
    return None


def _clean_lines(text):
    """Colour codes, progress bars redrawn with \r, runs of blank lines and runs of identical lines: safe for any output."""
    text = _ANSI.sub("", text)
    if "\r" in text:
        text = "\n".join(ln.rsplit("\r", 1)[-1] if ln.rstrip("\r") else ln for ln in text.split("\n"))
    out, prev, n = [], None, 0
    for ln in text.split("\n") + [None]:
        if ln == prev or (ln is not None and prev is not None and not ln.strip() and not prev.strip()):
            n += 1
            continue
        if prev is not None and not prev.strip():
            pass                            # several blank lines in a row: one is enough
        elif n > 2:
            out.append(f"[previous line repeated {n} more times]")
        elif n:
            out.extend([prev] * n)
        if ln is not None:
            out.append(ln)
        prev, n = ln, 0
    return "\n".join(out)


# --- lists of paths (find, fd, git ls-files, rg --files, the Glob tool): one line per folder (rtk, token-saver) ---
_PATH_CMDS = re.compile(r"(^|[;&|(]\s*)(find|fd|fdfind|locate|git ls-files|git ls-tree --name-only|rg --files|tree -fi)\b")
_PATHLIKE = re.compile(r"^(?!.*:\d)(?!.*: )[^\t\n]*[/.][^\t\n]*$")


def _group_paths(text):
    lines = [ln for ln in text.split("\n") if ln.strip()]
    paths = [ln for ln in lines if _PATHLIKE.match(ln)]
    if len(paths) < 20 or len(paths) < 0.9 * len(lines) or any(", " in p for p in paths):
        return text
    head = [ln for ln in lines if not _PATHLIKE.match(ln)]
    groups = {}
    for p in paths:
        folder, _, name = p.rstrip("/").rpartition("/")
        groups.setdefault(folder, []).append(name + ("/" if p.endswith("/") and p != "/" else ""))
    if len(groups) > 0.6 * len(paths):
        return text                         # almost one file per folder: nothing to gain
    out = head + [f"{(folder or '.')}/ ({len(names)}): {', '.join(names)}" for folder, names in groups.items()]
    out.append(f"[TokenQuest listed these {len(paths)} paths one line per folder to save tokens]")
    return "\n".join(out)


# --- search results (grep -rn, rg, git grep, the Grep tool): the file name once, then its lines (rtk, token-saver) ---
_SEARCH_CMDS = re.compile(r"(^|[;&|(]\s*)(grep|egrep|rg|ag|ack|git grep)\b")
# a file name has no spaces or colons and has a "/" or "." (so "2024-01-01 12:00:01 ERROR" is not a hit)
_HIT_NUM = re.compile(r"^(?P<path>[^\s:]*[/.][^\s:]*):(?P<num>\d+):(?P<rest>.*)$")      # path:12:text
_HIT_PLAIN = re.compile(r"^(?P<path>[^\s:]*[/.][^\s:]*):(?P<rest>.*)$")                 # path:text (no -n)
_CONTEXT = re.compile(r"(\d+)-(.*)$")                                                  # path-12-text (grep -C)


def _group_matches(text):
    lines = text.split("\n")
    parsed, paths = [], {}
    for ln in lines:
        m = _HIT_NUM.match(ln)
        parsed.append((m.group("path"), m.group("num") + ":", m.group("rest")) if m else None)
        if m:
            paths[m.group("path")] = True
    if paths and len(paths) <= 300:          # context lines, only for files already seen (a name may hold "-12-")
        for i, ln in enumerate(lines):
            if parsed[i] is None and ln.strip() != "--":
                for p in paths:
                    c = _CONTEXT.match(ln, len(p) + 1) if ln.startswith(p + "-") else None
                    if c:
                        parsed[i] = (p, c.group(1) + "-", c.group(2))
                        break
    if not paths:
        for i, ln in enumerate(lines):
            m = _HIT_PLAIN.match(ln)
            if m:
                parsed[i] = (m.group("path"), "", m.group("rest"))
                paths[m.group("path")] = True
    hits = [x for x in parsed if x]
    others = [ln for x, ln in zip(parsed, lines) if not x and ln.strip() and ln.strip() != "--"]
    if len(hits) < 15 or len(others) > 0.1 * len(hits) or len(paths) > 0.6 * len(hits):
        return text                         # not a search result, or mostly one hit per file
    out, current = [], None
    for x, ln in zip(parsed, lines):
        if not x:
            if ln.strip() and ln.strip() != "--":
                out.append(ln)
            continue
        if x[0] != current:
            current = x[0]
            out.append(f"{current}:")
        out.append(f"  {x[1]} {x[2]}" if x[1] else f"  {x[2]}")
    return "\n".join(out)


# --- stack traces: frames inside installed libraries are folded, your own code is kept (token-saver) ---
_PY_FRAME = re.compile(r'^\s*File "([^"]+)", line \d+')
_PY_LIB = re.compile(r"/(site|dist)-packages/|/lib/python\d[\d.]*/|<frozen |/\.venv/|/venv/lib/")
_JS_FRAME = re.compile(r"^\s+at .*(node_modules[\\/]|node:internal|\(internal/|<anonymous>\))")
_JAVA_FRAME = re.compile(r"^\s+at (java|javax|jdk|sun|com\.sun|kotlin|kotlinx|org\.springframework|org\.apache|org\.junit|"
                         r"org\.gradle|org\.hibernate|io\.netty|io\.micronaut|reactor|org\.eclipse|com\.fasterxml)\.")


def _fold_traces(text):
    lines = text.split("\n")
    out, i, folded = [], 0, 0
    while i < len(lines):
        ln = lines[i]
        m = _PY_FRAME.match(ln)
        if m and _PY_LIB.search(m.group(1)):
            frames, j = [], i
            while j < len(lines):
                fm = _PY_FRAME.match(lines[j])
                if not (fm and _PY_LIB.search(fm.group(1))):
                    break
                k = j + 1
                indent = len(lines[j]) - len(lines[j].lstrip())
                while k < len(lines) and not _PY_FRAME.match(lines[k]) and lines[k].strip() and \
                        len(lines[k]) - len(lines[k].lstrip()) > indent:
                    k += 1
                frames.append(lines[j:k])
                j = k
            if len(frames) >= 3:
                out += frames[0] + [f"{' ' * (len(ln) - len(ln.lstrip()))}[... {len(frames) - 2} frames inside installed "
                                    f"Python libraries hidden by TokenQuest ...]"] + frames[-1]
                folded += len(frames) - 2
            else:
                out += [x for f in frames for x in f]
            i = j
            continue
        for rx, what in ((_JS_FRAME, "Node.js"), (_JAVA_FRAME, "Java")):
            if rx.match(ln):
                j = i
                while j < len(lines) and rx.match(lines[j]):
                    j += 1
                if j - i >= 3:
                    out += [lines[i], f"{ln[:len(ln) - len(ln.lstrip())]}[... {j - i - 2} {what} library frames hidden "
                                      f"by TokenQuest ...]", lines[j - 1]]
                    folded += j - i - 2
                else:
                    out += lines[i:j]
                i = j
                break
        else:
            out.append(ln)
            i += 1
    return "\n".join(out) if folded else text


# --- JSON printed by a command: one value per line instead of deep indentation (Tamp's "minify") ---
def _compact_json(text):
    s = text.strip()
    if not s or s[0] not in "[{" or "\n" not in s:
        return text
    try:
        obj = json.loads(s)
    except ValueError:
        return text
    dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    if isinstance(obj, list):
        body = [dump(v) + ("," if i < len(obj) - 1 else "") for i, v in enumerate(obj)]
        return "[\n" + "\n".join(body) + "\n]"
    items = list(obj.items())
    body = [f"{dump(k)}: {dump(v)}" + ("," if i < len(items) - 1 else "") for i, (k, v) in enumerate(items)]
    return "{\n" + "\n".join(body) + "\n}"


# --- secrets: never sent to a free provider (token-saver's env redaction, gitleaks-style key formats) ---
# Free tiers may keep what you send them. Values that look like keys, tokens or passwords in command output
# (`env`, `cat .env`, `grep -r API_KEY`, a connection string) are hidden before the request leaves this computer;
# the start of the value stays, so the AI still sees what kind of key is set. Files themselves are not changed,
# and the Read tool's file contents are never touched (the AI needs them exactly to edit files).
_KEY_FORMATS = re.compile(
    r"\b(sk-[A-Za-z0-9_\-]{20,}|AIza[0-9A-Za-z_\-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|"
    r"gsk_[A-Za-z0-9]{30,}|tvly-[A-Za-z0-9\-]{20,}|xox[baprs]-[A-Za-z0-9\-]{10,}|AKIA[0-9A-Z]{16}|glpat-[A-Za-z0-9_\-]{20,}|"
    r"hf_[A-Za-z0-9]{30,}|npm_[A-Za-z0-9]{30,}|sk_live_[A-Za-z0-9]{20,}|rk_live_[A-Za-z0-9]{20,}|"
    r"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})")
_URL_PASSWORD = re.compile(r"\b([a-z][a-z0-9+.\-]*://[^/\s:@]+:)([^@\s/]{3,})(@)", re.I)
_PRIVATE_KEY = re.compile(r"-----BEGIN ([A-Z ]*)PRIVATE KEY-----.*?-----END \1PRIVATE KEY-----", re.S)
_SECRET_NAME = re.compile(r"(^|_)(API_?KEY|APIKEY|SECRET(_KEY)?|TOKEN|ACCESS_TOKEN|AUTH_TOKEN|REFRESH_TOKEN|PASSWORD|"
                          r"PASSWD|PASS|PWD|PRIVATE_KEY|ACCESS_KEY|CLIENT_SECRET|CREDENTIALS?|SIGNING_KEY)($|_)", re.I)
_ENV_LINE = re.compile(r"^(\s*(?:export |declare -x )?)([A-Za-z_][A-Za-z0-9_]*)(=)(.*)$")


def _hidden(value, keep=4):
    """A known key format keeps its first letters (sk-o…, AIza…: which kind of key); a password keeps none."""
    v = value.strip("'\"")
    return f"{v[:keep]}…[secret hidden by TokenQuest; the real value is unchanged]"


def _redact(text):
    if not text:
        return text
    new = _KEY_FORMATS.sub(lambda m: _hidden(m.group(1)), text)
    new = _URL_PASSWORD.sub(lambda m: m.group(1) + "[password hidden by TokenQuest]" + m.group(3), new)
    new = _PRIVATE_KEY.sub("[private key hidden by TokenQuest]", new)
    lines = new.split("\n")
    env = [_ENV_LINE.match(ln) for ln in lines]
    listing = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    if listing and sum(1 for m in env if m) >= 0.6 * len(listing):          # looks like `env` or a .env file
        for i, m in enumerate(env):
            if not m or m.group(2).upper() in ("PWD", "OLDPWD") or not _SECRET_NAME.search(m.group(2)):
                continue
            val = m.group(4).strip()
            if len(val.strip("'\"")) < 8 or "secret hidden by" in val or re.fullmatch(r"[\d.]+|true|false|yes|no|none|null", val, re.I):
                continue
            lines[i] = m.group(1) + m.group(2) + "=" + _hidden(val, 0)
        new = "\n".join(lines)
    return text if new == text else new


# --- error lines a filter would have hidden are put back (token-saver's critical-line recovery) ---
_CRITICAL = re.compile(r"^\s*(Traceback \(most recent call last\)|(\w+\.)*\w*(Error|Exception)(\[\w+\])?:|E {3}|FAILED\b|FAIL\b|"
                       r"ERROR\b|error(\[E\d+\])?:|fatal:|panic:|npm (ERR!|error)|Segmentation fault)")


def _recover_critical(original, new):
    kept = set(ln.strip() for ln in new.split("\n"))
    lost = [ln for ln in original.split("\n") if _CRITICAL.match(ln) and ln.strip() not in kept]
    if not lost:
        return new
    return new + "\n[TokenQuest kept these error lines from the hidden part:]\n" + "\n".join(lost[:10])


def _filter_output(cmd, text, tool="Bash"):
    base = _redact(text)
    if len(base) < FILTER_MIN:
        return base
    cmd = cmd or ""
    new = _clean_lines(base)
    if tool in ("Glob", "Grep") or _SEARCH_CMDS.search(cmd) or _PATH_CMDS.search(cmd):
        new = _group_matches(new)
        new = _group_paths(new)
    kind = _command_kind(cmd) if tool == "Bash" else None
    if kind:
        lines, kept, dropped = new.split("\n"), [], 0
        tail_from = max(0, len(lines) - 15)        # the end of a run is its summary: always kept
        for i, ln in enumerate(lines):
            if i < tail_from and _NOISE[kind].search(ln) and not _KEEP.search(ln.replace("PASSED", "")):
                dropped += 1
                continue
            kept.append(ln)
        if dropped:
            kept.append(f"[Claude Free hid {dropped} {_HID[kind]} lines of this output to save tokens; errors, warnings and the summary are all above]")
            new = "\n".join(kept)
    if tool == "Bash":
        new = _fold_traces(new)
        new = _compact_json(new)
    if new != base:
        new = _recover_critical(base, new)
    if len(new) < len(base) * 0.9:
        return new
    return base     # not worth it: keep the original exactly (with secrets hidden)


def _tool_calls(messages):
    calls = {}
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "assistant" and isinstance(m.get("content"), list):
            for b in m["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    calls[b.get("id")] = (b.get("name") or "", b.get("input") if isinstance(b.get("input"), dict) else {})
    return calls


def _set_result_text(block, new):
    c = block.get("content")
    if isinstance(c, str):
        block["content"] = new
    elif isinstance(c, list):
        texts = [x for x in c if isinstance(x, dict) and x.get("type") == "text"]
        if len(texts) == 1:
            texts[0]["text"] = new


FILTERED_TOOLS = ("Bash", "Grep", "Glob")


def _filter_outputs(messages):
    calls = _tool_calls(messages)
    for m in messages:
        if not (isinstance(m, dict) and isinstance(m.get("content"), list)):
            continue
        for b in m["content"]:
            if isinstance(b, dict) and b.get("type") == "tool_result":
                name, inp = calls.get(b.get("tool_use_id"), ("", {}))
                if name not in FILTERED_TOOLS:
                    continue
                c = b.get("content")
                if isinstance(c, list) and sum(1 for x in c if isinstance(x, dict) and x.get("type") == "text") != 1:
                    continue
                text = _result_text(c)
                new = _filter_output(inp.get("command", ""), text, name)
                if new != text:
                    _set_result_text(b, new)


# ---------------- build-error hints (idea from ECC's build-error-resolver agents) ----------------
# When a command fails, the first failure of each kind in a task gets ONE short hint for that kind of error,
# e.g. "read the last traceback line first" or "fix the first TypeScript error, later ones follow from it".
# Free models otherwise often read a long log from the top and fix the wrong thing. Hints are added to the
# failed output itself, only to the first one of each kind, so the conversation stays the same between
# steps (cache) and each hint is sent once. Old outputs are trimmed later as usual.
_HINTS = [
    ("missing-command", re.compile(r"command not found|: not found$|No such file or directory.*(bin/|\./)", re.M),
     "The program is not installed or not on PATH. Check once with `which NAME`; use the project's own runner "
     "(npm run …, .venv/bin/python …, ./gradlew …) instead of guessing other names."),
    ("permission", re.compile(r"Permission denied|EACCES", re.I),
     "Don't use sudo. Make sure the path is inside the project; run scripts with `bash script.sh` or `chmod +x` them."),
    ("pytest", re.compile(r"short test summary info|^=+ FAILURES =+$|^E\s{3}", re.M),
     "Read the first `E   ` lines and the values in the failing assert. Fix the code, not the test (unless the test is "
     "clearly wrong). Re-run only the failing test (`pytest path::test_name -q`) before the whole suite."),
    ("node", re.compile(r"npm (ERR!|error)|Cannot find module|ERR_MODULE_NOT_FOUND|node:internal"),
     "Read the first error line and its file:line; ignore `npm warn` lines. `Cannot find module`: run `npm install` in "
     "the folder that has package.json, or fix the import path."),
    ("python", re.compile(r"Traceback \(most recent call last\)|^\w+(Error|Exception): ", re.M),
     "Read the LAST line of the traceback first (the real error), then the last `File \"…\"` line that is in this "
     "project. ModuleNotFoundError: install into the project's virtual environment, not globally."),
    ("typescript", re.compile(r"error TS\d+:"),
     "Fix the FIRST TypeScript error (file(line,col)); many later ones follow from it. Re-check with `npx tsc --noEmit`."),
    ("rust", re.compile(r"error\[E\d+\]"),
     "Fix errors from the top. rustc's `help:` line under an error is usually the exact fix."),
    ("java", re.compile(r"\.java:\[?\d+|BUILD FAILURE|BUILD FAILED|Execution failed for task"),
     "Find the first `error:` with a file and line (…java:[line,col] or e: …kt:line); the lines after BUILD FAILED are "
     "only a summary. Re-run the same build task after fixing."),
    ("go", re.compile(r"\.go:\d+:\d+:"),
     "Fix the first file.go:line:col error. `declared and not used` / `imported and not used`: remove that name."),
]
_HINT_TAG = "\n[Claude Free tip: "


def _hint_for(cmd, text):
    blob = text[-6000:]
    for kind, rx, tip in _HINTS:
        if rx.search(blob) or (kind == "pytest" and "pytest" in cmd and "failed" in blob):
            return kind, tip
    return None, None


def _add_fix_hints(messages):
    calls, given = _tool_calls(messages), set()
    for m in messages:
        if not (isinstance(m, dict) and isinstance(m.get("content"), list)):
            continue
        for b in m["content"]:
            if not (isinstance(b, dict) and b.get("type") == "tool_result"):
                continue
            name, inp = calls.get(b.get("tool_use_id"), ("", {}))
            if name != "Bash":
                continue
            c = b.get("content")
            if isinstance(c, list) and sum(1 for x in c if isinstance(x, dict) and x.get("type") == "text") != 1:
                continue
            text = _result_text(c)
            if not (b.get("is_error") or _FAIL_TEXT.search(text[-4000:])):
                continue
            kind, tip = _hint_for(inp.get("command", ""), text)
            if not kind or kind in given:
                continue
            given.add(kind)            # first failure of this kind (even if trimmed): the hint goes there only
            if text.startswith(("[old ", "[Exactly the same")) or _HINT_TAG in text:
                continue
            _set_result_text(b, text + _HINT_TAG + tip + "]")


# ---------------- the same output twice: send it once ----------------
# Reading a file again (or re-running the same command) gives the same text. The LATER copy becomes a
# short note pointing to the earlier one, so the start of the conversation doesn't change (cache stays
# warm). If the earlier copy was already shortened by _trim_history, the later one is kept whole.
DEDUP_MIN = 400


def _dedupe_outputs(messages):
    calls = _tool_calls(messages)
    seen = {}
    for m in messages:
        if not (isinstance(m, dict) and isinstance(m.get("content"), list)):
            continue
        for b in m["content"]:
            if not (isinstance(b, dict) and b.get("type") == "tool_result") or b.get("is_error"):
                continue
            c = b.get("content")
            if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") not in ("text",) for x in c):
                continue
            text = _result_text(c)
            if len(text) < DEDUP_MIN:
                continue
            name, inp = calls.get(b.get("tool_use_id"), ("", {}))
            what = inp.get("file_path") or inp.get("command") or name
            key = hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()
            if key in seen:
                ename, ewhat = seen[key]
                _set_result_text(b, f"[Exactly the same output as the earlier {ename or 'tool'} call for {str(ewhat)[:120]!r} above "
                                    f"({len(text):,} characters not repeated to save tokens).]")
            else:
                seen[key] = (name, what)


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


# ---------------- text instead of pictures ----------------
# When the AI reads an image or PDF FILE, Claude Code sends it as pictures. That forces a switch to a
# vision model, which starts with an empty cache (~7-10K new tokens). If the file holds plenty of text
# (OCR for images, pdftotext for PDFs), we send that text instead, with a note. The FIRST read of a file
# gets text; reading the same file again gets the real picture (for layout, photos, charts, designs).
# Images pasted into the chat are never changed. Off: CLAUDE_FREE_OCR_FIRST=0 in the proxy environment.
OCR_FIRST = os.environ.get("CLAUDE_FREE_OCR_FIRST", "1") != "0"
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff")
MIN_IMAGE_WORDS = 8         # real words found by OCR before an image counts as "mostly text"
MIN_PDF_TEXT_PER_PAGE = 100
MAX_TEXT = 40_000
_text_cache = {}


def _tool(name):
    return shutil.which(name) or next((os.path.join(d, name) for d in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin")
                                       if os.path.exists(os.path.join(d, name))), None)


def _file_text(path, pages):
    """Text of an image (OCR) or PDF, or None if it has too little text. Cached per file version."""
    try:
        st = os.stat(path)
    except OSError:
        return None
    key = (path, st.st_mtime, st.st_size, pages)
    if key in _text_cache:
        return _text_cache[key]
    text = None
    try:
        if path.lower().endswith(".pdf") and _tool("pdftotext"):
            args = [_tool("pdftotext"), "-layout"]
            m = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+))?\s*", str(pages or ""))
            if m:
                args += ["-f", m.group(1), "-l", m.group(2) or m.group(1)]
            out = subprocess.run(args + [path, "-"], capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
            n = max(1, out.count("\f"))
            if len(out.strip()) >= MIN_PDF_TEXT_PER_PAGE * n:
                text = re.sub(r"\n{3,}", "\n\n", out).strip()
        elif path.lower().endswith(IMG_EXT) and _tool("tesseract"):
            out = subprocess.run([_tool("tesseract"), path, "-", "--psm", "3"], capture_output=True,
                                 timeout=60).stdout.decode("utf-8", "replace").strip()
            words = re.findall(r"[A-Za-z]{3,}", out)
            visible = len(re.sub(r"\s+", "", out))
            # enough real words, and mostly words (OCR of a photo gives scattered junk characters)
            if len(words) >= MIN_IMAGE_WORDS and sum(map(len, words)) >= 0.5 * visible:
                text = out
    except Exception:
        text = None
    if text and len(text) > MAX_TEXT:
        text = text[:MAX_TEXT] + f"\n[... {len(text) - MAX_TEXT:,} more characters not shown ...]"
    if len(_text_cache) > 200:
        _text_cache.clear()
    _text_cache[key] = text
    return text


def _paths_in(cmd):
    """File paths in a shell command (handles quotes; relative paths are kept as written)."""
    try:
        import shlex
        return [w for w in shlex.split(cmd) if "." in w]
    except ValueError:
        return re.findall(r"\S+", cmd)


def _picture_reads(messages):
    """tool_result blocks holding pictures from the FIRST Read of an image/PDF file, with (path, pages)."""
    if not OCR_FIRST or not isinstance(messages, list):
        return []
    first, seen, peeked = {}, set(), set()
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "assistant" and isinstance(m.get("content"), list):
            for b in m["content"]:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Bash":
                    # claude-peek already gave the AI this file's text: a later Read means it wants the picture
                    cmd = str((b.get("input") or {}).get("command", ""))
                    if "claude-peek" in cmd:
                        peeked.update(os.path.basename(p) for p in _paths_in(cmd) if p.lower().endswith(IMG_EXT + (".pdf",)))
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Read":
                    inp = b.get("input") or {}
                    p = inp.get("file_path") or ""
                    if p.lower().endswith(IMG_EXT + (".pdf",)) and p not in seen and os.path.basename(p) not in peeked:
                        seen.add(p)
                        first[b.get("id")] = (p, inp.get("pages"))
    jobs = []
    for m in messages:
        if isinstance(m, dict) and m.get("role") == "user" and isinstance(m.get("content"), list):
            for b in m["content"]:
                if (isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in first
                        and isinstance(b.get("content"), list) and any(isinstance(x, dict) and x.get("type") == "image" for x in b["content"])):
                    jobs.append((b, *first[b["tool_use_id"]]))
    return jobs


async def _text_instead_of_pictures(messages):
    for block, path, pages in _picture_reads(messages):
        text = await asyncio.to_thread(_file_text, path, pages)
        if not text:
            continue
        what = "PDF" if path.lower().endswith(".pdf") else "image"
        how = "its text (extracted)" if what == "PDF" else "the text in it (OCR, may have small errors)"
        block["content"] = [{"type": "text", "text":
            f"[To save tokens, the claude-free translator sent {how} instead of the {what} as pictures.]\n{text}\n"
            f"[If you need to SEE the {what} (layout, photo, chart, design), Read the same file again: "
            f"the second read sends the real pictures.]"}]


_CWD_RE = re.compile(r"((?:CWD|Primary working directory): )(/[^\n]* [^\n]*)")


def _hide_spaced_cwd(data):
    """Offline (small local models): when the project folder's path has a space ("Final Doc"), the model copies it
    into commands without quotes and they break. Show it "." instead; Claude Code's tools accept relative paths."""
    def fix(text):
        return _CWD_RE.sub(lambda m: m.group(1) + ". (the current folder: write paths relative to it, e.g. ./src/App.java)", text)
    sysp = data.get("system")
    if isinstance(sysp, str):
        data["system"] = fix(sysp)
    for part in sysp if isinstance(sysp, list) else []:
        if isinstance(part, dict) and isinstance(part.get("text"), str):
            part["text"] = fix(part["text"])
    for msg in (data.get("messages") or [])[:2]:
        c = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(c, str):
            msg["content"] = fix(c)
        for part in c if isinstance(c, list) else []:
            if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str):
                part["text"] = fix(part["text"])


# ---------------- old pictures pasted into the chat ----------------
# A picture pasted into the chat sent EVERY later step of that conversation to the few models that can see
# (weaker coders), and was sent again on every step (~1,600 tokens each time). Once the person has typed
# IMAGE_TURNS more messages, the picture has done its job: it becomes a short note with the text found in it
# (OCR, PDFs: their text), so the strongest coding models take over again. The note is the same on every
# step, so the provider's cache keeps working. Off: CLAUDE_FREE_KEEP_IMAGES=1 in the proxy environment.
KEEP_IMAGES = os.environ.get("CLAUDE_FREE_KEEP_IMAGES", "0") == "1"
IMAGE_TURNS = 2
PASTED_TEXT_MAX = 4000
_pasted_text = {}         # sha1 of the picture -> text found in it ("" if none)
_MEDIA_TYPES = ("image", "document", "image_url")


def _typed_turns(messages):
    """Indexes of the messages the person typed (a user message without tool results)."""
    out = []
    for i, m in enumerate(messages):
        if not isinstance(m, dict) or m.get("role") != "user":
            continue
        c = m.get("content")
        if isinstance(c, str) or (isinstance(c, list) and not any(isinstance(p, dict) and p.get("type") == "tool_result" for p in c)):
            out.append(i)
    return out


def _old_pasted_media(messages):
    """(message, index, part) of pictures/PDFs in typed messages that IMAGE_TURNS newer typed messages follow."""
    if KEEP_IMAGES or not isinstance(messages, list):
        return []
    typed = _typed_turns(messages)
    found = []
    for i in typed[:-IMAGE_TURNS] if len(typed) > IMAGE_TURNS else []:
        c = messages[i].get("content")
        for j, part in enumerate(c if isinstance(c, list) else []):
            if isinstance(part, dict) and part.get("type") in _MEDIA_TYPES:
                found.append((messages[i], j, part))
    return found


def _pasted_media_text(part):
    """Text in a pasted picture (OCR) or PDF, cached by the file's contents; "" when there is none."""
    src = part.get("source") if isinstance(part.get("source"), dict) else {}
    data = src.get("data") if isinstance(src.get("data"), str) else ""
    if not data:
        return ""
    key = hashlib.sha1(data.encode("ascii", "replace")).hexdigest()
    if key in _pasted_text:
        return _pasted_text[key]
    text = ""
    is_pdf = part.get("type") == "document" or "pdf" in str(src.get("media_type", ""))
    prog = _tool("pdftotext" if is_pdf else "tesseract")
    if prog and len(data) < 40_000_000:
        path = None
        try:
            fd, path = tempfile.mkstemp(suffix=".pdf" if is_pdf else ".png", prefix="tq-pasted-")
            with os.fdopen(fd, "wb") as f:
                f.write(base64.b64decode(data, validate=False))
            args = [prog, "-layout", path, "-"] if is_pdf else [prog, path, "-", "--psm", "3"]
            out = subprocess.run(args, capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
            out = re.sub(r"\n{3,}", "\n\n", out).strip()
            words = re.findall(r"[^\W\d_]{3,}", out)
            if is_pdf or (len(words) >= 3 and sum(map(len, words)) >= 0.4 * len(re.sub(r"\s+", "", out))):
                text = out
        except Exception:
            text = ""
        finally:
            if path:
                try:
                    os.unlink(path)
                except OSError:
                    pass
    if len(text) > PASTED_TEXT_MAX:
        text = text[:PASTED_TEXT_MAX] + f"\n[... {len(text) - PASTED_TEXT_MAX:,} more characters not shown ...]"
    if len(_pasted_text) > 300:
        _pasted_text.clear()
    _pasted_text[key] = text
    return text


async def _retire_old_pastes(messages):
    for msg, j, part in _old_pasted_media(messages):
        what = "PDF" if part.get("type") == "document" else "picture"
        text = await asyncio.to_thread(_pasted_media_text, part)
        found = (f" Text found in it:\n{text}\n[end of the {what}'s text]" if text else " No text was found in it.")
        msg["content"][j] = {"type": "text", "text":
            f"[A {what} the person pasted here was removed by TokenQuest to save tokens; you already looked at it.{found}"
            f" If you need to see it again, ask the person to paste it again.]"}


# ---------------- your own rules: a policy file ----------------
# Like claude-code-router's custom router: a small Python file can look at every request and change it.
# TokenQuest loads ~/.claude-free/policy.py (CLAUDE_FREE_POLICY; TokenQuest: Codex Edition sets CODEX_POLICY)
# if it exists; see config/policy.example.py. It is read again when it changes, and any error in it is
# written to policy.log and ignored, so it can never break the translator.
_POLICY_CACHE = {"path": None, "mtime": None, "mod": None}


def _policy_log(*parts):
    try:
        fd = os.open(os.path.join(STATE_DIR, "policy.log"), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in parts)[:2000] + "\n")
    except OSError:
        pass


def _policy():
    path = os.environ.get("CLAUDE_FREE_POLICY") or os.environ.get("CODEX_POLICY")
    if not path or not os.path.exists(path):
        return None
    try:
        mt = os.path.getmtime(path)
    except OSError:
        return None
    if _POLICY_CACHE["path"] == path and _POLICY_CACHE["mtime"] == mt:   # read again when the file changes
        return _POLICY_CACHE["mod"]
    mod = None
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("tokenquest_policy", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _policy_log("policy loaded from", path)
    except Exception as e:
        _policy_log("policy LOAD ERROR (ignored):", repr(e))
        mod = None
    _POLICY_CACHE.update(path=path, mtime=mt, mod=mod)
    return mod


class _PolicyDeny(Exception):
    status_code = 403


def _add_system_text(data, text, at="end", call_type=""):
    """Add instructions where this kind of request keeps them: Claude Code's "system", the Responses API's
    "instructions" (Codex), or a system message (chat requests)."""
    sysv = data.get("system")
    if sysv is None and "anthropic" in str(call_type):
        data["system"] = text
        return
    if sysv is None and ("instructions" in data or "input" in data):
        old = data.get("instructions") or ""
        data["instructions"] = (text + "\n\n" + old if at == "start" else old + "\n\n" + text).strip()
        return
    if isinstance(sysv, str):
        data["system"] = (text + "\n\n" + sysv) if at == "start" else (sysv + "\n\n" + text)
        return
    if isinstance(sysv, list):
        blk = {"type": "text", "text": text}
        sysv.insert(0, blk) if at == "start" else sysv.append(blk)
        return
    msgs = data.get("messages")
    if isinstance(msgs, list):
        for m in msgs:
            if isinstance(m, dict) and m.get("role") == "system":
                c = m.get("content")
                if isinstance(c, str):
                    m["content"] = (text + "\n\n" + c) if at == "start" else (c + "\n\n" + text)
                    return
                if isinstance(c, list):
                    blk = {"type": "text", "text": text}
                    c.insert(0, blk) if at == "start" else c.append(blk)
                    return
        msgs.insert(0, {"role": "system", "content": text})
        return
    data["system"] = text


def _map_text(data, fn):
    sysv = data.get("system")
    if isinstance(sysv, str):
        data["system"] = fn(sysv)
    for part in (sysv if isinstance(sysv, list) else []):
        if isinstance(part, dict) and isinstance(part.get("text"), str):
            part["text"] = fn(part["text"])
    for m in (data.get("messages") or []):
        if not isinstance(m, dict):
            continue
        c = m.get("content")
        if isinstance(c, str):
            m["content"] = fn(c)
        for part in (c if isinstance(c, list) else []):
            if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str):
                part["text"] = fn(part["text"])


class _PolicyCtx:
    """What a policy's before_request(ctx) sees and can change."""
    def __init__(self, data, requested, job, call_type=""):
        self.data = data
        self.call_type = str(call_type or "")
        self.requested_model = requested
        self.model = data.get("model")
        self.job = job or ""
        self.offline = str(data.get("model", "")).startswith("local-")
        self._denied = None

    @property
    def system(self):
        try:
            return _system_text(self.data)
        except Exception:
            return ""

    @property
    def messages(self):
        return self.data.get("messages")

    def set_model(self, name):
        self.data["model"] = name
        self.model = name
        self.offline = str(name).startswith("local-")

    def add_context(self, text, at="end"):
        if text:
            _add_system_text(self.data, str(text), "start" if at == "start" else "end", self.call_type)

    def set_param(self, key, value):
        self.data[key] = value

    def get_param(self, key, default=None):
        return self.data.get(key, default)

    def replace_text(self, fn):
        _map_text(self.data, fn)

    def deny(self, reason="denied by policy"):
        self._denied = str(reason)

    def log(self, *parts):
        _policy_log(*parts)


class _PolicyRespCtx:
    """What a policy's after_response(ctx) sees: ok, model, job, text, usage."""
    def __init__(self, kwargs, response_obj, ok):
        kwargs = kwargs or {}
        slo = kwargs.get("standard_logging_object") or {}
        self.ok = ok
        self.model = slo.get("model_group") or kwargs.get("model")
        self.usage = {}
        self.text = ""
        self.job = _JOB_BY_CALL.get(kwargs.get("litellm_call_id") or "")
        try:
            u = getattr(response_obj, "usage", None)
            if u is None and isinstance(response_obj, dict):
                u = response_obj.get("usage")
            if u is not None:
                self.usage = u if isinstance(u, dict) else (u.model_dump() if hasattr(u, "model_dump") else dict(u))
        except Exception:
            pass
        try:
            ch = getattr(response_obj, "choices", None) or (response_obj.get("choices") if isinstance(response_obj, dict) else None)
            msg = ch[0].get("message") if isinstance(ch[0], dict) else getattr(ch[0], "message", None)
            cont = msg.get("content") if isinstance(msg, dict) else getattr(msg, "content", None)
            if isinstance(cont, str):
                self.text = cont
        except Exception:
            pass

    def log(self, *parts):
        _policy_log(*parts)


def _run_policy_before(data, requested, job, call_type=""):
    mod = _policy()
    if not mod or not hasattr(mod, "before_request"):
        return
    ctx = _PolicyCtx(data, requested, job, call_type)
    try:
        mod.before_request(ctx)
    except Exception as e:
        _policy_log("before_request error (ignored):", repr(e))
    if ctx._denied:
        raise _PolicyDeny(f"Blocked by your TokenQuest policy: {ctx._denied}")


def _run_policy_after(kwargs, response_obj, ok):
    mod = _policy()
    if not mod or not hasattr(mod, "after_response"):
        return
    try:
        mod.after_response(_PolicyRespCtx(kwargs, response_obj, ok))
    except Exception as e:
        _policy_log("after_response error (ignored):", repr(e))


AUTO_MODELS = ("auto", "auto-fast", "auto-agent", "auto-plan")


class UsageLogger(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        requested = data.get("model")
        job = tokens = None
        try:
            for k in ("system", "messages", "tools"):
                if k in data:
                    _strip_cache_control(data[k])
            _strip_private(data.get("messages"))
            if not _is_safety_check(data):
                await _text_instead_of_pictures(data.get("messages"))
            if requested in AUTO_MODELS:
                msgs = data.get("messages")
                if isinstance(msgs, list):
                    _filter_outputs(msgs)
                    _trim_history(msgs)       # every token counts against the free quota
                    _dedupe_outputs(msgs)
                    _add_fix_hints(msgs)
                    await _retire_old_pastes(msgs)
                tokens = _estimate_tokens(data)
                job = _job(data, tokens)
                task = _task_key(data)
                _learn_from_last_step(task, data.get("messages"))
                data["model"] = _choose(data, job, task, tokens)
                _set_fallbacks(data, job, tokens)
                _remember_job(data.get("litellm_call_id"), job, task)
            if str(data.get("model", "")).startswith("local-"):
                # Offline models on this CPU: hidden thinking takes minutes, so switch it off.
                data["thinking"] = {"type": "disabled"}
                data.pop("output_config", None)
                _hide_spaced_cwd(data)
        except Exception:
            pass
        chosen = data.get("model")
        _run_policy_before(data, requested, job, call_type)   # your policy file, if any (may block the request)
        if data.get("model") != chosen and requested in AUTO_MODELS:
            try:
                _set_fallbacks(data, job, tokens)        # the policy picked another model: its own fallbacks
            except Exception:
                data.pop("fallbacks", None)
        return data

    async def async_pre_call_deployment_hook(self, kwargs, call_type):
        try:
            _note_attempt(kwargs)        # counts fallback attempts that LiteLLM doesn't report itself
        except Exception:
            pass
        return None

    async def async_post_call_failure_hook(self, request_data, original_exception, user_api_key_dict, traceback_str=None):
        try:
            _request_failed((request_data or {}).get("litellm_call_id"), original_exception)
        except Exception:
            pass
        return None

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, True, response_obj, _seconds(start_time, end_time))
        _run_policy_after(kwargs, response_obj, True)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, False)
        _run_policy_after(kwargs, response_obj, False)


def _set_fallbacks(data, job, tokens):
    """The request's own fallback list (see _fallbacks); a model auto doesn't know keeps config.yaml's lists."""
    model = data.get("model")
    if job and model in STRENGTHS:
        fb = _fallbacks(job, model, tokens or 0)
        if fb:
            data["fallbacks"] = [{model: fb}]
            return
    data.pop("fallbacks", None)


def _seconds(start, end):
    try:
        return (end - start).total_seconds() if hasattr(end - start, "total_seconds") else float(end - start)
    except Exception:
        return None


usage_logger_instance = UsageLogger()
