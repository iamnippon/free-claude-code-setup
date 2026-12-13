"""Usage logger for the claude-free translator (LiteLLM).

Writes one JSON line per model attempt to ~/.claude-free/usage.log:
time, model asked for (group), provider, real model, tokens, ok/failed, short error.
No keys and no message contents are recorded.
"""
import asyncio
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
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


def _write(kwargs, ok, response_obj=None, secs=None):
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
            elif "Rate limit exceeded for free models" in msg:   # Kilo: 200 free requests/hour per internet address
                err = err + " hourly-limit"
                _mark_used_up(slo.get("custom_llm_provider") or "", slo.get("model_group") or "")
        if not ok:
            _mark_busy(slo.get("model_group") or "", err)
        else:
            _mark_ok(slo.get("model_group") or "")
        _remember_good(kwargs.get("litellm_call_id") or slo.get("id"), slo.get("model_group") or "", ok)
        _learn_request(_JOB_BY_CALL.get(kwargs.get("litellm_call_id") or slo.get("id") or ""), slo.get("model_group") or "",
                       ok, err, secs, slo.get("completion_tokens") or 0)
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
            job = _JOB_BY_CALL.get(kwargs.get("litellm_call_id") or slo.get("id") or "")
            if job and job != "main":
                line["kind"] = job          # which job the translator chose this model for
            elif "You are a security monitor" in str(kwargs.get("input") or "")[:20000]:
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
    "munito-deepseek":    dict(code=5, see=0, speed=4, prose=4, supply=3, ctx=256,  limit="tokens", jobs="main fix long write"),
    "munito-glm":         dict(code=4, see=0, speed=4, prose=4, supply=3, ctx=200,  limit="tokens", jobs="main fix long write fast check agent explore"),
    "munito-deepseek-v4": dict(code=4, see=0, speed=4, prose=4, supply=3, ctx=256,  limit="tokens", jobs="main fix long write check agent explore"),
    "munito-qwen":        dict(code=3, see=4, speed=3, prose=3, supply=3, ctx=128,  limit="tokens", jobs="vision"),
    "gemini-lite":        dict(code=3, see=0, speed=5, prose=4, supply=3, ctx=1000, limit="requests", jobs="main fix long write fast check agent explore"),
    "vision-gemini":      dict(code=3, see=5, speed=5, prose=4, supply=3, ctx=1000, limit="requests", jobs="vision"),
    "gemma":              dict(code=2, see=3, speed=3, prose=3, supply=2, ctx=128,  limit="requests", jobs="vision"),
    "glm-flash":          dict(code=3, see=0, speed=3, prose=3, supply=2, ctx=200,  limit="none", jobs="main fix long write check agent explore"),
    "glm-flash-quick":    dict(code=2, see=0, speed=4, prose=3, supply=2, ctx=200,  limit="none", jobs="fast"),
    "nova-lite":          dict(code=3, see=0, speed=5, prose=3, supply=2, ctx=1000, limit="requests", jobs="main fix long write fast check agent explore"),
    "nova-pro":           dict(code=2, see=4, speed=3, prose=3, supply=1, ctx=300,  limit="requests", jobs="vision"),
    "nemotron-ultra":     dict(code=5, see=0, speed=2, prose=4, supply=1, ctx=1000, limit="requests", jobs="main fix agent"),
    "kilo-nemotron":      dict(code=5, see=0, speed=2, prose=4, supply=2, ctx=1000, limit="requests", jobs="main fix agent"),
    "kilo-muse":          dict(code=3, see=3, speed=4, prose=3, supply=2, ctx=1000, limit="requests", jobs="main long vision check agent explore"),
    "cf-oss-120b":        dict(code=3, see=0, speed=3, prose=3, supply=1, ctx=128,  limit="tokens", jobs="main check agent"),
    "nemotron-fast":      dict(code=2, see=0, speed=5, prose=2, supply=1, ctx=1000, limit="requests", jobs="main"),
    "groq-oss-20b":       dict(code=2, see=0, speed=5, prose=2, supply=1, ctx=8,    limit="requests", jobs="fast"),
    "openrouter-free":    dict(code=1, see=2, speed=3, prose=2, supply=1, ctx=200,  limit="requests", jobs="main vision agent"),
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
USED_UP_FILE = os.path.expanduser("~/.claude-free/used-up.json")
LONG_CHARS = 120_000 * 4      # about 120K tokens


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


def _job(data):
    """What this request is for: main, fix, vision, long, write, fast, check, agent or explore."""
    asked = data.get("model")
    if asked == "auto-fast":
        return "fast"
    if asked != "auto-agent" and _is_safety_check(data):
        return "check"
    if _has_image(data.get("messages")):
        return "vision"
    if asked == "auto-agent":
        return "explore" if "You are a fast code explorer" in _system_text(data)[:20000] else "agent"
    if len(json.dumps(data.get("messages", ""))) + len(json.dumps(data.get("system", ""))) > LONG_CHARS:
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
    """A task is one conversation: its first user message (sub-agents have their own) plus its job family."""
    msgs = data.get("messages") or []
    first = next((m for m in msgs if isinstance(m, dict) and m.get("role") == "user"), None)
    if not first:
        return None
    raw = _text_of(first.get("content"))[:4000] + "|" + _system_text(data)[:300]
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


