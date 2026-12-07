"""Usage logger for the claude-free translator (LiteLLM).

Writes one JSON line per model attempt to ~/.claude-free/usage.log:
time, model asked for (group), provider, real model, tokens, ok/failed, short error.
No keys and no message contents are recorded.
"""
import json
import os
import time

from litellm.integrations.custom_logger import CustomLogger

LOG_PATH = os.path.expanduser("~/.claude-free/usage.log")
MAX_BYTES = 5 * 1024 * 1024  # rotate at 5 MB (keeps one old file)


def _write(kwargs, ok):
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
            elif "PerDay" in msg or "per-day" in msg or "per day" in msg:
                err = err + " daily-limit"
        line = {
            "t": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "group": slo.get("model_group") or "",
            "provider": slo.get("custom_llm_provider") or "",
            "model": slo.get("model") or kwargs.get("model") or "",
            "in": slo.get("prompt_tokens") or 0,
            "out": slo.get("completion_tokens") or 0,
            "ok": ok,
            "err": err,
        }
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > MAX_BYTES:
            os.replace(LOG_PATH, LOG_PATH + ".1")
        fd = os.open(LOG_PATH, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        with os.fdopen(fd, "a") as f:
            f.write(json.dumps(line) + "\n")
    except Exception:
        pass  # logging must never break a request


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


class UsageLogger(CustomLogger):
    async def async_pre_call_hook(self, user_api_key_dict, cache, data, call_type):
        try:
            for k in ("system", "messages", "tools"):
                if k in data:
                    _strip_cache_control(data[k])
            if str(data.get("model", "")).startswith("local-"):
                # Offline models on this CPU: hidden thinking takes minutes, so switch it off.
                data["thinking"] = {"type": "disabled"}
                data.pop("output_config", None)
        except Exception:
            pass
        return data

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, True)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        _write(kwargs, False)


usage_logger_instance = UsageLogger()
