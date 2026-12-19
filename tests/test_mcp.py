"""Tests for bin/claude-free-mcp: JSON-RPC over stdio against fake state files."""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = os.path.join(REPO, "bin", "claude-free-mcp")


class McpTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.mkdtemp(prefix="tq-mcp-state-")
        self.proxy = tempfile.mkdtemp(prefix="tq-mcp-proxy-")
        today = datetime.date.today().isoformat()
        old = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        entries = [
            {"t": today + "T09:00:00", "group": "nova-lite", "provider": "nova", "model": "m1", "ok": True,
             "in": 100, "out": 50, "cached": 10},
            {"t": today + "T09:05:00", "group": "munito-deepseek", "provider": "munito", "model": "m2", "ok": False,
             "in": 20, "out": 0, "cached": 0},
            {"t": old + "T09:00:00", "group": "nova-lite", "provider": "nova", "model": "m1", "ok": True,
             "in": 999, "out": 999, "cached": 0},
        ]
        with open(os.path.join(self.state, "usage.log"), "w") as f:
            f.write("".join(json.dumps(e) + "\n" for e in entries))
        with open(os.path.join(self.state, "used-up.json"), "w") as f:
            json.dump({"munito": time.time() + 3600, "gone": time.time() - 3600}, f)
        with open(os.path.join(self.state, "learned.json"), "w") as f:
            json.dump({"models": {
                "main|munito-deepseek": {"ok": 0.9, "n_ok": 40, "secs": 3.0, "n_secs": 40},
                "main|nova-lite": {"ok": 0.6, "n_ok": 10, "secs": 9.0, "n_secs": 10},
            }}, f)
        with open(os.path.join(self.proxy, "config.yaml"), "w") as f:
            f.write("model_list:\n  - model_name: nova-lite\n    litellm_params: {model: hosted_vllm/nova-2-lite, api_base: 'x'}\n"
                    "  - model_name: munito-deepseek\n    litellm_params: {model: openai/deepseek-v4, api_key: sk-x}\n")

    def call(self, *messages):
        proc = subprocess.run([sys.executable, MCP], input="".join(json.dumps(m) + "\n" for m in messages),
                              capture_output=True, text=True, timeout=30,
                              env={**os.environ, "CLAUDE_FREE_DIR": self.state, "CLAUDE_FREE_PROXY_DIR": self.proxy})
        self.assertEqual(proc.stderr, "")
        return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]

    def tool(self, name, **args):
        [resp] = self.call({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                            "params": {"name": name, "arguments": args}})
        result = resp["result"]
        self.assertFalse(result.get("isError"))
        return json.loads(result["content"][0]["text"])

    def test_initialize_and_tool_list(self):
        init = self.call({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                          "params": {"protocolVersion": "2025-06-18"}})[0]["result"]
        self.assertEqual(init["protocolVersion"], "2025-06-18")
        self.assertEqual(init["serverInfo"]["name"], "tokenquest")
        names = {t["name"] for t in self.call({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})[0]["result"]["tools"]}
        self.assertEqual(names, {"quota_status", "models", "route_preview", "usage_recent"})

    def test_quota_counts_today_and_used_up(self):
        q = self.tool("quota_status")
        self.assertEqual(q["date"], datetime.date.today().isoformat())
        nova = next(p for p in q["providers"] if p["provider"] == "nova")
        self.assertEqual((nova["requests"], nova["in"], nova["out"]), (1, 100, 50))   # yesterday not counted
        self.assertEqual(list(q["used_up_for_the_day"]), ["munito"])                  # expired one dropped

    def test_models_from_config(self):
        models = {m["name"]: m["backend"] for m in self.tool("models")["models"]}
        self.assertEqual(models["nova-lite"], "hosted_vllm/nova-2-lite")
        self.assertEqual(models["munito-deepseek"], "openai/deepseek-v4")

    def test_route_preview_skips_used_up(self):
        rows = self.tool("route_preview", kind="main")["ranking"]
        self.assertEqual([r["group"] for r in rows], ["nova-lite"])                   # munito is used up
        self.assertEqual(rows[0]["ok_rate"], 0.6)

    def test_usage_recent_limits(self):
        rows = self.tool("usage_recent", limit=2)["entries"]
        self.assertEqual(len(rows), 2)
        self.assertTrue(rows[-1]["ok"])
        self.assertIn("999", json.dumps(rows[-1]))                                    # the last line is yesterday's

    def test_bad_method_and_notification(self):
        responses = self.call({"jsonrpc": "2.0", "method": "notifications/initialized"},
                              {"jsonrpc": "2.0", "id": 7, "method": "no/such"})
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0]["id"], 7)
        self.assertEqual(responses[0]["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
