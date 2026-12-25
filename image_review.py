import json
import re
from threading import Lock
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "data" / "image_review"
LOCK = Lock()


def review(issue="", change=None):
    issues = sorted((d.name for d in BASE.glob("*") if (d / "candidates.json").is_file()
                     and (ROOT / "issues" / (d.name + ".json")).is_file()
                     and re.fullmatch(r"[\w-]+", d.name)), reverse=True)
    if not issues:
        raise ValueError("수집된 이미지가 없습니다. python -B discover.py issues/2026-12-22.json")
    issue = issue or issues[0]
    if issue not in issues:
        raise ValueError("원고를 찾을 수 없습니다")
    folder = BASE / issue
    doc = json.loads((ROOT / "issues" / (issue + ".json")).read_bytes())
    cards = [c["title"].replace("\n", " ") for c in doc["cards"]]
    results = json.loads((folder / "candidates.json").read_bytes())
    file = folder / "decisions.json"
    decisions = json.loads(file.read_bytes()) if file.exists() else {}
    if change is not None:
        key, status, note, card = (change.get(k) for k in ("id", "status", "note", "card"))
        if not any(i["id"] == key for i in results["items"]):
            raise ValueError("후보가 변경되었습니다. 새로고침하세요.")
        if status not in ("pending", "approved", "rejected") or not isinstance(note, str):
            raise ValueError("판정 또는 메모 형식 오류")
        if type(card) is not int or not 0 <= card <= len(cards):
            raise ValueError("카드 번호 오류")
        if status == "approved" and not note.strip():
            raise ValueError("사용 허가 근거를 입력하세요")
        if card and status != "approved":
            raise ValueError("승인된 사진만 선택할 수 있습니다")
        if card:
            for prev in decisions.values():
                if prev["card"] == card:
                    prev["card"] = 0
        decisions[key] = dict(status=status, note=note.strip(), card=card)
        temp = file.with_suffix(".tmp")
        temp.write_text(json.dumps(decisions, ensure_ascii=False, indent=2), encoding="utf8")
        temp.replace(file)
    for item in results["items"]:
        key = item["id"]
        item.update(decisions.get(key, dict(status="pending", note="", card=0)))
        item["src"] = f"/preview/{issue}/{key}.jpg"
    return dict(issues=issues, issue=issue, title=cards[0], cards=cards, **results)


def handle(handler):
    req = urlsplit(handler.path)
    if handler.command == "GET" and req.path == "/images.html":
        data = (ROOT / "webapp/images.html").read_bytes()
        mime = "text/html; charset=utf-8"
    elif handler.command == "GET" and re.fullmatch(r"/preview/[\w-]+/[0-9a-f]{64}\.jpg", req.path):
        path = BASE / req.path.removeprefix("/preview/")
        if not path.is_file():
            return handler.send_error(404)
        data = path.read_bytes()
        mime = "image/jpeg"
    else:
        try:
            change = None
            issue = parse_qs(req.query).get("issue", [""])[0]
            if handler.command == "POST":
                origin = handler.headers.get("Origin")
                if origin and origin not in [f"http://{h}:{handler.server.server_port}" for h in ("localhost", "127.0.0.1")]:
                    return handler.send_error(403)
                size = int(handler.headers.get("Content-Length", 0))
                if handler.headers.get_content_type() != "application/json" or not 0 < size <= 16384:
                    raise ValueError("잘못된 요청")
                change = json.loads(handler.rfile.read(size))
                if not isinstance(change, dict) or not change.get("issue"):
                    raise ValueError("원고를 지정하세요")
                issue = change["issue"]
            with LOCK:
                result = review(issue, change)
            return handler._json(result)
        except ValueError as exc:
            return handler._json({"error": str(exc)}, 400)
    handler.send_response(200)
    handler.send_header("Content-Type", mime)
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)
