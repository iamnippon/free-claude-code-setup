#!/usr/bin/env python3
"""A fake OpenAI-compatible AI provider for tests: no keys, no internet.

    python3 tests/fake_provider.py PORT CALLS_FILE        (PORT 0: any free port)

Prints "ready PORT" when it listens. Every model answers "ok" (streaming or not), except:
  - a model whose name contains "fail503"/"fail429"/"fail400" answers with that HTTP error;
  - models listed in CALLS_FILE + ".fail" (the test can change this file while running), one per line:
        MODEL                      answers 503
        MODEL CODE [MESSAGE...]    answers CODE with MESSAGE (e.g. "munito-glm 429 quota PerDay exceeded")
Every request is appended to CALLS_FILE as one JSON line:
    {"model", "path", "stream", "images", "chars", "max_tokens"}
and the newest request body is kept whole in CALLS_FILE + ".last" (for tests that look at what was sent).
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()


def failing(calls_file):
    out = {}
    try:
        for ln in open(calls_file + ".fail"):
            parts = ln.split()
            if parts:
                code = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 503
                out[parts[0]] = (code, " ".join(parts[2:]) or f"fake overload for {parts[0]}")
    except OSError:
        pass
    return out


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, {"data": [], "object": "list"})

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(n) or b"{}"
        try:
            req = json.loads(raw)
        except ValueError:
            req = {}
        model = str(req.get("model", ""))
        msgs = req.get("messages") or []
        images = sum(1 for m in msgs if isinstance(m, dict) and isinstance(m.get("content"), list)
                     for p in m["content"] if isinstance(p, dict) and p.get("type") == "image_url")
        with LOCK:
            with open(self.server.calls_file, "a") as f:
                f.write(json.dumps({"model": model, "path": self.path, "stream": bool(req.get("stream")), "images": images,
                                    "chars": len(json.dumps(msgs)), "max_tokens": req.get("max_tokens")}) + "\n")
            with open(self.server.calls_file + ".last", "wb") as f:
                f.write(raw)
        for code in (503, 429, 400):
            if f"fail{code}" in model:
                return self._send(code, {"error": {"message": f"fake {code} for {model}", "type": "x", "code": code}})
        fails = failing(self.server.calls_file)
        if model in fails:
            code, message = fails[model]
            return self._send(code, {"error": {"message": message, "type": "x", "code": code}})
        usage = {"prompt_tokens": 1200, "completion_tokens": 2, "total_tokens": 1202}
        if not req.get("stream"):
            return self._send(200, {"id": "x", "object": "chat.completion", "created": 1, "model": model,
                                    "choices": [{"index": 0, "finish_reason": "stop",
                                                 "message": {"role": "assistant", "content": "ok"}}],
                                    "usage": usage})
        chunks = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": "ok"}, "finish_reason": None}]},
                  {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}], "usage": usage}]
        body = "".join("data: " + json.dumps({"id": "x", "object": "chat.completion.chunk", "created": 1,
                                              "model": model, **c}) + "\n\n" for c in chunks) + "data: [DONE]\n\n"
        self._send(200, body.encode(), "text/event-stream")


def main():
    port, calls = int(sys.argv[1]), sys.argv[2]
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.calls_file = calls
    open(calls, "a").close()
    print(f"ready {srv.server_address[1]}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    os.umask(0o077)
    main()
