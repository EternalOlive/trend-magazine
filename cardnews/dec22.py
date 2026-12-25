"""Build the five December 22 editorial drafts from locally reviewed assets."""
import json
import shutil
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from render_photo import render

out = Path(__file__).resolve().parents[1] / "output" / "dec22"
dest = out / "posts"
dest.mkdir(exist_ok=True)
posts = [
    ("01-sleep", "", [], "the_edit.co.kr/p/DhP177Ph1Gb", "GS아트센터 공식 공연 안내에 실린 과거 공연 사진", """공연 보다가 잠들어도 될까요? 이번엔 아예 침대에 누워서 듣습니다. 🌙

2027년 5월, 서울 GS아트센터 무대에 침대 100개가 놓여요. 막스 리히터와 율리아 마르의 〈슬립: 극장에서의 하룻밤〉은 밤 11시에 시작해 다음 날 아침 7시에 끝납니다. 잠깐 눈을 붙이고 새벽에 깨도 같은 공연이 이어지고 있겠죠.

막스 리히터의 연주를 듣고 싶다면 금요일을 고르세요. 리히터는 첫날에만 직접 연주하고, 앙상블 ACME는 이틀 모두 무대에 섭니다.

5월 21일(금) 밤 → 22일(토) 아침 · 전석 18만 원
5월 22일(토) 밤 → 23일(일) 아침 · 전석 15만 원
19세 이상 관람 가능(2008년생 포함 이전 출생자)
예매 안내는 GS아트센터 홈페이지에서 ‘슬립’을 검색하세요.

#막스리히터 #슬립 #GS아트센터 #서울공연"""),
    ("02-escape", "〈44교시 생존수업〉이\n신촌에선 공포 방탈출로", [(3,0,50)], "_tripgoing/p/DhP8xWQk7PR", "상C · 네이버웹툰 〈44교시 생존수업〉 원작 이미지", """학교를 통째로 삼켜버린 ‘검은 원’. 그 안에 친구들과 함께 떨어진다면 누가 제일 먼저 출구를 찾을까요?

상C 작가의 네이버웹툰 〈44교시 생존수업〉이 신촌에서 공포 방탈출로 이어졌어요. 웹툰에서는 도윤과 친구들이 출구를 찾지만, 여기서는 여러분이 직접 교실에 남은 단서를 찾아야 해요.

장소는 현대백화점 신촌점 옆 별관입니다. 본관으로 들어가기 전에 위치를 확인하세요. 운영 일정과 예약 가능 시간은 더현대Hi에서 ‘44교시 생존수업’을 검색해 확인할 수 있어요.

#44교시생존수업 #네이버웹툰 #신촌방탈출 #공포방탈출"""),
    ("03-cats", "박물관에 출근하는\n아기 고양이 오남매", [(1,7,42),(1,4,54),(1,12,50)], "_tripgoing/p/DhP1zxfk_Lt", "한국일보에 실린 동그람이의 충청남도역사박물관 인터뷰", """책상에 잠깐 엎드렸더니 등 위에 고양이가 자리를 잡았습니다. 이럴 땐 누가 먼저 일어나야 할까요? 🐈

충남 공주에 있는 충청남도역사박물관 이야기예요. 어미 없이 발견된 아기 고양이 다섯 마리를 직원들이 함께 돌보면서 박물관의 아침 풍경이 달라졌어요.

아침마다 고양이 화장실 모래를 치우는 건 관장님 몫. 낮에 넘어간 화분을 수습하는 건 가장 먼저 발견한 사람 몫이랍니다. 회의에 동석하는 고양이도 있고요.

오남매의 근황은 박물관 공식 인스타그램과 스레드에서 만날 수 있어요.

#충청남도역사박물관 #공주 #박물관고양이 #고양이오남매"""),
    ("04-sheep", "구름이와 별이의 아들\n아기 흑비양 이름은 태양", [(0,8,60),(0,1,50),(0,4,50)], "hweekmag/p/DhPsFYEmH5d", "삼성물산 뉴스룸 · 에버랜드", """아빠는 구름, 엄마는 별. 둘 사이에서 태어난 아기 양에게 ‘태양’이라는 이름이 생겼어요. ☀️

11월 7일 에버랜드에서 태어난 수컷 흑비양이에요. 에버랜드는 SNS로 이름을 공모한 뒤 현장 투표를 거쳐 이름을 정했어요.

하얀 곱슬털 사이로 얼굴과 귀만 새까맣게 보이죠. 스위스 발레 지역이 고향인 ‘발레 블랙노즈’의 특징이에요. 두 번째 사진에선 엄마와 나란히 걷는 태양이의 작은 보폭을 눈여겨보세요.

태양이가 지내는 곳은 에버랜드 프렌들리랜치입니다.

#에버랜드 #흑비양 #태양이 #발레블랙노즈"""),
    ("05-acg", "팥죽 먹고 밤길 걷기\n나이키 ACG의 동지", [(7,11,50)], "fastpapermag/p/DhQUvgvnQJm", "나이키 코리아 · ACG 북촌 마루 전경", """일 년 중 밤이 가장 긴 날, 나이키는 팥죽 한 그릇을 준비했어요.

나이키 ACG가 북촌 마루에서 선보인 ‘동지 야간 하이킹’ 이야기입니다. 붉은 팥죽을 먹으며 액운을 쫓는 동지 풍습에, 어두워진 뒤 함께 산길을 걷는 일정을 더했어요.

앞서 북촌 마루에서는 하이킹을 마친 뒤 김치 명장과 김장을 하는 프로그램도 선보였어요. 다음 계절엔 어떤 음식을 곁들이면 좋을까요?

동지 하이킹은 모집이 끝났어요. 사진은 프로그램을 기획한 ACG 북촌 마루의 전경입니다.

#나이키ACG #북촌마루 #동지 #야간하이킹""")
]
extras = [
    "https://www.gsartscenter.com/program/detail/716",
    "https://hi.thehyundai.com/o4o/reservation/detail/store?brndLowCd=A91787&storeCd=270\nhttps://cosette.kr/44gyosi-survival-class-escape-room-sinchon/",
    "https://www.nocutnews.co.kr/news/6592119",
    "https://www.sotwe.com/withEverland?lang=en",
    "https://www.nike.com/kr/ACG"]
