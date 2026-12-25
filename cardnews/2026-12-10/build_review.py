import re,html,json,os
src=json.load(open('images/sources.json'))
text=open('07_캡션_사용자수정본.md').read()
caps={}
for p in re.split(r'\n(?=\*\*0\d )',text)[1:]:
    ls=p.strip().split('\n'); caps[ls[0][2:4]]=(re.sub(r'\*\*','',ls[0]).split(' — ')[0][3:],'\n'.join(ls[1:]).strip())
def cap_html(t): return ''.join(f'<p>{html.escape(x).replace(chr(10),"<br>")}</p>' for x in t.split('\n\n'))
def link(u,label):
    m=re.search(r'https?://\S+',u or '')
    return f'<a href="{m.group(0).rstrip(").,")}" target="_blank">{label}</a>' if m else ''
def sec(ver):
    if not os.path.exists(f'posts_{ver}/slides.json'): return '<p>없음</p>'
    slides=json.load(open(f'posts_{ver}/slides.json')); r=''
    for n in ['01','02','03','04','05']:
        items=''
        for k,f in enumerate(slides[n],1):
            b=os.path.basename(f); s=src.get(b,{})
            meta=f'<div class="m"><b>{k}장</b> {"썸네일(제목)" if k==1 else "사진"} · {b}<br>{link(s.get("page"),"출처 페이지")} {link(s.get("img"),"원본 이미지")}<br><span>{html.escape((s.get("lic") or "조건 미확인")[:90])}</span></div>'
            items+=f'<div class="it"><a href="posts_{ver}/{n}_s{k}.html" target="_blank" class="cw"><iframe src="posts_{ver}/{n}_s{k}.html" scrolling="no"></iframe></a>{meta}</div>'
        r+=f'<section><h2>게시물 {n} · {html.escape(caps[n][0])}</h2><div class="strip">{items}</div><div class="cap">{cap_html(caps[n][1])}</div></section>'
    return r
open('review.html','w').write(f'''<!doctype html><meta charset="utf-8"><title>카드뉴스 + 캡션 + 출처</title>
<style>body{{font-family:'Noto Sans KR','Apple SD Gothic Neo',sans-serif;background:#f2f2f2;margin:0;padding:24px 32px}}
.tabs button{{padding:8px 16px;border:1px solid #333;background:#fff;cursor:pointer;margin-right:6px;font-size:14px}}.tabs button.on{{background:#111;color:#fff}}
section{{background:#fff;border-radius:12px;padding:20px 24px;margin:24px 0}}h2{{margin:0 0 14px;font-size:18px}}
.strip{{display:flex;gap:16px;overflow-x:auto;padding-bottom:10px}}.it{{flex:none;width:270px}}
.cw{{display:block;width:270px;height:337px;overflow:hidden;box-shadow:0 2px 10px #0003}}
iframe{{width:1080px;height:1350px;border:0;transform:scale(.25);transform-origin:0 0;pointer-events:none}}
.m{{font-size:12px;line-height:1.6;color:#333;margin-top:6px;word-break:break-all}}.m span{{color:#888}}.m a{{margin-right:8px;color:#2a5bd7}}
.cap{{margin-top:14px;border-top:1px solid #eee;padding-top:14px;line-height:1.7;font-size:15px;max-width:640px}}.cap p{{margin:0 0 12px}}
.v{{display:none}}.v.on{{display:block}}</style>
<div class="tabs"><button class="on" onclick="s('draft',this)">초안</button><button onclick="s('v2',this)">수정본</button></div>
<div id="draft" class="v on">{sec('draft')}</div><div id="v2" class="v">{sec('v2')}</div>
<script>function s(v,b){{document.querySelectorAll('.v').forEach(e=>e.classList.toggle('on',e.id==v));document.querySelectorAll('.tabs button').forEach(e=>e.classList.toggle('on',e==b))}}</script>''')
