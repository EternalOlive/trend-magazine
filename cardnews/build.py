import html
posts=[
("DgusD58Eyff","FOOD","스승과 제자의 포핸즈 갈라 다이닝","미쉐린 2스타 권숙수 권우중 셰프와 아사달 김정환 셰프가 ‘사제지연(師弟之緣)’을 주제로 한 무대에 섰다.","@dailyfashion_news","#E8553D"),
("DguptPgyg7h","TECH × CELEB","낫싱 × 뷔, 새 캠페인 공개","음성 녹음과 AI 텍스트 변환을 결합한 이어폰 ‘Ear (note)’. “What’s he saying?” 한 줄로 시작된 영상.","@_tripgoing","#2F6BFF"),
("DgulUh-GLni","TECH","말 걸면 대답하는 AI 선글라스","젠틀몬스터·구글·삼성의 ‘인텔리전트 아이웨어’가 12월 10일 출시. 무게는 단 41g, 핸즈프리로 제미나이와 대화한다.","@hweekmag","#1FA37A"),
("DgujHmuE8mF","BEAUTY POP-UP","입생로랑 뷰티 홀리데이 팝업","신세계백화점 강남점에 오픈. 레드·골드 공간, 트리 포토존과 매일 열리는 메이크업 쇼까지.","@_tripgoing","#C21F3A"),
("DguhTMwEx0W","FRAGRANCE","향수 디 아더 스테이지 × 리센느","첫 뮤즈 리센느와의 컬래버 예고. ‘ODDLY LOVELY’ 콘셉트의 신생 향수 브랜드가 움직인다.","@_tripgoing","#9B4DCA"),
]
css="""*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;font-family:'Apple SD Gothic Neo','Pretendard',sans-serif;background:#F6F3EC;color:#141414;position:relative}
.top{position:absolute;left:72px;right:72px;top:64px;display:flex;justify-content:space-between;font-size:26px;font-weight:700;letter-spacing:.08em}
.foot{position:absolute;left:72px;right:72px;bottom:56px;display:flex;justify-content:space-between;font-size:24px;color:#777;font-weight:600}
.tag{display:inline-block;color:#fff;font-weight:800;font-size:26px;padding:10px 22px;border-radius:999px;letter-spacing:.06em}
.img{position:absolute;left:72px;top:130px;width:936px;height:700px;background-size:cover;background-position:center;border-radius:28px}
.num{position:absolute;right:104px;top:150px;font-size:120px;font-weight:900;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.35)}
.txt{position:absolute;left:72px;right:72px;top:870px}
h1{font-size:68px;line-height:1.2;font-weight:900;letter-spacing:-.02em;margin-top:26px}
p{font-size:34px;line-height:1.55;color:#3a3a3a;margin-top:26px;font-weight:500}"""
def w(name,body):
    open(f"{name}.html","w").write(f"<!doctype html><meta charset=utf-8><style>{css}</style>{body}")
n=len(posts)
cov="".join(f'<div style="position:absolute;left:{72+i%3*312}px;top:{690+i//3*0}px"></div>' for i in range(0))
thumbs="".join(f'<div style="width:168px;height:224px;border-radius:16px;background:url(img/{c}.jpg) center/cover;box-shadow:0 8px 24px rgba(0,0,0,.18)"></div>' for c,*_ in posts)
w("00",f'''<div class="top"><span>TREND MAGAZINE</span><span>2026.12.09</span></div>
<div style="position:absolute;left:72px;top:230px;font-size:34px;font-weight:800;color:#E8553D;letter-spacing:.1em">TODAY'S PICK 5</div>
<div style="position:absolute;left:72px;top:300px;font-size:128px;line-height:1.12;font-weight:900;letter-spacing:-.03em">오늘의<br>트렌드<br>5가지</div>
<div style="position:absolute;left:72px;top:760px;font-size:34px;line-height:1.5;color:#555">푸드부터 테크, 뷰티까지<br>지금 SNS가 주목한 소식만 골랐어요</div>
<div style="position:absolute;left:72px;top:960px;display:flex;gap:20px">{thumbs[:0]}{"".join(f'<div style="width:168px;height:224px;border-radius:16px;background:url(img/{c}.jpg) center/cover;box-shadow:0 8px 24px rgba(0,0,0,.18)"></div>' for c,*_ in posts)}</div>
<div class="foot"><span>swipe →</span><span>1 / {n+1}</span></div>''')
for i,(c,cat,t,d,acc,col) in enumerate(posts,1):
    w(f"{i:02d}",f'''<div class="top"><span>TREND MAGAZINE</span><span>{i:02d} / {n:02d}</span></div>
<div class="img" style="background-image:url(img/{c}.jpg)"></div><div class="num">{i:02d}</div>
<div class="txt"><span class="tag" style="background:{col}">{cat}</span><h1>{html.escape(t)}</h1><p>{html.escape(d)}</p></div>
<div class="foot"><span>source {acc}</span><span>{i+1} / {n+1}</span></div>''')
