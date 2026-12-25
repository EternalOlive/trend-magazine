"""게시물별 슬라이드(썸네일 1 + 사진 N) 빌드. 사용: python3 build_posts.py draft|v2"""
import html,os,re,sys,glob,subprocess,json
VER=sys.argv[1] if len(sys.argv)>1 else "draft"
D=os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# 썸네일: (이미지, 이미지 스타일, 제목)
THUMB={
"01":("01_seoulplaza.jpg","width:139.5%;height:auto;left:-39.4%;top:-27.6%;object-fit:fill","서울광장 스케이트장\n12월 18일 개장"),
"02":("02_starbucks_gwanghwamun.jpg","object-position:0% 50%","스타벅스 광화문점,\n24년 만에 폐점"),
"03":("03_dune_seoulsky.jpg","object-position:50% 100%","서울스카이에 아라키스,\n듄: 파트 3 전시"),
"04":("04_letterboxd_nyt.jpg","object-position:55% 50%","뉴욕타임스, 레터박스\n3억 3천만 달러 인수"),
"05":("05_csm_reset_show.jpg","object-position:50% 50%","센트럴 세인트 마틴\n브리티시 뮤지엄 쇼"),
}
POSTER={"01_seoulplaza.jpg"}   # 글자가 박힌 포스터: 사진 슬라이드에서 제외
STYLE={}                      # 사진 슬라이드별 위치 override {파일명: css}
SKIP={f"05_{c}.jpg" for c in "abcdefghij"}   # 05 추가 사진은 2025년 리셋 쇼라 제외(사용자 확인 전까지)
if VER=="v2":
    pass
# 출처 파싱
src={}
cur=None
_L=[]
for _f in ["images/SOURCES.md"]+sorted(glob.glob("images/extra/SOURCES_*.md")): _L+=open(_f,encoding="utf-8").read().splitlines()
for line in _L:
    m=re.match(r'#{2,3}\s+(\S+\.(?:jpg|jpeg|png))',line)
    if m: cur=m.group(1); src[cur]={"file":cur}; continue
    if cur:
        m=re.match(r'- (출처 페이지|이미지 URL[^:]*|라이선스|결함):\s*(.*)',line)
        if m:
            k={"출처 페이지":"page","라이선스":"lic","결함":"defect"}.get(m.group(1),"img" if m.group(1).startswith("이미지 URL") else None)
            if k: src[cur][k]=m.group(2).strip()
json.dump(src,open("images/sources.json","w"),ensure_ascii=False,indent=1)
CSS="""*{margin:0;padding:0;box-sizing:border-box}
.card{position:relative;width:1080px;height:1350px;overflow:hidden;background:#222;font-family:'Pretendard','Noto Sans KR','Apple SD Gothic Neo',sans-serif}
.card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.dim{position:absolute;left:0;top:558px;width:1080px;height:792px;background:linear-gradient(to top,rgba(0,0,0,.7),rgba(0,0,0,0))}
.t{position:absolute;left:0;width:1080px;top:943px;text-align:center;color:#fff;font-weight:700;font-size:76px;line-height:86px;letter-spacing:-0.02em;white-space:pre}"""
def card(img,st,title=None):
    h=f'<div class="card"><img src="../images/{img}" style="{st}">'
    if title: h+=f'<div class="dim"></div><div class="t">{html.escape(title)}</div>'
    return h+'</div>'
out=f"posts_{VER}"; os.makedirs(out+"/png",exist_ok=True)
posts={}
for n,(img,st,title) in THUMB.items():
    slides=[(img,st,title)]
    files=sorted(glob.glob(f"images/{n}_*.jpg")+glob.glob(f"images/extra/{n}_*.jpg")+glob.glob(f"images/extra/{n}_*.png"))
    for f in files:
        rel=os.path.relpath(f,"images")
        if rel==img or os.path.basename(rel) in POSTER or os.path.basename(rel) in SKIP: continue
        slides.append((rel,STYLE.get(os.path.basename(rel),"object-position:50% 50%"),None))
    posts[n]=slides
    for k,(i,s,t) in enumerate(slides,1):
        open(f"{out}/{n}_s{k}.html","w").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{width:1080px;height:1350px;overflow:hidden}}</style>{card(i,s,t)}')
        subprocess.run([CHROME,"--headless","--disable-gpu","--hide-scrollbars","--allow-file-access-from-files","--window-size=1080,1350",f"--screenshot={out}/png/{n}_s{k}.png",f"file://{D}/{out}/{n}_s{k}.html"],capture_output=True)
json.dump({n:[s[0] for s in v] for n,v in posts.items()},open(f"{out}/slides.json","w"),ensure_ascii=False)
print({n:len(v) for n,v in posts.items()})
