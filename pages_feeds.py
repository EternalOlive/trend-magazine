"""Export the server-backed review screens as GitHub Pages documents."""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import desk
import image_review

ROOT = Path(__file__).resolve().parent


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def _feeds(site: Path) -> dict[str, dict]:
    result = {}
    for day, audit in sorted(desk.feeds().items(), reverse=True):
        payload = desk.daily_review(day, audit)
        for post in payload["posts"]:
            if not post.get("img"):
                continue
            if audit:
                source = audit.parents[1] / (post["code"] + ".jpg")
            else:
                source = ROOT / "output/app" / post["img"]
            if source.is_file():
                target = site / "feed" / day / (post["code"] + ".jpg")
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                post["img"] = f"feed/{day}/{post['code']}.jpg"
            else:
                post["img"] = ""
        result[day] = payload
    return result


def _review(template: str, feeds: dict[str, dict]) -> str:
    first = next(iter(feeds))
    template = template.replace(
        "const D = /*__DATA__*/null;",
        f"const DATASETS={_json(feeds)}; let D=DATASETS[new URLSearchParams(location.search).get('day')]||DATASETS[{_json(first)}];",
    )
    template = template.replace(
        "async function load() {\n  try { const r = await fetch('/api/labels'); if (r.ok) { labels = await r.json(); serverOk = true; } } catch (e) {}\n  render();\n}",
        """async function load() {
  try { labels = {...labels,...JSON.parse(localStorage.getItem('trend-pages-labels') || '{}')}; } catch (e) {}
  render();
}""",
    )
    template = template.replace(
        "  if (serverOk) { try { await fetch('/api/labels', {method: 'POST', body: JSON.stringify(labels)}); } catch (e) {} }",
        "  localStorage.setItem('trend-pages-labels', JSON.stringify(labels));",
    )
    template = template.replace(
        "  $('#tabs').innerHTML = T.map",
        "  const dayPicker=window===parent ? `<select aria-label=\"수집일\" onchange=\"location.search='?day='+this.value\">${Object.keys(DATASETS).map(d=>`<option ${d===D.day?'selected':''}>${d}</option>`).join('')}</select>` : ''; $('#tabs').innerHTML = dayPicker + T.map",
    )
    template = template.replace('href="/images.html"', 'href="images.html"')
    template = template.replace('href="/swipe.html"', 'href="swipe.html?day=${encodeURIComponent(D.day)}"')
    template = template.replace('href="/#05/${encodeURIComponent(p.post)}"', 'href="./#05/${encodeURIComponent(p.post)}"')
    return template


def _swipe(template: str, feeds: dict[str, dict]) -> str:
    first = next(iter(feeds))
    template = template.replace(
        "const D = /*__DATA__*/null;",
        f"const DATASETS={_json(feeds)}; const D=DATASETS[new URLSearchParams(location.search).get('day')]||DATASETS[{_json(first)}];",
    )
    template = template.replace(
        "  try { const r = await fetch('/api/labels'); if (r.ok) { labels = await r.json(); serverOk = true; } } catch (e) {}\n  if (!serverOk) { try { labels = JSON.parse(localStorage.getItem('labels') || '{}'); } catch (e) {} }",
        "  try { labels = JSON.parse(localStorage.getItem('trend-pages-labels') || '{}'); } catch (e) {}",
    )
    template = template.replace("localStorage.setItem('labels', JSON.stringify(labels));", "localStorage.setItem('trend-pages-labels', JSON.stringify(labels));")
    template = template.replace(
        "    if (!serverOk) { $('#saved').textContent = '(브라우저에만 저장)'; return; }\n    try { await fetch('/api/labels', {method: 'POST', body: JSON.stringify(labels)}); $('#saved').textContent = '저장됨 ✓'; }\n    catch (e) { $('#saved').textContent = '저장 실패'; }",
        "    $('#saved').textContent = '브라우저에 저장됨 ✓';",
    )
    return template


def _image_data(site: Path) -> dict[str, dict]:
    issues = image_review.review()["issues"]
    result = {}
    for issue in issues:
        payload = image_review.review(issue)
        for item in payload["items"]:
            source = ROOT / "data/image_review" / issue / (item["id"] + ".jpg")
            target = site / "image-candidates" / issue / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            item["src"] = f"image-candidates/{issue}/{source.name}"
        result[issue] = payload
    return result


def _images(template: str, datasets: dict[str, dict]) -> str:
    script = f"const STATIC_DATA={_json(datasets)};\n"
    template = template.replace("const $ = s => document.querySelector(s);", script + "const $ = s => document.querySelector(s);")
    template = re.sub(
        r"async function request\(url,options\)\{.*?\}\nasync function load\(issue=''\)\{.*?\}\nasync function save\(id,patch\)\{.*?\}\nfunction render\(\)",
        """function stored(issue){try{return JSON.parse(localStorage.getItem('trend-pages-images:'+issue)||'{}')}catch(_){return {}}}
function load(issue=''){const key=issue&&STATIC_DATA[issue]?issue:Object.keys(STATIC_DATA)[0];data=structuredClone(STATIC_DATA[key]);const saved=stored(key);data.items.forEach(x=>Object.assign(x,saved[x.id]||{}));$('#loading').hidden=true;render()}
function save(id,patch){if(busy)return;const item=data.items.find(x=>x.id===id);if(!item)return;const next={...item,...patch};if(next.status==='approved'&&!String(next.note||'').trim()){say('승인하려면 이미지 사용 권리의 근거를 메모해 주세요.',true);document.querySelector(`[data-note="${CSS.escape(id)}"]`)?.focus();return}if(next.card>0&&next.status!=='approved'){say('카드 배정은 승인된 이미지만 가능합니다.',true);return}if(next.card>0)data.items.forEach(x=>{if(x.id!==id&&Number(x.card)===Number(next.card))x.card=0});Object.assign(item,next);const decisions={};data.items.forEach(x=>decisions[x.id]={status:x.status,note:x.note||'',card:Number(x.card)||0});localStorage.setItem('trend-pages-images:'+data.issue,JSON.stringify(decisions));render();say(patch.card!==undefined?'카드 배정을 저장했습니다.':next.status==='approved'?'사용 승인으로 저장했습니다.':'제외로 저장했습니다.')}
function render()""",
        template,
        count=1,
        flags=re.S,
    )
    if "request('/api/images" in template:
        raise ValueError("images.html static conversion failed")
    template = template.replace("<code>python -B discover.py issues/2026-12-22.json</code>", "<code>로컬 프로젝트에서 후보 탐색을 다시 실행하세요.</code>")
    template = template.replace("검토 기록을 내려받아 주세요.", "검토 기록은 이 브라우저에 저장됩니다.")
    return template


def export(site: Path) -> list[str]:
    """Write static review screens and assets into an existing Pages directory."""
    site = Path(site)
    site.mkdir(parents=True, exist_ok=True)
    feeds = _feeds(site)
    (site / "review.html").write_text(_review((ROOT / "webapp/review.html").read_text("utf8"), feeds), "utf8")
    (site / "swipe.html").write_text(_swipe((ROOT / "webapp/swipe.html").read_text("utf8"), feeds), "utf8")
    images = _image_data(site)
    (site / "images.html").write_text(_images((ROOT / "webapp/images.html").read_text("utf8"), images), "utf8")
    return ["review.html", "swipe.html", "images.html"]
