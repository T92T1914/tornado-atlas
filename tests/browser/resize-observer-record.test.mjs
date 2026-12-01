import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,base} from './harness.mjs';

// The fixture wraps window.ResizeObserver so that a loop error can name the box
// that changed. These tests hold the wrapped constructor to the native contract
// and force two kinds of loop to see that each fixture fails with its record.

const LINE='ResizeObserver loop record: ';
// Stands in for a test context, so a fixture that has to fail can be finished and read here.
// The real context finishes it as well if the test stops early, so no browser context is left open.
function standIn(t){
  const hooks=[],diagnostics=[];let done;
  const finish=()=>done??=(async()=>{const failures=[];for(const hook of hooks){try{await hook();}catch(error){failures.push(error);}}return failures;})();
  t.after(finish);
  return {context:{after:hook=>{hooks.push(hook);},diagnostic:text=>{diagnostics.push(text);t.diagnostic(text);}},diagnostics,finish};
}
// An empty document of the owned loopback origin, so no page script adds an observer of its own.
const BLANK='/resize-observer-record-fixture.html';
async function blank(page){
  await page.route(base+BLANK,route=>route.fulfill({contentType:'text/html',
    body:'<!doctype html><html lang="en"><title>ResizeObserver record fixture</title><body></body></html>'}));
  await page.goto(base+BLANK);
}
// The one failure of a fixture whose page looped, and its records by kind.
async function loopFailure(stand){
  const failures=await stand.finish();
  assert.equal(failures.length,1,'Only the page error hook fails');
  assert.equal(failures[0].message.split('\n')[0],'Uncaught page errors');
  const lines=failures[0].actual.filter(line=>line.startsWith(LINE)),others=failures[0].actual.filter(line=>!line.startsWith(LINE));
  // An engine that also reports the loop as a page error lists its message once, before the records.
  assert.ok(others.length<=1&&others.every(line=>/ResizeObserver loop/.test(line)),'No other page error');
  assert.deepEqual(failures[0].actual.slice(others.length),lines);
  for(const line of lines)assert.ok(stand.diagnostics.includes(line),'Each record is also written as a diagnostic');
  const records=lines.map(line=>JSON.parse(line.slice(LINE.length)));
  assert.deepEqual(records.map(record=>[record.kind,record.loop,record.document]),[['loop',1,BLANK],['after',1,BLANK]]);
  return records;
}

