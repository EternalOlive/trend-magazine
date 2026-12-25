"""수집: RSS + 네이버 뉴스 검색 API. 제목·요약·링크·발행일만 저장한다."""
from __future__ import annotations

import html
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

import feedparser
import requests

UA = "Mozilla/5.0 (trend-magazine research bot; contact: n/a)"
TAG = re.compile(r"<[^>]+>")


@dataclass
class Item:
    title: str
    summary: str
    link: str
    published: datetime
    source: str          # 소스 식별자 (교차 계산용)
    weight: float = 1.0
    extra: dict = field(default_factory=dict)


def clean(text: str, limit: int = 300) -> str:
    text = html.unescape(TAG.sub(" ", text or ""))
    return re.sub(r"\s+", " ", text).strip()[:limit]


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def collect_rss(feeds: list[dict], since: datetime) -> tuple[list[Item], list[str]]:
    items, logs = [], []
    for f in feeds:
        try:
            resp = requests.get(f["url"], headers={"User-Agent": UA}, timeout=15)
            resp.raise_for_status()
            parsed = feedparser.parse(resp.content)
        except Exception as e:  # 소스 하나가 죽어도 계속 진행
            logs.append(f"[RSS 실패] {f['name']}: {e}")
            continue
        n = 0
        for e in parsed.entries:
            ts = e.get("published_parsed") or e.get("updated_parsed")
            if not ts:
                continue
            pub = datetime(*ts[:6], tzinfo=timezone.utc)
            if pub < since:
                continue
            items.append(Item(
                title=clean(e.get("title", ""), 200),
                summary=clean(e.get("summary", "")),
                link=e.get("link", ""),
                published=pub,
                source=f["name"],
                weight=f.get("weight", 1.0),
            ))
            n += 1
        logs.append(f"[RSS] {f['name']}: {n}건")
    return items, logs


def collect_naver(cfg: dict, since: datetime) -> tuple[list[Item], list[str]]:
    cid, secret = os.getenv("NAVER_CLIENT_ID"), os.getenv("NAVER_CLIENT_SECRET")
    if not cfg.get("enabled"):
        return [], ["[네이버] 비활성"]
    if not cid or not secret:
        return [], ["[네이버] 건너뜀: .env 에 NAVER_CLIENT_ID/SECRET 없음"]
    items, logs = [], []
    headers = {"X-Naver-Client-Id": cid, "X-Naver-Client-Secret": secret}
    for q in cfg["queries"]:
        try:
            r = requests.get(
                "https://openapi.naver.com/v1/search/news.json",
                headers=headers,
                params={"query": q, "display": cfg.get("display", 50), "sort": cfg.get("sort", "date")},
                timeout=15,
            )
            r.raise_for_status()
            rows = r.json().get("items", [])
        except Exception as e:
            logs.append(f"[네이버 실패] {q}: {e}")
            continue
        n = 0
        for row in rows:
            pub = _aware(parsedate_to_datetime(row["pubDate"]))
            if pub < since:
                continue
            origin = row.get("originallink") or row.get("link", "")
            host = urlparse(origin).netloc.replace("www.", "") or "naver"
            items.append(Item(
                title=clean(row["title"], 200),
                summary=clean(row["description"]),
                link=origin,
                published=pub,
                source=f"뉴스:{host}",   # 매체 단위로 교차 계산
                extra={"query": q},
            ))
            n += 1
        logs.append(f"[네이버] '{q}': {n}건")
    return items, logs


def default_since(days: int = 7) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=days)
