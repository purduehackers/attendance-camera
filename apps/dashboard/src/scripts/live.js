const $ = id => document.getElementById(id);
const canvas = $('video'), ctx = canvas.getContext('2d', {alpha: false});
const monitor = $('monitor');
let ws, reconnect, pending, decoding = false, current, meta, generation = 0;
let lastFrame = 0, started = 0, rendered = 0, fallback, lastPacket = 0;
let previousStatus;
const enabled = key => $(key).getAttribute('aria-pressed') === 'true';
const focused = !!$('session');
const signIn = () => location.replace(focused ? '/login?next=live' : '/login');
let crossing;
let overlayHeight = 540;

function sizePreview(target, image) {
  if (target.width === image.width && target.height === image.height) return;
  target.width = image.width;
  target.height = image.height;
  target.parentElement.style.aspectRatio = image.width + ' / ' + image.height;
}

export function drawSample() {
  const sample = $('sample'), pen = sample.getContext('2d');
  pen.clearRect(0, 0, sample.width, sample.height);
  if (current && meta) {
    sizePreview(sample, current);
    pen.drawImage(current, 0, 0, sample.width, sample.height);
  }
}

function label(text, x, y, color) {
  ctx.font = 'bold 15px monospace';
  const width = Math.ceil(ctx.measureText(text).width) + 14;
  x = Math.min(960 - width, Math.max(0, x));
  y = Math.min(overlayHeight - 24, Math.max(0, y));
  ctx.fillStyle = '#101011eb';
  ctx.fillRect(x, y, width, 24);
  ctx.fillStyle = color;
  ctx.fillText(text, x + 7, y + 17);
}

function paint() {
  if (!current) return;
  ctx.resetTransform();
  ctx.drawImage(current, 0, 0, canvas.width, canvas.height);
  if (!meta) return;
  // Keep overlay sizes in one coordinate system at any backing resolution.
  ctx.scale(canvas.width / 960, canvas.width / 960);
  const c = meta.calibration;
  const routing = c.inside === 'positive';
  const horizontal = c.axis === 'y';
  if (enabled('line')) {
    const x = c.x_min * 960, y = c.y_min * overlayHeight;
    const w = (c.x_max - c.x_min) * 960, h = (c.y_max - c.y_min) * overlayHeight;
    const yellow = '#fcd202';
    ctx.save();
    ctx.shadowColor = '#000b'; ctx.shadowBlur = 3;
    for (const offset of enabled('buffer') ? [-c.deadband, c.deadband, 0] : [0]) {
      const pos = c.position + offset;
      const a = horizontal ? x : x + pos * w, b = horizontal ? y + pos * h : y;
      ctx.strokeStyle = yellow;
      ctx.lineWidth = offset ? 1.5 : 3;
      ctx.setLineDash(offset ? [8, 9] : []);
      ctx.beginPath(); ctx.moveTo(a, b); ctx.lineTo(horizontal ? x + w : a, horizontal ? b : y + h); ctx.stroke();
    }
    ctx.restore();
    if (meta.calibrated) {
      if (horizontal) {
        const line = y + c.position * h;
        label(routing ? '↑ OUT' : '↑ IN', x - 70, line - 28, yellow);
        label(routing ? '↓ IN' : '↓ OUT', x - 70, line + 4, yellow);
      } else {
        const line = x + c.position * w;
        label(routing ? '← OUT' : '← IN', line - 70, y + 4, yellow);
        label(routing ? 'IN →' : 'OUT →', line + 4, y + 4, yellow);
      }
    }
  }
  if (enabled('boxes')) {
    for (const [x1,y1,x2,y2,score,kind] of meta.boxes) {
      const x = x1 * 960, y = y1 * overlayHeight, w = (x2 - x1) * 960, h = (y2 - y1) * overlayHeight;
      ctx.strokeStyle = '#071d13a8'; ctx.lineWidth = 6; ctx.strokeRect(x,y,w,h);
      ctx.strokeStyle = '#78f7ad'; ctx.lineWidth = 3; ctx.strokeRect(x,y,w,h);
      ctx.fillStyle = '#78f7ad'; ctx.beginPath(); ctx.arc(x+w/2,y+h/2,4,0,Math.PI*2); ctx.fill();
      if (enabled('scores')) label(kind.toUpperCase() + ' ' + Math.round(score * 100) + '%', x, y > 26 ? y - 24 : y + 3, '#78f7ad');
    }
  }
}

