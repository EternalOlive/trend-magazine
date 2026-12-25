"""Find image candidates on editorially supplied public HTTPS pages."""
import argparse
import hashlib
import ipaddress
import json
import socket
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "data" / "image_review"


class Pictures(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("property") or a.get("name")) in ("og:image", "twitter:image"):
            self.links.insert(0, (a.get("content"), "대표 이미지"))
        if tag == "img":
            url = a.get("data-src") or a.get("src")
            if url and not any(x in url.lower() for x in ("logo", "icon", ".svg", "avatar", "pixel.gif")):
                self.links.append((url, a.get("alt") or "본문 이미지"))


def fetch(url, limit):
    for _ in range(4):
        p = urlsplit(url)
        if p.scheme != "https" or p.port not in (None, 443) or not p.hostname or p.username:
            raise ValueError("공개 HTTPS 주소만 지원")
        if not all(ipaddress.ip_address(x[4][0]).is_global for x in socket.getaddrinfo(p.hostname, 443)):
            raise ValueError("내부 주소 제외")
        with requests.get(url, stream=True, timeout=9, allow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                continue
            r.raise_for_status()
            data = bytearray()
            for chunk in r.iter_content(65536):
                data.extend(chunk)
                if len(data) > limit:
                    raise ValueError("크기 제한 초과")
            return url, bytes(data)
    raise ValueError("리디렉션 한도 초과")


def quality(w, h):
    scale = min(w / 1080, h / 1350)
    return round(60 * min(1, scale) + 40 * min(w / h / .8, .8 * h / w))


def discover(file):
    issue = json.loads(file.read_bytes())
    folder = BASE / file.stem
    folder.mkdir(parents=True, exist_ok=True)
    pages = {c["source"]: "원고 출처" for c in issue["cards"] if c.get("source")}
    pages.update(issue.get("image_sources", {}))
    if not pages:
        raise ValueError("원고에 source 또는 image_sources가 필요합니다")
    items, errors, seen = {}, [], set()
    for page, label in pages.items():
        try:
            base, html = fetch(page, 5000000)
            parser = Pictures()
            parser.feed(html.decode("utf-8", "replace"))
        except Exception as exc:
            errors.append(f"{label}: {type(exc).__name__}")
            continue
        before = len(items)
        for path, alt in parser.links[:12]:
            url = urljoin(base, path)
            if not path or url in seen or len(items) >= 20:
                continue
            seen.add(url)
            try:
                final, data = fetch(url, 15000000)
                key = hashlib.sha256(data).hexdigest()
                if key in items:
                    continue
                with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as im:
                    if im.width * im.height > 32000000 or min(im.size) < 400:
                        continue
                    img = ImageOps.exif_transpose(im)
                    w, h = img.size
                    img.thumbnail((800, 1000))
                    img.convert("RGB").save(folder / (key + ".jpg"), quality=88)
                (folder / (key + ".original")).write_bytes(data)
                items[key] = dict(id=key, source=page, url=final, label=f"{label} · {alt[:80]}",
                                  width=w, height=h, score=quality(w, h))
            except (OSError, ValueError, Image.DecompressionBombError, requests.RequestException) as exc:
                errors.append(f"{label} · 이미지 {len(seen)}: {type(exc).__name__}")
        if len(items) == before:
            errors.append(f"{label} · 추가 후보 없음")
    print(len(items), "candidates", len(errors), "warnings")
    if not items:
        raise SystemExit("No candidates. Previous results preserved. " + str(errors))
    manifest = folder / "candidates.json"
    temp = manifest.with_suffix(".tmp")
    temp.write_text(json.dumps(dict(items=sorted(items.values(), key=lambda i: -i["score"]),
                                    errors=errors), ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(manifest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    discover(ap.parse_args().file)
