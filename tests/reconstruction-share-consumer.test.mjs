import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash,webcrypto} from 'node:crypto';

const readJSON=path=>JSON.parse(readFileSync(new URL(path,import.meta.url),'utf8'));
const index=readJSON('../web/events.json'),config=readJSON('../web/events/el-reno-2013.json');
const data=readJSON('../web/data.json');
const sourceB={...data.footage.sources[0],id:'synthetic-source-b',creator:'Synthetic provider B',video_id:'abcdefghijk',url:'https://www.youtube.com/watch?v=abcdefghijk'};
const anchorB={...data.footage.anchors[0],id:'synthetic-anchor-b',source_id:sourceB.id,video_seconds:20,note:'Synthetic source-switch test, not a historical observation.'};
data.footage.sources.push(sourceB);data.footage.anchors.splice(1,0,anchorB);
const bundle=Buffer.from(JSON.stringify(data));
config.bundle_sha256=createHash('sha256').update(bundle).digest('hex');
let moduleId=0;

async function fixture(t,href) {
  const ids=new Map(),created=[],frames=new Map(),requests=[],historyWrites=[];
  const location=new URL(href);let nextFrame=0,ready;
  const mounted=new Promise(resolve=>{ready=resolve;});
  class Element {
    constructor(tag='div') {this.tagName=tag.toUpperCase();this.children=[];this.parentElement=null;this.handlers=new Map();this.attributes=new Map();this.dataset={};this._text='';this._value='';this.checked=false;this.hidden=false;this.disabled=false;this.clientWidth=800;this.clientHeight=500;}
    set id(value) {this._id=value;ids.set(value,this);}
    get id() {return this._id;}
    set value(value) {this._value=String(value);}
    get value() {return this._value;}
    set textContent(value) {this.replaceChildren();this._text=String(value);}
    get textContent() {return this._text+this.children.map(child=>child.textContent).join('');}
    set href(value) {this.attributes.set('href',new URL(String(value),location.href).href);if(this.id==='replay-link')ready();}
    get href() {return this.attributes.get('href');}
    setAttribute(name,value) {this.attributes.set(name,String(value));}
    getAttribute(name) {return this.attributes.get(name)??null;}
    hasAttribute(name) {return this.attributes.has(name);}
    removeAttribute(name) {this.attributes.delete(name);}
    append(...children) {for(const child of children){child.remove();child.parentElement=this;this.children.push(child);}}
    get nextElementSibling() {const siblings=this.parentElement?.children;return siblings?.[siblings.indexOf(this)+1]??null;}
    before(child) {const parent=this.parentElement;if(!parent||child===this)return;child.remove();child.parentElement=parent;parent.children.splice(parent.children.indexOf(this),0,child);}
    after(child) {const parent=this.parentElement;if(!parent||child===this)return;child.remove();child.parentElement=parent;parent.children.splice(parent.children.indexOf(this)+1,0,child);}
    replaceChildren(...children) {for(const child of this.children)child.parentElement=null;this._text='';this.children=[];this.append(...children);}
    remove() {if(this.parentElement){const siblings=this.parentElement.children;siblings.splice(siblings.indexOf(this),1);this.parentElement=null;}}
    querySelector(selector) {
      const match=selector==='[value="illustrative"]'?node=>node.value==='illustrative':
        selector==='[data-unavailable-photo]'?node=>Object.hasOwn(node.dataset,'unavailablePhoto'):null;
      assert.ok(match,`Unsupported consumer fixture selector: ${selector}`);
      const visit=node=>{for(const child of node.children){if(match(child))return child;const found=visit(child);if(found)return found;}return null;};
      return visit(this);
    }
    addEventListener(name,callback) {if(!this.handlers.has(name))this.handlers.set(name,[]);this.handlers.get(name).push(callback);}
    fire(name) {for(const callback of this.handlers.get(name)||[])callback({target:this});}
    getContext() {return {};}
  }
  const document={hidden:false,readyState:'complete',documentElement:new Element(),head:new Element('head'),fonts:{ready:Promise.resolve()},
    createElement:tag=>{const element=new Element(tag);created.push(element);return element;},
    getElementById:id=>{if(!ids.has(id)){const element=new Element();element.id=id;}return ids.get(id);},
    querySelectorAll:()=>[],addEventListener:()=>{}};
  document.getElementById('replay-error').hidden=true;
  document.getElementById('replay-time').disabled=true;
  // Static HTML anchors have resolved hrefs in the real DOM. The fixture must
  // supply that surface before startup can version its formation destination.
  const simulationLink=document.getElementById('replay-simulation-link');
  simulationLink.href='reconstruction.html?event=el-reno-2013&appearance_view=formation&ground_view=synthetic-front&t=120#replay-appearance';
  assert.equal(new URL(simulationLink.href).origin,location.origin);
  const photoPanel=document.getElementById('replay-appearance-photo');
  const photoSamples=document.getElementById('replay-photo-samples'),photoRecord=document.getElementById('replay-photo-record');
  photoPanel.append(photoSamples,photoRecord);
  const appearance=document.getElementById('replay-appearance'),clockControls=document.getElementById('replay-clock-controls'),drawing=document.getElementById('replay-appearance-drawing');
  appearance.append(clockControls,drawing,photoPanel);
  clockControls.append(...['replay-clock','replay-play','replay-rate','replay-time'].map(id=>document.getElementById(id)));
  const siblingControl=document.createElement('div');drawing.before(siblingControl);
  assert.equal(clockControls.nextElementSibling,siblingControl);
  clockControls.before(siblingControl);
  assert.equal(siblingControl.nextElementSibling,clockControls,'Moving an existing node preserves native sibling order');
  siblingControl.remove();assert.equal(clockControls.nextElementSibling,drawing);
  const insertionControl=document.createElement('div');
  photoSamples.after(insertionControl);
  assert.deepEqual(photoPanel.children,[photoSamples,insertionControl,photoRecord],'Insertion preserves the real photo panel sibling order');
  assert.equal(insertionControl.parentElement,photoPanel);
  insertionControl.remove();
  const mode=document.createElement('select');mode.id='replay-appearance-mode';mode.value='source';
  const sourceOption=document.createElement('option');sourceOption.value='source';sourceOption.textContent='Selected original video source';
  const illustrativeOption=document.createElement('option');illustrativeOption.value='illustrative';illustrativeOption.textContent='Illustrative study';
  mode.append(sourceOption,illustrativeOption);
  assert.equal(mode.querySelector('[value="illustrative"]'),illustrativeOption,'The fixture supplies the actual static appearance option');
  const unavailableOption=document.createElement('option');unavailableOption.dataset.unavailablePhoto='true';mode.append(unavailableOption);
  assert.equal(mode.querySelector('[data-unavailable-photo]'),unavailableOption);
  unavailableOption.remove();
  assert.equal(mode.querySelector('[data-unavailable-photo]'),null,'Removal detaches the matched option');
  assert.deepEqual(mode.children,[sourceOption,illustrativeOption],'Removing an unavailable option preserves the static options');
  const globals={document,location,crypto:webcrypto,window:new EventTarget(),
    history:{state:null,...Object.fromEntries(['pushState','replaceState'].map(method=>[method,(_state,_title,url)=>{globals.history.state=_state;location.href=String(url);historyWrites.push({method,href:location.href});}]))},
    fetch:async path=>{
      requests.push(String(path));
      if(path==='events.json')return {ok:true,json:async()=>index};
      if(path==='events/el-reno-2013.json')return {ok:true,text:async()=>JSON.stringify(config)};
      if(path==='data.json')return {ok:true,arrayBuffer:async()=>Uint8Array.from(bundle).buffer};
      throw new Error(`Unexpected request: ${path}`);
    },
    matchMedia:()=>({matches:false,addEventListener:()=>{}}),
    requestAnimationFrame:callback=>{const id=++nextFrame;frames.set(id,callback);return id;},cancelAnimationFrame:id=>frames.delete(id),
    ResizeObserver:class{observe(){}},MutationObserver:class{observe(){}}};
  // The real Window exposes these same objects. This fixture is an ordinary
  // fresh visit, not a cached or newly loaded native history return.
  Object.assign(globals.window,{history:globals.history,location,
    performance:{getEntriesByType:()=>[{type:'navigate'}]},queueMicrotask,
    requestAnimationFrame:globals.requestAnimationFrame,cancelAnimationFrame:globals.cancelAnimationFrame});
  const original=new Map(Object.keys(globals).map(key=>[key,Object.getOwnPropertyDescriptor(globalThis,key)]));
  for(const [key,value] of Object.entries(globals))Object.defineProperty(globalThis,key,{value,writable:true,configurable:true});
  let disposed=false;
  const dispose=()=>{if(disposed)return;disposed=true;frames.clear();for(const [key,descriptor] of original)if(descriptor)Object.defineProperty(globalThis,key,descriptor);else delete globalThis[key];};
  t.after(dispose);
  // Mount the real package loader and replay/footage views. Painting is outside this fixture.
  await import(new URL(`../web/reconstruction.js?share-consumer=${++moduleId}`,import.meta.url));
  let timer;
  try {await Promise.race([mounted,new Promise((_resolve,reject)=>{timer=setTimeout(()=>reject(new Error(`Replay did not mount: ${document.getElementById('replay-error').textContent}`)),2000);})]);}
  finally {clearTimeout(timer);}
  assert.equal(document.getElementById('replay-error').hidden,true);
  assert.equal(document.getElementById('replay-time').disabled,false);
  assert.equal(new URL(simulationLink.href).searchParams.get('appearance_style'),'storm-v3');
  assert.equal(clockControls.nextElementSibling,drawing,'Documentary playback retains the original clock position');
  assert.equal(mode.querySelector('[value="illustrative"]'),null,'Real startup removes the unsupported illustrative option');
  assert.ok(mode.children.includes(sourceOption),'Real startup retains the selected original source option');
  assert.deepEqual(photoPanel.children,[photoSamples,ids.get('replay-documentary-image'),photoRecord],'Real startup inserts the documentary image between sample controls and their record');
  return {ids,location,historyWrites,dispose,
    share:()=>new URL(ids.get('replay-link').href),
    unloaded(){assert.deepEqual(requests,['events.json','events/el-reno-2013.json','data.json']);assert.equal(created.some(element=>['SCRIPT','IFRAME'].includes(element.tagName)),false,'Sharing never loads the video provider');},
    seek(seconds){const control=ids.get('replay-time');control.value=seconds;control.fire('input');},
    sourceB(){assert.equal(ids.get('footage-source').value,sourceB.id);},
    checkedB(){assert.match(ids.get('footage-status').textContent,/Synthetic provider B · video 0:20/);},
    gap(){assert.match(ids.get('footage-status').textContent,/No checked video frame/);}};
}

