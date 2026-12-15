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

test('The El Reno notice stays visible when the exhibit reports a failure',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844}});
  await page.route('**/data.json',route=>route.fulfill({status:503,body:'controlled unavailable data'}));
  await page.goto(base+'/index.html');
  await page.waitForFunction(()=>document.body?.dataset.exhibitReady==='error');
  assert.equal((await firstScreen(page)).statusVisible,true);
  assert.match(await page.locator('#enhancement-status').textContent(),/could not finish loading/);
});

test('Every museum header fits a phone with the project links',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844},javaScriptEnabled:false});
  for(const route of ['atlas','index','joplin','dossier','coverage','survey','curator','wind','china']){
    await page.goto(base+'/'+route+'.html');
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,route);
    assert.equal(await page.locator('header .project-links a').count(),2,route);
  }
});
