"""Unit tests for the translator's own logic (proxy/usage_logger.py). No LiteLLM, no keys, no internet.

    python3 -m unittest discover -s tests -v
"""
import asyncio
import copy
import json
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _setup  # noqa: E402,F401  (fake keys and an empty records folder, before the translator is imported)
import usage_logger as ul  # noqa: E402

TOOLS = [{"name": "Bash", "description": "Run a command", "input_schema": {"type": "object"}}]
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


def picture(data=PNG):
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}}


def bash_step(i, command, output, is_error=False):
    """One tool step: the AI runs a command (assistant) and gets its output (user)."""
    result = {"type": "tool_result", "tool_use_id": f"t{i}", "content": output}
    if is_error:
        result["is_error"] = True
    return [{"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": "Bash", "input": {"command": command}}]},
            {"role": "user", "content": [result]}]


def log_lines():
    try:
        with open(ul.LOG_PATH) as f:
            return [json.loads(x) for x in f if x.strip()]
    except OSError:
        return []


def run(coro):
    return asyncio.run(coro)


class Base(unittest.TestCase):
    def setUp(self):
        _setup.reset_state(ul)
        self._no_key = set(ul._NO_KEY)

    def tearDown(self):
        ul._NO_KEY.clear()
        ul._NO_KEY.update(self._no_key)
        _setup.reset_state(ul)


class JobTest(Base):
    def req(self, **kw):
        return {"model": "auto", "messages": [{"role": "user", "content": "hello"}], "tools": TOOLS, **kw}

    def test_jobs(self):
        self.assertEqual(ul._job(self.req()), "main")
        self.assertEqual(ul._job(self.req(model="auto-fast")), "fast")
        self.assertEqual(ul._job(self.req(tools=None)), "write")
        self.assertEqual(ul._job(self.req(model="auto-agent")), "agent")
        self.assertEqual(ul._job(self.req(model="auto-plan")), "plan")
        self.assertEqual(ul._job(self.req(model="auto-agent", system="You are a fast code explorer.")), "explore")
        self.assertEqual(ul._job(self.req(tools=None, system="You are a security monitor for an AI agent.")), "check")
        self.assertEqual(ul._job(self.req(messages=[{"role": "user", "content": [picture(), {"type": "text", "text": "?"}]}])), "vision")
        failed = [{"role": "user", "content": "run it"}] + bash_step(1, "python3 a.py", "Traceback (most recent call last):\nValueError: x")
        self.assertEqual(ul._job(self.req(messages=failed)), "fix")
        self.assertEqual(ul._job(self.req(), tokens=ul.LONG_TOKENS + 1), "long")

    def test_a_big_screenshot_is_not_a_long_conversation(self):
        data = self.req(messages=[{"role": "user", "content": [picture("A" * 1_400_000), {"type": "text", "text": "what is this?"}]}])
        tokens = ul._estimate_tokens(data)
        self.assertLess(tokens, 5000)                     # was ~350,000 when base64 was counted as text
        self.assertEqual(ul._job(data, tokens), "vision")

    def test_text_in_other_scripts_is_not_overcounted(self):
        bengali = "আমি বাংলায় গান গাই " * 600
        tokens = ul._estimate_tokens({"messages": [{"role": "user", "content": bengali}]})
        self.assertLess(tokens, len(bengali))            # \\u escapes made it ~15,000; real text is ~8,000
        self.assertGreater(tokens, len(bengali) / 4)

    def test_task_key_tells_conversations_apart(self):
        notes = "# Project notes (CLAUDE.md)\n" + "Use tabs. " * 600
        a = {"messages": [{"role": "user", "content": notes + "\nfix the login bug"}]}
        b = {"messages": [{"role": "user", "content": notes + "\nadd a dark mode"}]}
        self.assertNotEqual(ul._task_key(a), ul._task_key(b))
        later = {"messages": a["messages"] + [{"role": "assistant", "content": "ok"}, {"role": "user", "content": "next"}]}
        self.assertEqual(ul._task_key(a), ul._task_key(later))


