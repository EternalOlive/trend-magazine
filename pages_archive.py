"""Export the archived screens and Twitter snapshots for GitHub Pages."""
from __future__ import annotations

import html
import json
import os
import re
import shutil
from pathlib import Path

import screen_index


ROOT = Path(__file__).resolve().parent
ALLOWED = {".html", ".css", ".js", ".woff2", ".jpg", ".jpeg", ".png", ".webp", ".svg"}


def _root_relative(site: Path, destination: Path, url: str) -> str:
    """Translate a local root URL into a relative Pages URL."""
    path, marker, suffix = url[1:].partition("?")
    relative = Path(os.path.relpath(site / path, destination.parent)).as_posix()
    return relative + (marker + suffix if marker else "")


def _rewrite_html(site: Path, destination: Path, markup: str) -> str:
    def replace(match: re.Match[str]) -> str:
        quote, url = match.group(1), match.group(2)
        if not url.startswith("/") or url.startswith("//"):
            return match.group(0)
        return "=" + quote + _root_relative(site, destination, url) + quote

    return re.sub(r"=([\"'])(/[^\"']*)\1", replace, markup)


def _copy_tree(site: Path, source: Path, destination: Path) -> None:
    for file in source.rglob("*"):
        if not file.is_file() or file.suffix.lower() not in ALLOWED:
            continue
        target = site / destination / file.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        if file.suffix.lower() == ".html":
            markup = file.read_text("utf8")
            if source == ROOT / "output/dec22":
                markup = re.sub(
                    r'src="file:[^"]*?/output/([^"]+)"',
                    lambda match: 'src="/output/' + match.group(1) + '"',
                    markup,
                )
            if file.name == "gs-cover.html":
                markup = re.sub(
                    r'src="file:[^"]+"',
                    'src="/output/sleep-2027/cover-review/gs-source.jpg"',
                    markup,
                )
            elif source == ROOT / "output/sleep-2027/cover-review":
                markup = re.sub(
                    r'src="file:[^"]*/([^/"]+)"',
                    lambda match: 'src="' + match.group(1) + '"',
                    markup,
                )
            target.write_text(_rewrite_html(site, target, markup), "utf8")
        else:
            shutil.copyfile(file, target)


