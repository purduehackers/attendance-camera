import {showPipeline} from './live.js';
import {setupCamera} from './calibration.js';
import {day, stamp, minutes, peak, changes, drawChart} from './report.js';

const $ = id => document.getElementById(id);
const now = () => Date.now()/1000;
const csv = id => '/api/sessions/'+encodeURIComponent(id)+'/counts.csv';
const number = n => n == null ? '—' : n.toLocaleString('en-US');
const setMessage = (id,msg='') => {$(id).textContent=msg; $(id).hidden=!msg;};
let state, refreshed, busy=false, connected=false, polling=false;
let rows, recent=[], loadedAt=0, fetching, chartKey, range=0, joinedAt, initial;
let history=[], showAll=false, historyAt=0, loadingHistory=false, renderedHistory;
const archive = new Map();

async function api(path, method='GET', body) {
  const response = await fetch(path, {
    method, cache:'no-store', signal:AbortSignal.timeout(10000),
    headers:body ? {'Content-Type':'application/json'} : {},
    body:body ? JSON.stringify(body) : undefined,
  });
  if (response.status===401) {location.replace('/login'); throw Error('Sign in again.');}
  if (!response.ok) {
    const {detail} = await response.json().catch(()=>({}));
    throw Error(typeof detail==='string' ? detail : Array.isArray(detail) ? detail.map(x=>x.msg).join('. ') : 'Request failed ('+response.status+').');
  }
  if (response.status===204) return;
  if (path.endsWith('.csv')) return minutes(await response.text(),path.split('/')[3]);
  return response.json();
}

function activity() {
  const s=state?.session;
  const events=[...recent];
  if (s) {
    // Split the first minute at the first poll so the CSV and live changes
    // never show the same crossings twice.
    const boundary=Math.floor(joinedAt/60)*60;
    const prior=(rows??[]).filter(r=>r.time<boundary);
    if (rows && recent.length<40) {
      const totals={incoming:0,outgoing:0,correction:0};
      for (const r of prior) for (const key of Object.keys(totals)) totals[key]+=r[key];
      events.push(...changes(totals,initial,boundary,false));
    }
    for(const r of prior.reverse()) {
      if (events.length>=40) break;
      events.push(...changes(null,r,r.time,false));
    }
    events.push({type:'start',label:'Started with '+s.baseline,time:s.started_at,precise:true});
  }
  const list=$('events'), position=list.scrollTop;
  const items=events.slice(0,40).map(({type,label,time,precise})=>{
    const item=$('event-row').content.firstElementChild.cloneNode(true);
    item.className=type;
    item.querySelector('.text').textContent=label;
    const t=item.querySelector('time');
    t.textContent=stamp(time,precise);
    t.dateTime=new Date(time*1000).toISOString();
    t.title=precise?'Observed local time':'Grouped by minute';
    return item;
  });
  list.replaceChildren(...items);
  list.scrollTop=position;
  $('no-activity').hidden=items.length>0;
}

$('monitor').addEventListener('preview-crossing',({detail:[incoming,outgoing]})=>{
  if (!connected || state.session || !state.calibrated) return;
  recent=[...changes(null,{incoming,outgoing,correction:0},now()),...recent].slice(0,40);
  activity();
});

function chart(force=false) {
  const s=state?.session;
  const data = s ? rows : undefined;
  const key=[s?.id,s?.occupancy,loadedAt,range,Math.floor(now()/60),$('chart').clientWidth].join('-');
  if (!force && key===chartKey) return;
  chartKey=key;
  $('ranges').hidden=!s;
  $('no-chart').hidden=!!data;
  $('no-chart').querySelector('span').textContent = !s ? 'Start a session to see occupancy over time.' :
    fetching ? 'Loading counts…' : 'Counts unavailable. Retrying…';
  if (data) drawChart($('chart'),s,data,range);
  else $('chart').replaceChildren();
  $('peak').textContent=number(data ? peak(s,data) : null);
}
$('ranges').onclick=e=>{
  if (e.target.dataset.hours==null) return;
  range=Number(e.target.dataset.hours);
  for (const b of $('ranges').children) b.setAttribute('aria-pressed',String(b===e.target));
  chart();
};

async function refreshMinutes(id) {
  if (fetching===id) return;
  fetching=id;
  try {
    const data=await api(csv(id));
    if (id!==state?.session?.id) return;
    rows=data; loadedAt=now();
    setMessage('chart-caption');
    activity();
  } catch {
    if (id===state?.session?.id) setMessage('chart-caption','Minute totals are unavailable. Retrying…');
  } finally {
    if (fetching===id) {fetching=null; chart(true);}
  }
}

