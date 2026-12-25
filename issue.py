"""Render a reviewed or draft issue locally. No network or publishing."""
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
INK, PAPER, LIME = "#17231D", "#FAF7ED", "#C6F75C"


def block(draw, text, y, size, bottom, color):
    for px in range(size, 33, -4):
        font = ImageFont.truetype("malgunbd.ttf", px)
        lines = []
        for paragraph in text.strip().splitlines():
            line = ""
            for word in paragraph.split():
                candidate = (line + " " + word).strip()
                if font.getlength(candidate) > 910:
                    lines.append(line)
                    line = word
                else:
                    line = candidate
            lines.append(line)
        if y + len(lines) * px * 1.5 <= bottom and all(font.getlength(s) <= 910 for s in lines):
            for line in lines:
                draw.text((80, y), line, font=font, fill=color, anchor="lt")
                y += int(px * 1.5)
            return
    raise ValueError("카드 문구를 줄여주세요")


def render(file):
    raw = file.read_bytes()
    issue = json.loads(raw)
    cards = issue["cards"]
    if not 2 <= len(cards) <= 10 or not issue["caption"].strip():
        raise ValueError("카드 2~10장과 캡션이 필요합니다")
    sources = []
    for card in cards:
        if not all(card[k].strip() for k in ("title", "body", "section")):
            raise ValueError("빈 문구")
        link = card.get("source", "")
        if not link and issue.get("kind") == "intro":
            continue
        if urlsplit(link).scheme != "https" or not urlsplit(link).hostname:
            raise ValueError("뉴스 카드마다 공식 출처 URL이 필요합니다")
        sources.append(link)
    name = file.stem + "-" + hashlib.sha256(raw).hexdigest()[:10]
    base = ROOT / "output" / "issues"
    base.mkdir(parents=True, exist_ok=True)
    dest = base / name
    if dest.exists():
        return dest
    with TemporaryDirectory(dir=base) as tmp:
        folder = Path(tmp) / "draft"
        folder.mkdir()
        preview = Image.new("RGB", (270 * len(cards), 338))
        for i, card in enumerate(cards):
            bg, fg, accent = (INK, PAPER, LIME) if i == 0 else (PAPER, INK, INK)
            image = Image.new("RGB", (1080, 1350), bg)
            draw = ImageDraw.Draw(image)
            block(draw, "이번 주 세상에서 뜬 것", 78, 36, 160, fg)
            draw.line((80, 160, 1000, 160), fg, 3)
            draw.rounded_rectangle((80, 233, 140, 293), 30, LIME)
            block(draw, card["section"], 320, 40, 396, accent)
            block(draw, card["title"], 449, 94, 898, fg)
            block(draw, card["body"], 927, 46, 1190, fg)
            draw.line((80, 1210, 1000, 1210), fg, 2)
            block(draw, f"{i+1:02}  /  {len(cards):02}", 1250, 36, 1345, fg)
            image.save(folder / f"{i+1:02}.png")
            preview.paste(image.resize((270, 338)), (270*i, 0))
        preview.save(folder / "preview.jpg", quality=92)
        (folder / "caption.txt").write_text(issue["caption"], encoding="utf-8")
        (folder / "sources.txt").write_text("\n".join(dict.fromkeys(sources)), encoding="utf-8")
        folder.rename(dest)
    return dest


if __name__ == "__main__":
    print(render(Path(sys.argv[1])))
