import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,base} from './harness.mjs';

// The first phone screen names the Atlas and says what it is before any control.
async function firstScreen(page){
  return page.evaluate(()=>{
    const box=node=>node.getBoundingClientRect();
    const lead=document.querySelector('header .site-lead');
    // Only controls the visitor can see count, never links inside a closed menu.
    const controls=[...document.querySelectorAll('header a:not(.brand),header summary,header select')]
      .filter(node=>node.getClientRects().length>0&&!node.closest('details:not([open]) > .museum-menu')).map(node=>box(node).top);
    const status=document.querySelector('#enhancement-status');
    return {leadBottom:lead?box(lead).bottom:null,controls:controls.length,firstControl:controls.length?Math.min(...controls):null,
      brandTop:box(document.querySelector('header .brand')).top,height:innerHeight,
      overflow:document.documentElement.scrollWidth>innerWidth+1,
      statusVisible:status?status.getClientRects().length>0:null,h1Top:box(document.querySelector('h1')).top};
  });
}

for(const route of ['index','atlas'])for(const width of [390,1280])test(`${route} opens on the Atlas name and its sentence at ${width}`,async t=>{
  const page=await fixture(t,{viewport:{width,height:844}});
  await page.goto(base+'/'+route+'.html');
  if(route==='index')await page.waitForFunction(()=>document.body?.dataset.exhibitReady==='true');
  assert.equal(await page.title(),'Tornado Atlas | Trinidy Farris');
  const screen=await firstScreen(page),message=JSON.stringify(screen);
  assert.equal(screen.overflow,false,message);
  assert.ok(screen.controls>=6,message);
  assert.ok(screen.brandTop<screen.leadBottom,message);
  // On a phone the header stacks, so the sentence must come above every control.
  if(width<=760)assert.ok(screen.leadBottom<=screen.firstControl+1,message);
  assert.ok(screen.leadBottom<screen.height,message);
  if(route==='index'){
    assert.equal(screen.statusVisible,false,'The loading notice leaves once the exhibit is ready: '+message);
    assert.ok(screen.h1Top<screen.height,'The storm name stays on the first screen: '+message);
  }
  assert.deepEqual(await page.locator('header .project-links a').evaluateAll(links=>links.map(link=>[link.textContent,link.getAttribute('href')])),
    [['Source on GitHub','https://github.com/T92T1914/tornado-atlas'],['More projects','https://github.com/T92T1914']]);
});

test('Without scripts the El Reno notice still explains what needs JavaScript',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844},javaScriptEnabled:false});
  await page.goto(base+'/index.html');
  const screen=await firstScreen(page);
  assert.equal(screen.statusVisible,true,JSON.stringify(screen));
  assert.ok(screen.controls>=6&&screen.leadBottom<=screen.firstControl+1,JSON.stringify(screen));
});

test('With scripts the El Reno notice takes no room while the exhibit loads',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844}});
  let release;const held=new Promise(resolve=>release=resolve);
  await page.route('**/data.json',async route=>{await held;await route.continue();});
  await page.goto(base+'/index.html',{waitUntil:'domcontentloaded'});
  assert.notEqual(await page.locator('body').getAttribute('data-exhibit-ready'),'true');
  const loading=await page.locator('.passage-finder').evaluate(node=>node.getBoundingClientRect().top+scrollY);
  assert.equal((await firstScreen(page)).statusVisible,false);
  release();
  await page.waitForFunction(()=>document.body?.dataset.exhibitReady==='true');
  assert.equal(await page.locator('.passage-finder').evaluate(node=>node.getBoundingClientRect().top+scrollY),loading,'The search below the notice keeps its place when the exhibit becomes ready');
});

test('The El Reno notice stays visible when the exhibit reports a failure',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844}});
  await page.route('**/data.json',route=>route.fulfill({status:503,body:'controlled unavailable data'}));
  await page.goto(base+'/index.html');
  await page.waitForFunction(()=>document.body?.dataset.exhibitReady==='error');
  assert.equal((await firstScreen(page)).statusVisible,true);
  assert.match(await page.locator('#enhancement-status').textContent(),/could not finish loading/);
  // The notice floats over the page, so showing it moves nothing, and presses reach the page under it.
  assert.deepEqual(await page.locator('#enhancement-status').evaluate(node=>{const style=getComputedStyle(node);return [style.position,style.pointerEvents];}),['fixed','none']);
});

test('Every museum header fits a phone with the project links',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844},javaScriptEnabled:false});
  for(const route of ['atlas','index','joplin','dossier','coverage','survey','curator','wind','china']){
    await page.goto(base+'/'+route+'.html');
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,route);
    assert.equal(await page.locator('header .project-links a').count(),2,route);
  }
});

// A fetch still running when page.goto leaves a page is cut off, and WebKit reports
// the cut as an uncaught page error ("... due to access control checks."). The atlas
// map asks for land.json after its scripts start, so a test that walks several pages
// with scripts waits here until no fetch or XHR has run for a quiet interval.
function fetchQuiet(page,{quiet=300,limit=8000}={}){
  const kinds=new Set(['fetch','xhr']),pending=new Set();let last=Date.now();
  page.on('request',request=>{if(kinds.has(request.resourceType())){pending.add(request);last=Date.now();}});
  const done=request=>{if(pending.delete(request))last=Date.now();};
  page.on('requestfinished',done);page.on('requestfailed',done);
  return async route=>{
    // The interval also starts at the call, so a fetch that starts just after load still counts.
    const started=Date.now();last=Math.max(last,started);
    while(pending.size||Date.now()-last<quiet){
      assert.ok(Date.now()-started<limit,route+' still has fetches running: '+[...pending].map(request=>new URL(request.url()).pathname).join(', '));
      await new Promise(resolve=>setTimeout(resolve,50));
    }
  };
}

// Linux runners draw wider fallback fonts than Windows, so a header that fits here
// can overflow there. A wide font at doubled text stands in for them.
test('Museum headers fit 320 CSS pixels at doubled text in a wide font',async t=>{
  const page=await fixture(t,{viewport:{width:320,height:900}}),settled=fetchQuiet(page);
  for(const route of ['index','atlas','joplin','dossier','coverage','curator','china']){
    await page.goto(base+'/'+route+'.html');
    await settled(route);
    await page.addStyleTag({content:'*{font-family:Verdana,"DejaVu Sans",sans-serif!important}'});
    const width=await page.evaluate(()=>{
      const nodes=[document.body,...document.body.querySelectorAll('*')];
      const sizes=nodes.map(node=>parseFloat(getComputedStyle(node).fontSize));
      nodes.forEach((node,index)=>{node.style.fontSize=sizes[index]*2+'px';});
      return document.documentElement.scrollWidth;
    });
    assert.ok(width<=321,route+' is '+width+' CSS pixels wide');
    // The atlas page unpacks and indexes the whole catalogue before it asks for land.json,
    // and a slow runner can pass the quiet interval inside that work. The page has run it
    // by the time evaluate returns, so a second wait catches the fetch before page.goto.
    await settled(route);
  }
});
