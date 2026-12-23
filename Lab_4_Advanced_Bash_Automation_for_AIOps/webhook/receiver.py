#!/usr/bin/env python3
"""Minimal local webhook receiver for AIOps alert testing."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

DATA_DIR = os.environ.get("DATA_DIR", "/data")
ALERTS = os.path.join(DATA_DIR, "alerts.jsonl")
FAIL_FLAG = os.path.join(DATA_DIR, "FAIL")

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, ctype="application/json"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            self.reply(200, json.dumps({"status": "ok"}))
        elif self.path == "/alerts":
            content = open(ALERTS).read() if os.path.exists(ALERTS) else ""
            self.reply(200, content, "application/x-ndjson")
        else:
            self.reply(404, '{"error":"not found"}')

    def do_POST(self):
        if self.path != "/alert":
            self.reply(404, '{"error":"not found"}')
            return
        if os.path.exists(FAIL_FLAG):
            self.reply(503, '{"error":"simulated outage"}')
            return
        raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        try:
            doc = json.loads(raw)
        except ValueError:
            self.reply(400, '{"error":"invalid json"}')
            return
        with open(ALERTS, "a") as fh:
            fh.write(json.dumps(doc, sort_keys=True) + "\n")
        self.reply(202, '{"status":"accepted"}')

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