def _choose(data, job=None, task=None):
    job = job or _job(data)
    tokens = (len(json.dumps(data.get("messages", ""))) + len(json.dumps(data.get("system", "")))) // 4
    names = _ranked(job, tokens) or _ranked(job) or _ranked("main")
    used_up = _load_used_up()
    last = _last_good.get(task) if task else None
    if last and _sticky_ok(last, job, names, used_up):
        return last
    for name in names:
        if _available(name, used_up):
            return name
    if job != "main":   # none of this job's models can be used (e.g. no keys for them): any main model will do
        for name in _ranked("main"):
            if _available(name, used_up):
                return name
    keyed = [n for n in names if PROVIDER.get(n) not in _NO_KEY]
    return (keyed or names)[0]   # everything used up: try the best one anyway (it will say so)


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
LEARN_FILE = os.path.expanduser("~/.claude-free/learned.json")
LEARN_MAX = 5.0
LEARN_RATE = 0.08               # weight of the newest sample in the moving averages
LEARN_HALF_LIFE = 7 * 86400
LEARN_SAVE_EVERY = 20           # seconds between saves
STEP_JOBS = {"main", "fix", "agent", "long"}   # jobs whose next step shows whether they went well


_NOT_MODELS_FAULT = re.compile(r"requires approval|Permission to use .* (has been )?denied|doesn't want to (proceed|take this action)"
                               r"|was rejected|interrupted by user|denied by the user", re.I)


def _learn_load():
    try:
        d = json.load(open(LEARN_FILE))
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


# ---------------- command-aware output filters (idea from OmniRoute's "RTK" engine) ----------------
# Most of what a coding task sends is command output, and much of it is noise: passing tests, download
# progress, "Requirement already satisfied", colour codes, a line repeated 500 times. For long outputs of
# known noisy commands, those lines are dropped (with a note saying how many). Errors, warnings, failures,
# summaries and anything unknown are kept. The result only depends on the output itself, so the same
# conversation stays byte-for-byte the same on every step and the provider's cache keeps working.
FILTER_MIN = 1500           # shorter outputs are left alone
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
}


def _command_kind(cmd):
    for kind, rx in _CMD_KINDS:
        if rx.search(cmd):
            return kind
    return None


def _clean_lines(text):
    """Colour codes, progress bars redrawn with \r, and runs of identical lines: safe for any output."""
    text = _ANSI.sub("", text)
    if "\r" in text:
        text = "\n".join(ln.rsplit("\r", 1)[-1] if ln.rstrip("\r") else ln for ln in text.split("\n"))
    out, prev, n = [], None, 0
    for ln in text.split("\n") + [None]:
        if ln == prev:
            n += 1
            continue
        if n > 2:
            out.append(f"[previous line repeated {n} more times]")
        elif n:
            out.extend([prev] * n)
        if ln is not None:
            out.append(ln)
        prev, n = ln, 0
    return "\n".join(out)


def _filter_output(cmd, text):
    if len(text) < FILTER_MIN:
        return text
    new = _clean_lines(text)
    kind = _command_kind(cmd or "")
    if kind:
        lines, kept, dropped = new.split("\n"), [], 0
        tail_from = max(0, len(lines) - 15)        # the end of a run is its summary: always kept
        for i, ln in enumerate(lines):
            if i < tail_from and _NOISE[kind].search(ln) and not _KEEP.search(ln.replace("PASSED", "")):
                dropped += 1
                continue
            kept.append(ln)
        if dropped:
            what = {"test": "passing-test", "install": "download/progress", "build": "progress"}[kind]
            kept.append(f"[Claude Free hid {dropped} {what} lines of this output to save tokens; errors, warnings and the summary are all above]")
            new = "\n".join(kept)
    return new if len(new) < len(text) * 0.9 else text     # not worth it: keep the original exactly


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


def _filter_outputs(messages):
    calls = _tool_calls(messages)
    for m in messages:
        if not (isinstance(m, dict) and isinstance(m.get("content"), list)):
            continue
        for b in m["content"]:
            if isinstance(b, dict) and b.get("type") == "tool_result":
                name, inp = calls.get(b.get("tool_use_id"), ("", {}))
                if name != "Bash":
                    continue
                c = b.get("content")
                if isinstance(c, list) and sum(1 for x in c if isinstance(x, dict) and x.get("type") == "text") != 1:
                    continue
                text = _result_text(c)
                new = _filter_output(inp.get("command", ""), text)
                if new is not text:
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


class UsageLogger(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        try:
            for k in ("system", "messages", "tools"):
                if k in data:
                    _strip_cache_control(data[k])
            _strip_private(data.get("messages"))
            if not _is_safety_check(data):
                await _text_instead_of_pictures(data.get("messages"))
            if data.get("model") in ("auto", "auto-fast", "auto-agent"):
                msgs = data.get("messages")
                if isinstance(msgs, list):
                    _filter_outputs(msgs)
                    _trim_history(msgs)       # every token counts against the free quota
                    _dedupe_outputs(msgs)
                    _add_fix_hints(msgs)
            if data.get("model") in ("auto", "auto-fast", "auto-agent"):
                job = _job(data)
                task = _task_key(data)
                _learn_from_last_step(task, data.get("messages"))
                data["model"] = _choose(data, job, task)
                _remember_job(data.get("litellm_call_id"), job, task)
            if str(data.get("model", "")).startswith("local-"):
                # Offline models on this CPU: hidden thinking takes minutes, so switch it off.
                data["thinking"] = {"type": "disabled"}
                data.pop("output_config", None)
                _hide_spaced_cwd(data)
        except Exception:
            pass
        return data

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, True, response_obj, _seconds(start_time, end_time))

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, False)


def _seconds(start, end):
    try:
        return (end - start).total_seconds() if hasattr(end - start, "total_seconds") else float(end - start)
    except Exception:
        return None


usage_logger_instance = UsageLogger()
