"""Local tour of the original tools. Run python -B screen_index.py."""
import json
import mimetypes
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

import image_review

ROOT = Path(__file__).resolve().parent
TW = ROOT.parent/"TalkFile_biscit-twitter-trends/biscit-twitter-trends"
if not (TW/".next/server/app/index.html").is_file():
    TW = ROOT/"data/twitter"
OLD = ROOT/"cardnews/2026-12-10"
DATES = sorted((p.stem for p in (TW/"data").glob("????-??-??.json") if re.fullmatch(r"\d{4}-\d\d-\d\d",p.stem)),reverse=True)
labels = json.loads((ROOT/"data/labels.json").read_bytes())
screens = []


def section(group, title, desc, urls):
    screens.append(dict(group=group,title=title,desc=desc,urls=urls))


def listing(base, pattern="*.html"):
    def key(p):
        return [int(k) if k.isdigit() else k for k in re.split(r"(\d+)", p.name)]
    return ["/"+p.relative_to(ROOT).as_posix() for p in sorted(base.glob(pattern),key=key)]


section("소재 탐색","오늘의 추천 게시물","인스타그램 추천 · 애매 · 제외 분류와 지역 필터. 평가는 임시로만 반영됩니다.",["/index.html"])
section("소재 탐색","스와이프 평가","게시물을 한 장씩 보며 양질 · 별로 · 나중에 선택. 원본 평가 파일은 바뀌지 않습니다.",["/swipe.html"])
section("소재 탐색","BISCIT 트위터 트렌드",f"저장된 {len(DATES)}일치 트렌드를 날짜별로 탐색하고 카드를 선택합니다.",["/twitter.html"])
section("사진과 게시물","이미지 후보 검토실","이미지 해상도, 후보별 사용 근거와 승인 상태를 조회합니다. 여기서는 변경을 저장할 수 없습니다.",["/images.html"])
section("사진과 게시물","게시물 검토 · 사진 편집","현재 사용하는 갤러리입니다. 표지 교체와 사진 순서 변경은 기존 브라우저에 저장됩니다.",["http://127.0.0.1:8773/"])
section("사진과 게시물","12월 10일 기존 검수","사진을 가로로 훑으며 캡션과 출처를 함께 봅니다. 원래 수정본 탭은 비어 있습니다.",["/cardnews/2026-12-10/review.html"])
section("디자인과 시안","표지 디자인 비교","낫싱 캠페인 사진 한 장으로 만든 A~G 디자인 7종입니다.",["/cardnews/design/index.html"])
section("디자인과 시안","12월 9일 트렌드 5","초기 카드뉴스 6장입니다. 위 번호로 한 장씩 넘겨보세요.",listing(ROOT/"cardnews"))
for title,desc,base in [
    ("브랜드 소식 최종안","AI 안경부터 향수까지, 합본 표지와 개별 소식 5장입니다.", ROOT/"cardnews/final"),
    ("12월 10일 표지 초안","서울광장부터 리셋 쇼까지 처음 만든 표지 5종입니다.", OLD/"cards_draft"),
    ("12월 10일 표지 수정안","사진 구도와 제목 위치를 조정한 같은 소재의 두 번째 버전입니다.",OLD/"cards_v2")]:
    section("디자인과 시안",title,desc,["/"+(base/"index.html").relative_to(ROOT).as_posix(),*listing(base,"0*.html")])
section("개별 슬라이드","12월 10일 사진 전체","초안에 들어간 표지와 후속 사진입니다. 파일명 앞 두 자리가 게시물 번호입니다.",listing(OLD/"posts_draft"))
section("개별 슬라이드","슬립 표지 비교","공연 사진과 대안 표지, GS아트센터 표지를 비교합니다.",listing(ROOT/"output/sleep-2027/cover-review"))
section("개별 슬라이드","12월 22일 개별 시안","방탈출 · 고양이 · 흑비양 · ACG의 편집 전 카드입니다.",listing(ROOT/"output/dec22/posts","*/*.html"))

routes = {"/":ROOT/"webapp/screens.html","/index.html":ROOT/"output/app/index.html",
          "/swipe.html":ROOT/"output/app/swipe.html","/twitter.html":TW/".next/server/app/index.html"}
for base,prefix in [(ROOT/"cardnews","/cardnews/"),(ROOT/"output/app/img","/img/"),
                    (TW/".next/static","/_next/static/"),(ROOT/"output/dec22","/output/dec22/"),
                    (ROOT/"output/sleep-2027/cover-review","/output/sleep-2027/cover-review/")]:
    for f in base.rglob("*"):
        if f.is_file() and f.resolve().is_relative_to(base) and f.suffix.lower() in {".html",".css",".js",".woff2",".jpg",".png",".webp",".jpeg",".svg"}:
            routes[prefix+f.relative_to(base).as_posix()]=f


class Tour(BaseHTTPRequestHandler):
    def respond(self,body,mime):
        self.send_response(200)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self,data,code=200):
        if code!=200:
            return self.send_error(code)
        self.respond(json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")

    def do_GET(self):
        request=urlsplit(self.path)
        path=unquote(request.path)
        if path=="/screens.json":
            return self._json(screens)
        if path=="/api/labels":
            return self._json(labels)
        if path=="/api/trends/dates":
            return self._json(DATES)
        if path=="/api/trends":
            day=parse_qs(request.query).get("date",[""])[0]
            if day not in DATES:
                return self.send_error(404)
            return self.respond((TW/"data"/(day+".json")).read_bytes(),"application/json")
        if path in ("/images.html","/api/images") or path.startswith("/preview/"):
            return image_review.handle(self)
        if path=="/api/images/write":
            return self.send_error(403)
        file=routes.get(path)
        if not file or not file.is_file():
            return self.send_error(404)
        body=file.read_bytes()
        if path.startswith("/output/") and path.endswith(".html"):
            if path.endswith("gs-cover.html"):
                src="/output/sleep-2027/cover-review/gs-source.jpg"
            else:
                src=None
            def replace(m):
                return 'src="'+(src or "/output/"+m[1])+'"'
            body=re.sub(r'src="file:[^"]*?/output/([^"]+)"',replace,body.decode()).encode()
            if src:
                body=re.sub(rb'src="file:[^"]+"',b'src="/output/sleep-2027/cover-review/gs-source.jpg"',body)
        mime=mimetypes.guess_type(path)[0] or "application/octet-stream"
        if path=="/" or path.endswith(".html"):
            mime="text/html; charset=utf-8"
        if path.endswith(".js"):
            mime="text/javascript; charset=utf-8"
        self.respond(body,mime)

    def do_POST(self):
        global labels
        if self.path!="/api/labels" or self.headers.get("Origin")!="http://127.0.0.1:8780":
            return self._json({"error":"목록 미리보기에서는 저장하지 않습니다."},403)
        size=int(self.headers.get("Content-Length","0"))
        if not 0<size<=1000000:
            return self.send_error(400)
        data=json.loads(self.rfile.read(size))
        if not isinstance(data,dict):
            return self.send_error(400)
        labels=data
        self._json({"ok":True})

    def log_message(self,*args):
        pass


routes["/output/sleep-2027/cover-review/gs-source.jpg"]=next((ROOT/"data/image_review/2026-12-22").glob("f230a69c*.original"))
if __name__=="__main__":
    ThreadingHTTPServer(("127.0.0.1",8780),Tour).serve_forever()
