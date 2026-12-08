"""B2B Lead Intelligence Engine demo server — standard library only.

Run:  python3 app.py   then open http://localhost:8002
"""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from b2b_engine import analyse_lead, evaluate_intents, load_sample_leads  # noqa: E402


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

    def do_GET(self):
        if self.path == "/api/leads":
            return self._json({"leads": load_sample_leads(),
                               "evaluation": evaluate_intents()})
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "invalid JSON"}, 400)
        if self.path == "/api/analyse":
            return self._json(analyse_lead(data))
        return self._json({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("B2B Lead Intelligence Engine demo at http://localhost:8002")
    ThreadingHTTPServer(("127.0.0.1", 8002), Handler).serve_forever()
