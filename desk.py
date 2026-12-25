"""Run the local editorial desk with python -B desk.py."""
import json
import re
import socket
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
from datetime import datetime

import screen_index as tour
from build_app import collected_day, KST

ROOT = tour.ROOT
LABELS = ROOT / "data/desk-labels.json"
lock = threading.Lock()
gallery = ROOT / "output/gallery"

def feeds():
    raw = json.loads((ROOT/"data/instagram.json").read_bytes())
    days = {datetime.fromisoformat(p["date"].replace("Z","+00:00")).astimezone(KST).date().isoformat(): None
            for p in raw["posts"]}
    for audit in (ROOT/"output").glob("*/review/판정.json"):
        rows = json.loads(audit.read_bytes())
        if rows:
            days[rows[0]["date"][:10]] = audit
    return days


def gallery_posts():
    raw = (gallery / "data.js").read_text(encoding="utf8")
    return json.JSONDecoder().raw_decode(raw.split("=",1)[1].lstrip())[0]


def daily_review(day, audit):
    if not audit:
        return collected_day(day)
    by_topic = {p["refs"]["topic"]:p["id"] for p in gallery_posts() if p["date"] == day}
    items = []
    for row in json.loads(audit.read_bytes()):
        code = row["url"].rstrip("/").split("/")[-1]
        if not re.fullmatch(r"[\w-]+",code) or row["date"][:10] != day:
            continue
        detail = audit.parents[1]/"details"/(code+".json")
        cap = json.loads(detail.read_bytes())["caption"] if detail.is_file() else ""
        items.append(dict(code=code,account=row["account"],time=row["date"][11:16],ts=row["date"],
            type="릴스" if "/reel/" in row["url"] else "카드",ad=row["ad"],url=row["url"],
            auto=dict(verdict={"추천":"good","애매":"maybe","제외":"bad"}[row["status"]],reason=row["reason"]),
            text=row["title"],cap=cap,img=f"/feed/{day}/{code}.jpg",post=by_topic.get(row["url"])))
    return dict(day=day,posts=sorted(items,key=lambda p:p["ts"],reverse=True),
                n_ad=sum(p["ad"] for p in items),audit=True)


class Desk(tour.Tour):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/index.html","/swipe.html"):
            days = feeds()
            day = parse_qs(urlsplit(self.path).query).get("day",[max(days)])[0]
            if day not in days:
                return self.send_error(404)
            payload = daily_review(day,days[day])
            tpl = ROOT/"webapp"/("swipe.html" if path=="/swipe.html" else "review.html")
            data = json.dumps(payload,ensure_ascii=False).replace("<","\\u003c")
            return self.respond(tpl.read_text(encoding="utf8").replace("/*__DATA__*/null",data).encode(),"text/html; charset=utf-8")
        match = re.fullmatch(r"/feed/(\d{4}-\d{2}-\d{2})/([\w-]{10,12})\.jpg",path)
        if match:
            audit = feeds().get(match[1])
            if audit:
                img = audit.parents[1]/(match[2]+".jpg")
                if img.is_file():
                    return self.respond(img.read_bytes(),"image/jpeg")
            return self.send_error(404)
        if path == "/api/labels":
            return self._json(json.loads(LABELS.read_bytes()) if LABELS.exists() else tour.labels)
        if path == "/desk.json":
            sources = (ROOT / "config/sources.yaml").read_text(encoding="utf8")
            accounts = re.findall(r"^    - ([\w.]+)\s*$", sources.split("instagram:")[1].split("\n#")[0], re.M)
            posts = gallery_posts()
            return self._json(dict(accounts=accounts, screens=tour.screens, days=sorted(feeds(),reverse=True),
                posts=[{k:p[k] for k in ("id","date","title")} for p in posts]))
        if path == "/":
            return self.respond((ROOT / "webapp/desk.html").read_bytes(),"text/html; charset=utf-8")
        if path in ("/picks.js","/desk.js","/desk.css"):
            return self.respond((ROOT/"webapp"/path[1:]).read_bytes(),
                                "text/css" if path.endswith(".css") else "text/javascript")
        return super().do_GET()

    def do_POST(self):
        if self.headers.get("Origin") != "http://127.0.0.1:8781":
            return self.send_error(403)
        if urlsplit(self.path).path == "/api/images":
            return tour.image_review.handle(self)
        if self.path != "/api/labels":
            return self.send_error(404)
        size = int(self.headers.get("Content-Length","0"))
        if not 0 < size <= 4000000:
            return self.send_error(400)
        try:
            data = json.loads(self.rfile.read(size))
            if not isinstance(data,dict) or not all(isinstance(v,dict) for v in data.values()):
                raise ValueError
        except ValueError:
            return self.send_error(400)
        with lock:
            tmp = LABELS.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8")
            tmp.replace(LABELS)
        self._json({"ok":True})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1",8781),Desk)
    # Keep the gallery on its original origin and pathname for browser storage.
    try:
        with socket.create_connection(("127.0.0.1",8773),timeout=1):
            pass
    except OSError:
        handler = partial(SimpleHTTPRequestHandler,directory=str(gallery))
        media = ThreadingHTTPServer(("127.0.0.1",8773),handler)
        threading.Thread(target=media.serve_forever,daemon=True).start()
    server.serve_forever()
