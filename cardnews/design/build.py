import html
FONT="'Pretendard','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
BRAND="TREND MAG"   # 매거진 이름 미정 → 임시 표기
CAT="TECH"; KEY="NOTHING × V"; TITLE="낫싱이 뷔와 함께\n공개한 새 캠페인"; BODY="음성 녹음과 AI 텍스트 변환을 결합한\n이어폰 ‘Ear (note)’ 캠페인 영상 공개"
DIM=lambda a,h=853,top=558:f'<div style="position:absolute;left:0;top:{top}px;width:1080px;height:{h}px;background:linear-gradient(to top,rgba(0,0,0,{a}),rgba(0,0,0,0))"></div>'
def wrap(inner,extra=""):
    return f'<div class="c" style="{extra}"><img src="img/sample.jpg">{inner}</div>'
D={}
# A 사용자 템플릿1 (기준)
D['A_기준_템플릿1']=wrap(DIM(.7)+f'<div style="position:absolute;left:0;width:1080px;top:943px;text-align:center;color:#fff;font-weight:700;font-size:76px;line-height:86px;letter-spacing:-.02em;white-space:pre">{TITLE}</div>')
# B 데일리패션뉴스형: 키워드 + 설명
D['B_데패뉴형']=wrap(DIM(.75,900,450)+f'<div style="position:absolute;left:72px;top:64px;color:#fff;font-weight:800;font-size:28px;letter-spacing:.06em">{BRAND}</div>'
 f'<div style="position:absolute;left:72px;top:1000px;color:#fff"><div style="font-weight:900;font-size:84px;line-height:92px;letter-spacing:-.02em">{KEY}</div><div style="font-weight:500;font-size:46px;line-height:60px;margin-top:10px;opacity:.95;white-space:pre">새 캠페인 영상 공개</div></div>')
# C 트립고잉형: 로고 + 제목 + 메타
D['C_트립고잉형']=wrap(DIM(.75,900,450)+f'<div style="position:absolute;left:72px;top:960px;color:#fff"><div style="font-weight:800;font-size:30px;margin-bottom:22px;display:flex;align-items:center;gap:10px"><span style="background:#fff;color:#111;border-radius:6px;padding:2px 10px;font-size:24px">{BRAND}</span></div><div style="font-weight:800;font-size:64px;line-height:76px;letter-spacing:-.02em;white-space:pre">{TITLE}</div><div style="font-size:24px;opacity:.65;margin-top:28px;letter-spacing:.04em">Korea &nbsp;·&nbsp; Tech</div></div>'
 f'<div style="position:absolute;left:0;width:1080px;top:1285px;text-align:center;color:#fff;opacity:.55;font-weight:800;font-size:22px;letter-spacing:.12em">{BRAND}</div>')
# D 디에디트형: 모서리 원형 배지 + 3줄 제목
D['D_에디터픽배지형']=wrap(DIM(.7)+'<div style="position:absolute;left:-90px;top:-90px;width:300px;height:300px;border-radius:50%;background:#3ED13E"></div>'
 f'<div style="position:absolute;left:30px;top:26px;color:#111;font-weight:900;font-size:26px;line-height:28px;letter-spacing:.02em">the mag<br><span style="font-size:34px">{CAT}</span></div>'
 f'<div style="position:absolute;left:72px;top:1010px;color:#fff;font-weight:700;font-size:62px;line-height:76px;letter-spacing:-.02em;white-space:pre">{TITLE}\n영상으로 먼저 만나보세요</div>')
# E 휙형: 워드마크 + 라벨 + 제목 + 본문 + 스티커
D['E_휙형_라벨본문']=wrap(DIM(.8,950,400)+f'<div style="position:absolute;left:72px;top:64px;color:#19E0E6;font-weight:900;font-size:36px;letter-spacing:-.02em">{BRAND}</div>'
 '<div style="position:absolute;right:90px;top:700px;background:#19E0E6;color:#111;font-weight:800;font-size:34px;padding:16px 30px;border-radius:40px 40px 40px 6px;transform:rotate(6deg)">단독</div>'
 f'<div style="position:absolute;left:72px;top:880px;color:#fff"><span style="display:inline-block;background:#19E0E6;color:#111;font-weight:800;font-size:30px;padding:8px 20px">신제품 한눈에</span><div style="font-weight:800;font-size:62px;line-height:76px;letter-spacing:-.02em;margin-top:24px;white-space:pre">{TITLE}</div><div style="font-size:30px;line-height:46px;margin-top:22px;opacity:.9;white-space:pre">{BODY}</div></div>'
 f'<div style="position:absolute;left:0;width:1080px;top:1275px;text-align:center;color:#19E0E6;font-weight:900;font-size:28px">{BRAND}</div>')
# F 큰 타이포형: 사진 어둡게 + 거대한 제목
D['F_큰타이포형']=wrap('<div style="position:absolute;inset:0;background:rgba(0,0,0,.45)"></div>'+DIM(.5)+
 f'<div style="position:absolute;left:72px;top:64px;color:#fff;font-weight:700;font-size:26px;opacity:.8">{BRAND}</div>'
 '<div style="position:absolute;left:72px;top:760px;color:#fff;font-weight:900;font-size:128px;line-height:132px;letter-spacing:-.04em;white-space:pre">낫싱 ×\n뷔,\n새 캠페인</div>')
# G 정보패널형 (비스킷/룩스): 하단 어두운 패널 + 제목 + 본문
D['G_정보패널형']=wrap('<div style="position:absolute;left:0;top:760px;width:1080px;height:590px;background:linear-gradient(to top,rgba(0,0,0,.92) 70%,rgba(0,0,0,0))"></div>'
 f'<div style="position:absolute;left:72px;top:60px;color:#fff;font-size:22px;opacity:.75">출처: 낫싱 공식 계정</div>'
 f'<div style="position:absolute;left:72px;top:900px;right:72px;color:#fff"><div style="font-weight:800;font-size:56px;line-height:68px;letter-spacing:-.02em;white-space:pre">{TITLE}</div><div style="font-size:30px;line-height:48px;margin-top:26px;opacity:.88;white-space:pre">{BODY}\n12월 9일 공식 계정을 통해 공개됐다.</div></div>')
CSS=f"*{{margin:0;padding:0;box-sizing:border-box}}.c{{position:relative;width:1080px;height:1350px;overflow:hidden;background:#fff;font-family:{FONT}}}.c img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}"
for k,v in D.items():
    open(f"{k}.html","w").write(f'<!doctype html><meta charset="utf-8"><style>{CSS}body{{width:1080px;height:1350px;overflow:hidden}}</style>{v}')
cells="".join(f'<figure><div class="s">{v}</div><figcaption>{k}</figcaption></figure>' for k,v in D.items())
open("index.html","w").write(f'<!doctype html><meta charset="utf-8"><title>시안 비교</title><style>{CSS}body{{background:#eee;padding:24px;font-family:sans-serif}}.w{{display:grid;grid-template-columns:repeat(4,324px);gap:18px}}.s{{width:324px;height:405px;overflow:hidden}}.s .c{{transform:scale(.3);transform-origin:0 0}}figcaption{{font-size:14px;margin-top:6px;font-weight:700}}</style><div class="w">{cells}</div>')