class ChoiceTest(Base):
    def test_plan_picks_a_strong_coder(self):
        data = {"model": "auto-plan", "messages": [{"role": "user", "content": "plan it"}]}
        chosen = ul._choose(data, "plan", None, 1000)
        self.assertGreaterEqual(ul.STRENGTHS[chosen]["code"], 4)     # strongest coder, not a speed pick
        self.assertEqual(ul._job(data), "plan")

    def test_providers_without_a_key_are_never_chosen(self):
        ul._NO_KEY.update({"munito", "gemini"})
        data = {"model": "auto", "messages": [{"role": "user", "content": "x"}], "tools": TOOLS}
        for job in ul.JOBS:
            chosen = ul._choose(data, job, None, 100)
            self.assertNotIn(ul.PROVIDER[chosen], ("munito", "gemini"), job)
            for n in ul._fallbacks(job, chosen, 100, {}):
                self.assertNotIn(ul.PROVIDER[n], ("munito", "gemini"), (job, n))

    def test_fallbacks_fit_the_request(self):
        for job in ul.JOBS:
            chosen = ul._choose({"model": "auto", "messages": []}, job, None, 1000)
            fb = ul._fallbacks(job, chosen, 1000, {})
            self.assertNotIn(chosen, fb)
            self.assertLessEqual(len(fb), ul.MAX_FALLBACKS)
            self.assertGreaterEqual(len(fb), 2, job)
            provs = [ul.PROVIDER[n] for n in [chosen] + fb]
            self.assertTrue(all(provs.count(p) <= 2 for p in provs), (job, provs))
        self.assertTrue(all(ul.STRENGTHS[n]["see"] > 0 for n in ul._fallbacks("vision", "vision-gemini", 1000, {})))
        big = 300_000
        self.assertTrue(all(ul.STRENGTHS[n]["ctx"] * 1000 >= big * 1.2 for n in ul._fallbacks("long", "gemini-lite", big, {})))

    def test_busy_and_used_up_models_are_left_out(self):
        ul._busy_until["munito-glm"] = time.time() + 60
        fb = ul._fallbacks("main", "munito-deepseek", 1000, {"gemini-lite": time.time() + 999})
        self.assertNotIn("munito-glm", fb)
        self.assertNotIn("gemini-lite", fb)

    def test_when_everything_is_busy_the_best_busy_ones_are_still_tried(self):
        for n in ul.STRENGTHS:
            ul._busy_until[n] = time.time() + 60
        fb = ul._fallbacks("main", "munito-deepseek", 1000, {"nova": time.time() + 999})
        self.assertEqual(len(fb), 2)
        self.assertFalse(any(ul.PROVIDER[n] == "nova" for n in fb))

    def test_the_task_stays_on_its_model(self):
        data = {"model": "auto", "messages": [{"role": "user", "content": "task"}], "tools": TOOLS}
        task = ul._task_key(data)
        ul._remember_job("c1", "main", task)
        ul._remember_good("c1", "munito-glm", True)
        self.assertEqual(ul._choose(data, "main", task, 100), "munito-glm")
        ul._busy_until["munito-glm"] = time.time() + 60
        self.assertNotEqual(ul._choose(data, "main", task, 100), "munito-glm")


