const $=(s,r=document)=>r.querySelector(s);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function api(url,opt={}){
  const o={credentials:'same-origin',...opt};
  if(o.body&&!(o.body instanceof FormData)){o.headers={'Content-Type':'application/json'};o.body=JSON.stringify(o.body)}
  const r=await fetch(url,o),d=await r.json().catch(()=>({}));
  if(!r.ok)throw new Error(d.error||'Request failed ('+r.status+')');return d;
}
let history=[];
const COMMON=[
 {name:'name',label:'Full name',type:'text'},{name:'age',label:'Age',type:'number'},
 {name:'gender',label:'Gender',type:'select',options:['female','male','other']},
 {name:'state',label:'State',type:'text'},{name:'district',label:'District',type:'text'},
 {name:'income',label:'Annual family income (₹)',type:'number'},
 {name:'occupation',label:'Occupation',type:'select',options:['student','farmer','unemployed','employed','self-employed','homemaker','other']},
 {name:'education',label:'Education',type:'text'}];
const field=f=>`<label>${esc(f.label)}${f.type==='select'
 ?`<select name="${f.name}"><option value="">Select…</option>${f.options.map(o=>`<option>${esc(o)}</option>`).join('')}</select>`
 :`<input name="${f.name}" type="${f.type}">`}</label>`;