def _twitter_html(snapshots: list[dict]) -> str:
    payload = json.dumps(snapshots, ensure_ascii=False).replace("<", "\\u003c")
    return """<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>BISCIT 트위터 트렌드</title><style>
*{box-sizing:border-box}body{margin:0;background:#09090b;color:#f4f4f5;font:14px/1.5 system-ui,sans-serif;letter-spacing:-.025em}
header{position:sticky;top:0;z-index:2;background:#09090bf2;border-bottom:1px solid #27272a;padding:13px max(18px,3vw);display:flex;gap:20px;align-items:center;justify-content:space-between}
h1{font-size:16px;margin:0}header p{font-size:12px;color:#71717a;margin:2px 0 0}select{background:#18181b;border:1px solid #3f3f46;border-radius:7px;color:#d4d4d8;padding:7px 10px}main{padding:20px max(18px,3vw) 70px}.summary{color:#a1a1aa;margin-bottom:16px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}.card{border:1px solid #27272a;border-radius:12px;background:#111113;padding:16px;cursor:pointer;text-align:left;color:inherit;transition:.15s}.card:hover{border-color:#52525b}.card.on{border-color:#34d399;box-shadow:inset 0 0 0 1px #34d399}.who{display:flex;justify-content:space-between;color:#a1a1aa;font-size:12px}.card h2{font-size:15px;line-height:1.55;margin:11px 0;font-weight:600}.tag{display:inline-block;background:#27272a;color:#d4d4d8;border-radius:99px;padding:3px 8px;font-size:11px}.point{border-top:1px solid #27272a;color:#a1a1aa;margin-top:12px;padding-top:10px;font-size:12px}.stats{color:#71717a;margin-top:10px;font-size:12px}.empty{color:#71717a;padding:40px;text-align:center}@media(max-width:600px){header{align-items:flex-start;flex-direction:column;gap:9px}select{width:100%}}
</style><header><div><h1>BISCIT 트위터 트렌드</h1><p>카드를 클릭해 소재 목록에 담으세요</p></div><select aria-label="수집일"></select></header><main><div class="summary"></div><div class="grid"></div></main>
<script>const snapshots=""" + payload + """, select=document.querySelector('select'),grid=document.querySelector('.grid'),summary=document.querySelector('.summary');
const esc=s=>String(s??'').replace(/[&<>\"']/g,c=>'&#'+c.charCodeAt(0)+';');
const compact=n=>n>=10000?(n/10000).toFixed(1)+'만':Number(n||0).toLocaleString();
const key='tm.picks.v1';let picks=[];try{picks=JSON.parse(localStorage.getItem(key)||'[]')}catch{}
const id=t=>'twitter:'+t.tweetUrl;
function selected(t){return picks.some(x=>x.id===id(t))}
function toggle(t){const n=id(t),i=picks.findIndex(x=>x.id===n);if(i>=0)picks.splice(i,1);else picks.push({id:n,source:'트위터',author:t.handle,title:t.text.split('\\n')[0].slice(0,100),url:t.tweetUrl,note:t.biscitPoint||''});localStorage.setItem(key,JSON.stringify(picks));draw()}
function draw(){const d=snapshots.find(x=>x.date===select.value)||snapshots[0];summary.textContent=`수집 ${Number(d.collected||0).toLocaleString()}건 · 추천 ${Number(d.recommended||d.tweets.length).toLocaleString()}건 · 담은 소재 ${picks.length}건`;grid.innerHTML='';for(const t of d.tweets||[]){const b=document.createElement('button');b.className='card'+(selected(t)?' on':'');b.innerHTML=`<div class="who"><b>${esc(t.displayName||t.handle)}</b><span>${esc(t.handle)}</span></div><h2>${esc(t.text)}</h2><span class="tag">${esc(t.category||'트렌드')}</span><div class="stats">↻ ${compact(t.retweets)}　♥ ${compact(t.likes)}</div><div class="point">${esc(t.biscitPoint)}</div>`;b.onclick=()=>toggle(t);grid.append(b)}if(!grid.children.length)grid.innerHTML='<div class="empty">저장된 트렌드가 없습니다.</div>'}
for(const d of snapshots)select.add(new Option(d.date.replaceAll('-','.'),d.date));select.onchange=draw;draw();
</script></html>"""


def export(site: Path) -> list[dict]:
    """Write archive assets and return Pages-safe screen metadata."""
    site = Path(site)
    site.mkdir(parents=True, exist_ok=True)
    for source, destination in (
        (ROOT / "cardnews", Path("cardnews")),
        (ROOT / "output/dec22", Path("output/dec22")),
        (ROOT / "output/sleep-2027/cover-review", Path("output/sleep-2027/cover-review")),
    ):
        _copy_tree(site, source, destination)

    gs_source = next((ROOT / "data/image_review/2026-12-22").glob("f230a69c*.original"), None)
    if gs_source:
        shutil.copyfile(gs_source, site / "output/sleep-2027/cover-review/gs-source.jpg")

    twitter = [json.loads(file.read_bytes()) for file in sorted(
        (ROOT / "data/twitter/data").glob("????-??-??.json"), reverse=True
    )]
    (site / "twitter.html").write_text(_twitter_html(twitter), "utf8")

    screens = json.loads(json.dumps(screen_index.screens, ensure_ascii=False))
    fixed = ["review.html", "swipe.html", "twitter.html", "images.html", "gallery/"]
    for item, url in zip(screens, fixed):
        item["urls"] = [url]
    for item in screens[5:]:
        item["urls"] = ["." + url for url in item["urls"]]
    return screens