test('A recorded ResizeObserver keeps the native contract',{timeout:30000},async t=>{
  const page=await fixture(t);await blank(page);
  const seen=await page.evaluate(()=>new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('The observer did not deliver in time')),8000);
    const frames=count=>new Promise(done=>{const step=()=>count--?requestAnimationFrame(step):done();step();});
    const box=document.createElement('div');box.id='plain';box.style.cssText='width:120px;height:30px;padding:5px;box-sizing:content-box';document.body.append(box);
    const calls=[];let observer,next=()=>{};
    const callback=function(entries,self){
      const entry=entries[0];
      calls.push({receiver:this===observer,self:self===observer,list:Array.isArray(entries),count:entries.length,argumentCount:arguments.length,
        target:entry.target===box,native:entry instanceof ResizeObserverEntry,content:[entry.contentRect.width,entry.contentRect.height],
        border:[entry.borderBoxSize[0].inlineSize,entry.borderBoxSize[0].blockSize]});
      next();
    };
    const delivery=()=>new Promise(done=>{next=done;});
    const refused=build=>{try{build();return 'constructed';}catch(error){return error instanceof TypeError?'TypeError':String(error);}};
    (async()=>{
      observer=new ResizeObserver(callback);
      const shape={type:typeof ResizeObserver,name:ResizeObserver.name,length:ResizeObserver.length,instance:observer instanceof ResizeObserver,
        prototype:Object.getPrototypeOf(observer)===ResizeObserver.prototype,constructor:observer.constructor===ResizeObserver,
        prototypeConstructor:ResizeObserver.prototype.constructor===ResizeObserver,tag:Object.prototype.toString.call(observer),
        methods:['observe','unobserve','disconnect'].map(key=>typeof observer[key]),
        notAFunction:refused(()=>new ResizeObserver(1)),noCallback:refused(()=>new ResizeObserver()),withoutNew:refused(()=>ResizeObserver(()=>{}))};
      let waiting=delivery();const returned=observer.observe(box);await waiting;
      // A later change, made outside the callback, is delivered once.
      await frames(2);waiting=delivery();box.style.width='150px';await waiting;
      // After unobserve nothing is delivered.
      observer.unobserve(box);box.style.width='160px';await frames(3);const afterUnobserve=calls.length;
      // The options of observe reach the native method: only an observer of the border box hears the padding grow.
      waiting=delivery();observer.observe(box,{box:'border-box'});await waiting;
      await frames(2);waiting=delivery();box.style.padding='10px';await waiting;
      observer.disconnect();box.style.width='170px';await frames(3);const afterDisconnect=calls.length;
      // A subclass constructs, and its callback hears its own instance.
      class Counted extends ResizeObserver{constructor(heard){super(heard);this.counted=true;}}
      const subclass=await new Promise(done=>{const made=new Counted(function(entries,self){done({receiver:this===made,self:self===made,counted:made.counted,
        instance:made instanceof Counted&&made instanceof ResizeObserver,prototype:Object.getPrototypeOf(made)===Counted.prototype});made.disconnect();});made.observe(box);});
      clearTimeout(timer);resolve({shape,returned:returned===undefined,calls,afterUnobserve,afterDisconnect,subclass});
    })().catch(reject);
  }));
  assert.deepEqual(seen.shape,{type:'function',name:'ResizeObserver',length:1,instance:true,prototype:true,constructor:true,prototypeConstructor:true,
    tag:'[object ResizeObserver]',methods:['function','function','function'],notAFunction:'TypeError',noCallback:'TypeError',withoutNew:'TypeError'});
  assert.equal(seen.returned,true);
  const each={receiver:true,self:true,list:true,count:1,argumentCount:2,target:true,native:true};
  assert.deepEqual(seen.calls,[{...each,content:[120,30],border:[130,40]},{...each,content:[150,30],border:[160,40]},
    {...each,content:[160,30],border:[170,40]},{...each,content:[160,30],border:[180,50]}]);
  assert.equal(seen.afterUnobserve,2,'Nothing is delivered after unobserve');
  assert.equal(seen.afterDisconnect,4,'Nothing is delivered after disconnect');
  assert.deepEqual(seen.subclass,{receiver:true,self:true,counted:true,instance:true,prototype:true});
});