class FailureRecordTest(Base):
    def test_a_size_in_an_error_is_not_a_daily_limit(self):
        err = ul._error_text(429, "RateLimitError", "Request too large: 211130 tokens", "zai", "glm-flash")
        self.assertNotIn("daily-limit", err)
        self.assertEqual(ul._load_used_up(), {})
        err = ul._error_text(429, "RateLimitError", '{"error": {"code": "1113", "message": "quota"}}', "zai", "glm-flash")
        self.assertTrue(err.endswith("daily-limit"))
        self.assertIn("glm-flash", ul._load_used_up())

    def test_every_fallback_attempt_is_recorded_once(self):
        ul._remember_job("c1", "fix", "task1")
        first = {"model_group": "munito-deepseek", "model": "hosted_vllm/x", "exception_type": "ServiceUnavailableError",
                 "exception_string": "litellm.ServiceUnavailableError: 503 overloaded"}
        hop2 = {"litellm_call_id": "c1", "litellm_metadata": {"model_group": "munito-glm", "previous_models": [first]}}
        ul._note_attempt({"litellm_call_id": "c1", "litellm_metadata": {"model_group": "munito-deepseek", "previous_models": []}})
        ul._note_attempt(hop2)
        ul._note_attempt(hop2)                           # LiteLLM calls the hook twice per attempt
        ul._write({"litellm_call_id": "c1", "standard_logging_object": {   # LiteLLM's own report of the first failure
            "model_group": "munito-deepseek", "custom_llm_provider": "hosted_vllm", "error_str": "503 overloaded",
            "error_information": {"error_code": "503", "error_class": "ServiceUnavailableError"}}}, False)
        second = {"model_group": "munito-glm", "exception_type": "RateLimitError", "exception_string": "429 Too Many Requests"}
        ul._note_attempt({"litellm_call_id": "c1", "litellm_metadata": {"model_group": "gemini-lite", "previous_models": [first, second]}})
        last_error = type("ServiceUnavailableError", (Exception,), {})("gemini is down")
        ul._request_failed("c1", last_error)
        lines = log_lines()
        self.assertEqual([(x["group"], x["ok"]) for x in lines],
                         [("munito-deepseek", False), ("munito-glm", False), ("gemini-lite", False)])
        self.assertEqual([x["err"] for x in lines], ["503 ServiceUnavailableError", "429 RateLimitError", "503 ServiceUnavailableError"])
        self.assertTrue(all(x.get("kind") == "fix" for x in lines))
        for n in ("munito-deepseek", "munito-glm", "gemini-lite"):
            self.assertFalse(ul._available(n, {}), n)
        self.assertNotIn("c1", ul._HOPS)

    def test_an_answer_after_fallbacks_is_recorded(self):
        ul._remember_job("c2", "main", "t2")
        ul._note_attempt({"litellm_call_id": "c2", "litellm_metadata": {"model_group": "nova-lite", "previous_models": [
            {"model_group": "munito-glm", "exception_type": "Timeout", "exception_string": "timed out"}]}})
        ul._write({"litellm_call_id": "c2", "standard_logging_object": {"model_group": "nova-lite", "custom_llm_provider": "hosted_vllm",
                                                                         "prompt_tokens": 10, "completion_tokens": 2}}, True)
        self.assertEqual([(x["group"], x["ok"], x["err"]) for x in log_lines()],
                         [("munito-glm", False, "408 Timeout"), ("nova-lite", True, "")])
        self.assertNotIn("c2", ul._HOPS)
        self.assertEqual(ul._last_good["t2"], "nova-lite")