test('visible replay link reopens the selected source at its coincident checked anchor',async t=>{
  const f=await fixture(t,'https://example.test/reconstruction.html?event=el-reno-2013&t=783');
  const picker=f.ids.get('footage-source');picker.value=sourceB.id;picker.fire('change');
  f.sourceB();f.checkedB();
  const shared=f.share();
  assert.equal(shared.searchParams.get('event'),'el-reno-2013');
  assert.equal(shared.searchParams.get('t'),'783');
  assert.equal(shared.searchParams.get('footage_source'),sourceB.id);
  assert.equal(shared.searchParams.get('footage'),anchorB.id);
  f.unloaded();f.dispose();
  const reopened=await fixture(t,shared.href);reopened.sourceB();reopened.checkedB();reopened.unloaded();
  assert.equal(reopened.ids.get('replay-time').value,'783');
});

test('visible replay link retains the source through an unassigned gap without an anchor or stale fragment',async t=>{
  const f=await fixture(t,`https://example.test/reconstruction.html?event=el-reno-2013&t=783&footage=${anchorB.id}#registered-footage`);
  f.checkedB();f.seek(782);f.sourceB();f.gap();
  const shared=f.share();
  assert.equal(shared.searchParams.get('t'),'782');
  assert.equal(shared.searchParams.get('footage_source'),sourceB.id);
  assert.equal(shared.searchParams.has('footage'),false);assert.equal(shared.hash,'');
  assert.equal(f.location.searchParams.get('t'),'782');
  assert.equal(f.location.searchParams.has('footage'),false);
  f.unloaded();f.dispose();
  const reopened=await fixture(t,shared.href);reopened.sourceB();reopened.gap();reopened.unloaded();
});