test('A forced ResizeObserver loop fails its fixture with the record of the box that changed',{timeout:30000},async t=>{
  const stand=standIn(t),page=await fixture(stand.context);await blank(page);
  await page.evaluate(()=>new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('No ResizeObserver loop was reported')),8000);
    const still=document.createElement('div');still.id='still';still.style.cssText='width:80px;height:10px';
    const forced=document.createElement('div');forced.id='forced';forced.className='grows once';forced.style.cssText='width:100px;height:20px';
    document.body.append(still,forced);
    addEventListener('error',event=>{if(/ResizeObserver loop/.test(event.message)){clearTimeout(timer);requestAnimationFrame(()=>requestAnimationFrame(resolve));}});
    new ResizeObserver(()=>{}).observe(still);
    // The callback widens its own observed box once, which no later delivery of the same update may report.
    let calls=0;new ResizeObserver(()=>{if(++calls===1)forced.style.width='200px';}).observe(forced);
  }));
  const [loop,after]=await loopFailure(stand);
  assert.match(loop.message,/ResizeObserver loop/);
  assert.deepEqual([loop.faults,loop.evicted,loop.entries_not_held,loop.callbacks,loop.observers],[0,0,0,2,2]);
  assert.deepEqual(loop.differing,['div#forced.grows.once'],'The record names the box that changed and no other');
  const forced=loop.targets.find(row=>row.target==='div#forced.grows.once'),still=loop.targets.find(row=>row.target==='div#still');
  assert.deepEqual([forced.delivered.content,forced.delivered.border,forced.now.content,forced.now.rect],[[100,20],[100,20],[200,20],[200,20]]);
  assert.deepEqual([forced.content_differs,forced.border_rect_differs,forced.now.connected,forced.delivered.depth===forced.now.depth],[true,true,true,true]);
  assert.deepEqual([still.delivered.content,still.now.content,still.now.rect,still.content_differs,still.border_rect_differs],[[80,10],[80,10],[80,10],false,false]);
  const mine=loop.ring.filter(row=>row.held.some(held=>held.target==='div#forced.grows.once'));
  assert.equal(mine.length,1,'The loop was reported before the widened box was delivered');
  assert.deepEqual(mine[0].held[0].content,[100,20]);
  // The delivery the loop skipped follows in the next update, and the second record holds it.
  assert.equal(after.since_callback,2);
  assert.deepEqual(after.deliveries.map(row=>row.held.map(held=>[held.target,held.content])),[[['div#forced.grows.once',[200,20]]]]);
});

test('A box first observed inside a callback is named by the deliveries after the loop',{timeout:30000},async t=>{
  const stand=standIn(t),page=await fixture(stand.context);await blank(page);
  await page.evaluate(()=>new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('No ResizeObserver loop was reported')),8000);
    const first=document.createElement('div');first.id='first';first.style.cssText='width:60px;height:10px';
    const late=document.createElement('div');late.id='late';late.style.cssText='width:90px;height:15px';
    document.body.append(first,late);
    addEventListener('error',event=>{if(/ResizeObserver loop/.test(event.message)){clearTimeout(timer);requestAnimationFrame(()=>requestAnimationFrame(resolve));}});
    // The callback starts observing a sibling. The sibling is no deeper, so its first delivery has to wait.
    let started=false;new ResizeObserver(()=>{if(!started){started=true;new ResizeObserver(()=>{}).observe(late);}}).observe(first);
  }));
  const [loop,after]=await loopFailure(stand);
  // Nothing delivered so far changed, and the late box was never delivered, so the first record names no box.
  assert.deepEqual(loop.differing,[]);
  assert.deepEqual(loop.targets.map(row=>row.target),['div#first']);
  assert.deepEqual(after.deliveries.map(row=>row.held.map(held=>[held.target,held.content])),[[['div#late',[90,15]]]]);
});

test('A page without a loop leaves no record',{timeout:30000},async t=>{
  const stand=standIn(t),page=await fixture(stand.context);await blank(page);
  const calls=await page.evaluate(()=>new Promise(resolve=>{
    const box=document.createElement('div');box.style.cssText='width:100px;height:20px';
    const child=document.createElement('div');child.style.cssText='width:10px;height:10px';box.append(child);document.body.append(box);
    // A deeper observed box may change inside the callback, and so may the box itself between two updates.
    const seen=[];
    new ResizeObserver(entries=>{seen.push(['child',entries[0].contentRect.width]);}).observe(child);
    new ResizeObserver(entries=>{seen.push(['box',entries[0].contentRect.width]);child.style.width='30px';}).observe(box);
    requestAnimationFrame(()=>requestAnimationFrame(()=>{box.style.width='140px';requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(seen)));}));
  }));
  assert.deepEqual(calls.filter(([name])=>name==='box'),[['box',100],['box',140]]);
  assert.deepEqual(calls.filter(([name])=>name==='child'),[['child',10],['child',30]]);
  assert.deepEqual(await stand.finish(),[]);
});