class FilterTest(Base):
    def test_pytest_keeps_failures_and_summary(self):          # the same check as in the CI workflow
        out = "\n".join([f"t.py::test_{i} PASSED" for i in range(200)] + ["t.py::test_x FAILED", "E   assert 1 == 2", "1 failed, 200 passed"])
        f = ul._filter_output("python -m pytest -v", out)
        self.assertIn("test_x FAILED", f)
        self.assertIn("assert 1 == 2", f)
        self.assertIn("1 failed, 200 passed", f)
        self.assertLess(len(f), len(out) / 4)

    def test_search_results_name_each_file_once(self):
        out = "\n".join(f"src/app/module{f}.py:{10 + i}:    total = compute_total(items, {i})" for f in range(3) for i in range(15))
        g = ul._filter_output("grep -rn compute_total src", out)
        self.assertLess(len(g), len(out) * 0.9)
        self.assertEqual(g.count("compute_total"), 45)
        self.assertIn("src/app/module0.py:", g.split("\n"))
        self.assertIn("  24:     total = compute_total(items, 14)", g.split("\n"))

    def test_log_lines_with_times_are_not_search_results(self):
        out = "\n".join(f"2026-12-16 12:{i % 60:02d}:01 ERROR worker {i} failed to connect" for i in range(80))
        self.assertEqual(ul._filter_output("grep ERROR app.log", out), out)

    def test_path_lists_one_line_per_folder(self):
        paths = [f"./src/components/widgets/Widget{i}.tsx" for i in range(50)] + [f"./src/utils/helper{i}.ts" for i in range(20)]
        g = ul._filter_output("find . -name '*.ts*'", "\n".join(paths))
        self.assertIn("./src/components/widgets/ (50): Widget0.tsx, Widget1.tsx", g)
        self.assertIn("./src/utils/ (20): helper0.ts", g)
        for p in paths:
            folder, _, name = p.rpartition("/")
            self.assertIn(name, g)

    def test_library_frames_are_folded_and_the_error_kept(self):
        lib = "".join(f'  File "/home/me/proj/.venv/lib/python3.12/site-packages/requests/adapters{i}.py", line {i}, in send\n'
                      f"    return self._send_inner(request, timeout=timeout, verify=verify, proxies=proxies)\n" for i in range(12))
        tb = ('Traceback (most recent call last):\n  File "/home/me/proj/app.py", line 10, in <module>\n    main()\n'
              '  File "/home/me/proj/app.py", line 6, in main\n    requests.get(url)\n' + lib +
              "requests.exceptions.ConnectionError: HTTPSConnectionPool(host='x', port=443): Max retries exceeded")
        f = ul._filter_output("python3 app.py", tb)
        self.assertIn('File "/home/me/proj/app.py", line 6, in main', f)
        self.assertIn("adapters0.py", f)
        self.assertIn("adapters11.py", f)
        self.assertNotIn("adapters5.py", f)
        self.assertIn("frames inside installed Python libraries hidden", f)
        self.assertTrue(f.rstrip().endswith("Max retries exceeded"))

    def test_json_is_written_compactly_and_stays_the_same_data(self):
        obj = {"items": [{"id": i, "name": f"item {i}", "tags": ["a", "b"]} for i in range(30)], "total": 30}
        out = json.dumps(obj, indent=2)
        f = ul._filter_output("curl -s localhost:8080/api", out)
        self.assertLess(len(f), len(out) * 0.6)
        self.assertEqual(json.loads(f), obj)

    def test_short_or_unknown_output_is_left_alone(self):
        self.assertEqual(ul._filter_output("ls", "a.py\nb.py"), "a.py\nb.py")
        prose = "\n".join(f"Line {i} of a story about a dragon who liked tea." for i in range(100))
        self.assertEqual(ul._filter_output("cat story.txt", prose), prose)

    def test_lost_error_lines_are_put_back(self):
        new = ul._recover_critical("ok\nnpm ERR! missing script: build\nmore", "ok\nmore")
        self.assertIn("npm ERR! missing script: build", new)


