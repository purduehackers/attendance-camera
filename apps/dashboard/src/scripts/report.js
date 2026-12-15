// The worker emits numeric, sparse minute buckets. Gaps between rows have
// no recorded change. A row is a summary and cannot resolve individual events.
const fmt = options => new Intl.DateTimeFormat('en-US', {
  timeZone: 'America/Indiana/Indianapolis', ...options,
});
const date = fmt({ month: 'short', day: 'numeric' });
const clock = fmt({ hour: 'numeric', minute: '2-digit' });
const seconds = fmt({ hour: 'numeric', minute: '2-digit', second: '2-digit' });
export const day = t => date.format(t * 1000);
export const stamp = (t, precise = false) => (precise ? seconds : clock).format(t * 1000);

export function minutes(text, id) {
  const [header, ...lines] = text.trim().split(/\r?\n/);
  if (header !== 'session_id,minute,incoming,outgoing,correction,occupancy') throw Error('Unrecognized report.');
  return lines.map(line => {
    const [key, ...fields] = line.split(',');
    const values = fields.map(Number);
    if (key !== id || fields.length !== 5 || fields.includes('') || !values.every(Number.isSafeInteger))
      throw Error('Invalid count totals.');
    const [time, incoming, outgoing, correction, occupancy] = values;
    return {time, incoming, outgoing, correction, occupancy};
  });
}

export function peak(session, rows) {
  return rows.reduce((max, row) => Math.max(max, row.occupancy), Math.max(session.baseline, session.occupancy));
}

export function changes(previous, next, time, precise = true) {
  const diff = key => next[key] - (previous?.[key] ?? 0);
  const results = [];
  for (const [key, type, label] of [['incoming','in','Entered'], ['outgoing','out','Exited'], ['correction','adjust','Correction']]) {
    const n = diff(key);
    if (!n || (n < 0 && type !== 'adjust')) continue;
    const suffix = type === 'adjust' ? ' ' + (n > 0 ? '+' : '') + n : n > 1 ? ' × ' + n : '';
    results.push({ type, label: label + suffix, time, precise });
  }
  return results;
}

export function series(s, rows, hours, now) {
  const end = Math.max(s.started_at + 1, s.ended_at ?? now);
  const start = hours ? Math.max(s.started_at, end - hours * 3600) : s.started_at;
  const data = [{time:start, value:s.baseline}];
  for (const r of rows) {
    // Each bucket holds the count at its last change, up to the minute end.
    const time = r.time + 60;
    if (time <= start) data[0].value = r.occupancy;
    else if (time < end) data.push({time, value:r.occupancy, correction:r.correction});
  }
  data.push({time:end, value:s.occupancy, correction:rows.at(-1)?.time + 60 >= end ? rows.at(-1).correction : 0});
  return data;
}

export function drawChart(container, session, rows, hours = 0) {
  const width = container.clientWidth;
  if (!width) return;
  const data = series(session, rows, hours, Date.now() / 1000);
  const start = data[0].time, end = data.at(-1).time;
  const max = data.reduce((m,p) => Math.max(m,p.value), 4);
  const unit = 10 ** Math.floor(Math.log10(max / 4));
  const step = [1,2,2.5,5,10].map(v => v * unit).find(v => Number.isInteger(v) && v * 4 >= max);
  const left = 16 + String(step * 4).length * 7, right = width - 12, bottom = 153;
  const x = t => left + (right - left) * (t - start) / (end - start);
  const y = n => bottom - 137 * n / (step * 4);
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox', `0 0 ${width} 185`);
  svg.setAttribute('role','img');
  svg.setAttribute('aria-label', `Estimated occupancy from ${stamp(start)} to ${stamp(end)}, starting at ${data[0].value} and ending at ${data.at(-1).value} people.`);
  svg.setAttribute('tabindex','0');
  function add(name, attrs, text) {
    const el = document.createElementNS(svg.namespaceURI,name);
    for (const [key,value] of Object.entries(attrs)) el.setAttribute(key,value);
    if (text) el.textContent = text;
    svg.append(el);
    return el;
  }
  const label = {fill:'var(--dim)', 'font-size':11};
  for (let i=0; i<=4; i++) {
    const yPos = y(i*step);
    add('line',{x1:left,x2:right,y1:yPos,y2:yPos,stroke:'var(--line)','stroke-dasharray':i?'3 4':'0'});
    add('text',{...label,x:left-10,y:yPos+4,'text-anchor':'end'},String(i*step));
  }
  const slots = Math.min(7,Math.max(1,Math.floor((right-left)/94)), Math.max(1,Math.floor((end-start)/60)));
  for(let i=0;i<=slots;i++) {
    const t = start + (end-start)*i/slots;
    add('text',{...label,x:x(t),y:178,'text-anchor':!i?'start':i===slots?'end':'middle'},stamp(t,end-start<60));
  }
  const line = data.map((p,i) => `${i?'H':'M'}${x(p.time)}${i?'V':' '}${y(p.value)}`).join(' ');
  add('path',{d:line+' V153 H'+left+' Z',fill:'var(--accent)',opacity:'.055'});
  add('path',{d:line,fill:'none',stroke:'var(--accent)','stroke-width':2,'stroke-linejoin':'round'});
  for (const p of data.filter(r => r.correction)) {
    add('circle',{cx:x(p.time),cy:y(p.value),r:4,stroke:'var(--panel)',fill:'var(--orange)'});
  }
  add('circle',{cx:right,cy:y(data.at(-1).value),r:4,stroke:'var(--panel)',fill:'var(--accent)'});
  const guide = add('line',{y1:10,y2:bottom,visibility:'hidden',stroke:'var(--dim)','stroke-dasharray':'3 2'});
  const tip = document.createElement('div');
  tip.className='tip'; tip.hidden=true;
  let index = data.length-1;
  function inspect(i) {
    index = i;
    const p = data[i], pos = x(p.time);
    guide.setAttribute('x1',pos); guide.setAttribute('x2',pos); guide.setAttribute('visibility','visible');
    tip.hidden=false;
    tip.textContent=stamp(p.time)+' · '+p.value+(p.correction?' · correction '+(p.correction>0?'+':'')+p.correction:'');
    tip.style.left = Math.min(width-tip.offsetWidth,Math.max(0,pos-tip.offsetWidth/2))+'px';
  }
  svg.onpointermove = e => {
    const pos = e.clientX-svg.getBoundingClientRect().left;
    inspect(Math.max(0,data.findLastIndex(p => x(p.time)<=pos+2)));
  };
  svg.onfocus = () => inspect(index);
  svg.onkeydown = e => {
    if (!['ArrowLeft','ArrowRight'].includes(e.key)) return;
    e.preventDefault();
    inspect(Math.max(0,Math.min(data.length-1,index+(e.key==='ArrowLeft'?-1:1))));
  };
  svg.onblur = svg.onpointerleave = () => {tip.hidden=true;guide.setAttribute('visibility','hidden');};
  container.replaceChildren(svg,tip);
}