function pastSession(s) {
  const el=$('session-row').content.firstElementChild.cloneNode(true);
  const duration=Math.max(1,Math.round((s.ended_at-s.started_at)/60));
  const btn=el.querySelector('button'), detail=el.querySelector('.details'), plot=el.querySelector('.plot');
  const download=el.querySelector('a');
  btn.querySelector('strong').textContent=day(s.started_at);
  btn.querySelector('.duration').textContent= Math.floor(duration/60)+'h '+duration%60+'m';
  btn.querySelector('.entries').textContent=number(s.incoming)+' in';
  btn.querySelector('.peak').textContent='— peak';
  download.href=csv(s.id);
  download.setAttribute('aria-label','Download '+day(s.started_at)+' counts as CSV');
  function render() {
    const data=archive.get(s.id);
    if (!data) return;
    btn.querySelector('.peak').textContent=number(peak(s,data))+' peak';
    if (detail.hidden) return;
    detail.querySelector('p').textContent = [
      new Date(s.started_at*1000).toLocaleDateString('en-US',{timeZone:'America/Indiana/Indianapolis'}),
      stamp(s.started_at)+' – '+stamp(s.ended_at),
      s.baseline+' at start',s.incoming+' entrances',s.outgoing+' exits',s.occupancy+' at end',
      s.needs_reconciliation?'Count needs review':null,
    ].filter(Boolean).join(' · ');
    drawChart(plot,s,data);
  }
  let pending=false;
  async function load() {
    if (archive.has(s.id)) return render();
    if (pending) return;
    pending=true;
    detail.querySelector('p').textContent='Loading counts…';
    try {archive.set(s.id,await api(csv(s.id))); render();}
    catch {detail.querySelector('p').textContent='Counts unavailable. Reopen this session to retry.';}
    finally {pending=false;}
  }
  btn.onclick=()=>{
    detail.hidden=!detail.hidden;
    btn.setAttribute('aria-expanded',String(!detail.hidden));
    if (!detail.hidden) void load();
  };
  plot.addEventListener('resize-chart',render);
  return {el,load};
}

let historyGeneration=0, observer;
function renderHistory() {
  observer?.disconnect();
  const generation=++historyGeneration;
  const shown=(showAll?history:history.slice(0,3)).map(pastSession);
  $('sessions').replaceChildren(...shown.map(r=>r.el));
  $('no-sessions').hidden=!!history.length;
  $('all').hidden=history.length<=3;
  $('all').textContent=showAll?'Show fewer':'View all';
  // Fetch summaries sequentially and only when the row is on screen.
  const queue=[];
  let working=false;
  observer=new IntersectionObserver(async (entries,self)=>{
    for (const entry of entries) {
      if (entry.isIntersecting) {
        self.unobserve(entry.target);
        queue.push(shown.find(r=>r.el===entry.target));
      }
    }
    if (working) return;
    working=true;
    while(queue.length && generation===historyGeneration) await queue.shift().load();
    working=false;
  },{rootMargin:'480px'});
  for(const item of shown) observer.observe(item.el);
}
$('all').onclick=()=>{showAll=!showAll;renderHistory();};
async function loadHistory() {
  if (loadingHistory) return;
  loadingHistory=true;
  try {
    const list=(await api('/api/sessions')).filter(s=>s.ended_at);
    setMessage('history-error');
    const key=JSON.stringify(list);
    if (key!==renderedHistory) {
      history=list; renderedHistory=key;
      renderHistory();
    }
  } catch {setMessage('history-error','Previous sessions unavailable. Retrying…');}
  finally {historyAt=now();loadingHistory=false;}
}
new ResizeObserver(()=>{
  chart();
  for (const plot of document.querySelectorAll('.details:not([hidden]) .plot'))
    plot.dispatchEvent(new Event('resize-chart'));
}).observe($('main'));

function controls() {
  const active=!!state?.session;
  document.querySelector('.stats').hidden=!active;
  document.querySelector('.trend').hidden=!active;
  $('start').hidden=active;
  $('start').disabled=busy||!connected||!state?.fresh||!state.calibrated;
  $('end').hidden=$('reconcile').hidden=!active;
  $('end').disabled=busy||!connected;
  $('reconcile').disabled=busy||!connected||!state?.fresh;
  $('calibrate').hidden=active;
  $('settings').disabled=$('calibrate').disabled=busy||!connected;
  $('mode').textContent=active?'Session':'Preview only';
}

