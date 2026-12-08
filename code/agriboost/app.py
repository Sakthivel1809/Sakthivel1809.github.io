"""AgriBoost demo server — standard library only.

Run:  python3 app.py   then open http://localhost:8001
"""
import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from agriboost import load_crops, recommend  # noqa: E402

CROPS = load_crops()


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
        if self.path == "/api/crops":
            return self._json({"crops": [
                {"id": c["id"], "name_en": c["name_en"], "name_ta": c["name_ta"]}
                for c in CROPS]})
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "invalid JSON"}, 400)
        if self.path == "/api/recommend":
            try:
                result = recommend(
                    crop_id=data.get("crop_id", ""),
                    area_acres=float(data.get("area_acres", 1)),
                    soil_n=data.get("soil_n", "medium"),
                    soil_p=data.get("soil_p", "medium"),
                    soil_k=data.get("soil_k", "medium"),
                    soil_type=data.get("soil_type", "loam"),
                    crops=CROPS,
                )
            except (ValueError, TypeError) as exc:
                return self._json({"error": str(exc)}, 400)
            return self._json(result)
        return self._json({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("AgriBoost demo at http://localhost:8001")
    ThreadingHTTPServer(("127.0.0.1", 8001), Handler).serve_forever()