class SecretTest(Base):
    KEY = "sk-proj-" + "Ab1" * 15

    def test_env_listing(self):
        out = "\n".join([f"OPENAI_API_KEY={self.KEY}", "PATH=/usr/bin:/bin", "DB_PASSWORD=correct-horse-battery",
                         "SHORT_TOKEN=abc", "MAX_TOKENS=4096", "HOME=/home/me", "PWD=/home/me/project"])
        f = ul._filter_output("env", out)
        self.assertNotIn(self.KEY[8:], f)
        self.assertNotIn("correct-horse-battery", f)
        self.assertIn("DB_PASSWORD=…[secret hidden by TokenQuest", f)       # a password shows no letters at all
        self.assertIn("OPENAI_API_KEY=sk-p…[secret hidden", f)              # a known key format shows which kind it is
        for kept in ("PATH=/usr/bin:/bin", "SHORT_TOKEN=abc", "MAX_TOKENS=4096", "PWD=/home/me/project"):
            self.assertIn(kept, f)

    def test_keys_urls_and_private_keys_anywhere(self):
        out = (f"config.py:3:client = Client(api_key='{self.KEY}')\n"
               "db.py:1:URL = 'postgres://admin:hunter2secret@db.example.com/app'\n"
               "-----BEGIN RSA PRIVATE KEY-----\nMIIEow\nabc\n-----END RSA PRIVATE KEY-----")
        f = ul._filter_output("grep -rn api_key .", out)
        self.assertNotIn(self.KEY[8:], f)
        self.assertNotIn("hunter2secret", f)
        self.assertNotIn("MIIEow", f)
        self.assertIn("postgres://admin:[password hidden by TokenQuest]@db.example.com", f)

    def test_ordinary_words_and_read_files_are_not_touched(self):
        prose = "Remember to change your password every month. The token count is 400."
        self.assertEqual(ul._filter_output("cat notes.txt", prose), prose)
        msgs = [{"role": "assistant", "content": [{"type": "tool_use", "id": "r", "name": "Read", "input": {"file_path": ".env"}}]},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "r", "content": f"KEY={self.KEY}\n"}]}]
        before = copy.deepcopy(msgs)
        ul._filter_outputs(msgs)
        self.assertEqual(msgs, before)                    # the AI needs a file's real contents to edit it


class PastedPictureTest(Base):
    def chat(self, later_typed):
        msgs = [{"role": "user", "content": [picture(), {"type": "text", "text": "this is the screen"}]},
                {"role": "assistant", "content": "I see it."}]
        for i in range(later_typed):
            msgs += [{"role": "user", "content": f"message {i}"}, {"role": "assistant", "content": "ok"}]
        return msgs[:-1]

    def test_retired_after_two_more_typed_messages(self):
        self.assertEqual(ul._old_pasted_media(self.chat(1)), [])
        msgs = self.chat(2)
        self.assertEqual(len(ul._old_pasted_media(msgs)), 1)
        again = copy.deepcopy(msgs)
        run(ul._retire_old_pastes(msgs))
        run(ul._retire_old_pastes(again))
        self.assertEqual(msgs, again)                     # the same note every time: the provider's cache keeps working
        self.assertEqual(msgs[0]["content"][0]["type"], "text")
        self.assertIn("removed by TokenQuest", msgs[0]["content"][0]["text"])
        self.assertFalse(ul._has_image(msgs))
        self.assertEqual(ul._job({"model": "auto", "messages": msgs, "tools": TOOLS}), "main")

    def test_tool_steps_are_not_typed_messages(self):
        msgs = [{"role": "user", "content": [picture(), {"type": "text", "text": "fix this"}]}]
        for i in range(5):
            msgs += bash_step(i, "ls", "a.py")
        msgs.append({"role": "user", "content": "thanks"})
        self.assertEqual(ul._old_pasted_media(msgs), [])

    def test_can_be_switched_off(self):
        ul.KEEP_IMAGES = True
        try:
            self.assertEqual(ul._old_pasted_media(self.chat(3)), [])
        finally:
            ul.KEEP_IMAGES = False


