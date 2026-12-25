"""정제·클러스터링·점수화·주간 TOP N 선별."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .collect import Item

TOKEN = re.compile(r"[가-힣]{2,}|[A-Za-z][A-Za-z0-9]{2,}")
STOP = set("""그리고 하지만 있는 있다 한다 했다 이번 오늘 지난 올해 내년 최근 가장 모든 함께 위한 통해
대한 관련 라고 에서 으로 에게 까지 부터 하는 되는 됐다 밝혔다 전했다 공개 출시 발매 진행 열린 열려""".split())


def tokens(text: str) -> set[str]:
    return {t.lower() for t in TOKEN.findall(text) if t.lower() not in STOP}


@dataclass
class Cluster:
    items: list[Item] = field(default_factory=list)
    score: float = 0.0
    parts: dict = field(default_factory=dict)
    category: str = "기타"
    excluded_reason: str = ""

    @property
    def title(self) -> str:
        return max(self.items, key=lambda i: (i.weight, i.published)).title

    @property
    def sources(self) -> set[str]:
        return {i.source for i in self.items}


def _blob(c: Cluster) -> str:
    return " ".join(f"{i.title} {i.summary}" for i in c.items)


def cluster_items(items: list[Item], min_shared: int = 2, jaccard: float = 0.3) -> list[Cluster]:
    """제목 토큰이 겹치는 기사끼리 병합 (union-find)."""
    toks = [tokens(i.title) for i in items]
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            if items[a].link == items[b].link:
                parent[find(b)] = find(a)
                continue
            inter = toks[a] & toks[b]
            if not inter:
                continue
            union = toks[a] | toks[b]
            if len(inter) >= min_shared and len(inter) / len(union) >= jaccard:
                parent[find(b)] = find(a)
    groups: dict[int, Cluster] = {}
    for idx, it in enumerate(items):
        groups.setdefault(find(idx), Cluster()).items.append(it)
    return list(groups.values())


def _hits(text: str, words) -> int:
    return sum(1 for w in words if w and w.lower() in text.lower())


def classify(c: Cluster, cats: dict) -> str:
    text = _blob(c)
    titles = " ".join(i.title for i in c.items)
    best, best_n = "기타", 0
    for name, words in cats.items():
        n = _hits(text, words) + 2 * _hits(titles, words)  # 제목 일치에 가중
        if n > best_n:
            best, best_n = name, n
    return best


def score_cluster(c: Cluster, f: dict, now: datetime | None = None) -> Cluster:
    now = now or datetime.now(timezone.utc)
    text = _blob(c)
    sc = f["scoring"]

    # 즉시 제외
    for group, words in f["exclude_hard"].items():
        if _hits(text, words):
            c.excluded_reason = f"제외어({group})"
            c.score = -100
            return c

    # 소스 교차
    n_src = len(c.sources)
    cross = 0 if n_src <= 1 else (sc["source_cross"] * 2 // 3 if n_src == 2 else sc["source_cross"])
    # 실체 정보
    concrete = sc["concrete_info"] if any(re.search(p, text) for p in f["concrete_patterns"]) else 0
    # 20~30대 관련성
    aud = min(sc["audience_fit"], _hits(text, f["audience_terms"]) * 7)
    # 시의성
    newest = max(i.published for i in c.items)
    age_h = (now - newest).total_seconds() / 3600
    fresh = sc["freshness"] if age_h <= 48 else (8 if age_h <= 24 * 7 else 0)
    # 자료만으로 완성 가능성
    desk = sc["desk_completable"] if _hits(text, f["desk_completable_hints"]) else 5

    # 포함 키워드 가점 (소수점 보정, 점수 정렬용)
    inc = sum(_hits(text, ws) for ws in f["include_keywords"].values())
    bonus = min(5, inc)

    pen = 0
    for name, rule in f["penalty"].items():
        if _hits(text, rule["keywords"]):
            pen += rule["score"]

    c.parts = dict(cross=cross, concrete=concrete, audience=aud, fresh=fresh, desk=desk, bonus=bonus, penalty=pen)
    c.score = cross + concrete + aud + fresh + desk + bonus + pen
    c.category = classify(c, f["categories"])
    return c


def pick_weekly(clusters: list[Cluster], f: dict) -> list[Cluster]:
    """점수순으로 고르되 구성 규칙(셀럽 상한, 패션/라이프 최소, 시즌 슬롯)을 만족시킨다."""
    mix = f["weekly_mix"]
    thr = f["scoring"]["candidate_threshold"]
    pool = sorted([c for c in clusters if c.score > -100], key=lambda c: c.score, reverse=True)
    eligible = [c for c in pool if c.score >= thr] or pool  # 70점 후보가 없으면 상위로 대체

    chosen: list[Cluster] = []

    def take(cat: str):
        for c in eligible:
            if c not in chosen and c.category == cat:
                chosen.append(c)
                return

    take(mix["fixed_slot"])
    for _ in range(mix["min_fashion_beauty"]):
        take("fashion_beauty")
    for _ in range(mix["min_life_consumer"]):
        take("life_consumer")
    for c in eligible:
        if len(chosen) >= mix["top_n"]:
            break
        if c in chosen:
            continue
        if c.category == "celebrity" and sum(x.category == "celebrity" for x in chosen) >= mix["max_celebrity"]:
            continue
        chosen.append(c)
    return sorted(chosen, key=lambda c: c.score, reverse=True)[: mix["top_n"]]
