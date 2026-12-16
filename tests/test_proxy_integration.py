"""The real translator (LiteLLM + proxy/usage_logger.py + proxy/config.yaml) against a fake provider.

No keys and no internet: every model in config.yaml is pointed at tests/fake_provider.py, which answers "ok"
or fails on request. Needs LiteLLM: TokenQuest's own (~/.local/share/claude-free-proxy/venv) or TQ_LITELLM=path.
Skipped when there is none.

    python3 -m unittest tests.test_proxy_integration -v

The tests share one translator and run in order (test_01, test_02, ...): a model that failed in one test is
still "busy" in the next, as it would be in real use.
"""
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (fake keys and an empty records folder, before the translator is imported)
import usage_logger as ul  # noqa: E402  (only its tables are used here; LiteLLM is not needed for that)


def _litellm():
    for path in (os.environ.get("TQ_LITELLM"), os.path.expanduser("~/.local/share/claude-free-proxy/venv/bin/litellm")):
        if path and os.path.exists(path):
            return path
    return None


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _test_config(src, fake_port):
    """config.yaml with every model pointed at the fake provider (same names, same fallbacks, same settings)."""
    def repl(m):
        name, comment, params = m.group(1), m.group(2), m.group(3)
        extra = ", use_chat_completions_api: true" if "use_chat_completions_api: true" in params else ""
        return (f"  - model_name: {name}{comment}\n    litellm_params: {{model: \"hosted_vllm/{name}\", "
                f"api_base: \"http://127.0.0.1:{fake_port}/v1\", api_key: x, timeout: 20{extra}}}")
    out, n = re.subn(r"  - model_name: (\S+)([^\n]*)\n    litellm_params: (\{[^\n]*\})", repl, src)
    assert n >= 20, "config.yaml format changed: update _test_config"
    return out


