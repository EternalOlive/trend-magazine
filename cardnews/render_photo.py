"""Render a real-photo carousel with the December T1 cover. Local drafts only."""
import html
import os
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "2026-12-10/cards_v2/03.html"


def render(photo, title, position, dest):
    if not photo.is_file():
        raise FileNotFoundError(photo)
    if title and len(title.splitlines()) != 2:
        raise ValueError("표지 제목은 두 줄로 작성하세요.")
    head = TEMPLATE.read_text(encoding="utf8").split('<div class="card">')[0]
    page = head + f'<div class="card"><img src="{photo.as_uri()}" style="object-position:{position}% 50%">'
    if title:
        page += '<div class="dim"></div><div class="t">' + html.escape(title) + '</div>'
    dest.with_suffix(".html").write_text(page + "</div>", encoding="utf8")
    chrome = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    with tempfile.TemporaryDirectory(dir=dest.parent, ignore_cleanup_errors=True) as tmp:
        shot = Path(tmp) / "card.png"
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run",
                        "--disable-background-networking", "--no-default-browser-check",
                        f"--user-data-dir={tmp}", "--window-size=1080,1350",
                        "--force-device-scale-factor=1", f"--screenshot={shot}",
                        dest.with_suffix(".html").as_uri()], check=True, timeout=40)
        with Image.open(shot) as frame:
            if frame.size != (1080, 1350) or frame.convert("L").getextrema()[0] > 80:
                raise ValueError("표지 크기 또는 이미지 로드 확인 필요")
            frame.convert("RGB").save(dest, quality=97, subsampling=0)


if __name__ == "__main__":
    base = HERE.parent / "output/sleep-2027"
    folder = base / "cover-review"
    front = folder / "concert1.jpg"
    wide = folder / "concert0.jpg"
    render(front, "침대에 누워 듣는 8시간\n막스 리히터 〈슬립〉 내한", 39, folder / "01.jpg")
    render(wide, "", 76, folder / "02.jpg")
    render(wide, "공연장에 침대 100개\n막스 리히터의 〈슬립〉", 76, folder / "alternate.jpg")
    caption = (base / "graphic/caption.txt").read_text(encoding="utf8").replace(
        "\n\n#", "\n사진  Ned Botwood · Max Richter SLEEP (과거 공연)\n\n#")
    (folder / "caption.txt").write_text(caption, encoding="utf8")
    (folder / "sources.txt").write_text(
        "내부 검토용 · 두 사진 모두 재게시 허가 미확인. 서울 실황 아님.\n"
        "사진 Ned Botwood · https://heimendinger.art/\n"
        "01 https://heimendinger.art/img/carousel/sleep-2025-3.jpeg\n"
        "02 및 대안 표지 https://heimendinger.art/img/carousel/sleep-2025-2.jpeg\n"
        "공연 정보 https://www.gsartscenter.com/program/detail/716\n"
        "소재 https://www.instagram.com/the_edit.co.kr/p/DhP177Ph1Gb/\n", encoding="utf8")
    with ZipFile(folder / "sleep-review.zip", "w") as bundle:
        for name in ("01.jpg", "02.jpg", "caption.txt", "sources.txt"):
            bundle.write(folder / name, name)
    preview = Image.new("RGB", (972, 600), "white")
    for i, name in enumerate(("01.jpg", "alternate.jpg")):
        with Image.open(folder / name) as cover:
            preview.paste(cover.resize((480, 600), Image.Resampling.LANCZOS), (i*492, 0))
    preview.save(folder / "compare.jpg", quality=96)