function display(image, info) {
  current?.close();
  current = image; meta = info;
  sizePreview(canvas, image);
  overlayHeight = 960 * image.height / image.width;
  lastFrame = performance.now();
  $('waiting').hidden = true;
  $('signal').toggleAttribute('data-live', !!info);
  $('source').textContent = info ? 'Live' : 'Snapshots';
  $('event').hidden = !info?.calibrated || !info?.crossing;
  // The worker repeats its last crossing for two seconds. Only show an edge
  // in idle preview. Session counts always come from the authoritative API.
  const key = info?.calibrated && info.crossing?.join(',');
  if (key && key !== crossing) {
    monitor.dispatchEvent(new CustomEvent('preview-crossing', {detail: info.crossing}));
  }
  crossing = key;
  if (!$('event').hidden) {
    const [incoming, outgoing] = info.crossing;
    $('event').textContent = [incoming && (incoming + ' in'), outgoing && (outgoing + ' out')].filter(Boolean).join(' · ');
  }
  if (info) {
    const n = info.boxes.length;
    $('heads').textContent = n + (n === 1 ? ' head' : ' heads');
    const c = info.calibration;
    const direction = c.axis === 'y' ? ['down', 'up'] : ['right', 'left'];
    if (c.inside === 'negative') direction.reverse();
    $('direction').textContent = info.calibrated
      ? 'Entering moves ' + direction[0] + ' · Exiting moves ' + direction[1]
      : 'Boundary pending calibration';
    if (!started) started = lastFrame;
    if (lastFrame - started >= 1500) {
      $('rate').textContent = 'View ' + Math.round(rendered * 1000 / (lastFrame - started)) + ' fps';
      rendered = 0; started = lastFrame;
    }
    rendered++;
  } else {
    $('direction').textContent = 'Showing snapshots while the live stream reconnects.';
    $('rate').textContent = 'View — fps'; $('heads').textContent = '— heads';
    started = rendered = 0;
  }
  $('inference').hidden = !Number.isFinite(info?.inference_ms);
  if (!$('inference').hidden) $('inference').textContent = Math.round(info.inference_ms) + ' ms inference';
  if ($('camera')?.open) drawSample();
  controls();
  paint();
}

function clear(message) {
  generation++; pending = null; current?.close(); current = meta = null;
  ctx.resetTransform(); ctx.clearRect(0, 0, canvas.width, canvas.height);
  lastFrame = started = rendered = 0;
  $('signal').removeAttribute('data-live');
  $('source').textContent = 'Offline';
  $('waiting').textContent = message; $('waiting').hidden = false;
  $('heads').textContent = '— heads'; $('rate').textContent = 'View — fps';
  $('event').hidden = true; $('direction').textContent = '';
  $('inference').hidden = true;
  if ($('sample')) drawSample();
  controls();
}

// Bound memory on slow decoders: only the latest waiting packet is useful.
async function decode() {
  if (decoding) return;
  decoding = true;
  try {
    while (pending) {
      const packet = pending, epoch = generation; pending = null;
      const bytes = new Uint8Array(packet), end = bytes.indexOf(10);
      if (end < 0 || end >= 16384) continue;
      const info = JSON.parse(new TextDecoder().decode(bytes.subarray(0,end)));
      const image = await createImageBitmap(new Blob([bytes.subarray(end+1)], {type:'image/jpeg'}));
      if (epoch !== generation || document.hidden) image.close();
      else display(image, info);
    }
  } catch { ws?.close(); }
  finally { decoding = false; }
}

