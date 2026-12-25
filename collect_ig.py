#!/usr/bin/env python3
"""레퍼런스 인스타 계정의 '오늘(KST)' 게시물만 수집하고 대표 이미지를 저장한다.

결과: data/instagram.json (누적), output/app/img/<code>.jpg
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from concurrent.futures import ThreadPoolExecutor

import requests
import yaml

from trendmag.instagram import collect_accounts

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "instagram.json"
IMG_DIR = ROOT / "output" / "app" / "img"
KST = timezone(timedelta(hours=9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="수집할 날짜(KST) YYYY-MM-DD, 기본: 오늘")
    ap.add_argument("--headed", action="store_true", help="창을 보이게 실행")
    ap.add_argument("--only", nargs="*", help="특정 계정만")
    args = ap.parse_args()

    day = datetime.strptime(args.date, "%Y-%m-%d").replace(tzinfo=KST) if args.date else \
        datetime.now(KST).replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = day.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    cfg = yaml.safe_load((ROOT / "config/sources.yaml").read_text(encoding="utf-8"))["instagram"]
    accounts = args.only or cfg["accounts"]
    known = [r["code"] for r in json.loads(DATA.read_text(encoding="utf-8"))["posts"]] if DATA.exists() else []
    rows, logs = collect_accounts(accounts, cutoff, known=known, headless=not args.headed)

    IMG_DIR.mkdir(parents=True, exist_ok=True)

    def fetch_img(r):
        r["caption"] = r["caption"][:200]          # 전체 캡션은 저장하지 않는다
        url = r.pop("img_url", "")
        if not url:
            return 0
        dest = IMG_DIR / f"{r['code']}.jpg"
        try:
            if not dest.exists():
                resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
                resp.raise_for_status()
                dest.write_bytes(resp.content)
            r["img"] = f"img/{r['code']}.jpg"
            return 1
        except Exception as e:
            logs.append(f"[이미지 실패] {r['code']}: {e}")
            return 0

    with ThreadPoolExecutor(max_workers=8) as ex:
        ok = sum(ex.map(fetch_img, rows))

    DATA.parent.mkdir(exist_ok=True)
    old = {r["code"]: r for r in json.loads(DATA.read_text(encoding="utf-8"))["posts"]} if DATA.exists() else {}
    for r in rows:
        old[r["code"]] = r
    posts = sorted(old.values(), key=lambda r: r["date"], reverse=True)
    DATA.write_text(json.dumps({"updated": datetime.now(KST).isoformat(timespec="seconds"), "posts": posts},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(logs))
    print(f"{day:%Y-%m-%d} 게시물 {len(rows)}건, 이미지 {ok}장 저장 → {DATA}")


if __name__ == "__main__":
    main()
