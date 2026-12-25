"""Extract the T1 title style once per batch and prepare static slide variants."""
import hashlib
import html
import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageOps, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "cardnews/2026-12-10"


def original(day, slug, file, title):
    if day == "2026-12-10":
        page = OLD / f"posts_draft/{slug}_s1.html"
    elif day == "2026-12-22":
        page = ROOT/"output/sleep-2027/cover-review/gs-cover.html" if slug=="01-sleep" else file.with_suffix(".html")
    else:
        return (file.parent/"cover-original.jpg", title)
    markup = page.read_text("utf8")
    heading = html.unescape(markup.split('<div class="t">')[1].split("</div>")[0])
    src = unquote(urlsplit(re.search(r'<img src="([^"]+)"', markup)[1]).path)
    if src.startswith("../images/"):
        path = page.parent/src
    elif "/data/image_review/" in src:
        path = ROOT/"data/image_review"/src.split("/data/image_review/")[1]
    else:
        path = ROOT/"output/dec22"/Path(src).name
    if not path.is_file() or not path.resolve().is_relative_to(ROOT):
        raise FileNotFoundError(path)
    return path, heading


def masks(headings):
    css = (OLD/"cards_v2/03.html").read_text("utf8").split("<style>")[1].split("</style>")[0]
    # Render the exact CSS and line breaks on black, then use luminance as alpha.
    style = "body{height:auto;overflow:visible;background:black}.card{height:220px;background:black}.t{top:20px}"
    rows = "".join(f'<div class="card"><div class="t">{html.escape(t)}</div></div>' for t in headings)
    markup = f'<!doctype html><meta charset="utf-8"><style>{css}{style}</style>{rows}'
    cache = ROOT/"output"/("t1-"+hashlib.sha256(markup.encode()).hexdigest()[:16]+".png")
    if not cache.exists():
        chrome = os.environ.get("CHROME",r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        with TemporaryDirectory(dir=ROOT/"output",ignore_cleanup_errors=True) as tmp:
            src = Path(tmp)/"titles.html"
            src.write_text(markup,"utf8")
            subprocess.run([chrome,"--headless","--disable-gpu","--no-first-run","--disable-background-networking",
                            f"--user-data-dir={tmp}",f"--window-size=1080,{220*len(headings)}",
                            "--force-device-scale-factor=1",f"--screenshot={cache}",src.as_uri()],check=True,timeout=60)
    with Image.open(cache) as sheet:
        for i in range(len(headings)):
            mask = sheet.crop((0,i*220,1080,(i+1)*220)).convert("L")
            if not mask.getbbox() or mask.getbbox()[0]<2:
                raise ValueError("표지 제목 길이 확인 필요: "+headings[i])
            yield mask


def inspect_cover(path, mask, top):
    """Measure light letter interiors and nearby background in the encoded JPEG."""
    with Image.open(path) as jpg:
        if jpg.size != (1080,1350):
            raise ValueError(f"{path}: 1080×1350 필요")
        area = jpg.convert("L").crop((0,top,1080,top+220))
    ink = mask.point(lambda v: 255 if v >= 240 else 0)
    ring = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(9)),mask).point(
        lambda v: 255 if v >= 220 else 0)
    def percentile(region, fraction):
        hist = area.histogram(region)
        left = sum(hist)*fraction
        if not left:
            raise ValueError(f"{path}: 제목 픽셀 누락")
        for value,n in enumerate(hist):
            left -= n
            if left <= 0:
                return value
    return percentile(ink,.05), percentile(ring,.95)


def render_checked(slide, mask, path, top):
    x,y,right,bottom = mask.getbbox()
    if x<45 or right>1035 or y<2 or bottom>218:
        raise ValueError(f"{path}: 두 줄 제목의 안전 여백 부족")
    attempts=[]
    for strength in (.70,.88,1.0):
        gradient=Image.new("L",(1,1350))
        gradient.putdata([round(255*strength*min(1,max(0,(i-top+365)/792),max(0,(top+425-i)/205) if top<500 else 1))
                          for i in range(1350)])
        cover=slide.copy()
        cover.paste("black",(0,0,1080,1350),gradient.resize(cover.size))
        cover.paste("white",(0,top,1080,top+220),mask)
        cover.save(path,quality=93)
        white,bg=inspect_cover(path,mask,top)
        attempts.append([white,bg])
        if white>=225 and white-bg>=115:
            return attempts
    raise ValueError(f"{path}: 제목 대비 재검사 실패 {attempts}")


def variants(folder, sources, mask, checked=False):
    results=[]
    dim = Image.new("L",(1,1350))
    dim.putdata([round(255*.7*max(0,y-558)/792) for y in range(1350)])
    dim = dim.resize((1080,1350))
    for i, src in enumerate(sources):
        if not src.exists():
            continue
        with Image.open(src) as original_image:
            im = ImageOps.exif_transpose(original_image).convert("RGBA")
            photo = Image.new("RGB", im.size, "#222")
            photo.paste(im, mask=im.getchannel("A"))
            slide = ImageOps.fit(photo,(1080,1350),method=Image.Resampling.LANCZOS)
        slide.save(folder/f"plain-{i}.jpg",quality=93)
        if checked:
            # Keep text on wide trailer stills intact in the carousel.
            if (folder.name.endswith("03-FILM") and i) or (folder.name.endswith("04-OTT") and src.stem=="01"):
                plain=ImageOps.pad(photo,(1080,1350),color="#161616")
                plain.save(folder/f"plain-{i}.jpg",quality=93)
                if i:
                    plain.save(folder/f"{i+1}.jpg",quality=93)
            top=923
            if folder.name.endswith("03-FILM") and src.stem=="01":
                top=285
            if folder.name.endswith("04-OTT") and src.stem!="01":
                slide=ImageOps.fit(photo.crop((0,int(photo.height*.09),photo.width,int(photo.height*.83))),
                                   (1080,1350),method=Image.Resampling.LANCZOS)
            path=folder/(f"cover-{i}.jpg" if i else "1.jpg")
            results.append(render_checked(slide,mask,path,top))
            if not i:
                with Image.open(path) as cover:
                    cover.resize((520,650),Image.Resampling.LANCZOS).save(folder/"thumb.webp",quality=87)
        elif i:
            slide.paste("black",(0,0,1080,1350),dim)
            slide.paste("white",(0,923,1080,1143),mask)
            slide.save(folder/f"cover-{i}.jpg",quality=93)
    return results