class HookTest(Base):
    def hook(self, data):
        return run(ul.UsageLogger().async_pre_call_hook(None, None, data, "anthropic_messages"))

    def test_auto_requests_get_a_model_and_their_own_fallbacks(self):
        data = self.hook({"model": "auto", "messages": [{"role": "user", "content": "hi"}], "tools": TOOLS, "litellm_call_id": "h1"})
        self.assertIn(data["model"], ul.STRENGTHS)
        [(model, fb)] = data["fallbacks"][0].items()
        self.assertEqual(model, data["model"])
        self.assertEqual(fb, ul._fallbacks("main", data["model"], ul._estimate_tokens(data), {}))
        self.assertEqual(ul._JOB_BY_CALL["h1"], "main")

    def test_named_and_offline_models(self):
        data = self.hook({"model": "gemini-lite", "messages": [{"role": "user", "content": "hi"}]})
        self.assertEqual(data["model"], "gemini-lite")
        self.assertNotIn("fallbacks", data)              # config.yaml's own list applies
        data = self.hook({"model": "local-qwen", "messages": [{"role": "user", "content": "hi"}], "thinking": {"type": "enabled"}})
        self.assertEqual(data["thinking"], {"type": "disabled"})

    def test_same_conversation_same_request(self):
        msgs = [{"role": "user", "content": "build it"}]
        for i in range(30):
            msgs += bash_step(i, "npm run build", "\n".join(f"[{j}%] Building CXX object x{j}.o" for j in range(60)) + "\nerror: x", i % 7 == 0)
        a = self.hook({"model": "auto", "messages": copy.deepcopy(msgs), "tools": TOOLS})
        b = self.hook({"model": "auto", "messages": copy.deepcopy(msgs), "tools": TOOLS})
        self.assertEqual(json.dumps(a["messages"]), json.dumps(b["messages"]))
        self.assertLess(len(json.dumps(a["messages"])), len(json.dumps(msgs)) / 2)


class PolicyTest(Base):
    def setUp(self):
        super().setUp()
        self.path = os.path.join(ul.STATE_DIR, "policy.py")
        os.environ["CLAUDE_FREE_POLICY"] = self.path

    def tearDown(self):
        os.environ.pop("CLAUDE_FREE_POLICY", None)
        try:
            os.remove(self.path)
        except OSError:
            pass
        super().tearDown()

    def write(self, code):
        with open(self.path, "w") as f:
            f.write(code)
        t = time.time() + len(ul._POLICY_CACHE) + (ul._POLICY_CACHE.get("mtime") or 0) % 7 + 1
        os.utime(self.path, (t, t))                       # a new time, so it is read again

    def hook(self, text="hi"):
        return run(ul.UsageLogger().async_pre_call_hook(None, None, {"model": "auto", "tools": TOOLS,
                                                                     "messages": [{"role": "user", "content": text}]},
                                                                    "anthropic_messages"))

    def test_set_model_deny_and_reload(self):
        self.write("def before_request(ctx):\n"
                   "    if ctx.job == 'main' and 'nova' in str(ctx.messages):\n"
                   "        ctx.set_model('nova-lite')\n"
                   "    if 'secret' in str(ctx.messages):\n"
                   "        ctx.deny('not this one')\n")
        data = self.hook("use nova please")
        self.assertEqual(data["model"], "nova-lite")
        self.assertEqual(list(data["fallbacks"][0]), ["nova-lite"])
        self.assertNotIn("nova-lite", data["fallbacks"][0]["nova-lite"])
        with self.assertRaises(ul._PolicyDeny) as e:
            self.hook("a secret")
        self.assertIn("not this one", str(e.exception))
        self.write("def before_request(ctx):\n    ctx.add_context('Answer briefly.')\n")
        data = self.hook("use nova please")
        self.assertNotEqual(data["model"], "nova-lite")
        self.assertIn("Answer briefly.", data["system"])

    def test_a_broken_policy_changes_nothing(self):
        self.write("def before_request(ctx)\n    return\n")          # a mistake: no colon
        data = self.hook()
        self.assertIn(data["model"], ul.STRENGTHS)
        with open(os.path.join(ul.STATE_DIR, "policy.log")) as f:
            self.assertIn("LOAD ERROR", f.read())
        self.write("def before_request(ctx):\n    raise RuntimeError('oops')\n")
        self.assertIn(self.hook()["model"], ul.STRENGTHS)

    def test_after_response_sees_the_job(self):
        ul._remember_job("r1", "fix")
        ctx = ul._PolicyRespCtx({"litellm_call_id": "r1", "standard_logging_object": {"model_group": "munito-glm"}}, None, True)
        self.assertEqual((ctx.job, ctx.model, ctx.ok), ("fix", "munito-glm", True))


if __name__ == "__main__":
    unittest.main()
