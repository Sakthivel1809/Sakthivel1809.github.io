"""NIYATI AI demo server — standard library only.

Run:  python3 app.py   then open http://localhost:8000
"""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from niyati import answer_question, load_schemes, match_schemes  # noqa: E402

SCHEMES = load_schemes()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "static"), **kwargs)

    def _json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "invalid JSON"}, 400)
        if self.path == "/api/match":
            return self._json({"matches": match_schemes(data, SCHEMES)})
        if self.path == "/api/ask":
            return self._json(answer_question(str(data.get("question", "")), SCHEMES))
        return self._json({"error": "not found"}, 404)

    def log_message(self, *args):  # keep the console quiet
        pass


if __name__ == "__main__":
    print("NIYATI AI demo at http://localhost:8000")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
