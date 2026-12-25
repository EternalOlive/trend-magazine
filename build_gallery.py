"""Build a standalone, local-file-compatible review gallery. Never publish."""
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from PIL import Image, ImageOps
from cardnews.gallery_covers import masks, original, variants
import hashlib

HEADINGS = {
    "2026-12-23-01-LIFESTYLE": "모나미 마카로\n내가 칠하는 파우치",
    "2026-12-23-02-DESIGN": "야말의 레고에\n304가 숨은 이유",
    "2026-12-23-03-FILM": "〈젤다의 전설〉 실사판\n한국은 4월 28일 개봉",
    "2026-12-23-04-OTT": "〈환승연애5〉가 돌아온다\n1월 27일 저녁 6시",
}

def check_copy(heading, caption, refs):
    problems=[]
    if len(heading.splitlines())!=2 or not all(line.strip() for line in heading.splitlines()):
        problems.append("두 줄 표지 제목")
    if not 1<=len(caption)<=2200 or len(caption.split("\n\n"))<3 or len(caption.splitlines()[0])>90:
        problems.append("도입부·본문·분량")
    if not refs["code"] or refs["account"] not in caption or not refs["facts"]:
        problems.append("소재 계정·원문·사실 근거")
    if not re.search(r"^(사진|이미지 출처)\s+\S",caption,re.M) or not all(
            x["page"] and x["original"] for x in refs["images"]):
        problems.append("사진 크레딧·원본")
    body=caption.split("소재 발견")[0]
    for number in re.findall(r"\d+월\s*\d+일|\d+[시원명개]?",heading):
        if not re.search(r"(?<!\d)"+re.escape(number).replace(r"\ ",r"\s*")+r"(?!\d)",body):
            problems.append("캡션과 날짜·숫자 불일치 "+number)
    if not any(word[:2] in body for word in re.findall(r"[가-힣A-Za-z]{2,}",heading)):
        problems.append("제목과 본문에 공통 주제어 없음")
    if problems:
        raise ValueError(heading+" / "+", ".join(problems))

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
URL = re.compile(r"https?://[^\s<>\"']+")
NAMES = {
    "gsartscenter.com":"GS아트센터 · 슬립 공연 안내", "thehyundai.com":"더현대Hi · 신촌점 예약",
    "cosette.kr":"코제트 · 방탈출 소개", "m.comic.naver.com":"상C · 네이버웹툰 원작",
    "nocutnews.co.kr":"노컷뉴스 · 학예연구부 인터뷰", "hankookilbo.com":"한국일보 · 동그람이 인터뷰",
    "sotwe.com":"@withEverland 게시물 · Sotwe 경유", "news.samsungcnt.com":"삼성물산 뉴스룸 · 에버랜드",
    "nike.com":"나이키 코리아 · ACG", "mediahub.seoul.go.kr":"서울시 내 손안에 서울",
    "commons.wikimedia.org":"위키미디어 공용", "wikitree.co.kr":"위키트리", "insight.co.kr":"인사이트",
    "donga.com":"동아일보", "news1.kr":"뉴스1", "gizmodo.com":"기즈모도",
    "heimendinger.art":"Ned Botwood · Marc Heimendinger 포트폴리오",
    "series.naver.com":"네이버 시리즈", "comic.naver.com":"네이버웹툰", "stnsports.co.kr":"STN뉴스",
    "deutschegrammophon.com":"도이치 그라모폰", "philharmoniedeparis.fr":"파리 필하모니"
}


def credit(page="", original="", note="", name=""):
    host = urlsplit(page or original).hostname or ""
    return dict(page=page, original=original, name=name or NAMES.get(host.removeprefix("www."),host) or "기록 없음", note=note)


def references(topic, images, facts=(), note=""):
    match = re.search(r"instagram\.com/([\w.]+)/(?:p|reel|tv)/([\w-]+)",topic)
    return dict(topic=topic, account="@"+match[1] if match else "", code=match[2] if match else "",
                note=note, images=images, facts=[credit(url) for url in facts])


def read_sources(folder, n):
    config=folder/"sources.json"
    if config.exists():
        data=json.loads(config.read_bytes())
        images=[credit(**{k:v for k,v in item.items() if k in {"page","original","note","name"}})
                for item in data["images"]]
        if len(images)!=n:
            raise ValueError(f"{folder} 이미지별 출처 수를 확인하세요")
        return references(data["topic"],images,data.get("facts",[]),data.get("note",""))
    file=folder/"sources.txt"
    lines=file.read_text("utf8").splitlines() if file.exists() else []
    links=URL.findall("\n".join(lines))
    if folder.parent != OUT/"dec22/posts":
        return references("",[credit() for _ in range(n)],links,"기존 링크의 용도 미확인")
    topic=links[0]
    if folder.name=="01-sleep":
        return references(topic,[credit(links[1],links[2],"과거 공연 사진 · 서울 실황 아님")],[links[1]])
    first=next(i for i,line in enumerate(lines) if line.startswith("01 "))
    images=[]
    for i in range(first,len(lines),2):
        images.append(credit(lines[i].split()[1],lines[i+1]))
    if len(images)!=n:
        raise ValueError(folder)
    return references(topic,images,URL.findall("\n".join(lines[:first]))[1:])


