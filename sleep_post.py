"""Build the Seoul SLEEP carousel locally with python -B sleep_post.py."""
import json
import math
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageFont, ImageOps

from image_review import ROOT, BASE, review

ISSUE = "2026-12-22"
OUT = ROOT / "output" / "sleep-2027"
INK, ICE, WHITE = "#101021", "#C1B9FF", "#FAF9F4"
KO, BODY, IT, EN = "malgunbd.ttf", "malgun.ttf", "georgiai.ttf", "arialbd.ttf"
CAPTION = """공연 보다가 잠들면 아까울까요? 이번엔 아예 침대에 누워서 듣습니다. 🌙

2027년 5월, 서울 GS아트센터 무대에 침대 100개가 놓입니다. 막스 리히터와 율리아 마르의 〈슬립: 극장에서의 하룻밤〉은 밤 11시에 시작해 다음 날 아침 7시에 끝나요. 눈을 감고 잠이 들어도, 문득 새벽에 깨어도 연주는 계속됩니다.

두 밤 중 막스 리히터가 직접 연주하는 건 금요일뿐이에요. 아메리칸 컨템퍼러리 뮤직 앙상블(ACME)은 이틀 모두 무대에 섭니다.

5월 21일(금) 밤 → 22일(토) 아침  ·  전석 18만 원
5월 22일(토) 밤 → 23일(일) 아침  ·  전석 15만 원

19세 이상 관람 가능(2008년생 포함 이전 출생자)
예매 정보는 GS아트센터 홈페이지에서 ‘슬립’을 검색해 확인하세요.

같이 갈 친구에게 먼저 물어보세요. “혹시 나 코 골아?”

공연 정보  @gsartscenter
소재 발견  @the_edit.co.kr"""


def card(n, bg, fg):
    im = Image.new("RGB", (1080, 1350), bg)
    d = ImageDraw.Draw(im)

    def put(x, y, line, size, color=fg, face=KO, anchor="lt"):
        font = ImageFont.truetype(face, size)
        a, b, c, e = d.textbbox((x, y), line, font=font, anchor=anchor)
        if min(a, b) < 0 or c > 1080 or e > 1350:
            raise ValueError(line)
        d.text((x, y), line, color, font=font, anchor=anchor)

    put(67, 58, "SLEEP", 40, fg, IT)
    put(243, 69, "SEOUL     /     MAY  2027", 24, fg, EN)
    put(1010, 65, f"0{n}   /   04", 28, fg, EN, "rt")
    d.line((70, 123, 1010, 123), fg, 2)
    return im, d, put


