"""인스타그램 계정 수집 (읽기 전용).

전용 크롬 프로필(.ig_profile)에 사용자가 한 번 로그인해 두면, 그 세션으로
프로필 격자 → 각 게시물 페이지의 og:description(캡션·좋아요·댓글·날짜)을 읽는다.
비밀번호는 코드가 다루지 않는다. 좋아요·팔로우·댓글 등 쓰기 동작은 하지 않는다.
"""
from __future__ import annotations

import asyncio
import html
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / ".ig_profile"

JS_COLLECT = """
async ({limit, cutoff, knownCodes}) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  const ts = c => { let id = 0n; for (const ch of c) id = id * 64n + BigInt(A.indexOf(ch));
                    return new Date(Number(id >> 23n) + 1314220021721).toISOString(); };
  // 인스타 격자는 가상화되어 위쪽 행이 DOM에서 사라진다 → 스크롤할 때마다 누적 수집한다.
  const known = new Set(knownCodes);
  const seen = new Map();
  const grab = () => {
    for (const a of document.querySelectorAll('main a[href*="/p/"], main a[href*="/reel/"]')) {
      const h = a.getAttribute('href'); const code = h.split('/').filter(Boolean).pop();
      if (!seen.has(code)) seen.set(code, {h, code, type: h.includes('/reel/') ? 'reel' : 'post', date: ts(code)});
    }
  };
  grab();
  let stall = 0, old = 0;
  for (let i = 0; i < 90; i++) {
    const before = seen.size;
    window.scrollBy(0, 550); await sleep(700); grab();   // 작은 보폭: 큰 보폭은 사이 행을 건너뛰어 누락됨
    const fresh = [...seen.values()].slice(before);
    stall = fresh.length ? 0 : stall + 1;
    old = fresh.length && fresh.every(p => p.date < cutoff || known.has(p.code)) ? old + 1 : 0;   // 고정글은 예외, 2번 연속 오래된 글이면 중단
    if (stall >= 4 || old >= 3) break;
  }
  const posts = [...seen.values()];
  posts.sort((a, b) => b.date.localeCompare(a.date));      // 고정글이 앞에 와도 최신순으로 정렬
  const todo = posts.filter(p => p.date >= cutoff && !known.has(p.code)).slice(0, limit);
  const one = async p => {
    try {
      const t = await (await fetch(p.h, {credentials: 'include'})).text();
      const og = (t.match(/property="og:description" content="([^"]*)"/) || [])[1] || '';
      const img = (t.match(/property="og:image" content="([^"]*)"/) || [])[1] || '';
      return {...p, og, img};
    } catch (e) { return {...p, og: '', img: ''}; }
  };
  const out = [];
  for (let i = 0; i < todo.length; i += 6) {
    out.push(...await Promise.all(todo.slice(i, i + 6).map(one)));
    await sleep(120);
  }
  return out;
}
"""

OG = re.compile(
    r'^([\d,.]+[KkMm만천]?)\s+likes?,\s+([\d,.]+[KkMm만천]?)\s+comments?\s+-\s+\S+\s+-\s+(.+?):\s+"(.*)"\.?\s*$',
    re.S,
)
OG_NO_LIKES = re.compile(r'^\S+\s+-\s+(.+?):\s+"(.*)"\.?\s*$', re.S)   # 좋아요 비공개 계정
AD_TAGS = ("#광고", "#협찬", "#제작지원", "#ad ", "유료 광고")


def parse_og(raw: str) -> dict:
    text = html.unescape(raw or "")
    m = OG.match(text.strip())
    if m:
        likes, comments, _, caption = m.groups()
    else:
        m2 = OG_NO_LIKES.match(text.strip())
        likes = comments = None
        caption = m2.group(2) if m2 else text
    caption = re.sub(r"\s+", " ", caption).strip()
    return {"likes": likes, "comments": comments, "caption": caption,
            "ad": any(t in caption.lower() or t in caption for t in AD_TAGS)}


def _context(p, headless: bool):
    return p.chromium.launch_persistent_context(
        str(PROFILE), channel="chrome", headless=headless,
        viewport={"width": 1280, "height": 900}, locale="ko-KR",
    )


def login():
    """창을 띄워 사용자가 직접 로그인하게 한다. 로그인되면(세션 쿠키 확인) 자동 종료."""
    with sync_playwright() as p:
        ctx = _context(p, headless=False)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.instagram.com/accounts/login/")
        print("열린 크롬 창에서 인스타그램에 로그인해 주세요 (최대 5분 대기)...")
        for _ in range(150):
            if any(c["name"] == "sessionid" for c in ctx.cookies("https://www.instagram.com")):
                page.wait_for_timeout(3000)
                print("로그인 확인됨. 프로필 저장 완료.")
                break
            page.wait_for_timeout(2000)
        else:
            print("시간 초과: 로그인이 확인되지 않았습니다.")
        ctx.close()


async def _one_account(ctx, acc, cutoff_iso, limit, known):
    page = await ctx.new_page()
    try:
        await page.goto(f"https://www.instagram.com/{acc}/", wait_until="domcontentloaded")
        try:   # 격자가 실제로 그려질 때까지 대기
            await page.wait_for_selector('main a[href*="/p/"], main a[href*="/reel/"]', timeout=20000)
        except Exception:
            return acc, [], f"[IG 경고] {acc}: 게시물 격자가 로드되지 않음 (또는 로그인 필요)"
        if "/accounts/login" in page.url:
            return acc, [], f"[IG 실패] {acc}: 로그인 필요 → python ig_login.py 를 먼저 실행하세요"
        posts = await page.evaluate(JS_COLLECT, {"limit": limit, "cutoff": cutoff_iso, "knownCodes": known})
        return acc, posts, f"[IG] {acc}: 신규 {len(posts)}건"
    except Exception as e:
        return acc, [], f"[IG 실패] {acc}: {e}"
    finally:
        await page.close()


async def _collect(accounts, cutoff_iso, limit, known, headless, parallel):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            str(PROFILE), channel="chrome", headless=headless,
            viewport={"width": 1280, "height": 900}, locale="ko-KR")
        sem = asyncio.Semaphore(parallel)

        async def run(acc):
            async with sem:
                return await _one_account(ctx, acc, cutoff_iso, limit, known)
        results = await asyncio.gather(*(run(a) for a in accounts))
        await ctx.close()
    return results


def collect_accounts(accounts: list[str], cutoff_iso: str, limit: int = 100, known: list[str] | None = None,
                     headless: bool = True, parallel: int = 6) -> tuple[list[dict], list[str]]:
    """known: 이미 저장된 게시물 코드 (다시 읽지 않아 훨씬 빠르다)."""
    rows, logs = [], []
    for acc, posts, log in asyncio.run(_collect(accounts, cutoff_iso, limit, known or [], headless, parallel)):
        logs.append(log)
        for r in posts:
            info = parse_og(r["og"])
            rows.append({"code": r["code"], "account": acc, "type": r["type"], "date": r["date"],
                         "url": "https://www.instagram.com" + r["h"],
                         "img_url": html.unescape(r.get("img", "")), **info})
    return rows, logs
