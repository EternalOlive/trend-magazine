#!/usr/bin/env python3
"""주간 실행: 수집 → 클러스터링 → 점수화 → TOP 5 → output/YYYY-MM-DD/report.md"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

import yaml

from trendmag.collect import collect_naver, collect_rss, default_since
from trendmag.score import cluster_items, pick_weekly, score_cluster

ROOT = Path(__file__).parent
CAT_KO = {"celebrity": "셀럽·엔터", "fashion_beauty": "패션·뷰티", "life_consumer": "라이프·소비",
          "season_curation": "시즌 큐레이션", "기타": "기타"}


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def render(top, ranked, logs, days):
    today = datetime.now().strftime("%Y-%m-%d")
    out = [f"# 이번 주 세상에서 뜬 것 — {today}", "", f"수집 범위: 최근 {days}일 · 후보 {len(ranked)}개", ""]
    out += ["## TOP 5", ""]
    for n, c in enumerate(top, 1):
        out += [f"### {n}. {c.title}",
                f"- 분류: {CAT_KO.get(c.category, c.category)} · 점수 {c.score:.0f} · 소스 {len(c.sources)}곳 ({', '.join(sorted(c.sources))})",
                f"- 점수 내역: {c.parts}",
                "- 출처:"]
        for it in sorted(c.items, key=lambda i: i.published, reverse=True)[:4]:
            out.append(f"  - [{it.source}] [{it.title}]({it.link}) ({it.published:%m/%d})")
        out.append("")
    out += ["## 후보 상위 30 (검증 대기)", "", "| 점수 | 분류 | 제목 | 소스수 |", "|---|---|---|---|"]
    for c in ranked[:30]:
        out.append(f"| {c.score:.0f} | {CAT_KO.get(c.category, c.category)} | {c.title.replace('|', '/')} | {len(c.sources)} |")
    out += ["", "## 수집 로그", ""] + [f"- {l}" for l in logs]
    out += ["", "> 다음 단계: TOP 5는 반드시 공식 출처(브랜드 발표·보도자료)로 교차 검증 후 카드뉴스로 작성하세요."]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    args = ap.parse_args()
    load_env()
    filters = yaml.safe_load((ROOT / "config/filters.yaml").read_text(encoding="utf-8"))
    sources = yaml.safe_load((ROOT / "config/sources.yaml").read_text(encoding="utf-8"))

    since = default_since(args.days)
    items, logs = collect_rss(sources["rss"], since)
    n_items, n_logs = collect_naver(sources.get("naver_news", {}), since)
    items += n_items
    logs += n_logs

    clusters = [score_cluster(c, filters) for c in cluster_items(items)]
    ranked = sorted([c for c in clusters if c.score > -100], key=lambda c: c.score, reverse=True)
    top = pick_weekly(ranked, filters)

    outdir = ROOT / "output" / datetime.now().strftime("%Y-%m-%d")
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "report.md").write_text(render(top, ranked, logs, args.days), encoding="utf-8")
    (outdir / "candidates.json").write_text(json.dumps([
        {"title": c.title, "score": c.score, "category": c.category, "parts": c.parts,
         "items": [{"source": i.source, "title": i.title, "link": i.link, "published": i.published.isoformat()} for i in c.items]}
        for c in ranked], ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(logs))
    print(f"\n수집 {len(items)}건 → 후보 {len(ranked)}개 → 리포트: {outdir / 'report.md'}")


if __name__ == "__main__":
    main()
