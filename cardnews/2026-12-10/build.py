import html,os,sys
# 사용: python3 build.py draft|v2   (cards_<ver>.py 대신 아래 딕셔너리 사용)
VER=sys.argv[1] if len(sys.argv)>1 else "draft"
# (파일명, 이미지, 이미지 스타일, 제목)
SETS={
"draft":[
("01","01_seoulplaza.jpg","width:125%;height:auto;left:-12%;top:0","서울광장 스케이트장\n12월 18일 개장"),
("02","02_starbucks_gwanghwamun.jpg","object-position:35% 50%","스타벅스 광화문점,\n24년 만에 폐점"),
("03","03_dune_seoulsky.jpg","object-position:50% 30%","서울스카이에 아라키스,\n듄: 파트 3 전시"),
("04","04_letterboxd_nyt.jpg","object-position:55% 50%","뉴욕타임스, 레터박스\n3억 3천만 달러 인수"),
("05","05_csm_reset_show.jpg","object-position:50% 50%","센트럴 세인트 마틴\n브리티시 뮤지엄 쇼"),
],
"v2":[
("01","01_seoulplaza.jpg","width:139.5%;height:auto;left:-39.4%;top:-27.6%;object-fit:fill","서울광장 스케이트장\n12월 18일 개장"),
("02","02_starbucks_gwanghwamun.jpg","object-position:0% 50%","스타벅스 광화문점,\n24년 만에 폐점"),
("03","03_dune_seoulsky.jpg","object-position:50% 100%","서울스카이에 아라키스,\n듄: 파트 3 전시"),
("04","04_letterboxd_nyt.jpg","object-position:55% 50%","뉴욕타임스, 레터박스\n3억 3천만 달러 인수"),
("05","05_csm_reset_show.jpg","object-position:50% 50%","센트럴 세인트 마틴\n브리티시 뮤지엄 쇼"),
]}
cards=SETS[VER]
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
.card{position:relative;width:1080px;height:1350px;overflow:hidden;background:#222;font-family:'Pretendard','Noto Sans KR','Apple SD Gothic Neo',sans-serif}
.card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.dim{position:absolute;left:0;top:558px;width:1080px;height:792px;background:linear-gradient(to top,rgba(0,0,0,.7),rgba(0,0,0,0))}
.t{position:absolute;left:0;width:1080px;top:943px;text-align:center;color:#fff;font-weight:700;font-size:76px;line-height:86px;letter-spacing:-0.02em;white-space:pre}
"""
def card(img,st,title):
    return f'<div class="card"><img src="../images/{img}" style="{st}"><div class="dim"></div><div class="t">{html.escape(title)}</div></div>'
d=f"cards_{VER}"; os.makedirs(d,exist_ok=True)
for n,img,st,t in cards:
    open(f"{d}/{n}.html","w").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{width:1080px;height:1350px;overflow:hidden}}</style>{card(img,st,t)}')
prev="".join(f'<figure><div class="s">{card(i,s,t)}</div><figcaption>{n}</figcaption></figure>' for n,i,s,t in cards)
open(f"{d}/index.html","w").write(f'<!doctype html><meta charset="utf-8"><title>카드뉴스 {VER}</title><style>{CSS}body{{background:#eee;padding:24px;font-family:sans-serif}}.wrap{{display:grid;grid-template-columns:repeat(3,360px);gap:20px}}figure .s{{width:360px;height:450px;overflow:hidden}}figure .card{{transform:scale(.3333);transform-origin:0 0}}figcaption{{font-size:13px;color:#555;margin-top:4px}}</style><div class="wrap">{prev}</div>')
