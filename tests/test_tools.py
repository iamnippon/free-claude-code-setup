"""Tests for the command-line tools in bin/ (project map, Bash safety hook, status line helpers).

    python3 -m unittest discover -s tests -v
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(REPO, "bin")


def load(name):
    """Import a bin/ script as a module without running its main()."""
    path = os.path.join(BIN, name)
    with open(path) as f:
        src = f.read()
    for call in ('\nif __name__ == "__main__":', "\nmain()\n"):
        if call in src:
            src = src[:src.rindex(call)] + "\n"
    mod = type(sys)(name.replace("-", "_"))
    mod.__file__ = path
    exec(compile(src, path, "exec"), mod.__dict__)
    return mod


class MapTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="tq-map-")
        os.makedirs(os.path.join(self.root, "app"))
        os.makedirs(os.path.join(self.root, "tests"))
        files = {
            "app/db.py": "class Database:\n    def query(self, sql):\n        return []\n\n\ndef connect_database(url):\n"
                         "    def helper():\n        pass\n    return Database()\n\n\ndef unused_thing():\n    pass\n",
            "app/users.py": "from app.db import connect_database, Database\n\n\ndef load_user(uid):\n"
                            "    db = connect_database('x')\n    return db.query('select')\n",
            "app/orders.py": "from app.db import connect_database\nfrom app.users import load_user\n\n\n"
                             "def place_order(uid):\n    user = load_user(uid)\n    return connect_database('y')\n",
            "app/web.ts": "import { placeOrder } from './api';\nexport function renderOrderPage(id: string) {\n"
                          "  return placeOrder(id);\n}\nexport const formatPrice = (n: number) => n.toFixed(2);\n",
            "app/api.ts": "export async function placeOrder(id: string) {\n  return fetch('/order/' + id);\n}\n",
            "tests/test_db.py": "from app.db import connect_database\n\ndef test_connect_database():\n"
                                "    assert connect_database('x')\n",
        }
        for rel, text in files.items():
            with open(os.path.join(self.root, rel), "w") as f:
                f.write(text)
        self.map = load("claude-free-map")

    def test_most_used_code_comes_first_with_line_numbers(self):
        lines = self.map.key_code(self.root, seconds=10)
        text = "\n".join(lines)
        self.assertEqual(lines[0], os.path.join("app", "db.py"))       # used by three other files
        self.assertIn("  6: def connect_database(url)", lines)
        self.assertIn("  1: class Database", lines)
        self.assertIn("placeOrder", text)
        self.assertNotIn("helper", text)              # a function inside a function
        self.assertNotIn("unused_thing", text)        # used nowhere
        self.assertNotIn("test_connect_database", text)   # tests use code; they are not listed as key code

    def test_session_map_stays_outside_the_project(self):
        home = tempfile.mkdtemp(prefix="tq-home-")
        out = subprocess.run([sys.executable, os.path.join(BIN, "claude-free-map"), "--session"],
                             input=json.dumps({"cwd": self.root}), capture_output=True, text=True,
                             env={**os.environ, "HOME": home}, timeout=60).stdout
        self.assertIn("A map of this project", out)
        self.assertFalse(os.path.exists(os.path.join(self.root, ".claude")))
        self.assertFalse(os.path.exists(os.path.join(self.root, "CLAUDE.md")))
        [made] = os.listdir(os.path.join(home, ".claude-free", "maps"))
        with open(os.path.join(home, ".claude-free", "maps", made)) as f:
            self.assertIn("## Key code", f.read())

    def test_big_projects_stay_fast(self):
        for i in range(400):
            with open(os.path.join(self.root, "app", f"mod{i}.py"), "w") as f:
                f.write("".join(f"def function_{i}_{j}(x):\n    return connect_database(x)\n\n" for j in range(20)))
        t = time.time()
        lines = self.map.key_code(self.root, seconds=2.5)
        self.assertLess(time.time() - t, 6)
        self.assertLessEqual(sum(len(x) + 1 for x in lines), self.map.KEY_CODE_CHARS + 200)

    def test_budget_flags_and_env(self):
        parse = self.map._parse_budget
        self.assertEqual(parse([], {}), (None, self.map.KEY_CODE_SECONDS))  # None = map's own default
        self.assertEqual(parse(["--budget", "nonsense"], {}), (None, self.map.KEY_CODE_SECONDS))
        small, _ = parse(["--budget", "small"], {})
        medium, _ = parse(["--budget", "Medium"], {})
        large, _ = parse(["--budget", "large"], {})
        self.assertLess(small, medium)
        self.assertLess(medium, large)
        self.assertEqual(parse(["--tokens", "250"], {})[0], 1000)
        self.assertEqual(parse([], {"CLAUDE_FREE_MAP_TOKENS": "500"})[0], 2000)
        self.assertEqual(parse([], {"CLAUDE_FREE_MAP_TOKENS": "junk"}), (None, self.map.KEY_CODE_SECONDS))
        self.assertEqual(parse(["--seconds", "7"], {})[1], 7.0)

    def test_small_budget_writes_less_key_code(self):
        small = "\n".join(self.map.key_code(self.root, seconds=10, budget=2000))
        large = "\n".join(self.map.key_code(self.root, seconds=10, budget=12000))
        self.assertLessEqual(len(small), len(large))
        self.assertLessEqual(len(small), 2200)


class BashHookTest(unittest.TestCase):
    def run_hook(self, command, cwd="/home/me/project"):
        out = subprocess.run([sys.executable, os.path.join(BIN, "claude-free-fixpath")], capture_output=True, text=True,
                             input=json.dumps({"tool_name": "Bash", "cwd": cwd, "tool_input": {"command": command}}), timeout=30).stdout
        return json.loads(out)["hookSpecificOutput"] if out.strip() else {}

    def test_risky_options_ask_first(self):
        for cmd in ("git diff HEAD --output=/home/me/.bashrc", "git log -p --output x.txt", "tree -L 2 -o out.txt",
                    "date -f ~/.ssh/id_rsa", "jq . /etc/passwd", "jq --rawfile k key.txt .", "git diff --no-index /etc/hosts a",
                    "git status; git diff --output=x"):
            self.assertEqual(self.run_hook(cmd).get("permissionDecision"), "ask", cmd)

    def test_normal_use_is_not_slowed_down(self):
        for cmd in ("git diff --stat", "git log --oneline -5", "tree -L 2 src", "date +%F", "cat a.json | jq .name",
                    "jq .scripts package.json", "jq . ./data/x.json", "ls -la"):
            self.assertEqual(self.run_hook(cmd), {}, cmd)

    def test_spaced_project_path_is_fixed(self):
        d = self.run_hook("ls /x/My Docs/src", cwd="/x/My Docs")
        self.assertEqual(d["updatedInput"]["command"], "ls ./src")
        self.assertNotIn("permissionDecision", d)


class BackwardsReadingTest(unittest.TestCase):
    def test_lines_backwards_matches_the_file(self):
        sl = load("claude-free-statusline")
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".jsonl") as f:
            lines = [json.dumps({"n": i, "pad": "é" * (i % 37)}) for i in range(3000)]
            f.write("\n".join(lines))
        for block in (7, 64, 1000, 1 << 18):
            self.assertEqual(list(sl.lines_backwards(f.name, block)), lines[::-1], block)
        os.remove(f.name)

    def test_latest_typed_message_is_found(self):
        tc = load("claude-free-taskcost")
        rows = [{"type": "user", "timestamp": "2026-12-16T10:00:00Z", "message": {"content": "first task"}},
                {"type": "assistant", "timestamp": "2026-12-16T10:00:05Z", "message": {"content": "ok"}},
                {"type": "user", "timestamp": "2026-12-16T10:01:00Z", "message": {"content": "second task"}},
                {"type": "user", "timestamp": "2026-12-16T10:01:10Z", "message": {"content": [{"type": "tool_result", "content": "x"}]}},
                {"type": "user", "timestamp": "2026-12-16T10:01:20Z", "isMeta": True, "message": {"content": "meta"}},
                {"type": "assistant", "timestamp": "2026-12-16T10:02:00Z", "message": {"content": "done"}}]
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".jsonl") as f:
            f.write("\n".join(json.dumps(r) for r in rows) + "\n")
        start, newest = tc.task_span(f.name)
        os.remove(f.name)
        utc = datetime.timezone.utc
        self.assertEqual(start, datetime.datetime(2026, 12, 16, 10, 1, 0, tzinfo=utc))     # the second task
        self.assertEqual(newest, datetime.datetime(2026, 12, 16, 10, 2, 0, tzinfo=utc))    # the newest entry


if __name__ == "__main__":
    unittest.main()
