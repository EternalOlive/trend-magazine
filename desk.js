const $=s=>document.querySelector(s), main=$('main'), viewer=$('#viewer');
const groups=[
 ['홈',{home:'편집실'}],
 ['소재 탐색',{'01':'인스타그램','02':'스와이프','03':'트위터',saved:'담은 소재',queue:'제작 대기'}],
 ['게시물',{'05':'게시물 관리','04':'이미지 검토'}],
 ['디자인',{'07':'표지 디자인 A–G'}],
 ['보관함',{archive:'전체 기록','06':'이전 검수','08':'초기 카드뉴스','09':'브랜드 소식','10':'초안','11':'수정안','12':'개별 사진','13':'슬립 표지','14':'12월 22일 시안'}],
 ['설정',{settings:'참고 계정과 저장 위치'}]
];
// Keep the original screen numbers as deep links, including the older drafts.
const first=['home','01','05','07','archive','settings'];
const gallery=()=>data.screens[4].urls[0];
const galleryVersion='?v='+Date.now();
const esc=value=>String(value??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const picks=()=>JSON.parse(localStorage.getItem('tm.picks.v1')||'[]');
const readJobs=()=>JSON.parse(localStorage.getItem('tm.jobs.v1')||'{}');
let data,page,frame;
const link=(id,label,active=false)=>'<a href="#'+id+'" class="'+(active?'on':'')+'">'+esc(label)+'</a>';
function tile(target,title,desc,no=''){
 return '<a href="#'+target+'"><em>'+esc(no)+'</em><b>'+esc(title)+' ↗</b><p>'+esc(desc)+'</p></a>';
}
function layout(title,desc,body){
 main.innerHTML='<div class="wrap"><h1>'+esc(title)+'</h1><p>'+esc(desc)+'</p>'+body+'</div>';
 main.scrollTop=0;
}
function updateCounts(){
 const saved=picks().length, queued=Object.keys(readJobs()).length;
 for(const [key,count] of [['saved',saved],['queue',queued]]){
  const tab=$('#tabs a[href="#'+key+'"]');
  if(tab)tab.textContent=groups[1][1][key]+' '+count;
 }
}
function recentCovers(rows){
 return '<div class="covers">'+rows.map(p=>'<a href="'+('#05/'+encodeURIComponent(p.id))+'"><img src="'+(p.thumb||gallery()+'media/'+encodeURIComponent(p.id)+'/thumb.webp'+galleryVersion)+'" alt="">'+esc(p.title)+'</a>').join('')+'</div>';
}
function home(){
 const latest=data.posts.map(p=>p.date).sort().at(-1);
 layout('편집실',data.static?'공개 검토본 · 변경 사항은 이 브라우저에만 저장됩니다.':'소재부터 발행 검토까지 한곳에서 관리하세요.',
 '<div class="tiles shortcuts">'+tile('01','소재 탐색','인스타그램 · 스와이프 · 트위터 · 커뮤니티','01 / DISCOVER')+
 tile('saved','담은 소재 '+picks().length+'건','제작 대기 '+Object.keys(readJobs()).length+'건','02 / SELECT')+
 tile('05','게시물 '+data.posts.length+'건','표지 편집 · 캡션 · 진행 상태','03 / EDIT')+'</div>'+
 '<div class="row"><h2>최근 제작분　<time>'+latest+'</time></h2><a href="#05">전체 보기 ↗</a></div>'+
 recentCovers(data.posts.filter(p=>p.date===latest))+
 '<div class="tiles">'+tile('04','이미지 검토','출처와 사용 근거 확인','PHOTO')+tile('07','디자인 비교','표지 7종과 이전 시안','DESIGN')+tile('archive','보관함','초안과 기존 화면 전체','ARCHIVE')+'</div>');
}
function archive(){
 layout('보관함','기존 화면 번호를 유지했습니다. 항목을 열면 상단에서 개별 카드로 이동할 수 있어요.',
 '<div class="tiles">'+data.screens.map((s,i)=>tile(String(i+1).padStart(2,'0'),s.title,
 i===0?'인스타그램 추천·애매·제외 분류':i===3?'사진 해상도와 승인 상태 관리':s.desc,
 String(i+1).padStart(2,'0')+' / '+s.group+' · '+s.urls.length+'개')).join('')+'</div>');
}
function settings(){
 const storage=data.static?'소재 평가, 담은 소재, 제작 메모, 이미지 승인과 사진 순서는 이 브라우저에만 저장됩니다. 다른 기기나 GitHub 저장소와 동기화되지 않습니다.':'소재 평가 · data/desk-labels.json (기존 평가에서 시작)<br>담은 소재와 제작 메모 · 현재 브라우저<br>게시물과 사진 순서 · 기존 갤러리 브라우저 저장소<br>이미지 승인 · 기존 이미지 검토 파일';
 layout('참고 계정과 저장 위치','현재 수집 설정에 등록한 인스타그램 계정입니다.',
 '<h2>참고 계정 '+data.accounts.length+'개</h2><div class="tiles">'+data.accounts.map(a=>'<a href="https://www.instagram.com/'+encodeURIComponent(a)+'/" target="_blank" rel="noopener">@'+esc(a)+' ↗</a>').join('')+
 '</div><h2>저장 방식</h2><div class="card">'+storage+'<br>계정 목록 · config/sources.yaml</div>');
}
function saved(){
 const jobs=readJobs(), queued=page==='queue';
 const entries=queued?Object.values(jobs):picks();
 layout(queued?'제작 대기':'담은 소재',queued?'제작 메모를 작성하고 목록을 내려받을 수 있어요. 대기 등록만으로 제작이나 발행이 시작되지는 않아요.':'인스타그램과 트위터에서 담은 소재를 함께 봅니다.',
 entries.length?'<div class="row"><h2>'+entries.length+'건</h2><button id="export">목록 저장 ↓</button></div>':'<div class="card">'+(queued?'제작 대기 중인 소재가 없어요.　<a href="#saved">담은 소재 보기 →</a>':'아직 담은 소재가 없어요.　<a href="#01">소재 탐색하기 →</a>')+'</div>');
 if(!entries.length)return;
 $('#export').onclick=()=>{
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(queued?Object.values(readJobs()):entries,null,2)],{type:'application/json'}));
  a.download=page+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
 };
 for(const item of entries){
  const card=document.createElement('article');card.className='card';
  card.innerHTML='<small>'+esc(item.source)+'　'+esc(item.author)+'</small><h2>'+esc(item.title)+'</h2>'+
  (queued?'<textarea aria-label="제작 메모" placeholder="제작 방향, 제목, 확인할 내용"></textarea>':'')+
  '<div class="row">'+(/^https?:\/\//.test(item.url)?'<a href="'+esc(item.url)+'" target="_blank" rel="noopener">원문 보기 ↗</a>':'')+
  '<button>'+(queued?'대기 해제':jobs[item.id]?'제작 대기 보기':'제작 대기에 추가')+'</button></div>';
  main.firstChild.append(card);
  if(queued){
   const memo=card.querySelector('textarea');memo.value=item.note||'';
   memo.oninput=()=>{const j=readJobs();if(j[item.id]){j[item.id].note=memo.value;localStorage.setItem('tm.jobs.v1',JSON.stringify(j))}};
  }
  card.querySelector('button').onclick=()=>{
   const j=readJobs();
   if(queued){localStorage.setItem('tm.memo.'+item.id,j[item.id]?.note||'');delete j[item.id]}
   else if(j[item.id]){location.hash='queue';return}
   else j[item.id]={...item,note:localStorage.getItem('tm.memo.'+item.id)||''};
   localStorage.setItem('tm.jobs.v1',JSON.stringify(j));saved();updateCounts();
  };
 }
}
function fit(){
 if(frame&&viewer.classList.contains('single'))frame.style.zoom=Math.min(1,viewer.clientWidth/1080,viewer.clientHeight/1350);
}
function showFrame(s,part){
 const idx=Number.isInteger(+part)&&s.urls[+part]?+part:0;
 let url=s.urls[idx];
 if(page==='01'||page==='02'){
  const day=data.days.includes(part)?part:data.days.includes(sessionStorage.feedDay)?sessionStorage.feedDay:data.days[0];
  sessionStorage.feedDay=day;
  url+='?day='+day;
  const picker=document.createElement('select');
  picker.setAttribute('aria-label','수집일');
  for(const d of data.days)picker.add(new Option(d,d,false,d===day));
  picker.onchange=()=>location.hash=page+'/'+picker.value;
  $('#bar').prepend(picker);
 }
 if(page==='05')url+=galleryVersion;
 if(page==='05'&&part&&data.posts.some(p=>p.id===part))url+='#post='+part;
 $('#open').href=url;
 if(s.urls.length>1){
  $('#parts').innerHTML=s.urls.map((u,j)=>{
   const f=u.split('/').pop().replace('.html','');
   return link(page+'/'+j,f==='index'?'전체':u.includes('/dec22/')?u.split('/').at(-2).slice(3)+' '+f:f,j===idx);
  }).join('');
  $('#parts .on').scrollIntoView({block:'nearest',inline:'nearest'});
 }
 viewer.classList.toggle('single',s.urls.length>1&&!url.endsWith('index.html'));
 frame=document.createElement('iframe');frame.title=s.title;
 const current=frame;
 current.onload=()=>{
  if(frame!==current||url.startsWith('http'))return;
  const doc=current.contentDocument;if(!doc)return;
  if(page==='05'){
   const theme=doc.createElement('style');
   theme.textContent=`
   :root{--font:"Pretendard","Apple SD Gothic Neo","Malgun Gothic",sans-serif;--r-panel:12px;--r-tile:12px;--r-group:12px}
   :root:is([data-theme=white],:not([data-theme])){--c-bg:#f6f5f0;--c-label:#24241e;--c-sec:#68685f;--c-sep:#dcdad0;--c-fill:#eeede6;--sh-card:none}
   :root[data-screen=solve]:not([data-theme=dark]){--c-acc:#a73510;--c-acc-fill:#262620;--c-acc-tint:#ffebe1}
   .bar .brand svg{color:#ff6539}.bar .button,.toolbar button{border-radius:8px}.headline{margin:24px 0 18px}
   `;
   doc.head.append(theme);
  }
  if(page==='06'||(page==='07'||['09','10','11'].includes(page))&&url.endsWith('index.html')){
   const style=doc.createElement('style');
   style.textContent='body{background:#f6f5f0;color:#24241e;font-family:Malgun Gothic,sans-serif}body>h1,body>h2,figure>figcaption{color:#24241e}';
   doc.head.append(style);
  }
  const routes={'/index.html':'01','/swipe.html':'02','/twitter.html':'03','/images.html':'04'};
  const id=data.static?({'review.html':'01','swipe.html':'02','twitter.html':'03','images.html':'04'})[doc.location.pathname.split('/').pop()]:routes[doc.location.pathname];
  if(id&&id!==page){location.hash=id;return}
  if(['01','02','03'].includes(page)){
   const script=doc.createElement('script');script.src=new URL('./picks.js',location.href).href;doc.body.append(script);
  }
  if(['07','09','10','11'].includes(page)&&url.endsWith('index.html')){
   const style=doc.createElement('style');style.textContent='.w{display:flex!important;flex-wrap:wrap!important;width:auto!important;justify-content:center}figure{margin:0}';doc.head.append(style);
  }
 };
 current.src=['01','02','03','04'].includes(page)?url+(url.includes('?')?'&':'?')+'ui=1231b':url;viewer.append(current);fit();
}
function render(){
 const [id,part]=location.hash.slice(1).replace(/^(\d\d)-/,'$1/').split('/');
 page=groups.some(g=>Object.hasOwn(g[1],id))?id:'home';
 const g=groups.findIndex(x=>Object.hasOwn(x[1],page));
 $('nav').innerHTML=groups.map(([name],i)=>link(first[i],name,g===i)).join('');
 const keys=g===4?['archive',...(page==='archive'?[]:[page])]:Object.keys(groups[g][1]);
 $('#bar select')?.remove();
 $('#tabs').innerHTML=keys.map(k=>link(k,groups[g][1][k],page===k)).join('');
 $('#bar').hidden=keys.length===1;
 $('#parts').replaceChildren();viewer.replaceChildren();frame=null;
 const s=data.screens[Number(page)-1];
 main.hidden=!!s;viewer.hidden=!s;$('#open').hidden=g!==4||!s;
 if(s)showFrame(s,part);
 else if(page==='home')home();
 else if(page==='archive')archive();
 else if(page==='settings')settings();
 else saved();
 updateCounts();
 if(g===1){
  $('#tabs a[href="#saved"]').insertAdjacentHTML('beforebegin','<a href="./community-1231.html#survey">커뮤니티 분류</a>');
  $('#tabs').insertAdjacentHTML('beforeend','<a href="./factcheck.html">팩트체크</a>');
 }
 document.title=groups[g][1][page]+' · Trend Magazine';
 $('#tabs .on')?.scrollIntoView({block:'nearest',inline:'nearest'});
}
window.onresize=fit;
window.onmessage=e=>{if(e.origin===location.origin&&e.data==='tm:picks')updateCounts()};
window.onstorage=e=>{if(data&&['tm.picks.v1','tm.jobs.v1'].includes(e.key)){updateCounts();if(page==='home')home();if(page==='saved')saved()}};
Promise.all([fetch('./desk.json').then(r=>r.json()),fetch('./community-covers-1231.json').then(r=>r.json()).catch(()=>[])]).then(([result,rows])=>{
 data=result;data.community=rows.filter(p=>!data.posts.some(q=>q.id===p.id));data.posts=[...data.community,...data.posts].sort((a,b)=>b.date.localeCompare(a.date));window.onhashchange=render;render()}).catch(err=>{main.textContent='편집실을 열지 못했습니다. '+err.message});