function connect() {
  if (document.hidden || ws) return;
  const url = new URL('/api/live', location.href);
  url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
  const socket = ws = new WebSocket(url);
  socket.binaryType = 'arraybuffer';
  socket.onmessage = ({data}) => {
    if (socket !== ws || document.hidden) return;
    if (data === 'expired') { clear('Sign in again to continue.'); signIn(); return; }
    if (!(data instanceof ArrayBuffer)) return;
    lastPacket = performance.now();
    fallback?.abort();
    pending = data;
    void decode();
  };
  socket.onclose = () => {
    if (socket !== ws) return;
    ws = null;
    if (!document.hidden) reconnect = setTimeout(connect, current ? 250 : 1800);
  };
}

async function checkFeed() {
  if (document.hidden) return;
  const now = performance.now();
  if (lastFrame && now - lastFrame > 2500) clear('Waiting for a fresh camera frame…');
  if (fallback || now - lastPacket < 2200) return;
  const controller = fallback = new AbortController();
  const timer = setTimeout(() => controller.abort(), 4000);
  try {
    const response = await fetch('/api/preview.jpg', {cache:'no-store', signal:controller.signal});
    if (response.status === 401) return signIn();
    if (!response.ok) throw new Error();
    const image = await createImageBitmap(await response.blob());
    if (document.hidden || controller.signal.aborted) image.close();
    else display(image, null);
  } catch {
    if (!controller.signal.aborted && !document.hidden) clear('Camera unavailable. Reconnecting…');
  } finally { clearTimeout(timer); fallback = null; }
}

export function showPipeline(data) {
  const {fresh, captured_frames: captured, processed_frames: processed} = data;
  const now = performance.now(), prev = previousStatus;
  if (fresh && prev && captured >= prev.captured && processed >= prev.processed) {
    if (now - prev.now < 3000) return;
    const rate = delta => Math.round(delta * 1000 / (now - prev.now));
    $('pipeline').textContent = 'Input ' + rate(captured - prev.captured) + ' · Model ' + rate(processed - prev.processed) + ' fps';
    $('pipeline').hidden = false;
  } else {
    $('pipeline').hidden = true;
  }
  previousStatus = fresh ? {now, captured, processed} : null;
}

async function status() {
  if (document.hidden) return;
  try {
    const res = await fetch('/api/status', {cache:'no-store', signal:AbortSignal.timeout(6000)});
    if (res.status === 401) return signIn();
    if (!res.ok) throw new Error();
    const data = await res.json(), {session} = data;
    showPipeline(data);
    $('session').textContent = session
      ? session.incoming + ' in · ' + session.outgoing + ' out' + (session.needs_reconciliation ? ' · Check occupancy' : '')
      : 'No active session';
  } catch {
    previousStatus = null; $('pipeline').hidden = true;
    $('session').textContent = 'Session unavailable';
  }
}

function controls() {
  $('boxes').disabled = $('line').disabled = !meta;
  $('scores').disabled = !meta || !enabled('boxes');
  $('buffer').disabled = !meta || !enabled('line');
}
for (const key of ['boxes','line','scores','buffer']) {
  $(key).onclick = () => { $(key).setAttribute('aria-pressed', String(!enabled(key))); controls(); paint(); };
}
controls();
function expanded() {
  const active = document.fullscreenElement || monitor.classList.contains('expanded');
  $('expand').title = active ? 'Exit fullscreen' : 'Enter fullscreen';
  $('expand').setAttribute('aria-label', $('expand').title);
}
$('expand').onclick = async () => {
  if (document.fullscreenElement) return document.exitFullscreen();
  if (document.fullscreenEnabled && !monitor.classList.contains('expanded')) {
    try { await monitor.requestFullscreen(); return; } catch { /* Use the viewport. */ }
  }
  monitor.classList.toggle('expanded');
  expanded();
};
document.addEventListener('fullscreenchange', expanded);
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { monitor.classList.remove('expanded'); expanded(); }
});
function stop() {
  clearTimeout(reconnect); fallback?.abort(); ws?.close(); ws = null;
  previousStatus = null; $('pipeline').hidden = true;
  clear('Connecting to camera…');
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden) stop(); else { connect(); if (focused) void status(); }
});
window.addEventListener('pagehide', stop);
window.addEventListener('pageshow', connect);
setInterval(checkFeed, 1000);
if (focused) { setInterval(status, 5000); void status(); }
connect();
