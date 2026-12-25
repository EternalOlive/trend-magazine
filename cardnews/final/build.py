import html
# (파일명, 이미지, 템플릿, 제목)  템플릿: T1=가운데 하단, T2=정중앙, T3=왼쪽 하단
cards=[
("00_cover","ysl_c.jpg","T1","AI 안경부터 향수까지,\n이번 주 브랜드 소식 5"),
("01","asadal_c.jpg","T1","권숙수 × 아사달,\n스승과 제자의 합동 디너"),
("02","nothing_c.jpg","T1","낫싱 × 뷔 캠페인,\n새 이어폰 영상 공개"),
("03","gentle_c.jpg","T1","젠틀몬스터 AI 안경,\n12월 10일 출시"),
("04","cube_clean.jpg","T1","입생로랑 뷰티,\n신세계 강남에 팝업 오픈"),
("05","rescene_board.jpg","T1","향수 브랜드 첫 뮤즈에\n리센느 발탁"),
]
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
.card{position:relative;width:1080px;height:1350px;overflow:hidden;background:#fff;font-family:'Pretendard','Noto Sans KR','Apple SD Gothic Neo',sans-serif}
.card img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.dim{position:absolute;left:0;top:558px;width:1080px;height:853px;background:linear-gradient(to top,rgba(0,0,0,.7),rgba(0,0,0,0))}
.t{position:absolute;color:#fff;font-weight:700;font-size:76px;line-height:86px;letter-spacing:-0.02em;white-space:pre}
.T1 .t{left:0;width:1080px;top:943px;text-align:center}
.T2 .t{left:0;width:1080px;top:589px;text-align:center}
.T3 .t{left:110px;top:943px;text-align:left}
"""
def card(img,tpl,title):
    return f'<div class="card {tpl}"><img src="img/{img}"><div class="dim"></div><div class="t">{html.escape(title)}</div></div>'
for n,img,tpl,t in cards:
    open(f"{n}.html","w").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{width:1080px;height:1350px;overflow:hidden}}</style>{card(img,tpl,t)}')
prev="".join(f'<figure><div class="s">{card(i,tp,t)}</div><figcaption>{n}</figcaption></figure>' for n,i,tp,t in cards)
open("index.html","w").write(f'''<!doctype html><meta charset="utf-8"><title>카드뉴스 미리보기</title><style>{CSS}
body{{background:#eee;padding:24px;font-family:sans-serif}}
.wrap{{display:grid;grid-template-columns:repeat(3,360px);gap:20px}}
figure .s{{width:360px;height:450px;overflow:hidden}} figure .card{{transform:scale(.3333);transform-origin:0 0}}
figcaption{{font-size:13px;color:#555;margin-top:4px}}</style><div class="wrap">{prev}</div>''')
