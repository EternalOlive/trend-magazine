#!/usr/bin/env python3
"""웹앱 로컬 서버: output/app 을 보여주고, 체크한 라벨을 data/labels.json 에 저장한다.

실행: .venv/bin/python serve.py  →  http://127.0.0.1:8765
(127.0.0.1 에만 열려 있어 외부에서 접근할 수 없다)
"""
import json
import image_review
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
LABELS = ROOT / "data" / "labels.json"


class Handler(SimpleHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith(("/api/images", "/preview/", "/images.html")):
            return image_review.handle(self)
        if self.path.startswith("/api/labels"):
            self._json(json.loads(LABELS.read_text(encoding="utf-8")) if LABELS.exists() else {})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/api/images":
            return image_review.handle(self)
        if not self.path.startswith("/api/labels"):
            return self._json({"error": "not found"}, 404)
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        LABELS.parent.mkdir(exist_ok=True)
        LABELS.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        self._json({"ok": True, "count": len(data)})

    def log_message(self, *a):  # 조용히
        pass


if __name__ == "__main__":
    handler = partial(Handler, directory=str(ROOT / "output" / "app"))
    print("http://127.0.0.1:8765  (종료: Ctrl+C)")
    ThreadingHTTPServer(("127.0.0.1", 8765), handler).serve_forever()
