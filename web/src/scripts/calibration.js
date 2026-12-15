import {drawSample} from './live.js';

const $ = key => document.getElementById(key);
const fields = ['position','deadband','x_min','x_max','y_min','y_max'];
const bound = (n,min,max) => Math.max(min, Math.min(max,n));
const pct = x => Math.round(x*10000)/100;

export function setupCamera(getState, save) {
  let original, draft, drag, sessionId;
  const panel = $('camera'), region = $('region'), editor = $('editor');
  const inputs = $('calibration-fields');
  function render() {
    const c = draft, vertical = c.axis === 'x';
    Object.assign(region.style,{
      left:pct(c.x_min)+'%', top:pct(c.y_min)+'%',
      width:pct(c.x_max-c.x_min)+'%', height:pct(c.y_max-c.y_min)+'%',
    });
    region.classList.toggle('vertical', vertical);
    region.style.setProperty('--pos',pct(c.position)+'%');
    region.style.setProperty('--gap',pct(c.deadband)+'%');
    const plus = c.inside === 'positive';
    $('enter-arrow').textContent = (vertical ? (plus?'→':'←') : (plus?'↓':'↑'))+' In';
    $('reverse').querySelector('span').textContent = (vertical ? (plus?'Right':'Left') : (plus?'Down':'Up'))+' enters · Flip';
  }
  function sync() {
    for (const key of fields) $(key).value = pct(draft[key]);
    $('axis').value = draft.axis;
    render();
  }
  function reset() {
    draft = {...original};
    $('calibration-error').hidden = true;
    sync();
  }
  function open() {
    const state=getState();
    original = state?.calibration;
    sessionId = state?.session?.id;
    if (!original) return;
    reset();
    $('calibration-warning').hidden = !state.session;
    panel.showModal();
    drawSample();
  }
  $('settings').onclick = $('calibrate').onclick = open;
  $('reset').onclick = reset;
  $('reverse').onclick = () => {
    draft.inside = draft.inside === 'positive' ? 'negative' : 'positive';
    render();
  };
  $('axis').onchange = () => {draft.axis=$('axis').value; render();};
  for (const key of fields) {
    $(key).oninput = () => {
      if (!$(key).validity.valid) return;
      draft[key] = $(key).valueAsNumber/100;
      render();
    };
    $(key).oninvalid = () => {inputs.querySelector('details').open=true;};
  }
  editor.onpointerdown = e => {
    if (!e.target.dataset.handle) return;
    e.preventDefault();
    drag = e.target.dataset.handle;
    editor.setPointerCapture(e.pointerId);
  };
  editor.onlostpointercapture = () => {drag=null;};
  editor.onpointermove = e => {
    if (!drag || !editor.hasPointerCapture(e.pointerId)) return;
    const rect = editor.getBoundingClientRect(), c=draft;
    const x=(e.clientX-rect.left)/rect.width, y=(e.clientY-rect.top)/rect.height;
    if (drag === 'line') {
      const pos = c.axis==='x' ? (x-c.x_min)/(c.x_max-c.x_min) : (y-c.y_min)/(c.y_max-c.y_min);
      const edge = Math.max(.1,c.deadband+.01);
      c.position = bound(pos,edge,1-edge);
    } else {
      if (drag.endsWith('w')) c.x_min=bound(x,0,c.x_max-.11);
      else c.x_max=bound(x,c.x_min+.11,1);
      if (drag.startsWith('n')) c.y_min=bound(y,0,c.y_max-.11);
      else c.y_max=bound(y,c.y_min+.11,1);
    }
    sync();
  };
  $('calibration-form').onsubmit = async e => {
    e.preventDefault();
    const state=getState(), c=draft;
    const show = message => {
      $('calibration-error').textContent=message;
      $('calibration-error').hidden=false;
    };
    if (sessionId!==state?.session?.id || JSON.stringify(state?.calibration)!==JSON.stringify(original)) return show('Session or boundary changed. Close and reopen settings to refresh it.');
    if (c.x_max-c.x_min<.1 || c.y_max-c.y_min<.1) return show('The region must cover at least 10% of each dimension.');
    if (c.deadband>=Math.min(c.position,1-c.position)) return show('Leave space on both sides of the buffer.');
    $('save').disabled = inputs.disabled = true;
    try { await save(c); panel.close(); }
    catch (err) {show(err.message);}
    finally { $('save').disabled = inputs.disabled = false; }
  };
}