def alternatives(key, folder, refs, paths):
    pool=[]
    if key=="2026-12-22-01-sleep":
        base=ROOT/"data/image_review/2026-12-22"
        decisions=json.loads((base/"decisions.json").read_bytes())
        for item in json.loads((base/"candidates.json").read_bytes())["items"]:
            status=decisions.get(item["id"],{})
            reason="제외 · "+status["note"] if status.get("status")=="rejected" else item["label"]
            pool.append((base/(item["id"]+".original"),credit(item["source"],item["url"],reason)))
        for i in (0,1):
            pool.append((OUT/f"sleep-2027/cover-review/concert{i}.jpg",
                         credit("https://heimendinger.art/",f"https://heimendinger.art/img/carousel/sleep-2025-{i+2}.jpeg","해외 공연")))
    elif key.startswith("2026-12-22-"):
        indexes={"02-escape":[3,8,14,17],"03-cats":[1],"04-sheep":[0],"05-acg":[7,10]}
        for k in indexes.get(key[11:],[]):
            site,urls=json.loads((OUT/f"dec22/{k}.json").read_bytes())
            for file in sorted((OUT/"dec22").glob(f"{k}-*.jpg")):
                pool.append((file,credit(site,urls[int(file.stem.split("-")[1])])))
    elif key=="2026-12-10-05":
        base=ROOT/"cardnews/2026-12-10/images"
        for name,r in json.loads((base/"sources.json").read_bytes()).items():
            if name.startswith("05_") and (base/"extra"/name).exists():
                pool.append((base/"extra"/name,credit(r["page"].split()[0],r["img"].split()[0],"제외 · 2025년 행사")))
    seen={r["original"] for r in refs["images"]}
    result=[]
    for path,info in pool:
        if info["original"] in seen:
            continue
        seen.add(info["original"])
        name=f"candidate-{len(result)+1}.webp"
        with Image.open(path) as im:
            info["size"]=f"{im.width} × {im.height}"
            im.thumbnail((740,740),Image.Resampling.LANCZOS)
            im.save(folder/name,"WEBP",quality=85)
        paths.append(path)
        result.append(dict(info,file=name))
    return result


def archive():
    old = ROOT / "cardnews/2026-12-10"
    page = (old / "review.html").read_text("utf8")
    slides = json.loads((old / "posts_draft/slides.json").read_bytes())
    credits = json.loads((old / "images/sources.json").read_bytes())
    saved={p["code"]:p["url"] for p in json.loads((ROOT/"data/instagram.json").read_bytes())["posts"]}
    codes=["DgtmCgpE9Oe","DgtjlaTE-qe","DgtM2qrIP6h","DgtFJUdTIrC","DgsV4OwnakL"]
    for num, files in slides.items():
        section = page.split(f"<section><h2>게시물 {num} · ", 1)[1]
        title = html.unescape(section.split("</h2>")[0])
        body = section.split('<div class="cap">', 1)[1].split("</div>")[0]
        caption = html.unescape(re.sub("<[^>]*>", "", body.replace("<br>", "\n").replace("</p>", "\n\n"))).strip()
        refs, pics = [], []
        for n, file in enumerate(files, 1):
            ref = credits.get(Path(file).name, {})
            refs.append(credit(ref.get("page","").partition(" ")[0],ref.get("img","").partition(" ")[0],ref.get("lic","")))
            pics.append(old / f"posts_draft/png/{num}_s{n}.png")
        note="수집 기록에서 같은 소재의 게시물을 연결했어요. 최초 발견 경로는 미확인입니다."
        if num=="02":
            note+=" 수집 계정은 @dailyfashion_news, 게시물 주소는 @dailyfood_news입니다."
        yield "2026-12-10", num, title, caption, pics, references(saved[codes[int(num)-1]],refs,note=note)


def drafts():
    batches = {"2026-12-22": OUT / "dec22/posts", "2026-12-23": OUT / "dec23/review"}
    batches.update({p.name:p for p in (ROOT/"gallery-input").glob("????-??-??") if p.is_dir()})
    names = ["막스 리히터 〈슬립〉 내한", "44교시 생존수업 방탈출", "박물관 고양이 오남매",
             "에버랜드 흑비양 태양", "나이키 ACG 동지 하이킹"]
    dec23 = {
        "01-LIFESTYLE":"모나미 파우치에 색을 입히는 건 나",
        "02-DESIGN":"라민 야말의 레고에 숨은 숫자 304",
        "03-FILM":"하이랄로 가는 첫날, 한국은 4월 28일",
        "04-OTT":"〈환승연애5〉 첫 방송은 수요일 저녁",
    }
    editorial = OUT / "dec23/editorial.json"
    reasons = {}
    if editorial.exists():
        chosen, _ = json.loads(editorial.read_bytes())
        source_rows = json.loads((OUT/"dec23/rows.json").read_bytes())
        reasons = {source_rows[item[0]]["url"]:item[3] for item in chosen}
    for day, batch in batches.items():
        for folder in sorted(batch.glob("*/caption.txt")):
            p = folder.parent
            title = p / "title.txt"
            label = title.read_text("utf8").strip() if title.exists() else (
                names[int(p.name[:2])-1] if day == "2026-12-22" else dec23.get(p.name,p.name))
            photos = sorted(f for f in p.iterdir() if re.fullmatch(r"\d{2}\.(jpg|jpeg|png|webp)", f.name, re.I))
            refs = read_sources(p,len(photos))
            if day == "2026-12-23":
                refs["note"] = reasons.get(refs["topic"], refs["note"])
                first={"02-DESIGN":1,"04-OTT":2}.get(p.name,0)
                for items in (photos,refs["images"]):
                    items.insert(0,items.pop(first))
            yield day, p.name, label, folder.read_text("utf8").strip(), photos, refs


