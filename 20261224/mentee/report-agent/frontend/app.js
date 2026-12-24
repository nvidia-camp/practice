'use strict';
const $=id=>document.getElementById(id),base='/api/v1/reports', editor=$('editor');
let mode='title',stage='Windows',current=0,offset=0,seq=0,requestNo=0;
const tell=(s='',bad=false)=>{ $('notice').hidden=!s; $('notice').className=bad?'error':''; $('notice').textContent=s; };
const error=e=>tell(e.message||'서버 연결을 확인하세요.',true);
async function api(url,body){
  let res;
  try{res=await fetch(url,body?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{cache:'no-store'});}
  catch{throw Error('서버 응답을 받지 못했습니다. 주소와 연결을 확인하고 저장 전에는 제목을 먼저 검색하세요.');}
  const data=await res.json();
  if(!res.ok)throw Error(res.status+'   '+(res.status===422?'제목, 별칭, 업무일, 진행 상황, 본문과 공백을 제외한 10자 이상의 개요를 확인하세요.':typeof data.detail==='string'?data.detail:'요청을 처리할 수 없습니다.'));
  return data;
}
function highlight(){for(const b of $('list').querySelectorAll('button'))b.classList.toggle('active',Number(b.dataset.id)===current);}
async function list(){
  const n=++requestNo;
  const query=new URLSearchParams({mode,q:$('q').value.trim(),offset});
  const r=await api(base+'?'+query);
  if(n!==requestNo)return;
  $('total').textContent=r.total;
  $('list').replaceChildren();
  for(const x of r.items){
    const b=document.createElement('button');
    b.dataset.id=x.report_id;b.textContent='#'+x.report_id+'   '+x.title;
    const info=document.createElement('small');
    info.textContent=x.author+'  /  '+x.work_date+(x.score===null?'':'  /  유사도 '+x.score.toFixed(3));
    b.append(info);b.onclick=()=>openReport(x.report_id).catch(error);$('list').append(b);
  }
  if(!r.items.length){
    const d=document.createElement('div');d.className='empty';
    d.textContent=r.total?'조건에 맞는 글이 없습니다.':'첫 보고서를 작성해 보세요.';$('list').append(d);
  }
  $('pager').hidden=!(offset||r.more);$('prev').disabled=!offset;$('next').disabled=!r.more;
  $('page').textContent=1+offset/12;highlight();
}
function showPanel(){if(innerWidth<=800)$('notice').parentElement.scrollIntoView({block:'start'});}
function draft(){
  seq++;current=0;tell();editor.hidden=false;$('detail').hidden=true;
  if(!editor.elements.work_date.value)editor.elements.work_date.value='2026-12-24';
  $('trace').textContent='POST   '+base+'   /   DAILY_WORK';highlight();
}
async function openReport(id,saved=false){
  const n=++seq,r=await api(base+'/'+id);if(n!==seq)return;
  current=id;editor.hidden=true;$('detail').hidden=false;
  tell(saved?'201 Created   /   보고서 #'+id+' 저장 완료. 같은 ID로 다시 읽었습니다.':'');
  $('num').textContent='#'+id+'    /    일일 업무 보고서';
  $('meta').textContent=r.author+'    ·    '+r.details.work_date+'    ·    개정 '+r.revision+'    ·    색인 '+r.index_status;
  for(const k of ['title','overview','content'])$(k).textContent=r[k];
  $('progress').textContent='진행 상황   '+r.details.progress+'\n장애 사항   '+(r.details.blockers||'없음');
  $('extract').textContent='원문에서 핵심 문장을 최대 두 개 뽑습니다.';
  $('trace').textContent='200 OK   GET   '+base+'/'+id;highlight();showPanel();
}
$('summarize').onclick=async()=>{
  const id=current;
  try{const a=await api(base+'/'+id+'/summary');if(id===current){
    $('extract').textContent='출처 #'+a.report_id+'   /   '+a.method+'\n'+a.summary;
    $('trace').textContent='200 OK   GET   '+base+'/'+id+'/summary';
  }}catch(e){error(e);}
};
$('again').onclick=()=>openReport(current).catch(error);
$('compose').onclick=()=>{draft();showPanel();editor.elements.title.focus();};
$('sample').onclick=()=>{
  const f=editor.elements;
  if((f.title.value||f.content.value||f.overview.value)&&!confirm('작성 중인 내용을 예시로 바꿀까요?'))return;
  const sample={Windows:'LOCAL-07-01',Docker:'DOCKER-07-02',Handoff:'HANDOFF-07-03'};
  const record={title:sample[stage],author:'peer07',work_date:'2026-12-24',progress:'검증 완료',blockers:'',
    overview:'교육망에서 보고서 등록과 조회를 확인했다.',content:'짝의 PC에서 보고서를 작성하고 운영자가 DB에서 같은 글을 찾았다.'};
  for(const [k,v] of Object.entries(record))f[k].value=v;
  tell('제목과 별칭의 07을 본인의 번호로 바꾸고 실제 확인한 내용을 적으세요.');
};
editor.onsubmit=async e=>{
  e.preventDefault();const values=Object.fromEntries(new FormData(editor));
  const {work_date,progress,blockers,...common}=values;
  if(values.overview.trim().length<10){tell('개요는 앞뒤 공백을 제외하고 10자 이상 입력하세요.',true);return;}
  $('save').disabled=true;tell('개요를 색인하고 저장합니다.');
  try{
    const r=await api(base,{...common,category_code:'DAILY_WORK',details:{work_date,progress,blockers}});
    editor.reset();$('q').value='';offset=0;
    try{await openReport(r.report_id,true);await list();}
    catch{tell('201 저장 완료 #'+r.report_id+'   /   재조회에 실패했습니다. 다시 저장하지 말고 제목을 검색하세요.',true);}
  }catch(e){error(e);}finally{$('save').disabled=false;}
};
function setMode(value){
  mode=value;
  $('titles').setAttribute('aria-pressed',mode==='title');$('semantic').setAttribute('aria-pressed',mode==='semantic');
  $('q').placeholder=mode==='title'?'보고서 제목':'관련 내용을 한 문장으로';
  $('hint').textContent=mode==='title'?'빈 검색어로 전체 글을 볼 수 있습니다.':'개요 벡터와의 코사인 유사도 순입니다.';
}
$('titles').onclick=()=>setMode('title');$('semantic').onclick=()=>setMode('semantic');
$('search').onsubmit=e=>{e.preventDefault();offset=0;list().catch(error);};
$('next').onclick=()=>{offset+=12;list().catch(error);};
$('prev').onclick=()=>{offset=Math.max(0,offset-12);list().catch(error);};
draft();
api('/health').then(r=>{stage=r.stage;$('env').textContent=stage+'   /   '+r.db;return list();}).catch(e=>{$('env').textContent='서버 확인 필요';error(e);});