board = Image.new("RGB", (1104, 912), "#eeeef0")
captions = []
for n, (slug, title, images, ref, credit, copy) in enumerate(posts):
    folder = dest / slug
    folder.mkdir(exist_ok=True)
    notes = ["내부 검토용 · 재게시 허가 미확인", "https://www.instagram.com/"+ref+"/", extras[n]]
    if not images:
        shutil.copyfile(out.parent / "sleep-2027/cover-review/gs-cover.jpg", folder / "01.jpg")
        notes.append(next(i["url"] for i in json.loads((out.parents[1]/"data/image_review/2026-12-22/candidates.json").read_bytes())["items"] if i["id"].startswith("f230a69c")))
    for j, (k,i,pos) in enumerate(images,1):
        site, links = json.loads((out / f"{k}.json").read_bytes())
        notes.extend([f"{j:02}  {site}", links[i]])
        path = folder / f"{j:02}.jpg"
        if not path.exists() or j == 1:
            render(out / f"{k}-{i}.jpg", title if j == 1 else "", pos, path)
    text, tags = copy.rsplit("\n\n",1)
    caption = f"{text}\n\n이미지 출처  {credit}\n소재 발견  @{ref.split('/')[0]}\n\n{tags}"
    (folder/"caption.txt").write_text(caption,encoding="utf8")
    (folder/"sources.txt").write_text("\n".join(notes),encoding="utf8")
    captions.append(caption)
    with Image.open(folder/"01.jpg") as im:
        board.paste(im.resize((360,450),Image.Resampling.LANCZOS),((n%3)*372,(n//3)*462))
board.save(out/"preview.jpg",quality=96)
(out/"captions.txt").write_text("\n\n──────────────\n\n".join(captions),encoding="utf8")
with ZipFile(out/"dec22-review.zip","w") as z:
    for p in sorted(dest.glob("*/*")):
        if p.suffix in (".jpg",".txt"):
            if p.suffix == ".jpg":
                with Image.open(p) as im:
                    assert im.size == (1080,1350)
                    im.verify()
            z.write(p,p.relative_to(dest))
with ZipFile(out/"dec22-review.zip") as z:
    assert z.testzip() is None
    print(z.namelist())