def pages(photos):
    im, d, t = card(1, INK, WHITE)
    t(62, 191, "공연장에 침대가", 112)
    t(62, 338, "100개나 깔린다", 114, ICE)
    t(72, 520, "막스 리히터 × 율리아 마르   〈슬립: 극장에서의 하룻밤〉", 35)
    if photos:
        im.paste(ImageOps.fit(photos[0], (1080, 724)), (0, 626))
    else:
        # Ten rows of ten beds, split down the middle by an aisle.
        for row in range(10):
            for col in range(10):
                step = 58 + row * 4
                x = int(540 + (col - 4.5) * step + (-25 if col < 5 else 25))
                y = 625 + 48 * row + 2 * row ** 2
                w = step // 3
                color = WHITE if (row, col) == (6, 4) else ICE
                d.rounded_rectangle((x-w, y, x+w, y+step-13), 6, color)
                d.rounded_rectangle((x-w+5, y+4, x+w-5, y+step//4), 4, INK)
    yield im

    im, d, t = card(2, ICE, INK)
    t(66, 197, "잠이 들어도", 103)
    t(66, 330, "연주는 계속돼요", 103)
    for j in range(9):
        x = 100 + 110*j
        y = 812 - int(201*math.sin(math.pi*j/8))
        d.ellipse((x-29, y-29, x+29, y+29), INK)
        if j < 8:
            shift = 8*j
            d.ellipse((x-29+shift, y-29, x+29+shift, y+29), ICE)
        if j == 0:
            d.ellipse((x-29, y-29, x+29, y+29), outline=INK, width=3)
        if j == 4:
            t(x, y-113, "8 hours", 55, INK, IT, "mt")
    t(65, 884, "23:00", 88, INK, EN)
    t(1015, 884, "07:00", 88, INK, EN, "rt")
    d.line((70, 1020, 1010, 1020), INK, 2)
    t(70, 1081, "밤 11시, 무대 위 침대에 누워 음악을 듣습니다.", 41)
    t(70, 1153, "마지막 음이 울릴 때쯤이면 다음 날 아침이에요.", 41, INK, BODY)
    yield im

    im, d, t = card(3, INK, WHITE)
    if photos:
        im.paste(ImageOps.fit(photos[1], (1080, 613), centering=(.5, 0)), (0, 158))
    else:
        for j in range(64):
            points = []
            for x in range(0, 1081, 3):
                h = math.sin(x/160+j/18)*math.sin(math.pi*x/1080)
                points.append((x, 319+j*5+int(142*h)))
            d.line(points, ICE, 2)
        t(69, 654, "Max Richter", 72, ICE, IT)
    t(66, 837, "리히터의 연주를", 88)
    t(66, 957, "듣고 싶다면 금요일에", 87, ICE)
    t(70, 1134, "막스 리히터는 5월 21일에만 직접 연주해요.", 42)
    t(70, 1203, "앙상블 ACME는 이틀 모두 무대에 섭니다.", 42, WHITE, BODY)
    yield im

    im, d, t = card(4, WHITE, INK)
    t(65, 199, "어느 밤을 고를까요?", 91)
    t(72, 355, "2027년 5월   ·   서울 GS아트센터", 39)
    for y, day, end, price, players in [
        (470, "21일 금요일", "22일 토요일", "전석 18만 원", "막스 리히터 + ACME"),
        (754, "22일 토요일", "23일 일요일", "전석 15만 원", "ACME")]:
        d.line((70, y, 1010, y), INK, 2)
        t(68, y+43, day, 64)
        t(1009, y+43, price, 64, INK, KO, "rt")
        t(71, y+152, f"밤 11시  →  {end} 아침 7시", 37, INK, BODY)
        t(71, y+214, players, 32, "#56479D")
    d.rectangle((0, 1057, 1080, 1350), ICE)
    t(70, 1115, "19세 이상 관람 가능  ·  2008년생 포함 이전 출생자", 36)
    t(70, 1203, "GS아트센터 홈페이지에서 ‘슬립’을 검색하세요.", 40)
    yield im


def export(assets):
    doc = json.loads((ROOT / "issues" / f"{ISSUE}.json").read_bytes())
    name = "photo-review-only" if assets else "graphic"
    target = OUT / name
    target.mkdir(parents=True, exist_ok=True)
    notes = [doc["reference"], "참고 게시물 표기  Image @gsartscenter, 유튜브 <Max richter>",
             "붉은 조명의 참고 표지와 공식 흑백 공연 사진은 다른 컷. 동일 원본 미확인.",
             "공연 정보  " + doc["cards"][0]["source"]]
    photos = []
    caption = CAPTION
    if assets:
        notes.insert(0, "내부 검토 전용. 게시 전 각 이미지 사용 범위와 크레딧 확인 필요.")
        for n, item in zip((1, 3), assets):
            notes.extend([f"{n}장  {item['status']}", item["source"], item["url"]])
            with Image.open(BASE / ISSUE / (item["id"] + ".original")) as src:
                photos.append(src.convert("RGB"))
        caption += "\n공연 참고 사진  GS아트센터 홈페이지(서울 공연 실황 아님)\n인물 사진 출처  Deutsche Grammophon"
    caption += "\n\n#막스리히터 #슬립 #GS아트센터 #서울공연 #이색공연"
    preview = Image.new("RGB", (972, 1212), "#DEDDE2")
    with ZipFile(OUT / (name + ".zip"), "w") as archive:
        for i, im in enumerate(pages(photos)):
            path = target / f"{i+1:02}.jpg"
            im.save(path, quality=96, subsampling=0)
            archive.write(path, path.name)
            preview.paste(im.resize((480, 600), Image.Resampling.LANCZOS), (492*(i%2), 612*(i//2)))
        for file, text in [("caption.txt", caption), ("sources.txt", "\n".join(notes))]:
            (target / file).write_text(text, encoding="utf8")
            archive.write(target / file, file)
    preview.save(target / "preview.jpg", quality=94)


if __name__ == "__main__":
    export([])
    items = review(ISSUE)["items"]
    picks = [i for prefix in ("f230a69c10587ecf", "9c57e8edba0dafd0")
             for i in items if i["id"].startswith(prefix) and i["status"] != "rejected"]
    if len(picks) == 2:
        export(picks)
