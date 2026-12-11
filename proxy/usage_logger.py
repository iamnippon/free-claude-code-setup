"""Usage logger for the claude-free translator (LiteLLM).

Writes one JSON line per model attempt to ~/.claude-free/usage.log:
time, model asked for (group), provider, real model, tokens, ok/failed, short error.
No keys and no message contents are recorded.
"""
import asyncio
import datetime as dt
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
            elif "Rate limit exceeded for free models" in msg:   # Kilo: 200 free requests/hour per internet address
                err = err + " hourly-limit"
                _mark_used_up(slo.get("custom_llm_provider") or "", slo.get("model_group") or "")
        if not ok:
            _mark_busy(slo.get("model_group") or "", err)
        else:
            _mark_ok(slo.get("model_group") or "")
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
    "main":   ["munito-deepseek", "munito-glm", "gemini-lite", "glm-flash", "munito-deepseek-v4", "nova-lite",
               "nemotron-ultra", "kilo-nemotron", "cf-oss-120b", "kilo-muse", "openrouter-free", "nemotron-fast", "kilo-auto"],
    "vision": ["vision-gemini", "munito-qwen", "nova-pro", "kilo-muse", "gemma", "openrouter-free"],    # request contains an image
    "long":   ["gemini-lite", "munito-deepseek", "munito-glm", "glm-flash", "nova-lite", "kilo-muse"],   # very long conversation
    # Claude Code background jobs (titles, summaries). Groq last: it rejects some of these requests (400).
    "fast":   ["munito-glm", "glm-flash-quick", "gemini-lite", "nova-lite", "groq-oss-20b"],
    # auto mode's safety check before a command runs: a big prompt but a yes/no answer, so a capable
    # mid-tier model (not Groq: its free tier takes only small requests). Keeps the main model's quota.
    "check":  ["munito-glm", "gemini-lite", "munito-deepseek-v4", "glm-flash", "munito-deepseek", "nova-lite", "cf-oss-120b", "kilo-muse"],
    # sub-agents (e.g. the explorer): good mid-tier models, so the main model's quota lasts longer
    "agent":  ["munito-glm", "munito-deepseek-v4", "gemini-lite", "glm-flash", "munito-deepseek", "nova-lite",
               "nemotron-ultra", "kilo-muse", "kilo-nemotron", "cf-oss-120b", "openrouter-free"],
}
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


def _mark_busy(group, err):
    if not group or "daily-limit" in err or "hourly-limit" in err or "RouterRateLimitError" in err:   # the router's own cooldown is not a new failure
        return
    if any(x in err for x in _FAIL_SIGNS):
        _strikes[group] = _strikes.get(group, 0) + 1
        _busy_until[group] = time.time() + min(BUSY_MAX, BUSY_FIRST * 2 ** (_strikes[group] - 1))


def _mark_ok(group):
    _strikes.pop(group, None)
    _busy_until.pop(group, None)


def _available(name, used_up):
    base = name.replace("-quick", "")
    if _busy_until.get(name, 0) > time.time():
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
                _trim_history(data.get("messages"))
                data["model"] = _choose(data)
            if str(data.get("model", "")).startswith("local-"):
                # Offline models on this CPU: hidden thinking takes minutes, so switch it off.
                data["thinking"] = {"type": "disabled"}
                data.pop("output_config", None)
                _hide_spaced_cwd(data)
        except Exception:
            pass
        return data

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, True, response_obj)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, False)


usage_logger_instance = UsageLogger()
