"""Imported by every test module BEFORE proxy/usage_logger.py: the translator reads these when it is imported.

Every provider gets a fake key (none is real, nothing goes to the internet), and the translator's records
(usage.log, learned.json, used-up.json) go to a new empty folder instead of ~/.claude-free, so what was learned
on this computer can't change the results and the tests never touch your own records.
"""
import os
import sys
import tempfile

FAKE_KEYS = {k + "_API_KEY": "test-not-a-key" for k in ("MUNITO", "GEMINI", "ZAI", "OPENROUTER", "GROQ", "CLOUDFLARE", "NOVA", "KILO")}
FAKE_KEYS["CF_AI_BASE"] = "http://127.0.0.1:9/accounts/test/ai/v1"

if "usage_logger" in sys.modules:
    raise RuntimeError("tests/_setup.py must be imported before usage_logger")
os.environ.update(FAKE_KEYS)
os.environ["CLAUDE_FREE_DIR"] = tempfile.mkdtemp(prefix="tq-unit-")
for var in ("CLAUDE_FREE_POLICY", "CODEX_POLICY", "CLAUDE_FREE_KEEP_IMAGES"):
    os.environ.pop(var, None)
os.environ["CLAUDE_FREE_OCR_FIRST"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "proxy"))


def reset_state(ul):
    """Forget everything the translator noted at run time (busy models, last good model, learning, records)."""
    for d in (ul._busy_until, ul._strikes, ul._provider_fails, ul._provider_busy, ul._provider_strikes, ul._last_good,
              ul._pending_step, ul._HOPS, ul._JOB_BY_CALL, ul._TASK_BY_CALL, ul._pasted_text, ul._POLICY_CACHE):
        d.clear()
    ul._POLICY_CACHE.update(path=None, mtime=None, mod=None)
    ul._learned.clear()
    ul._learned["models"] = {}
    for f in (ul.LOG_PATH, ul.USED_UP_FILE, ul.LEARN_FILE, os.path.join(ul.STATE_DIR, "policy.log")):
        try:
            os.remove(f)
        except OSError:
            pass