def build(target):
    target.mkdir()
    for name in ["index.html","gallery.css","gallery.js"]:
        shutil.copyfile(ROOT/"webapp/gallery"/name,target/name)
    shutil.copyfile(ROOT/"design/tokens.css",target/"tokens.css")
    (target/".nojekyll").touch()
    posts = []
    batches=sorted([*archive(), *drafts()], key=lambda x:x[0], reverse=True)
    covers=[(files[0],HEADINGS[day+"-"+slug]) if day=="2026-12-23" else original(day,slug,files[0],title)
            for day,slug,title,_,files,_ in batches]
    layers=masks([heading for _,heading in covers])
    for (day, slug, title, caption, files, refs),(raw,heading),mask in zip(batches,covers,layers):
        if not files or not caption or not re.fullmatch(r"[\w-]+",slug):
            raise ValueError((day,slug))
        key = day+"-"+slug
        folder = target/"media"/key
        folder.mkdir(parents=True)
        for i, path in enumerate(files,1):
            with Image.open(path) as source:
                pic = ImageOps.exif_transpose(source).convert("RGB")
                if pic.size != (1080,1350):
                    if day != "2026-12-23":
                        raise ValueError((path,pic.size))
                    pic = ImageOps.fit(pic,(1080,1350),method=Image.Resampling.LANCZOS)
                if path.suffix.lower() == ".jpg" and source.size == (1080,1350):
                    shutil.copyfile(path,folder/f"{i}.jpg")
                else:
                    pic.save(folder/f"{i}.jpg",quality=94)
                if i==1:
                    ImageOps.fit(pic,(520,650),method=Image.Resampling.LANCZOS).save(folder/"thumb.webp",quality=87)
        paths=[raw,*files[1:]]
        candidates=alternatives(key,folder,refs,paths)
        checked=day not in ("2026-12-10","2026-12-22")
        if checked:
            check_copy(heading,caption,refs)
            if not all(path.is_file() for path in paths):
                raise ValueError(key+" 표지 원본 누락")
        attempts=variants(folder,paths,mask,checked)
        refs["images"][0]["hasPlain"]=raw.is_file()
        posts.append(dict(id=key,date=day,title=title.replace("\n"," "),caption=caption,count=len(files),refs=refs,candidates=candidates))
        digest=hashlib.sha256(json.dumps(posts[-1],sort_keys=True).encode())
        for file in sorted(folder.glob("*.jpg")):
            digest.update(file.read_bytes())
        posts[-1].update(revision=digest.hexdigest(),checks=attempts)
    (target/"data.js").write_text("const posts = "+json.dumps(posts,ensure_ascii=False)+";\n","utf8")
    final=json.loads((target/"data.js").read_text("utf8").removeprefix("const posts = ").rstrip(";\n"))
    for post,(_,heading) in zip(final,covers,strict=True):
        if post["date"] in {"2026-12-10","2026-12-22"}:
            continue
        check_copy(heading,post["caption"],post["refs"])
        if len(post["checks"])!=post["count"]+len(post["candidates"]):
            raise ValueError(post["id"]+" 표지 검수 누락")
        for i,attempts in enumerate(post["checks"]):
            print(post["id"],i+1,"contrast:",[white-bg for white,bg in attempts])
    index=target/"index.html"
    markup=index.read_text("utf8")
    for name in ("data.js","gallery.js","gallery.css","tokens.css"):
        version=hashlib.sha256((target/name).read_bytes()).hexdigest()[:16]
        markup=markup.replace('"'+name+'"','"'+name+'?v='+version+'"')
    index.write_text(markup,"utf8")
    print(len(posts), "posts,", sum(p["count"] for p in posts), "images")


if __name__ == "__main__":
    with TemporaryDirectory(dir=OUT) as temp:
        stage = Path(temp)/"site"
        build(stage)
        site = OUT/"gallery"
        if site.exists():
            if not (site/"data.js").exists():
                raise FileExistsError(site)
            site.rename(Path(temp)/"previous")
        stage.rename(site)
    with ZipFile(OUT/"gallery-pages.zip","w",ZIP_DEFLATED) as z:
        for file in site.rglob("*"):
            if file.is_file():
                z.write(file,file.relative_to(site))