TOOLS = [{"name": "Bash", "description": "Run a command", "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}}}]
PNG = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


@unittest.skipUnless(_litellm(), "LiteLLM not found (install TokenQuest or set TQ_LITELLM)")
class TranslatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _setup.reset_state(ul)         # the translator started below starts with nothing noted either
        cls.tmp = tempfile.mkdtemp(prefix="tq-test-")
        cls.home = os.path.join(cls.tmp, "home")
        cls.state = os.path.join(cls.tmp, "state")       # CLAUDE_FREE_DIR (the Codex Edition uses its own)
        os.makedirs(cls.home)
        os.makedirs(cls.state)
        cls.calls = os.path.join(cls.tmp, "calls.jsonl")
        cls.policy = os.path.join(cls.tmp, "policy.py")
        cls.fake = subprocess.Popen([sys.executable, os.path.join(REPO, "tests", "fake_provider.py"), "0", cls.calls],
                                    stdout=subprocess.PIPE, text=True)
        fake_port = int(cls.fake.stdout.readline().split()[1])
        with open(os.path.join(REPO, "proxy", "config.yaml")) as f:
            cfg = _test_config(f.read(), fake_port)
        with open(os.path.join(cls.tmp, "config.yaml"), "w") as f:
            f.write(cfg)
        shutil.copy(os.path.join(REPO, "proxy", "usage_logger.py"), cls.tmp)
        cls.port = _free_port()
        env = {"HOME": cls.home, "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LITELLM_MASTER_KEY": "sk-test",
               "LITELLM_LOCAL_MODEL_COST_MAP": "True", "LITELLM_TELEMETRY": "False", "LITELLM_LOG": "ERROR",
               "NO_DOCS": "True", "CLAUDE_FREE_DIR": cls.state, "CLAUDE_FREE_POLICY": cls.policy,
               "CLAUDE_FREE_OCR_FIRST": "0", **_setup.FAKE_KEYS}
        cls.proxy_log = open(os.path.join(cls.tmp, "proxy.log"), "w")
        cls.proxy = subprocess.Popen([_litellm(), "--config", os.path.join(cls.tmp, "config.yaml"), "--host", "127.0.0.1",
                                      "--port", str(cls.port)], env=env, cwd=cls.tmp, stdout=cls.proxy_log,
                                     stderr=subprocess.STDOUT)
        t0 = time.time()
        while True:
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{cls.port}/health/liveliness", timeout=2)
                break
            except Exception:
                if time.time() - t0 > 120 or cls.proxy.poll() is not None:
                    cls.tearDownClass()
                    raise RuntimeError("translator did not start:\n" + open(os.path.join(cls.tmp, "proxy.log")).read()[-3000:])
                time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        for p in (cls.proxy, cls.fake):
            try:
                p.send_signal(signal.SIGINT)
                p.wait(10)
            except Exception:
                p.kill()
        cls.fake.stdout.close()
        cls.proxy_log.close()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # --- helpers ---
    def setUp(self):
        self.set_failing()

    def set_failing(self, *lines):
        with open(self.calls + ".fail", "w") as f:
            f.write("".join(ln + "\n" for ln in lines))

    def lines(self, path):
        try:
            with open(path) as f:
                return [json.loads(x) for x in f if x.strip()]
        except OSError:
            return []

    def send(self, messages, model="auto", stream=False, tools=True, path="/v1/messages", body=None):
        """Send one request; returns (status, text, models the provider was asked for, new usage.log lines)."""
        if body is None:
            body = {"model": model, "max_tokens": 200, "stream": stream, "messages": messages}
            if tools:
                body["tools"] = TOOLS
        n_calls, n_log = len(self.lines(self.calls)), len(self.lines(os.path.join(self.state, "usage.log")))
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", json.dumps(body).encode(),
                                     {"x-api-key": "sk-test", "authorization": "Bearer sk-test",
                                      "content-type": "application/json", "anthropic-version": "2023-06-01"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                status, text = r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            status, text = e.code, e.read().decode()
            e.close()
        time.sleep(0.6)               # usage.log is written just after the answer
        calls = [c["model"] for c in self.lines(self.calls)[n_calls:]]
        log = self.lines(os.path.join(self.state, "usage.log"))[n_log:]
        return status, text, calls, log

    def last_body(self):
        with open(self.calls + ".last") as f:
            return f.read()

    def assert_each_failure_logged_once(self, calls, log, answered_by=None):
        failed = [c for c in calls if c != answered_by]
        logged = [x["group"] for x in log if not x["ok"]]
        self.assertEqual(sorted(logged), sorted(set(failed)), f"calls={calls} log={log}")

    # --- tests ---
    def test_01_auto_request_is_routed_and_logged(self):
        status, text, calls, log = self.send([{"role": "user", "content": "task 01: say ok"}])
        self.assertEqual(status, 200, text)
        best = ul._choose({"model": "auto", "messages": [{"role": "user", "content": "x"}], "tools": TOOLS}, "main", None, 100)
        self.assertEqual(calls, [best])
        self.assertEqual([(x["group"], x["ok"]) for x in log], [(best, True)])
        self.assertTrue(os.path.exists(os.path.join(self.state, "usage.log")), "usage.log belongs in CLAUDE_FREE_DIR")
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude-free", "usage.log")))

    def test_02_every_failed_attempt_is_logged_and_then_skipped(self):
        expected = ["munito-deepseek", "munito-glm", "gemini-lite", "nova-lite"]
        self.assertEqual(ul._fallbacks("main", "munito-deepseek", 100, {})[:3], expected[1:])
        self.set_failing(*expected[:3])
        status, text, calls, log = self.send([{"role": "user", "content": "task 02: say ok"}], stream=True)
        self.assertEqual(status, 200, text)
        self.assertEqual(calls, expected)
        self.assert_each_failure_logged_once(calls, log, answered_by="nova-lite")
        self.assertIn(("nova-lite", True), [(x["group"], x["ok"]) for x in log])
        # the next task starts on a model that is not busy (Munito is benched: two of its models failed)
        status, text, calls, log = self.send([{"role": "user", "content": "task 02b: say ok"}])
        self.assertEqual(status, 200, text)
        self.assertEqual(calls, ["nova-lite"])

    def test_03_when_everything_fails_the_request_ends_after_a_few_tries(self):
        self.set_failing(*ul.STRENGTHS)
        status, text, calls, log = self.send([{"role": "user", "content": "task 03: say ok"}])
        self.assertNotEqual(status, 200)
        self.assertGreaterEqual(len(calls), 2)
        self.assertLessEqual(len(calls), 1 + ul.MAX_FALLBACKS, calls)      # no endless walk through fixed chains
        self.assert_each_failure_logged_once(calls, log)
        self.assertTrue(all(x["err"] for x in log if not x["ok"]))

    def test_04_pictures_go_only_to_models_that_can_see(self):
        self.set_failing("vision-gemini")
        msg = [{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": PNG}},
                                            {"type": "text", "text": "task 04: what is in this picture?"}]}]
        status, text, calls, log = self.send(msg)
        self.assertEqual(status, 200, text)
        self.assertTrue(calls)
        for model in calls:
            self.assertGreater(ul.STRENGTHS[model]["see"], 0, f"{model} can't see but got a picture ({calls})")
        self.assertTrue(all(x.get("kind") == "vision" for x in log), log)

    def test_05_an_old_pasted_picture_is_retired(self):
        picture = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": PNG}}
        msgs = [{"role": "user", "content": [picture, {"type": "text", "text": "task 05: this is the screen"}]},
                {"role": "assistant", "content": "I see a blank screen."},
                {"role": "user", "content": "make the title bigger"},
                {"role": "assistant", "content": "Done."},
                {"role": "user", "content": "now run the tests"}]
        status, text, calls, log = self.send(msgs)
        self.assertEqual(status, 200, text)
        self.assertEqual(ul.STRENGTHS[calls[-1]]["see"], 0, f"a coding model should take over, got {calls}")
        self.assertIn("removed by TokenQuest", self.last_body())
        self.assertEqual(self.lines(self.calls)[-1]["images"], 0)
        # a picture in one of the last two typed messages stays
        status, text, calls, log = self.send(msgs[2:4] + [{"role": "user", "content": [picture, {"type": "text", "text": "and this?"}]}])
        self.assertEqual(status, 200, text)
        self.assertGreater(ul.STRENGTHS[calls[-1]]["see"], 0)
        self.assertEqual(self.lines(self.calls)[-1]["images"], 1)

    def test_06_secrets_in_command_output_never_leave_the_computer(self):
        secret = "sk-proj-" + "Ab1" * 15
        env_out = "\n".join([f"OPENAI_API_KEY={secret}", "PATH=/usr/bin:/bin", "HOME=/home/me", "LANG=C.UTF-8",
                             "DB_PASSWORD=correct-horse-battery", "SHELL=/bin/bash"])
        msgs = [{"role": "user", "content": "task 06: what is set?"},
                {"role": "assistant", "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "env"}}]},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t1", "content": env_out}]}]
        status, text, calls, log = self.send(msgs)
        self.assertEqual(status, 200, text)
        body = self.last_body()
        self.assertNotIn(secret[8:], body)
        self.assertNotIn("correct-horse-battery", body)
        self.assertIn("secret hidden by TokenQuest", body)
        self.assertIn("PATH=/usr/bin:/bin", body)

    def test_07_policy_file(self):
        with open(self.policy, "w") as f:
            f.write("def before_request(ctx):\n"
                    "    text = str(ctx.messages)\n"
                    "    if 'forbidden-word' in text:\n"
                    "        ctx.deny('no forbidden words here')\n"
                    "    if 'please-use-nova' in text:\n"
                    "        ctx.set_model('nova-lite')\n"
                    "    ctx.log('before', ctx.requested_model, ctx.job, ctx.model)\n"
                    "def after_response(ctx):\n"
                    "    ctx.log('after', ctx.ok, ctx.model, ctx.job)\n")
        try:
            status, text, calls, log = self.send([{"role": "user", "content": "task 07: forbidden-word"}])
            self.assertNotEqual(status, 200)
            self.assertIn("no forbidden words here", text)
            self.assertEqual(calls, [])
            status, text, calls, log = self.send([{"role": "user", "content": "task 07b: please-use-nova"}])
            self.assertEqual(status, 200, text)
            self.assertEqual(calls, ["nova-lite"])
            with open(os.path.join(self.state, "policy.log")) as f:
                plog = f.read()
            self.assertIn("before auto main nova-lite", plog)
            self.assertIn("after True nova-lite main", plog)
        finally:
            os.remove(self.policy)

    def test_08_codex_responses_requests_still_work(self):
        status, text, calls, log = self.send(None, path="/v1/responses",
                                             body={"model": "auto", "input": "task 08: say ok", "stream": False})
        self.assertEqual(status, 200, text)
        self.assertEqual(len(calls), 1)
        self.assertIn("ok", text)


if __name__ == "__main__":
    unittest.main()
