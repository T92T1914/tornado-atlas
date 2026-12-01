import {before, after} from 'node:test';
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {createReadStream} from 'node:fs';
import {stat} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {chromium,webkit,firefox} from 'playwright';
import {RESIZE_LOOP_MARK,recordResizeObservers} from './resize-observer-record.mjs';

// Serve the checked-in exhibit in an owned loopback server. No user profile,
// display capture, clipboard, audible playback or external tile service is used.
const root=fileURLToPath(new URL('../../web/',import.meta.url));
const mime={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript',
  '.mp4':'video/mp4','.webm':'video/webm','.css':'text/css','.json':'application/json','.gz':'application/gzip',
  '.jpg':'image/jpeg','.webp':'image/webp','.png':'image/png','.gif':'image/gif','.svg':'image/svg+xml'};
let browser,server;
export let base;
before(async()=>{
  server=createServer(async(req,res)=>{
    const pathname=new URL(req.url,'http://localhost').pathname.replace(/^\/tornado-atlas(?=\/)/,'');
    const file=path.resolve(root,'.'+decodeURIComponent(pathname==='/'?'/index.html':pathname));
    if(!file.startsWith(root.endsWith(path.sep)?root:root+path.sep)){res.writeHead(403).end();return;}
    try{const info=await stat(file);if(!info.isFile())throw Error('Not a file');
      const type=mime[path.extname(file)]||'application/octet-stream';
      const media=/^video\//.test(type),headers={'Content-Type':type,'Content-Length':info.size,...(media?{'Accept-Ranges':'bytes'}:{})};
      if(media&&req.headers.range){
        const match=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
        const start=match?Number(match[1]):NaN,end=match&&match[2]?Math.min(Number(match[2]),info.size-1):info.size-1;
        if(!Number.isSafeInteger(start)||start<0||start>end||start>=info.size){res.writeHead(416,{'Content-Range':'bytes */'+info.size}).end();return;}
        res.writeHead(206,{...headers,'Content-Length':end-start+1,'Content-Range':'bytes '+start+'-'+end+'/'+info.size});
        createReadStream(file,{start,end}).pipe(res);return;
      }
      res.writeHead(200,headers);createReadStream(file).pipe(res);
    }catch{res.writeHead(404).end('Not found');}
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  base=`http://127.0.0.1:${server.address().port}`;
  const engine=process.env.ATLAS_BROWSER_ENGINE || 'chromium';
  assert.ok(['chromium','webkit','firefox'].includes(engine),'Known isolated browser engine required');
  browser=await ({chromium,webkit,firefox}[engine]).launch({headless:true,
    ...(engine!=='chromium'?{}:{chromiumSandbox:true,
    ...(process.env.ATLAS_BROWSER_EXECUTABLE?{executablePath:process.env.ATLAS_BROWSER_EXECUTABLE}:
      process.env.ATLAS_BROWSER_CHANNEL?{channel:process.env.ATLAS_BROWSER_CHANNEL}:{}),
    args:['--mute-audio','--disable-gpu']}),});
  console.log(`Isolated browser: ${browser.version()}`);
});
after(async()=>{await browser?.close();if(server){server.closeAllConnections();await new Promise(r=>server.close(r));}});

const singleCheckWaits=new WeakMap();
export async function fixture(t,options={}){
  const supportedOptions={...options};
  // Firefox supports narrow viewports and touch input, but not Playwright's
  // mobile viewport mode. Keep that acceptance distinction explicit.
  if(browser.browserType().name()==='firefox') delete supportedOptions.isMobile;
  const context=await browser.newContext({viewport:{width:1280,height:800},acceptDownloads:false,permissions:[],...supportedOptions});
  t.after(()=>context.close());
  // Every document this context opens with scripts notes what its ResizeObserver deliveries hold.
  // A loop error then writes two console lines, the record at the error and the deliveries that
  // follow it, in any engine and on any page of the context. Chrome reports such a loop to the
  // window only, so the record is also what makes the loop fail here. See resize-observer-record.mjs.
  const loops=[];
  if(options.javaScriptEnabled!==false){
    await context.addInitScript(recordResizeObservers,RESIZE_LOOP_MARK);
    context.on('console',message=>{const text=message.text();
      if(text.startsWith(RESIZE_LOOP_MARK))loops.push('ResizeObserver loop record: '+text.slice(RESIZE_LOOP_MARK.length));});
  }
  // Keep ordinary checks deterministic and prevent external protocol navigation.
  await context.route('**/*',route=>{
    const url=route.request().url();
    // WebKit also intercepts a checked image's owned Blob URL. It carries
    // already-read loopback bytes and does not request an external provider.
    if(url.startsWith('blob:'+base+'/')) {
      t.diagnostic('Owned loopback Blob request admitted.');
      return route.continue();
    }
    return url.startsWith(base+'/')?route.continue():route.abort();
  });
  const page=await context.newPage(),errors=[];page.on('pageerror',error=>errors.push(error.message));
  t.after(()=>{for(const loop of loops)t.diagnostic(loop);assert.deepEqual([...errors,...loops],[],'Uncaught page errors');});
  page.setDefaultTimeout(10000);
  // Without scripts page.waitForFunction checks once and never again (see settle
  // below), so a wait whose condition turns true after that check always times out.
  // The page refuses it at the call. A test that shows that single check on
  // purpose names singleCheckWait instead. Only the page returned here is guarded.
  // Frame waits and any later page in the same context still need the same care.
  if(options.javaScriptEnabled===false){
    singleCheckWaits.set(page,page.waitForFunction.bind(page));
    page.waitForFunction=()=>{throw new Error('page.waitForFunction checks only once on a page without scripts. Wait with settle from harness.mjs.');};
  }
  return page;
}
// The original page.waitForFunction of a page opened without scripts, for a
// control that reports how often it checks. Every other wait there uses settle.
export function singleCheckWait(page,...args){
  const wait=singleCheckWaits.get(page);
  assert.ok(wait,'singleCheckWait is only for a page opened without scripts');
  return wait(...args);
}
function observeOpenResources(page,critical=new Set(['/atlas.js','/catalogue/index.json.gz','/catalogue/index.json','/catalogue/media.json'])){
  const started=Date.now(),rows=[],states=new WeakMap(),counts={requested:0,responded:0,finished:0,failed:0,pending:0,omitted:0,outside_scope:0};
  let frozen=false,ordinary=0;
  const bounded=value=>String(value??'').slice(0,256);
  const elapsed=()=>Date.now()-started;
  const request=req=>{
    if(frozen||states.has(req))return;
    const url=new URL(req.url());
    if(url.origin!==new URL(base).origin){counts.outside_scope++;return;}
    const state={responded:false,terminal:false,row:null};states.set(req,state);counts.requested++;counts.pending++;
    const isCritical=critical.has(url.pathname);
    if(rows.length>=64||!isCritical&&ordinary>=48){counts.omitted++;return;}
    state.row={path:bounded(url.pathname),type:bounded(req.resourceType()),critical:isCritical,started_ms:elapsed(),state:'requested',status:null};
    rows.push(state.row);if(!isCritical)ordinary++;
  };
  const response=res=>{
    if(frozen)return;const state=states.get(res.request());if(!state)return;
    if(!state.responded){state.responded=true;counts.responded++;}
    if(state.row){state.row.status=res.status();state.row.response_ms=elapsed();if(!state.terminal)state.row.state='responded';}
  };
  const terminal=(req,failed)=>{
    if(frozen)return;const state=states.get(req);if(!state||state.terminal)return;
    state.terminal=true;counts.pending--;counts[failed?'failed':'finished']++;
    if(state.row){state.row.state=failed?'failed':'finished';state.row.terminal_ms=elapsed();if(failed)state.row.failure=bounded(req.failure()?.errorText);}
  };
  const finished=req=>terminal(req,false),failed=req=>terminal(req,true);
  page.on('request',request);page.on('response',response);page.on('requestfinished',finished);page.on('requestfailed',failed);
  const stop=()=>{page.off('request',request);page.off('response',response);page.off('requestfinished',finished);page.off('requestfailed',failed);};
  return {stop,freeze:()=>{frozen=true;return {elapsed_ms:elapsed(),counters:{...counts},resources:rows.map(row=>({...row})),limits:{resource_rows:64,ordinary_resource_rows:48,field_characters:256,max_json_bytes:16384,dom_snapshot_ms:500}};}};
}
function openRoute(value){
  try{const url=new URL(value),layer=url.searchParams.get('layer'),record=new URLSearchParams(url.hash.slice(1)).get('record');
    return {path:url.pathname.slice(0,256),layer:layer?.slice(0,256)??null,record:record?.slice(0,256)??null};
  }catch{return {path:'unavailable',layer:null,record:null};}
}
async function boundedOpenSnapshot(page,readState=null){
  let timer;
  try{return {status:'observed',state:await Promise.race([
    page.evaluate(readState??(()=>{
      const read=id=>{const node=document.getElementById(id);if(!node)return {present:false};const style=getComputedStyle(node);
        return {present:true,visible:!node.hidden&&style.display!=='none'&&style.visibility!=='hidden'&&node.getClientRects().length>0,text:node.textContent.slice(0,256)};};
      return {captured_at_ms:performance.now(),document_ready_state:document.readyState,body_ready:document.body?.dataset.ready??null,
        atlas_ready_mark:performance.getEntriesByName('atlas-ready').length>0,error:read('error'),record_error:read('record-error'),retry_catalogue:read('retry-catalogue'),coverage:read('coverage')};
    })),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('Owned DOM diagnostic exceeded 500 milliseconds')),500);})
  ])};}catch(error){
    const snapshot={status:'unavailable',error_name:error.name,error_message:String(error.message).slice(0,256),owned_context_cleanup:'not_needed'};
    if(error.message==='Owned DOM diagnostic exceeded 500 milliseconds'){
      let closeTimer;try{await Promise.race([page.context().close(),new Promise((_,reject)=>{closeTimer=setTimeout(()=>reject(new Error('Owned diagnostic context closure unconfirmed after 500 milliseconds')),500);})]);snapshot.owned_context_cleanup='closed';}
      catch(closeError){snapshot.owned_context_cleanup='unconfirmed';snapshot.cleanup_error=String(closeError.message).slice(0,256);}finally{clearTimeout(closeTimer);}
    }
    return snapshot;
  }finally{clearTimeout(timer);}
}
function printOpenDiagnostic(record,prefix='ATLAS_OPEN_FAILURE_DIAGNOSTIC'){
  let text=JSON.stringify(record);record.json_resource_rows_omitted=0;
  while(Buffer.byteLength(text,'utf8')>16384&&record.resources.length){
    const ordinary=record.resources.findIndex(row=>!row.critical);record.resources.splice(ordinary>=0?ordinary:record.resources.length-1,1);
    record.json_resource_rows_omitted++;text=JSON.stringify(record);
  }
  text=JSON.stringify(record);
  if(record.events)record.json_event_rows_omitted=0;
  while(Buffer.byteLength(text,'utf8')>16384&&record.events?.length){
    record.events.pop();record.json_event_rows_omitted++;text=JSON.stringify(record);
  }
  text=JSON.stringify(record);
  // All scalar and DOM text fields have fixed caps; resource rows are optional.
  if(Buffer.byteLength(text,'utf8')>16384)text=JSON.stringify({phase:record.phase,error_name:record.error_name,error_message:record.error_message,diagnostic:'Size bound exceeded; detailed snapshot omitted',counters:record.counters,limits:record.limits});
  console.error(prefix+' '+text);
}
function navigationRoute(value){
  try{const url=new URL(value);return {path:url.pathname.slice(0,256),
    query:Object.fromEntries(['event','t','appearance_view','appearance_photo','survey','surveyPhotos'].map(key=>[key,url.searchParams.get(key)?.slice(0,256)??null])),
    fragment:url.hash.slice(0,256)};
  }catch{return {path:'unavailable'};}
}
// Observe the original journey. Only a failure prints these bounded details.
// Inputs, history, clock state and the original assertion deadlines stay intact.
export async function withNavigationDiagnostics(page,phase,journey){
  const critical=new Set(['/app.js','/reconstruction.html','/reconstruction.js','/event-package-model.mjs',
    '/playback-model.mjs','/footage-view.mjs','/data.json','/events.json','/events/el-reno-2013.json',
    '/documentary-media.mjs','/assets/el-reno-2013/bohac-opening-source-relative.mp4','/assets/el-reno-2013/bohac-opening-source-relative.webm']);
  const observer=observeOpenResources(page,critical),events=[];
  let omitted=0,expectedRoute=null;
  const mark=(stage,destination=null)=>{phase=String(stage).slice(0,96);if(destination)expectedRoute=navigationRoute(new URL(destination,page.url()).href);};
  const retain=row=>{if(events.length>=16){events.splice(8,1);omitted++;}events.push(row);};
  const consoleListener=message=>{
    const text=message.text();if(!text.startsWith('ATLAS_NAVIGATION_OBSERVATION '))return;
    if(text.length>4096){omitted++;return;}
    try{
      const row=JSON.parse(text.slice('ATLAS_NAVIGATION_OBSERVATION '.length)),small=value=>value===null||typeof value==='string'&&value.length<=256;
      if(!row||!['pointerdown','click','atlas:replay-url-change','popstate','hashchange'].includes(row.type)
        ||typeof row.trusted!=='boolean'||typeof row.intended_target!=='boolean'
        ||!small(row.target_id)||!small(row.control_id)||!small(row.time)
        ||!small(row.target_tag)||!small(row.target_text)||!small(row.control_href)||!small(row.exhibit_ready)
        ||!Array.isArray(row.client)||row.client.length!==2||!row.client.every(value=>value===null||Number.isFinite(value))
        ||!Array.isArray(row.intended_rects)||row.intended_rects.length>4
        ||!row.intended_rects.every(rect=>Array.isArray(rect)&&rect.length===4&&rect.every(Number.isFinite))
        ||!row.route||!small(row.route.path)||!small(row.route.t)||!small(row.route.fragment)
        ||!Number.isFinite(row.document_time_origin)||!Number.isInteger(row.history_length)
        ||!([true,false,null].includes(row.dialog_open)))throw new Error('Unexpected passive observation shape');
      retain({type:row.type,trusted:row.trusted,target_id:row.target_id,control_id:row.control_id,intended_target:row.intended_target,
        target_tag:row.target_tag,target_text:row.target_text,control_href:row.control_href,client:row.client,
        intended_rects:row.intended_rects,exhibit_ready:row.exhibit_ready,
        route:{path:row.route.path,t:row.route.t,fragment:row.route.fragment},document_time_origin:row.document_time_origin,
        history_length:row.history_length,time:row.time,dialog_open:row.dialog_open});
    }catch{omitted++;}
  };
  const navigationListener=frame=>{if(frame===page.mainFrame())retain({type:'main_frame_commit',route:navigationRoute(frame.url())});};
  page.on('console',consoleListener);page.on('framenavigated',navigationListener);
  try{
    await page.addInitScript(()=>{
      const route=()=>({path:location.pathname.slice(0,256),t:new URL(location.href).searchParams.get('t')?.slice(0,256)??null,fragment:location.hash.slice(0,256)});
      const state=()=>({route:route(),document_time_origin:performance.timeOrigin,history_length:history.length,
        time:(document.getElementById('timeline')?.value??document.getElementById('replay-time')?.value)?.slice(0,256)??null,
        dialog_open:document.getElementById('photo-dialog')?.open??null});
      let count=0;
      const observe=event=>{
        if(count++>=16)return;
        const target=event.target instanceof Element?event.target:null,control=target?.closest('a,button,input');
        const intended=document.querySelector('#partial-condensation-reading a[href*="reconstruction.html"]');
        console.debug('ATLAS_NAVIGATION_OBSERVATION '+JSON.stringify({type:event.type,trusted:event.isTrusted,
          target_id:target?.id.slice(0,96)??null,control_id:control?.id.slice(0,96)??null,
          target_tag:target?.tagName.slice(0,32)??null,target_text:target?.textContent.slice(0,128)??null,
          control_href:control?.getAttribute('href')?.slice(0,256)??null,
          client:[Number.isFinite(event.clientX)?event.clientX:null,Number.isFinite(event.clientY)?event.clientY:null],
          intended_rects:intended?[...intended.getClientRects()].slice(0,4).map(rect=>[rect.x,rect.y,rect.width,rect.height]):[],
          exhibit_ready:document.body?.dataset.exhibitReady?.slice(0,256)??null,
          intended_target:Boolean(target?.closest('#next, #partial-condensation-reading a[href*="reconstruction.html"]')),
          ...state()}));
      };
      for(const type of ['pointerdown','click'])document.addEventListener(type,observe,{capture:true,passive:true});
      for(const type of ['atlas:replay-url-change','popstate','hashchange'])window.addEventListener(type,observe,{capture:true,passive:true});
    });
    return await journey(mark);
  }catch(error){
    const record={...observer.freeze(),phase,expected_route:expectedRoute,observed_route:navigationRoute(page.url()),events:[...events],events_omitted:omitted,
      error_name:error.name,error_message:String(error.message).slice(0,256),resource_snapshot_at_original_failure:true};
    Object.assign(record.limits,{event_rows:16,document_event_rows:16,observation_payload_characters:4096,intended_client_rects:4});
    observer.stop();page.off('console',consoleListener);page.off('framenavigated',navigationListener);
    try{
      record.dom=await boundedOpenSnapshot(page,()=>{
        const read=id=>{const node=document.getElementById(id);if(!node)return {present:false};const style=getComputedStyle(node),rect=node.getBoundingClientRect();
          return {present:true,hidden:node.hidden,visible:!node.hidden&&style.display!=='none'&&style.visibility!=='hidden'&&node.getClientRects().length>0,
            disabled:node.disabled??null,value:node.value?.slice(0,256)??null,open:node.open??null,text:node.textContent.slice(0,256),rect:[rect.x,rect.y,rect.width,rect.height]};};
        const clip=document.querySelector('[data-documentary-clip]'),clipRegion=clip?.closest('section');
        return {captured_at_ms:performance.now(),document_ready_state:document.readyState,document_time_origin:performance.timeOrigin,history_length:history.length,
          visibility_state:document.visibilityState,document_hidden:document.hidden,
          documentary_clip:clip?{current_source:clip.currentSrc?new URL(clip.currentSrc,location.href).pathname.slice(0,256):'',
            current_time:clip.currentTime,duration:Number.isFinite(clip.duration)?clip.duration:null,paused:clip.paused,ended:clip.ended,
            ready_state:clip.readyState,network_state:clip.networkState,video_width:clip.videoWidth,video_height:clip.videoHeight,
            error:clip.error?{code:clip.error.code,message:String(clip.error.message).slice(0,256)}:null,
            action:clipRegion?.querySelector('[data-clip-action]')?.textContent.slice(0,256)??null,
            status:clipRegion?.querySelector('[data-clip-status]')?.textContent.slice(0,256)??null,
            sources:[...clip.querySelectorAll('source')].slice(0,2).map(source=>({path:source.getAttribute('src')?.slice(0,256)??null,type:source.getAttribute('type')?.slice(0,64)??null}))}:null,
          path:location.pathname.slice(0,256),t:new URL(location.href).searchParams.get('t')?.slice(0,256)??null,title:document.title.slice(0,256),
          exhibit_ready:document.body?.dataset.exhibitReady??null,
          replay_content:read('replay-content'),replay_time:read('replay-time'),replay_event:read('replay-event'),replay_error:read('replay-error'),timeline:read('timeline'),
          next:read('next'),dialog:read('photo-dialog'),survey_share:document.getElementById('survey-share')?.getAttribute('href')?.slice(0,256)??null};
      });
      record.listener_cleanup='Node listeners removed. Passive document listeners retire with the owned fixture context.';
      printOpenDiagnostic(record,'ATLAS_NAVIGATION_FAILURE_DIAGNOSTIC');
    }catch(diagnosticError){console.error('ATLAS_NAVIGATION_FAILURE_DIAGNOSTIC '+JSON.stringify({phase,error_name:error.name,
      error_message:String(error.message).slice(0,256),diagnostic_error:String(diagnosticError.message).slice(0,256),original_failure_retained:true}));}
    throw error;
  }finally{observer.stop();page.off('console',consoleListener);page.off('framenavigated',navigationListener);}
}
export async function open(page,suffix=''){
  const requested=base+'/atlas.html?layer=local'+suffix,observer=observeOpenResources(page);
  let phase='navigation',navigation_ms=null;
  const start=Date.now();
  try{
    await page.goto(base+'/atlas.html?layer=local'+suffix);
    navigation_ms=Date.now()-start;phase='application_ready';
    await page.waitForFunction(()=>document.body.dataset.ready==='true');
  }catch(error){
    const record={...observer.freeze(),phase,navigation_ms,requested_route:openRoute(requested),observed_route:openRoute(page.url()),error_name:error.name,error_message:String(error.message).slice(0,256),resource_snapshot_at_original_failure:true};
    observer.stop();
    try{record.dom=await boundedOpenSnapshot(page);record.listener_cleanup='removed';printOpenDiagnostic(record);}
    catch(diagnosticError){console.error('ATLAS_OPEN_FAILURE_DIAGNOSTIC '+JSON.stringify({phase,error_name:error.name,error_message:String(error.message).slice(0,256),diagnostic_error:String(diagnosticError.message).slice(0,256),original_failure_retained:true}));}
    throw error;
  }finally{observer.stop();}
}
// page.waitForFunction checks its condition once, then again on each animation
// frame of the page's own script world. With scripts disabled that first check
// is the only one in WebKit, Chrome and Firefox, and a condition that turns true
// later is never seen. settle checks again from the test until the page reports
// ok, and keeps the last state the page reported for the failure message. read
// runs in the page and returns an object with an ok field. Each check races the
// time that is left, so a check the page never answers ends with the wait. Use
// it for every wait on a page without scripts, and within one document only,
// because an evaluate across a navigation rejects at once.
export async function settle(page,read,arg,message,timeout=10000){
  const deadline=performance.now()+timeout,expired=Symbol('expired');
  let state={ok:false,unanswered:true},checks=0,timer;
  const limit=new Promise(resolve=>{timer=setTimeout(resolve,timeout,expired);});
  try{
    for(;;){
      const check=page.evaluate(read,arg);
      // A check still open when the time runs out may reject after the page closes.
      check.catch(()=>{});
      const answer=await Promise.race([check,limit]);
      if(answer===expired)break;
      state=answer;checks++;
      if(state.ok||performance.now()>=deadline)break;
      await new Promise(resolve=>setTimeout(resolve,50));
    }
  }finally{clearTimeout(timer);}
  assert.ok(state.ok,message+' after '+checks+' checks '+JSON.stringify(state));
}
export async function search(page,text){await page.locator('#query').fill(text);await page.locator('#query').press('Enter');}
export async function select(page,id){await page.locator(`#results [data-record="${id}"]`).click();}
export async function detail(page,id){
  await page.waitForFunction(id=>document.querySelector('#detail .eyebrow')?.textContent===id&&!!document.querySelector('#detail .source-link'),id);
}
export async function photo(page,id){
  await page.waitForFunction(id=>new URL(location.href).searchParams.get('media')===id&&document.querySelector('#photo-dialog').open&&document.querySelector('#photo-full').naturalWidth>0,id);
}