function present(next) {
  const s=next.session, prev=state?.session;
  const switched=!state || s?.id!==prev?.id;
  const current=now();
  if (switched) {
    recent=[]; rows=undefined; loadedAt=0; historyAt=0;
    setMessage('chart-caption');
    joinedAt=current;
    initial=s;
  } else if (s) {
    const diff=changes(prev,s,current);
    if (diff.length) recent=[...diff,...recent].slice(0,40);
  }
  state=next; connected=true; refreshed=current;
  showPipeline(next);
  $('connection').textContent=next.mode==='demo'?'Demo':next.fresh?'Connected':'Offline';
  $('connection').parentElement.toggleAttribute('data-live',next.fresh);
  $('title').textContent='Hack Night · '+day(s?.started_at ?? current);
  $('session-state').textContent=s?'Started at '+stamp(s.started_at)+' · '+(next.fresh?'Counting':'Interrupted'):'No active session';
  for (const id of ['occupancy','incoming','outgoing']) $(id).textContent=number(s?.[id]);
  const warnings=[];
  if (next.mode==='demo') warnings.push('Synthetic demo data.');
  if (!next.fresh) warnings.push('No fresh camera frames. '+(next.detail || 'Reconnecting…'));
  if (!next.calibrated) warnings.push('Save a counting boundary in camera settings before starting.');
  if (s && (!next.fresh||s.needs_reconciliation)) warnings.push('Check the headcount and correct the estimate.');
  setMessage('notice',warnings.join(' '));
  setMessage('error');
  $('diagnostics').textContent=[
    next.fresh?'Connected':'Camera unavailable',
    !$('pipeline').hidden ? $('pipeline').textContent:null,
    $('rate').textContent, !$('inference').hidden?$('inference').textContent:null,
  ].filter(Boolean).join(' · ');
  if (s && (switched || current-loadedAt>15)) void refreshMinutes(s.id);
  if (switched || (s && (prev?.incoming!==s.incoming || prev?.outgoing!==s.outgoing || prev?.correction!==s.correction))) activity();
  if (current-historyAt>45) void loadHistory();
  controls(); chart();
}
let requestId=0;
async function poll() {
  if (document.hidden||polling||busy) return;
  polling=true;
  const id=++requestId;
  try {
    const next=await api('/api/status');
    if (id===requestId) present(next);
  } catch {
    if (id!==requestId) return;
    connected=false;
    $('connection').textContent='Offline';
    $('connection').parentElement.removeAttribute('data-live');
    $('session-state').textContent=refreshed?'Last updated '+stamp(refreshed,true):'Session unavailable';
    setMessage('error','Can’t reach the attendance server. Retrying…');
    controls();
  } finally {polling=false;}
}
document.addEventListener('visibilitychange',()=>{if (!document.hidden) void poll();});
setInterval(poll,1000);
controls();
void poll();

let undoTimer;
function toast(message,undo) {
  const box=$('toast');
  clearTimeout(undoTimer);
  box.querySelector('span').textContent=message;
  $('undo').hidden=!undo;
  $('undo').onclick=()=>{box.hidden=true; void undo();};
  box.hidden=false;
  undoTimer=setTimeout(()=>{box.hidden=true;},undo?9000:3200);
}

async function change(path,body,expected,guard) {
  if (busy) throw Error('Another update is pending.');
  busy=true; requestId++;
  controls();
  try {
    const latest = await api('/api/status');
    if (expected!==latest.session?.id || (guard && !guard(latest))) {
      present(latest);
      throw Error('The session changed. Check the current count and try again.');
    }
    const result=await api(path,path==='/api/calibration'?'PUT':'POST',body);
    loadedAt=0;
    if (path==='/api/session/end') present({...latest,session:null});
    else if (result?.id) present({...latest,session:result});
    return result;
  } finally {busy=false;controls();void poll();}
}

const action=$('action'), input=$('headcount');
let operation, selected;
const actions={
  start:['Start session','Count everyone already in the room. Enter 0 if the room is empty.','/api/sessions'],
  reconcile:['Correct count','Set the current headcount. Entrance and exit totals stay unchanged.','/api/session/reconcile'],
  end:['End session','This stops counting for this session and saves the totals in Previous sessions.','/api/session/end'],
};
for (const key of Object.keys(actions)) {
  $(key).onclick=()=>{
    operation=key; selected=state.session;
    const [title,help]=actions[key];
    $('action-title').textContent=$('confirm').textContent=title;
    $('action-help').textContent=help;
    $('confirm').classList.toggle('danger',key==='end');
    $('headcount-label').hidden=input.disabled=key==='end';
    input.value=key==='reconcile'?selected.occupancy:'';
    setMessage('action-error');
    action.showModal();
    if (!input.disabled) {input.focus();input.select();}
  };
}
for(const button of document.querySelectorAll('[data-close]')) button.onclick=()=>button.closest('dialog').close();
$('session-form').onsubmit=async event=>{
  event.preventDefault();
  $('confirm').disabled=true;
  const kind=operation, previous=selected;
  const value=input.valueAsNumber;
  try {
    const result=await change(actions[kind][2],kind==='end'?undefined:{occupancy:value},previous?.id,
      kind==='reconcile'?s=>s.session.occupancy===previous.occupancy:undefined);
    action.close();
    if (kind!=='reconcile') toast(kind==='start'?'Session started':'Session ended');
    else {
      const delta=result.correction-previous.correction;
      toast('Count set to '+value,delta && previous.net_count>=0 ? async()=>{
        try {
          const active=state.session;
          if (!active || active.id!==result.id || active.correction!==result.correction || active.net_count-delta<0)
            throw Error('Count changed. Check it before correcting.');
          await change('/api/session/reconcile',{occupancy:active.net_count-delta},result.id,
            s=>s.session.correction===result.correction && s.session.net_count===active.net_count);
          toast('Correction undone');
        } catch(err) {toast(err.message);}
      }:null);
    }
  } catch(err) {setMessage('action-error',err.message);}
  finally {$('confirm').disabled=false;}
};
setupCamera(()=>state,async draft=>{
  const before=JSON.stringify(state.calibration);
  await change('/api/calibration',draft,state.session?.id,
    s=>JSON.stringify(s.calibration)===before);
  toast('Boundary saved');
});
