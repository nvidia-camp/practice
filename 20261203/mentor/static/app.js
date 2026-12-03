// mentor 정답 예시. API 계약을 먼저 읽고 이 파일을 검토한다.
// UI에는 실제 응답 데이터만 표시한다. Backend·DB는 수정하지 않는다.
const $ = id => document.getElementById(id);
const API = '/api/v1/reports';
const CATEGORIES = {EXPERIMENT:'실험',DAILY_WORK:'일일업무',RESEARCH_PLAN:'연구계획',DATA_PROCESSING:'데이터처리',PROMPT:'프롬프트',MEETING:'회의록'};
const FIELDS = {
  EXPERIMENT:[['experiment_date','실험일','date'],['hypothesis','가설'],['result_summary','결과 요약']],
  DAILY_WORK:[['work_date','업무일자','date'],['progress','진행상황'],['blockers','장애요인']],
  RESEARCH_PLAN:[['research_goal','연구 목표'],['methodology','연구 방법'],['target_date','목표일','date']],
  DATA_PROCESSING:[['dataset_name','데이터셋명'],['processing_steps','처리 절차'],['quality_notes','품질 메모']],
  PROMPT:[['purpose','목적'],['prompt_text','프롬프트 원문']],
  MEETING:[['meeting_at','회의 시각 (예: 2026-12-03T10:00:00+09:00)'],['attendees','참석자'],['decisions','결정사항']]
};
const OPTIONAL = new Set(['blockers','quality_notes']);
let selected = null, editing = false, busy = false, page = 1, total = 0;
const pageSize = 20;

// 핵심 1: 상대 URL로 서버 호출. JSON 형식과 HTTP 실패를 확인한다.
async function requestJSON(url, method='GET', body) {
  const options = {method, headers:{Accept:'application/json'}};
  if (body !== undefined) {
    options.headers['Content-Type']='application/json';
    options.body=JSON.stringify(body);
  }
  const response=await fetch(url, options);
  const data=await response.json().catch(()=>null);
  if(!response.ok) throw new Error(`HTTP ${response.status} · ${data?.error?.message || 'API 호출 실패'}`);
  if(!data) throw new Error('서버가 JSON 응답을 반환하지 않았습니다.');
  return data;
}
function notice(message,kind='') { $('notice').textContent=message; $('notice').className=kind; }
function element(tag,text,cls) { const e=document.createElement(tag); e.textContent=text; if(cls)e.className=cls; return e; }
function button(label,handler) { const b=element('button',label); b.type='button'; b.addEventListener('click',handler); return b; }
function controls(){
  for(const id of ['new-report','search','save','cancel','close-detail','filter-category','keyword']) $(id).disabled=busy;
  $('prev').disabled=busy||page<=1; $('next').disabled=busy||page*pageSize>=total;
  for(const id of ['edit-report','delete-report']) $(id).disabled=busy||!selected?.editable;
  for(const b of $('report-rows').querySelectorAll('button'))b.disabled=busy;
  $('draft-category').disabled=busy||editing;
  for(const input of $('report-form').querySelectorAll('input,textarea'))input.disabled=busy;
}
async function action(fn){
  if(busy)return; busy=true;controls();notice('요청 처리 중...');
  try{await fn();}catch(err){notice(err.message||'요청 실패','error');}
  finally{busy=false;controls();}
}

// 핵심 2: 목록의 rows와 total을 읽어 실제 데이터로 테이블을 만든다.
async function refreshList(){
  const params=new URLSearchParams({page:String(page),page_size:String(pageSize)});
  if($('filter-category').value)params.set('category_code',$('filter-category').value);
  if($('keyword').value.trim())params.set('keyword',$('keyword').value.trim());
  const result=await requestJSON(`${API}?${params}`);
  total=result.total;
  if(page>1&&!result.rows.length){page=1;return refreshList();}
  const rows=$('report-rows'); rows.replaceChildren();
  for(const r of result.rows){
    const tr=rows.insertRow();
    for(const v of [r.report_id,r.title,CATEGORIES[r.category_code]||r.category_code,r.revision])tr.insertCell().textContent=v;
    tr.insertCell().append(button('조회',()=>action(async()=>{await showDetail(r.report_id);notice('상세 조회 완료','success');})));
  }
  if(!result.rows.length){const td=rows.insertRow().insertCell();td.colSpan=5;td.textContent='조회 결과 없음';}
  $('page-info').textContent=`${page} / ${Math.max(1,Math.ceil(total/pageSize))} · ${total}건`;
}

