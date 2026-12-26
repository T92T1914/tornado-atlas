import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fixture,base} from './harness.mjs';

// The replay page serves every event. Its own words stay on screen with scripts off and when a
// package is refused, so they may not describe the replay of one storm.
const EVENTS=['el-reno-2013','bridge-creek-moore-1999'];
const ONE_STORM=/center position|reconstruct|landscape|radar|outline|funnel|El Reno|three dimensions|geographic|spatial/i;
const OPENING=['#replay-event-name','#replay-eyebrow','#replay-title','#replay-introduction','#replay-footer-note'];
const words=page=>Promise.all(OPENING.map(selector=>page.locator(selector).textContent()));

async function withoutScripts(t){
  const page=await fixture(t,{javaScriptEnabled:false,viewport:{width:390,height:900}});
  await page.goto(base+'/reconstruction.html');
  return page;
}

test('The replay page without scripts opens in words that fit any event',async t=>{
  const page=await withoutScripts(t);
  for(const text of await words(page)){
    assert.ok(text.trim());
    assert.doesNotMatch(text,ONE_STORM);
  }
  assert.match(await page.locator('#replay-footer-note').textContent(),/No wind or damage prediction\.$/);
  assert.match(await page.locator('noscript').textContent(),/requires JavaScript/);
  // The menu entry is marked as the current page for every event, and a search engine shows the description.
  const marked=await page.locator('.museum-nav a[aria-current="page"]').evaluateAll(links=>links.map(link=>[link.getAttribute('href'),link.textContent]));
  assert.deepEqual(marked,[['reconstruction.html','Storm replay and chronology']]);
  const description=await page.locator('meta[name="description"]').getAttribute('content');
  assert.match(description,/^Replays and chronologies of historical tornadoes/);
  assert.doesNotMatch(description,/paths|shared clock/);
  for(const text of [marked[0][1],description])assert.doesNotMatch(text,ONE_STORM);
  for(const text of [await page.title(),await page.locator('.skip').textContent(),await page.locator('noscript').textContent()])
    assert.doesNotMatch(text,ONE_STORM);
  // The label in the header is not shown on a narrow screen.
  for(const selector of [...OPENING.slice(1),'noscript'])assert.equal(await page.locator(selector).isVisible(),true,selector);
});

for(const event of EVENTS)test(`A refused package leaves the words that fit any event ${event}`,async t=>{
  const own=await words(await withoutScripts(t));
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  const manifest=JSON.parse(readFileSync(new URL(`../../web/events/${event}.json`,import.meta.url),'utf8'));
  await page.route(url=>url.pathname.endsWith(`/events/${event}.json`),route=>route.fulfill({contentType:'application/json',
    body:JSON.stringify({...manifest,bundle_sha256:'0'.repeat(64)})}));
  await page.goto(base+'/reconstruction.html?event='+event);
  await page.locator('#replay-error').waitFor({state:'visible'});
  assert.ok((await page.locator('#replay-error').textContent()).trim());
  const shown=await words(page);
  assert.deepEqual(shown,own);
  for(const text of shown)assert.doesNotMatch(text,ONE_STORM);
  assert.equal(await page.locator('#replay-content').isHidden(),true);
  assert.equal(await page.locator('#anchor-replay').isHidden(),true);
});

// Joplin has a chronology and no geographic replay. Udall has neither.
for(const [event,eyebrow] of [['joplin-2011',/^SOURCE CHRONOLOGY/],['udall-1955',/^DOCUMENTARY AVAILABLE/]])
  test(`An event without a geographic replay keeps the general footer ${event}`,async t=>{
    const page=await fixture(t);
    await page.goto(base+'/reconstruction.html?event='+event);
    await page.waitForFunction(()=>!/^REVIEWED/.test(document.getElementById('replay-eyebrow').textContent));
    assert.match(await page.locator('#replay-eyebrow').textContent(),eyebrow);
    assert.deepEqual(await page.locator('.museum-nav a[aria-current="page"]').allTextContents(),['Storm replay and chronology']);
    assert.equal(await page.locator('#replay-error').isHidden(),true);
    assert.equal(await page.locator('#replay-footer-note').textContent(),'Published replays and chronologies from reviewed records. No wind or damage prediction.');
    assert.doesNotMatch(await page.locator('#replay-introduction').textContent(),/center position|landscape|available radar/i);
  });

test('An event with neither a replay nor a chronology says so in plain words',async t=>{
  const page=await fixture(t);
  await page.goto(base+'/reconstruction.html?event=udall-1955');
  await page.locator('#replay-readiness').waitFor({state:'visible'});
  assert.equal(await page.locator('#replay-eyebrow').textContent(),'DOCUMENTARY AVAILABLE / NO REPLAY YET');
  assert.match(await page.locator('#replay-title').textContent(),/: no replay yet$/);
  assert.match(await page.title(),/ without a replay \| Tornado Atlas$/);
  assert.match(await page.locator('#replay-event option:checked').textContent(),/ · No replay yet$/);
  for(const selector of ['#replay-eyebrow','#replay-title','#replay-readiness'])
    assert.doesNotMatch(await page.locator(selector).textContent(),/regist|readiness/i);
});

test('A scene that cannot start leaves no words about published center positions',async t=>{
  const page=await fixture(t);
  await page.addInitScript(()=>{HTMLCanvasElement.prototype.getContext=()=>null;});
  await page.goto(base+'/reconstruction.html?event=el-reno-2013');
  await page.locator('#replay-error').waitFor({state:'visible'});
  assert.match(await page.locator('#replay-error').textContent(),/scene cannot start in this browser/);
  for(const selector of ['#replay-eyebrow','#replay-introduction','#replay-footer-note'])
    assert.doesNotMatch(await page.locator(selector).textContent(),ONE_STORM);
});

test('The El Reno replay keeps the words for its published center positions',async t=>{
  const page=await fixture(t);
  await page.goto(base+'/reconstruction.html?event=el-reno-2013');
  await page.locator('#replay-content').waitFor({state:'visible'});
  assert.equal(await page.locator('#replay-error').isHidden(),true);
  assert.equal(await page.locator('#replay-eyebrow').textContent(),'A DOCUMENTED PATH IN THREE DIMENSIONS');
  assert.match(await page.locator('#replay-introduction').textContent(),/^Follow the published center positions across the landscape\./);
  assert.equal(await page.locator('#replay-footer-note').textContent(),'Geographic evidence and reconstruction readiness. No wind or damage prediction.');
});
