import json, pathlib, re, collections, shutil, zipfile
from PIL import Image
base=pathlib.Path(__file__).resolve().parent
r=base/'review'
r.mkdir(exist_ok=True)
def read(f):return (base/f).read_text(encoding='utf8')
def save(f,t):(r/f).write_text(t,encoding='utf8')
rows=json.loads(read('rows.json'))
entries=read('판정원본.txt').splitlines()
assert len(entries)==len(rows)==len(set(x['code'] for x in rows))==94
topics,links=json.loads(read('editorial.json'))
titles={t[0]:t[1] for t in topics}
md=['# 2026년 12월 23일 인스타그램 판정 기록','',
'한국시간 00시부터 다음 날 00시 직전까지 게시물 코드에서 추정한 시각으로 분류했다. 인스타그램 본문의 영문 날짜는 시차로 22일일 수 있다. 계정마다 공개 피드에서 보인 최근 12개를 읽었으므로 당일 전수 집계는 아니다. 광고 판정은 수집 당시 공개 설명의 표기를 기준으로 하며 미표기 협찬까지 확인할 수는 없다.','',
'**94건 중 추천 21건 · 애매 16건 · 제외 57건**. 제외에는 광고·협찬·제작지원 22건이 포함된다. 추천 중 4건을 선정했다. 이 날짜의 개별 사용자 평가가 없어 기존 criteria.md와 12월 9일 정정 사항을 적용한 편집 판정이다.','',
'## 계정별 공개 피드에서 확인한 수','', ' · '.join('@'+a+' '+str(n)+'건' for a,n in collections.Counter(x['account'] for x in rows).items()),'',
'## 최종 선정과 보류','']
for i,title,cat,why,*_ in topics:md.append('- **'+title+'** — '+why)
md+=['- **콜로라도 신종 땃쥐** — [대학 발표]('+links['sh']+')의 대표 사진 설명이 일반 땃쥐여서 신종 사진으로 쓰지 않았다.','',
'## 게시물별 판정','', '번호는 0부터 시작하는 원자료 행 번호다. 사유에 등장하는 번호도 같은 기준이다.','',
'|번호|한국 시각|계정과 원문|소재|판정|판단 이유|','|---|---|---|---|---|---|']
audit=[]
for i,(p,line) in enumerate(zip(rows,entries)):
 assert p['date'].startswith('2026-12-23') and p['date'].endswith('+09:00')
 d=json.loads(read('details/'+p['code']+'.json'))
 assert d['caption'] and d['ad']==(line[0]=='광'),(i,line,d['ad'])
 title,_,why=line[2:].partition('|')
 if d['ad']:
  match=re.search(r'#광고|#협찬|#제작지원|#ad\b|유료\s*광고|#제품제공|#유료광고',d['caption'],re.I)
  why='본문에 '+(match[0] if match else '광고성 협업')+' 표기가 있어 먼저 제외했다.'
 status={'보':'애매','광':'제외','제':'제외','추':'추천'}[line[0]]
 account=p['account']
 short=p['date'][11:16]
 md.append(f"|{i}|{short}|[@{account}]({p['url']})|{title}|{status}"+(' · 선정' if i in titles else '')+f"|{why}|")
 audit.append(dict(id=i,account=account,url=p['url'],date=p['date'],title=title,status=status,reason=why,ad=d['ad'],selected=i in titles))
save('판정.md','\n'.join(md))
save('판정.json',json.dumps(audit,ensure_ascii=False,indent=1))
captions=['# 12월 23일 인스타그램 편집안','', '이미지는 검토용이다. 공개 게시 전 이용 조건을 확인한다.']
for j,(idx,title,cat,reason,facts,photos,caption) in enumerate(topics):
 p=rows[idx]
 folder=r/('0'+str(j+1)+'-'+cat);folder.mkdir(exist_ok=True)
 files=[];sources=[];ref=p['url']
 caption=caption.replace('\n\n#','\n\n소재 발견  @'+p['account']+'\n사진  '+['모나미','The LEGO Group','닌텐도 · 소니 픽처스','티빙'][j]+'\n\n#')
 if (folder/'caption.txt').is_file():
  caption=(folder/'caption.txt').read_text('utf8').strip()
 captions+=['','## '+title,'',caption,'','**선정 이유** '+reason,'','- 소재 [@'+p['account']+']('+ref+')','- 사실 확인 '+' · '.join('[자료 '+str(n+1)+']('+links[k]+')' for n,k in enumerate(facts))]
 for n,(f,key,credit,note) in enumerate(photos):
  src=base/f
  with Image.open(src) as im:w,h=im.size;im.verify()
  dest=folder/(f'{n+1:02d}'+src.suffix)
  shutil.copyfile(src,dest)
  file=dest.relative_to(r).as_posix();files.append(file)
  orig=src.with_suffix('.url').read_text(encoding='utf8')
  sources.append(dict(file=dest.name,name=credit,page=links[key],original=orig,note=note+' · 게시 전 이용 조건 확인'))
  captions.append(f'- 사진 {n+1} [{credit}]({links[key]}) · [{note}]({file}) · [원본]({orig})')
 (folder/'sources.json').write_text(json.dumps(dict(topic=ref,facts=[links[k] for k in facts],images=sources),ensure_ascii=False,indent=2),encoding='utf8')
 (folder/'caption.txt').write_text(caption,encoding='utf8')
save('캡션과출처.md','\n'.join(captions))
with zipfile.ZipFile(base/'dec23-review.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in r.rglob('*'):
  if f.is_file() and f.suffix != ".html":z.write(f,f.relative_to(r))
print(len(audit),len(topics),len(list(r.glob('*/*.jpg')))+len(list(r.glob('*/*.png'))))