// 핵심 3: 상세 조회 결과를 선택 상태로 저장. 변경 시 최신 revision을 사용한다.
function renderDetail(row){
  selected=row;editing=false;
  $('empty-detail').hidden=true;$('report-form').hidden=true;$('detail').hidden=false;
  $('detail-title').textContent=`${row.report_id} · ${row.title}`;
  $('detail-meta').textContent=`${CATEGORIES[row.category_code]} · ${row.author} · Revision ${row.revision} · ${row.editable?'실습 보고서':'기존 보고서(조회 전용)'}`;
  $('detail-content').textContent=row.content;$('detail-overview').textContent=row.overview;
  const extra=$('detail-extra');extra.replaceChildren();
  for(const [key,label] of FIELDS[row.category_code]){extra.append(element('h4',label),element('p',row.details[key]||'','multiline'));}
  if(row.active_version_no!=null)extra.append(element('p',`활성 Prompt 버전: ${row.active_version_no}`,'meta'));
  controls();
}
async function showDetail(id){renderDetail(await requestJSON(`${API}/${id}`));}
function closeDetail(){selected=null;editing=false;$('detail').hidden=true;$('report-form').hidden=true;$('empty-detail').hidden=false;controls();}

// 유형별 필드는 계약에 있는 정확한 키만 생성한다. 사용자 문자열은 textContent/값으로 처리한다.
function renderFields(cat,values={}){
  const root=$('draft-details');root.replaceChildren();
  for(const [key,label,type] of FIELDS[cat]){
    const lab=element('label',label);const input=document.createElement(type==='date'?'input':'textarea');
    if(type==='date')input.type='date';else input.rows=2;
    input.id='field-'+key;input.required=!OPTIONAL.has(key);input.maxLength=20000;input.value=values[key]??'';lab.append(input);root.append(lab);
  }
}
function openEditor(row=null){
  if(row&&!row.editable)return;
  editing=!!row;selected=row;
  $('detail').hidden=true;$('empty-detail').hidden=true;$('report-form').hidden=false;
  $('draft-category').value=row?.category_code||'DAILY_WORK';
  // 서버가 붙인 scope prefix는 UI 제목 입력에서 제외한다. 서버가 다시 붙인다.
  $('title').value=(row?.title||'').replace(/^\[D33-[0-9a-f]{12}\] /,'');
  for(const key of ['author','content','overview'])$(key).value=row?.[key]||'';
  renderFields($('draft-category').value,row?.details||{});controls();
}
function collectDraft(){
  const category_code=$('draft-category').value;
  const details={};for(const [key] of FIELDS[category_code])details[key]=$('field-'+key).value.trim();
  return {category_code,title:$('title').value.trim(),author:$('author').value.trim(),content:$('content').value.trim(),overview:$('overview').value.trim(),details};
}
// 핵심 4: POST/PUT 성공 응답을 화면에 표시한 후 실제 목록을 다시 요청한다.
// 저장이 성공한 뒤 목록만 실패했을 때 재등록하지 않도록 분리한다.
async function saveReport(){
  const body=collectDraft();const method=editing?'PUT':'POST';const url=editing?`${API}/${selected.report_id}`:API;
  if(editing)body.revision=selected.revision;
  const result=await requestJSON(url,method,body);renderDetail(result);notice(`${method==='POST'?'등록':'수정'} 완료 · ID ${result.report_id} / Revision ${result.revision}`,'success');
  page=1;try{await refreshList();}catch(err){notice('저장은 완료됐습니다. 목록 갱신 실패: '+err.message,'error');}
}
async function deleteReport(){
  if(!selected?.editable)return;
  if(!window.confirm(`보고서 ${selected.report_id}을(를) 삭제할까요?`))return;
  const id=selected.report_id;const revision=selected.revision;
  await action(async()=>{const result=await requestJSON(`${API}/${id}?revision=${revision}`,'DELETE');
    if(result.deleted!==true)throw new Error('삭제 결과를 확인할 수 없습니다.');closeDetail();notice('삭제 완료 · ID '+id,'success');
    try{await refreshList();}catch(err){notice('삭제는 완료됐습니다. 목록 갱신 실패: '+err.message,'error');}
  });
}
for(const [key,label] of Object.entries(CATEGORIES))for(const id of ['filter-category','draft-category']){const opt=element('option',label);opt.value=key;$(id).append(opt);}
$('search-form').addEventListener('submit',e=>{e.preventDefault();page=1;action(async()=>{await refreshList();notice('목록 조회 완료','success');});});
$('filter-category').addEventListener('change',()=>{page=1;action(async()=>{await refreshList();notice('목록 조회 완료','success');});});
$('prev').addEventListener('click',()=>{if(page>1){page--;action(async()=>{await refreshList();notice('목록 조회 완료','success');});}});
$('next').addEventListener('click',()=>{if(page*pageSize<total){page++;action(async()=>{await refreshList();notice('목록 조회 완료','success');});}});
$('new-report').addEventListener('click',()=>openEditor());
$('edit-report').addEventListener('click',()=>openEditor(selected));
$('delete-report').addEventListener('click',deleteReport);
$('close-detail').addEventListener('click',closeDetail);
$('cancel').addEventListener('click',()=>selected?renderDetail(selected):closeDetail());
$('draft-category').addEventListener('change',()=>renderFields($('draft-category').value));
$('report-form').addEventListener('submit',e=>{e.preventDefault();action(saveReport);});
action(async()=>{await refreshList();notice('목록 조회 완료','success');});