const ST={ELIGIBLE:'Eligible (based on the details you provided)',NOT_ELIGIBLE:'Not eligible',ADDITIONAL_VERIFICATION_REQUIRED:'Additional verification required'};
const LBL={failed:'Not met',missing:'Need more information',passed:'Met'};
const evalHtml=e=>`<div class="res"><b>${ST[e.status]}</b>${['failed','missing','passed'].map(k=>e[k].length?`<p><b>${LBL[k]}:</b></p><ul>${e[k].map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'').join('')}${e.notes.length?`<p><small>${e.notes.map(esc).join(' ')}</small></p>`:''}</div>`;

async function loadSectors(){
  const d=await api('/api/sectors');
  $('#sectorGrid').innerHTML=d.sectors.map(s=>`<div class="card" data-s="${esc(s.name)}"><h3 class="mod">${esc(s.name)}</h3><p>${s.count} scheme(s)</p></div>`).join('');
  document.querySelectorAll('#sectorGrid .card').forEach(c=>c.onclick=async()=>{
    showSchemes((await api('/api/sectors/schemes?name='+encodeURIComponent(c.dataset.s))).schemes);location.hash='schemes'});
}
function showSchemes(list,note=''){
  $('#schemeList').innerHTML=(note?`<p>${esc(note)}</p>`:'')+(list.length?list.map(s=>`<div class="card" data-id="${esc(s.id)}" data-s="${esc(s.sector)}"><span class="badge">${esc(s.sector)}</span><span class="badge">${s.free?'Free':(s.fee==null?'Cost varies':'Paid ₹'+s.fee)}</span><h3 class="mod">${esc(s.name)}</h3><p>${esc(s.summary)}</p></div>`).join(''):'<p>No schemes found.</p>');
  document.querySelectorAll('#schemeList .card').forEach(c=>c.onclick=()=>openScheme(c.dataset.id));
}
async function openScheme(id){
  const s=(await api('/api/schemes/'+id)).scheme;
  $('#drawerBody').innerHTML=`<h2 class="mod">${esc(s.name)}</h2>
  <p><span class="badge">${esc(s.sector)}</span><span class="badge">${esc(s.level)}</span><span class="badge">${s.free?'Free':(s.fee==null?'Cost varies':'Paid – fee ₹'+s.fee)}</span></p>
  <p>${esc(s.summary)}</p>
  <h3 class="mod">Eligibility criteria</h3><ul>${s.eligibility.rules.map(r=>`<li>${esc(r.label)}</li>`).join('')}</ul>
  <h3 class="mod">Required documents</h3><ul>${s.documents.map(d=>`<li>${esc(d.name)}</li>`).join('')}</ul>
  <h3 class="mod">How to apply</h3><ol>${s.steps.map(t=>`<li>${esc(t)}</li>`).join('')}</ol>
  <p><a class="btn" href="${esc(s.apply_url)}" target="_blank" rel="noopener noreferrer">Official website</a></p>
  <h3 class="mod">Check eligibility</h3>
  <form id="eligForm" class="form-grid">${[...COMMON,...(s.extra_fields||[])].map(field).join('')}<button class="btn">Check eligibility</button></form>
  <div id="eligOut"></div>
  <div id="applyBox"></div>`;
  $('#eligForm').onsubmit=async e=>{
    e.preventDefault();
    const a=Object.fromEntries([...new FormData(e.target)].filter(([,v])=>v));
    try{
      $('#eligOut').innerHTML=evalHtml((await api(`/api/schemes/${id}/eligibility`,{method:'POST',body:a})).eligibility);
      $('#applyBox').innerHTML=guidanceHtml(s);
    }catch(x){$('#eligOut').textContent=x.message}
  };
  $('#drawer').hidden=false;return s;
}
function guidanceHtml(s){
  return `<section class="res">
    <h3 class="mod">Application guidance</h3>
    <p>This portal does not submit applications or send your personal details to the scheme portal. Follow these steps yourself on the official government website.</p>
    <h4 class="mod">Before you apply</h4>
    <ul>${s.documents.map(d=>`<li>${esc(d.name)} — keep this document ready and check the official portal for its required format</li>`).join('')}</ul>
    <h4 class="mod">Steps to apply</h4>
    <ol>${s.steps.map(t=>`<li>${esc(t)}</li>`).join('')}</ol>
    <p><a class="btn" href="${esc(s.apply_url)}" target="_blank" rel="noopener noreferrer">Open official application website</a></p>
    <small>Check eligibility, fees, deadlines and document requirements on the official website before submitting. Never share your password or OTP with this portal.</small>
  </section>`;
}
function add(cls,t){const d=document.createElement('div');d.className='msg '+cls;d.textContent=t;$('#chatLog').append(d);$('#chatLog').scrollTop=1e9;return d}
$('#chatForm').onsubmit=async e=>{
  e.preventDefault();const i=$('#chatIn'),m=i.value.trim();if(!m)return;i.value='';add('user',m);const w=add('bot','Thinking…');
  try{
    const r=await api('/api/chat',{method:'POST',body:{message:m,history}});
    w.textContent=r.reply;
    if(r.sources&&r.sources.length){const p=document.createElement('div');p.innerHTML='<small>Sources: '+r.sources.map(esc).join(', ')+'</small>';w.append(p)}
    history=[...history,{role:'user',content:m},{role:'assistant',content:r.reply}].slice(-8);
  }catch(x){w.textContent=x.message}
};
$('#searchForm').onsubmit=async e=>{
  e.preventDefault();const q=$('#q').value.trim();if(!q)return;
  try{const d=await api('/api/schemes/search?q='+encodeURIComponent(q));showSchemes(d.schemes,d.semantic?'':'Showing keyword matches (semantic search unavailable or found nothing).');location.hash='schemes'}catch(x){alert(x.message)}
};
$('#closeDrawer').onclick=()=>$('#drawer').hidden=true;
const io=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('in')),{threshold:.1});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
async function checkAuth(){
  try {
    const d = await api('/api/me');
    if (d.user) {
      $('#userAuth').innerHTML = `<span class="user-info">Welcome, ${esc(d.user.name || d.user.email || 'User')}</span><button class="btn btn-sm" onclick="logout()">Logout</button>`;
    }
  } catch(e) {}
}
async function logout(){
  await api('/api/logout', {method:'POST'});
  window.location.reload();
}
checkAuth();

(async()=>{loadSectors();showSchemes((await api('/api/schemes')).schemes)})();
