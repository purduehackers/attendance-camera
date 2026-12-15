import {expect, test} from 'bun:test';
import {readFileSync} from 'node:fs';
import {createContext, runInContext} from 'node:vm';
import {changes, minutes, peak, series} from '../src/scripts/report.js';

const header = 'session_id,minute,incoming,outgoing,correction,occupancy\r\n';

test('CSV is scoped to the requested session and includes corrections', () => {
  const csv = header + 'abc,120,8,2,-1,6\r\n';
  expect(minutes(csv,'abc')).toEqual([{time:120,incoming:8,outgoing:2,correction:-1,occupancy:6}]);
  expect(minutes(header,'abc')).toEqual([]);
  expect(()=>minutes(csv,'def')).toThrow();
  expect(()=>minutes(header+'abc,120,8,2,-1,NaN','abc')).toThrow();
  expect(()=>minutes('<html>Login</html>','abc')).toThrow();
});

test('sparse minutes carry the last estimate into a clipped range and preserve live totals', () => {
  const s = {started_at:65,baseline:3,occupancy:7};
  const rows = minutes(header+'abc,120,8,2,-1,8\nabc,780,0,2,0,6\n','abc');
  expect(peak(s,rows)).toBe(8);
  expect(series(s,rows,1,4200)).toEqual([
    {time:600,value:8},{time:840,value:6,correction:0},{time:4200,value:7,correction:0}
  ]);
  expect(series({...s,ended_at:900},rows,0,4200).at(-1).time).toBe(900);
  expect(peak({...s,baseline:14},rows)).toBe(14);
  expect(peak({...s,occupancy:12},[])).toBe(12);
});

test('new sessions and corrections have honest time and count labels', () => {
  const s = {started_at:65,baseline:1,occupancy:1};
  expect(series(s,[],0,65).length).toBe(2);
  const a = {incoming:1,outgoing:4,correction:3};
  expect(changes(a,a,720)).toEqual([]);
  const events = changes(a,{incoming:3,outgoing:5,correction:1},720,false);
  expect(events.map(e=>e.label)).toEqual(['Entered × 2','Exited','Correction -2']);
  expect(events.every(e=>e.time===720 && !e.precise)).toBe(true);
});

// Simulate the monitor in isolation. No real connection, camera or user session.
function monitor() {
  const elements = new Map(), listeners = {}, rendered = [], events = [];
  const get = id => {
    if (id==='session' || id==='sample' || id==='camera') return null;
    if (!elements.has(id)) elements.set(id,{
      hidden:false, parentElement:{style:{}},
      getContext:()=>({resetTransform(){},clearRect(){},drawImage(image){rendered.push(image);},scale(){}}),
      getAttribute:()=> 'false',setAttribute(){},toggleAttribute(){},removeAttribute(){},
      dispatchEvent(e){events.push(e.detail);},
    });
    return elements.get(id);
  };
  const env = createContext({
    document:{hidden:false,getElementById:get,addEventListener:(name,callback)=>{listeners[name]=callback;}},
    location:{href:'https://example.org/',replace:path=>{env.redirect=path;}},
    window:{addEventListener(){}}, CustomEvent:class {constructor(_,data){this.detail=data.detail;}},
    AbortController,URL,TextDecoder,Blob,performance:{now:()=>5000},
    setTimeout(){},clearTimeout(){},setInterval(){},
    WebSocket:class {constructor(){env.socket=this;}close(){}},
    fetch:async()=>new Response('image',{status:200}),createImageBitmap:async()=>({close(){}}),
  });
  const source = readFileSync(new URL('../src/scripts/live.js',import.meta.url),'utf8');
  runInContext(source.replaceAll('export function','function'),env);
  return {env,get,listeners,rendered,events};
}

test('the viewer connects automatically, clears stale frames, and recovers', async () => {
  const {env,get,rendered}=monitor();
  expect(env.socket).toBeDefined();
  await env.checkFeed();
  expect(rendered).toHaveLength(1);
  expect(get('source').textContent).toBe('Snapshots');
  env.fetch=async()=>new Response(null,{status:503});
  await env.checkFeed();
  expect(get('waiting').hidden).toBe(false);
  env.fetch=async()=>new Response('image');
  await env.checkFeed();
  expect(get('waiting').hidden).toBe(true);
});

test('hiding the page during snapshot decode discards the pending frame', async () => {
  const {env,listeners,rendered}=monitor();
  let closed=false;
  env.createImageBitmap=async()=>{
    env.document.hidden=true;
    listeners.visibilitychange();
    return {close(){closed=true;}};
  };
  await env.checkFeed();
  expect(closed).toBe(true);
  expect(rendered).toHaveLength(0);
});

test('expired preview credentials return to sign-in',async()=>{
  const {env}=monitor();
  env.fetch=async()=>new Response(null,{status:401});
  await env.checkFeed();
  expect(env.redirect).toBe('/login');
});

test('a crossing indicator held over multiple frames produces only one preview event',()=>{
  const {env,events}=monitor();
  const info={boxes:[],calibrated:true,calibration:{axis:'y'},crossing:[1,0]};
  for (const crossing of [[1,0],[1,0],null,[0,1]]) env.display({close(){}},{...info,crossing});
  expect(events).toEqual([[1,0],[0,1]]);
});

test('VGA and HD frames keep their aspect ratio in both viewers', () => {
  const {env,get}=monitor();
  const video=get('video'), sample=get('test-sample');
  env.document.getElementById=id => id === 'sample' ? sample : get(id);
  const info={boxes:[],calibrated:true,calibration:{axis:'y'}};
  for (const [width,height] of [[640,480],[1280,720]]) {
    env.display({width,height,close(){}},info);
    env.drawSample();
    for (const target of [video,sample]) {
      expect([target.width,target.height]).toEqual([width,height]);
      expect(target.parentElement.style.aspectRatio).toBe(width+' / '+height);
    }
  }
});