test('visible replay link floors time while the current address preserves its fractional second and source',async t=>{
  const href=`https://example.test/reconstruction.html?event=el-reno-2013&t=783.5&footage_source=${sourceB.id}`;
  const f=await fixture(t,href);f.sourceB();f.checkedB();
  assert.equal(f.location.href,href);assert.equal(f.ids.get('replay-time').value,'784','The whole-second slider rounds without changing the fractional historical clock');
  assert.deepEqual(f.historyWrites,[],'Computing a share link does not rewrite the current address');
  const shared=f.share();
  assert.equal(shared.searchParams.get('t'),'783');
  assert.equal(shared.searchParams.get('footage_source'),sourceB.id);
  assert.equal(shared.searchParams.get('footage'),anchorB.id);
  assert.equal(f.location.searchParams.has('footage'),false,'A fractional current time does not acquire an exact anchor');
  f.seek(783.1);assert.equal(f.ids.get('replay-time').value,'783');
  f.seek(783.9);assert.equal(f.ids.get('replay-time').value,'784','Seeking within one cached historical second still refreshes the slider');
  assert.equal(f.location.searchParams.get('t'),'783.9','The slider display does not round clock state or its current URL');
  f.sourceB();f.checkedB();
  f.unloaded();f.dispose();
  const reopened=await fixture(t,shared.href);reopened.sourceB();reopened.checkedB();reopened.unloaded();
  assert.equal(reopened.ids.get('replay-time').value,'783');
});
