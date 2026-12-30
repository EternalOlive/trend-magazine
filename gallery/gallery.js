"use strict";
(async function(){
const extras=typeof editions!=='undefined'?editions:[];
posts.unshift(...extras.filter(p=>!posts.some(q=>q.id===p.id)));
const lego=posts.find(p=>p.id==='2026-12-23-02-DESIGN');
if(lego&&typeof legoExtras!=='undefined')lego.candidates.push(...legoExtras);
async function prepareCover(p,a){
 const pic=new Image();pic.src=a.preview;await pic.decode();
 const c=document.createElement('canvas');c.width=960;c.height=1200;
 const ctx=c.getContext('2d');ctx.fillStyle='#102420';ctx.fillRect(0,0,960,1200);
 const ratio=Math.min(960/pic.width,868/pic.height),w=pic.width*ratio,h=pic.height*ratio;
 ctx.drawImage(pic,(960-w)/2,(868-h)/2,w,h);
 ctx.fillStyle='#b6fed9';ctx.font='bold 32px sans-serif';ctx.fillText('trend.    /    '+p.date,52,938);
 ctx.fillStyle='white';ctx.font='bold 58px "Malgun Gothic",sans-serif';
 let lines=[''];for(const word of p.title.split(' ')){
  let line=(lines.at(-1)+' '+word).trim();
  if(ctx.measureText(line).width>855)lines.push(word);else lines[lines.length-1]=line
 }
 lines.forEach((t,i)=>ctx.fillText(t,50,1020+72*i,855));
 a.coverURL=c.toDataURL('image/jpeg',.91)
}
await Promise.all(posts.flatMap(p=>p.candidates.filter(a=>a.preview).map(a=>prepareCover(p,a).catch(()=>{a.coverURL=a.preview}))));
function creditsFor(p){
 return [...new Set(p.refs.images.map((a,i)=>a.license&&a.name!=='©2026 The LEGO Group.'?a.name+' · '+a.page+' · '+a.license+' ('+(i?'축소':'축소 및 표지 문구 추가')+')':a.name))].join(' / ')
}
const $ = id => document.getElementById(id);
const paths = {
  save:"M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
  search:"M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6",
  calendar:"M3 5h18v16H3zM3 10h18M8 3v4m8-4v4",
  down:"m6 9 6 6 6-6",left:"m15 5-7 7 7 7",right:"m9 5 7 7-7 7",
  close:"M5 5l14 14M5 19 19 5",copy:"M9 9h12v12H9zM5 15H3V3h12v2",
  stack:"M3 3h14v14H3zM7 21h14V7",moon:"M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z",
  note:"M4 4h16v12H9l-5 4z",sun:"M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2"
};
function icon(key,size=18){
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 24 24");
  svg.setAttribute("width",size);
  svg.setAttribute("height",size);
  svg.setAttribute("aria-hidden","true");
  svg.innerHTML='<path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.9" d="'+paths[key]+'"/>';
  return svg;
}
document.querySelectorAll("[data-icon]").forEach(el=>el.prepend(icon(el.dataset.icon)));
function add(parent,tag,cls="",text=""){
  const el=document.createElement(tag);
  el.className=cls;
  el.textContent=text;
  parent.append(el);
  return el;
}
let timer;
function notice(message){
  clearTimeout(timer);
  ($("reader").open ? $("reader") : document.body).append($("toast"));
  $("toast").textContent=message;
  timer=setTimeout(()=>$("toast").textContent="",2400);
}
const states=["미검토","수정 필요","검토 완료"];
const workflows=["제작 중","검토 대기","발행 예정","발행 완료"];
const key="trend-gallery:v1:"+location.pathname;
let records={}, filter=-1, workflowFilter=-1, visible=[], session=[], current, slide=1;
try{records=JSON.parse(localStorage.getItem(key)) || {}}catch{notice("저장소에 접근할 수 없어요")}
function record(p){return records[p.id] || {state:0,memo:""}}
function persist(){
  try{localStorage.setItem(key,JSON.stringify(records))}
  catch{notice("저장할 수 없어요. 검토 기록을 내려받아 주세요.")}
}
const themes=["white","paper","dark"];
function theme(){
  document.documentElement.dataset.theme=records.theme||"white";
  $("theme").replaceChildren(icon(records.theme==="dark"?"sun":"moon",20));
  $("theme").title="테마 변경 · 화이트 / 페이퍼 / 다크";
}
$("theme").onclick=()=>{
  records.theme=themes[(themes.indexOf(records.theme||"white")+1)%3];
  theme();persist();
};
theme();
const dates=[...new Set(posts.map(p=>p.date))];
const dayLabel=day=>day.split("-").map(Number).join(". ")+".";
for(const d of dates)$("dates").add(new Option(dayLabel(d),d));
states.forEach((s,i)=>$("status").add(new Option(s,i)));
workflows.forEach((s,i)=>$("workflow").add(new Option(s,i)));
function asset(p,item,cover){
  if(item.preview)return cover?item.coverURL:item.preview;
  const i=item.index;
  const file=cover?(i?"cover-"+i:1):(i>0&&i<p.initial.length?i+1:"plain-"+i);
  return "media/"+p.id+"/"+file+".jpg?v="+p.revision;
}
const photo=(p,n)=>asset(p,p.refs.images[n-1],n===1);
function applyOrder(p,ids){
  const items=ids.map(id=>p.library.get(id));
  if(!items.length||items.some((r,i)=>!r||(i>0&&r.hasPlain===false))||new Set(ids).size!==ids.length)return false;
  p.order=ids;
  p.count=ids.length;
  p.refs.images=items;
  p.candidates=[...p.library.values()].filter(r=>!ids.includes(r.key));
  p.caption=p.originalCopy;
  if((ids.join("\n")!==p.initial.join("\n")&&record(p).customText===undefined)||p.updateCredit){
    const credits=creditsFor(p);
    p.caption=p.caption.replace(/^(이미지 출처|사진) .*$/m,(_,label)=>label+"  "+credits);
    if(p.id.endsWith("04-sheep")&&ids[1]!==p.initial[1])
      p.caption=p.caption.replace(" 두 번째 사진에선 엄마와 나란히 걷는 태양이의 작은 보폭을 눈여겨보세요.","");
    if(p.id.endsWith("05-acg"))p.caption=p.caption.replace(" 사진은 프로그램을 기획한 ACG 북촌 마루의 전경입니다.","");
  }
  return true;
}
for(const p of posts){
  p.originalCopy=record(p).customText??p.caption;
  p.library=new Map();
  [...p.refs.images,...p.candidates].forEach((r,index)=>{
    r.index=index;
    r.key=r.original||"slide-"+index;
    if(p.library.has(r.key))r.key+="#"+index;
    p.library.set(r.key,r);
  });
  p.initial=p.refs.images.map(r=>r.key);
  const saved=record(p).order;
  if(!Array.isArray(saved)||!applyOrder(p,saved))applyOrder(p,p.initial);
  const old=records[p.id];
  if(old && old.revision!==p.revision && old.workflow!==3){
    Object.assign(old,{state:0,workflow:0,proof:[],revision:p.revision});
    persist();
  }
}
const norm=s=>s.normalize("NFC").toLowerCase().replace(/\s+/g,"");
function draw(){
  const q=norm($("query").value);
  const matches=posts.filter(p=>(!$("dates").value || p.date===$("dates").value) && norm([p.title,p.caption,p.refs.account,p.refs.code,...p.refs.images.map(x=>x.name)].join(" ")).includes(q));
  $("workflowFilters").replaceChildren();
  ["전체 단계",...workflows].forEach((name,i)=>{
    const b=add($("workflowFilters"),"button","",name);
    add(b,"span","",matches.filter(p=>!i || (record(p).workflow||0)===i-1).length);
    b.setAttribute("aria-pressed",workflowFilter===i-1);
    b.onclick=()=>{workflowFilter=i-1;draw();$("workflowFilters").children[i].focus()};
  });
  const workflowMatches=matches.filter(p=>workflowFilter===-1 || (record(p).workflow||0)===workflowFilter);
  $("filters").replaceChildren();
  ["전체",...states].forEach((name,i)=>{
    const b=add($("filters"),"button","",name);
    add(b,"span","",workflowMatches.filter(p=>!i || record(p).state===i-1).length);
    b.setAttribute("aria-pressed",filter===i-1);
    b.onclick=()=>{filter=i-1;draw();$("filters").children[i].focus()};
  });
  visible=workflowMatches.filter(p=>filter===-1 || record(p).state===filter);
  $("total").textContent=visible.length+"개 게시물 · 사진 "+visible.reduce((s,p)=>s+p.count,0)+"장";
  $("groups").replaceChildren();
  for(const d of dates){
    const batch=visible.filter(p=>p.date===d);
    if(!batch.length)continue;
    const heading=add($("groups"),"div","groupTitle");
    const date=new Date(d+"T12:00:00");
    add(heading,"h2","",date.toLocaleDateString("ko-KR",{year:"numeric",month:"long",day:"numeric",weekday:"short"}));
    add(heading,"span","",batch.length+"개");
    const grid=add($("groups"),"div","grid");
    for(const p of batch){
      const tile=add(grid,"button","tile");
      tile.dataset.id=p.id;
      tile.title=p.title;
      const cover=add(tile,"span","cover");
      const img=add(cover,"img");
      img.alt=p.title;img.loading="lazy";img.src=p.order[0]===p.initial[0]?(p.thumb||"media/"+p.id+"/thumb.webp?v="+p.revision):photo(p,1);
      if(p.count>1)add(cover,"span","badge",p.count).prepend(icon("stack",14));
      const snippet=add(tile,"span","snippet");
      const r=record(p);
      const stage=add(snippet,"span","stage",workflows[r.workflow||0]);
      stage.dataset.workflow=r.workflow||0;
      const label=add(snippet,"span","label",states[r.state]);
      label.dataset.state=r.state;
      if(r.memo)label.append(icon("note",15));
      add(snippet,"span","excerpt",p.caption.split("\n")[0]);
      add(snippet,"span","by","소재 "+(p.refs.account||"미확인"));
      tile.onclick=()=>{session=visible.slice();openPost(p)};
    }
  }
  if(!visible.length){
    const empty=add($("groups"),"div","empty","조건에 맞는 게시물이 없어요.");
    add(empty,"button","button","필터 초기화").onclick=()=>{filter=workflowFilter=-1;$("query").value=$("dates").value="";draw()};
  }
}
$("query").oninput=$("dates").onchange=draw;
draw();
function external(el,url,label){
  if(!/^https?:\/\//.test(url))return;
  const a=add(el,"a","",label+" ↗");
  a.href=url;a.target="_blank";a.rel="noopener noreferrer";
}
function pane(index){
  $("reader").classList.toggle("editing",index===2);
  ["copyPane","links","pool"].forEach((id,i)=>{
    $(id).hidden=i!==index;
    $("panes").children[i].setAttribute("aria-pressed",i===index);
  });
}
[...$("panes").children].forEach((b,i)=>b.onclick=()=>pane(i));
function renderCredits(p){
  const {topic,account,code,images,facts,note}=p.refs;
  const links=$("links");
  links.replaceChildren();
  $("topic").replaceChildren();
  add($("topic"),"b","",p.date==="2026-12-10"?"관련 소재":"소재 발견");
  if(topic)external($("topic"),topic,(account||"게시물")+" · "+(code||"원글"));
  else add($("topic"),"span","","미확인");
  add(links,"h3","","소재 · "+p.title);
  external(links,topic,(account||"참고 글")+" "+code);
  if(note)add(links,"p","",note);
  if(p.date==="2026-12-22")add(links,"p","","이 인스타그램 글에서는 주제만 참고했어요. 이미지는 아래 자료에서 가져왔어요.");
  if(facts.length){
    add(links,"h3","",note.includes("용도 미확인")?"분류 전 링크":"본문 참고 자료");
    for(const f of facts)external(links,f.page,f.name);
  }
  add(links,"h3","","시안에 사용한 이미지 · "+images.length+"장");
  add(links,"p","","이미지 출처와 재게시 허가는 별도로 확인해 주세요.");
  images.forEach((r,i)=>{
    const row=add(links,"div","sourceRow");
    const line=add(row,"strong");
    add(line,"button","",i?i+1+"장 보기":"표지 보기").onclick=()=>showPhoto(i+1);
    add(line,"span","",r.name);
    external(row,r.page,"게재 페이지");
    external(row,r.original,r.original?.includes(".zip#")?"공식 ZIP":"원본 이미지");external(row,r.license,"이용 조건");
    if(r.note)add(row,"p","",r.note);
  });
  renderEditor(p);
}
let historyStack=[], dragging=null;
function edit(ids,n,message,remember=true){
  const p=current, previous=p.order;
  p.updateCredit=true;
  if(!applyOrder(p,ids)){p.updateCredit=false;return}
  p.updateCredit=false;
  if(record(p).customText!==undefined)p.customText=p.originalCopy=p.caption;
  if(remember)historyStack.push(previous);
  resetProof();
  save();
  const scroll=document.querySelector("article").scrollTop;
  const readerScroll=$("reader").scrollTop;
  refresh(p,n);
  document.querySelector("article").scrollTop=scroll;
  $("reader").scrollTop=readerScroll;
  notice(message);
}
function move(from,to){
  const ids=current.order.slice();
  if(from<1||to<1||to>=ids.length||from===to)return;
  ids.splice(to,0,ids.splice(from,1)[0]);
  edit(ids,to+1,(to+1)+"장으로 이동했어요");
}
function promote(item){
  const ids=current.order.slice(), index=ids.indexOf(item.key);
  if(index>0){
    if(current.refs.images[0].hasPlain===false)ids.splice(index,1);
    else ids[index]=ids[0];
  }
  ids[0]=item.key;
  edit(ids,1,"새 표지를 적용했어요");
}
function renderEditor(p){
  $("poolTab").textContent="사진 편집 · "+p.candidates.length;
  $("selection").textContent="선택한 사진 "+p.count;
  $("available").textContent="다른 후보 "+p.candidates.length;
  $("undo").disabled=!historyStack.length;
  $("reset").disabled=p.order.join("\n")===p.initial.join("\n");
  $("undo").onclick=()=>edit(historyStack.pop(),1,"직전 변경을 취소했어요",false);
  $("reset").onclick=()=>edit(p.initial.slice(),1,"처음 시안으로 돌아왔어요");
  const order=$("order");
  order.replaceChildren();
  p.refs.images.forEach((r,i)=>{
    const row=add(order,"div","pick");
    const mini=add(row,"button","mini");
    const img=add(mini,"img");
    img.src=photo(p,i+1);img.alt=(i+1)+"장 미리보기";
    mini.onclick=()=>showPhoto(i+1);
    add(row,"b","",i?i+1+"장":"표지");
    if(!i)return;
    add(row,"button","","표지로").onclick=()=>promote(r);
    for(const step of [-1,1]){
      const b=add(row,"button","shift",step<0?"↑":"↓");
      b.setAttribute("aria-label",(i+1)+"장 "+(step<0?"앞으로":"뒤로"));
      b.disabled=i+step<1||i+step>=p.count;
      b.onclick=()=>move(i,i+step);
    }
    const remove=add(row,"button","","빼기");
    remove.onclick=()=>edit(p.order.filter(id=>id!==r.key),Math.min(i+1,p.count-1),"후보로 돌려놓았어요");
    row.draggable=true;img.draggable=false;
    row.ondragstart=e=>{dragging=i;e.dataTransfer.setData("text/plain",String(i))};
    row.ondragover=e=>{if(dragging!==null){e.preventDefault();row.classList.add("over")}};
    row.ondragleave=()=>row.classList.remove("over");
    row.ondragend=()=>{dragging=null;row.classList.remove("over")};
    row.ondrop=e=>{e.preventDefault();row.classList.remove("over");move(dragging,i);dragging=null};
  });
  const grid=$("options");
  grid.replaceChildren();
  for(const candidate of p.candidates){
    const block=add(grid,"section");
    const b=add(block,"button");
    const img=add(b,"img");
    img.loading="lazy";img.alt=candidate.name+" 후보 확대";
    img.src=candidate.file?"media/"+p.id+"/"+candidate.file:asset(p,candidate,candidate.hasPlain===false);
    b.onclick=()=>zoomImage(img);
    const controls=add(block,"div","choice");
    add(controls,"button","","표지로").onclick=()=>promote(candidate);
    if(candidate.hasPlain!==false)
      add(controls,"button","","뒤에 추가").onclick=()=>edit([...p.order,candidate.key],p.count+1,"마지막 장에 추가했어요");
    add(block,"strong","",candidate.name);
    if(candidate.size)add(block,"div","",candidate.size);
    if(candidate.note)add(block,"div","",candidate.note);
    external(block,candidate.page,"게재 글");
    external(block,candidate.original,candidate.original?.includes(".zip#")?"공식 ZIP":"원본");external(block,candidate.license,"이용 조건");
  }
}
function showPhoto(n){
  if(n<1||n>current.count)return;
  slide=n;
  [...$("order").children].forEach((row,i)=>row.classList.toggle("selected",i+1===n));
  const ref=current.refs.images[n-1];
  const info=$("activeCredit");
  info.replaceChildren();
  add(info,"b","",n===1?"표지 이미지":n+"장 이미지");
  if(ref.page||ref.original)external(info,ref.page||ref.original,ref.name);
  else add(info,"span","","기록 없음");
  $("picture").src=photo(current,n);
  $("picture").alt=current.title+" "+n+"장";
  $("download").href=photo(current,n);
  $("download").download=current.id+"-"+n+".jpg";
  $("number").textContent=n+" / "+current.count;
  $("back").hidden=n===1;
  $("forward").hidden=n===current.count;
  [...$("strip").children].forEach((el,i)=>el.setAttribute("aria-current",i+1===n));
  const active=$("strip").children[n-1];
  if(active)$("strip").scrollLeft=active.offsetLeft-$("strip").offsetLeft-100;
}
function openPost(p){
  if(!p)return;
  current=p;
  const rank=session.indexOf(p);
  $("prev").disabled=!rank;
  $("next").disabled=rank===session.length-1;
  $("position").textContent=(rank+1)+" / "+session.length;
  $("when").textContent=dayLabel(p.date);
  $("title").textContent=p.title;
  historyStack=[];
  $("memo").value=record(p).memo;
  $("status").value=record(p).state;
  $("workflow").value=record(p).workflow||0;
  proof.forEach((box,i)=>box.checked=!!record(p).proof?.[i]);
  history.replaceState(null,"",location.pathname+location.search+"#post="+encodeURIComponent(p.id));
  pane(0);
  if(!$("reader").open)$("reader").showModal();
  refresh(p,1);
  $("reader").scrollTop=document.querySelector("article").scrollTop=0;
}
function refresh(p,n){
  const tries=p.checks?.[p.refs.images[0].index];
  $("result").textContent=tries?.length?
    "표지 크기·제목 명암·캡션 형식 통과"+(tries.length>1?" · 배경 보정 후 재검사 "+(tries.length-1)+"회":"")+" · 내용은 아래에서 확인하세요.":
    "이전 제작분 · 표지와 캡션을 직접 확인하세요.";
  $("editText").hidden=true;$("caption").hidden=false;$("changeText").textContent="캡션 수정";
  $("caption").textContent=p.caption;
  $("strip").replaceChildren();
  $("strip").hidden=$("number").hidden=p.count===1;
  if(p.count>1)for(let n=1;n<=p.count;n++){
    const b=add($("strip"),"button");
    const img=add(b,"img");img.src=photo(p,n);img.alt=n+"장 보기";
    b.onclick=()=>showPhoto(n);
  }
  renderCredits(p);
  showPhoto(n);
}
$("prev").onclick=()=>openPost(session[session.indexOf(current)-1]);
$("next").onclick=()=>openPost(session[session.indexOf(current)+1]);
$("back").onclick=()=>showPhoto(slide-1);
$("forward").onclick=()=>showPhoto(slide+1);
$("close").onclick=()=>$("reader").close();
$("reader").onclose=()=>{
  draw();
  history.replaceState(null,"",location.pathname+location.search);
  document.querySelector('[data-id="'+current.id+'"]')?.focus({preventScroll:true});
};
$("reader").onclick=e=>{if(e.target===$("reader"))$("reader").close()};
function zoomImage(img){
  $("large").src=img.src;$("large").alt=img.alt;
  $("zoom").showModal();
}
$("full").onclick=()=>zoomImage($("picture"));
$("zoom").onclick=()=>$("zoom").close();
let start;
$("full").ontouchstart=e=>{start=e.touches[0]};
$("full").ontouchend=e=>{
  const t=e.changedTouches[0],dx=start.clientX-t.clientX;
  if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(start.clientY-t.clientY))showPhoto(slide+Math.sign(dx));
};
$("reader").onkeydown=e=>{
  if(e.target.matches("textarea,select")||e.ctrlKey||e.metaKey)return;
  if(e.key==="ArrowLeft"||e.key==="ArrowRight"){
    e.preventDefault();
    const step=e.key==="ArrowLeft"?-1:1;
    if(e.shiftKey||current.count===1)openPost(session[session.indexOf(current)+step]);
    else showPhoto(slide+step);
  }
};
const proof=["visual","copycheck","sequence"].map($);
function resetProof(){
  proof.forEach(box=>box.checked=false);
  $("status").value=0;
  $("workflow").value=0;
}
function save(event){
  let rejected=record(current).rejected;
  const version=JSON.stringify([current.revision,current.order,current.caption]);
  if(event?.target===$("status") && $("status").value==="1"){
    rejected=version;
    resetProof();
    $("status").value=1;
  }
  if(rejected===version && $("status").value==="2"){
    $("status").value=1;
    notice("수정 필요로 표시한 버전이에요. 사진이나 원고를 수정한 뒤 다시 검토하세요");
  }
  if(!proof.every(box=>box.checked) && $("status").value==="2"){
    $("status").value=0;
    notice("표지·캡션·사진 순서를 모두 확인해 주세요");
    $("proof").scrollIntoView({block:"nearest"});
  }
  if($("status").value!=="2" && Number($("workflow").value)>=2){
    $("workflow").value=1;
    notice("검토 완료 후 발행 단계로 옮길 수 있어요");
  }
  records[current.id]={state:Number($("status").value),workflow:Number($("workflow").value),memo:$("memo").value,order:current.order,
    proof:proof.map(box=>box.checked),revision:current.revision,rejected,customText:current.customText??record(current).customText};
  persist();
}
proof.forEach(box=>box.onchange=save);
$("memo").oninput=$("status").onchange=$("workflow").onchange=save;
$("changeText").onclick=()=>{
 const field=$("editText");field.hidden=!field.hidden;$("caption").hidden=!field.hidden;
 $("changeText").textContent=field.hidden?"캡션 수정":"수정 완료 · 자동 저장";
 if(!field.hidden){field.value=current.caption;field.focus()}
};
$("editText").oninput=e=>{
 current.caption=current.originalCopy=current.customText=e.target.value;
 $("caption").textContent=current.caption;resetProof();save();
};
$("copy").onclick=async()=>{
  try{await navigator.clipboard.writeText(current.caption);notice("캡션을 복사했어요")}
  catch{
    const range=document.createRange();range.selectNodeContents($("caption"));
    const sel=getSelection();sel.removeAllRanges();sel.addRange(range);
    notice(document.execCommand("copy")?"캡션을 복사했어요":"선택된 캡션을 복사해 주세요");
  }
};
$("export").onclick=()=>{
  const rows=[["날짜","게시물","운영 단계","검토 상태","메모","캡션","선택 사진 순서"],...posts.map(p=>[p.date,p.title,workflows[record(p).workflow||0],states[record(p).state],record(p).memo,p.caption,p.order.join("\n")])];
  const cell=s=>'"'+(/^\s*[=+\-@]/.test(s)?"'":"")+s.replaceAll('"','""')+'"';
  const csv=rows.map(row=>row.map(cell).join(",")).join("\r\n");
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob(["\ufeff",csv],{type:"text/csv;charset=utf-8"}));
  a.download="trend-review.csv";a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),5000);
};
const linkedPost=posts.find(p=>p.id===new URLSearchParams(location.hash.slice(1)).get("post"));
if(linkedPost){session=posts.slice();openPost(linkedPost)}

})().catch(e=>{document.getElementById('total').textContent="편집실 오류 · "+e.message;console.error(e)});

