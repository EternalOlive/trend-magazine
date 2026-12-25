#!/usr/bin/env python3
"""data/instagram.json → output/app/index.html (오늘 게시물을 시간순으로 나열하는 단일 페이지)."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).parent
KST = timezone(timedelta(hours=9))


def snippet(caption: str, n: int = 140) -> str:
    t = re.sub(r"#(광고|협찬|제작지원)\s*", "", caption)
    t = re.sub(r"\s*(Editor|Assistant|Video|Image|영상|에디터)\b.*$", "", t).strip()
    return t[:n] + ("…" if len(t) > n else "")


def collected_day(day, oldest_first=False):
    raw = json.loads((ROOT / "data/instagram.json").read_text(encoding="utf-8"))
    labels = json.loads((ROOT / "data/labels.json").read_text(encoding="utf-8")) if (ROOT / "data/labels.json").exists() else {}
    summ = json.loads((ROOT / "data/summaries.json").read_text(encoding="utf-8")) if (ROOT / "data/summaries.json").exists() else {}
    regions = json.loads((ROOT / "data/regions.json").read_text(encoding="utf-8")) if (ROOT / "data/regions.json").exists() else {}
    auto = json.loads((ROOT / "data/auto_labels.json").read_text(encoding="utf-8")) if (ROOT / "data/auto_labels.json").exists() else {}
    posts, n_ad = [], 0
    for p in raw["posts"]:
        t = datetime.fromisoformat(p["date"].replace("Z", "+00:00")).astimezone(KST)
        if t.strftime("%Y-%m-%d") != day:
            continue
        if p["ad"]:                      # 광고·협찬 표기 게시물은 제외
            n_ad += 1
            continue
        posts.append({"code": p["code"], "account": p["account"], "time": t.strftime("%H:%M"), "ts": t.isoformat(),
                      "type": "릴스" if p["type"] == "reel" else "카드", "ad": False,
                      "auto": auto.get(p["code"]), "user": (labels.get(p["code"]) or {}).get("v"),
                      "text": summ.get(p["code"]) or snippet(p["caption"]), "cap": snippet(p["caption"], 260), "region": regions.get(p["code"], ""), "img": p.get("img", ""), "url": p["url"]})
    posts.sort(key=lambda x: x["ts"], reverse=not oldest_first)
    return {"day": day, "updated": raw["updated"], "posts": posts, "n_ad": n_ad}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="표시할 날짜(KST) YYYY-MM-DD, 기본: 오늘")
    ap.add_argument("--oldest-first", action="store_true", help="오래된 순으로 정렬")
    args = ap.parse_args()
    day = args.date or datetime.now(KST).strftime("%Y-%m-%d")
    payload = collected_day(day, args.oldest_first)
    out = ROOT / "output/app"
    out.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    for tpl_name, out_name in (("review.html", "index.html"), ("swipe.html", "swipe.html")):
        tpl = (ROOT / "webapp" / tpl_name).read_text(encoding="utf-8")
        (out / out_name).write_text(tpl.replace("/*__DATA__*/null", data), encoding="utf-8")
    print(f"{day} 게시물 {len(payload['posts'])}건(광고·협찬 {payload['n_ad']}건 제외) → {out / 'index.html'}, swipe.html")


if __name__ == "__main__":
    main()
