import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';

// An authored version 3 package, served in place of the published index.
// Nothing in it is a historical record. The player has no scene for survey
// time anchors yet, so it has to say so and draw nothing from the package.
const synthetic=JSON.parse(readFileSync(new URL('../fixtures/survey-anchors-synthetic.json',import.meta.url),'utf8'));
const index=JSON.parse(readFileSync(new URL('../../web/events.json',import.meta.url),'utf8'));
const bytes=Buffer.from(JSON.stringify(synthetic.bundle)+'\n','utf8');
const manifest={...synthetic.config,bundle_sha256:createHash('sha256').update(bytes).digest('hex')};
const REFUSAL='This replay places the times a survey printed along a damage path. This page does not draw that kind of replay yet. The documentary remains available from the atlas.';

async function serve(page,{bundle=bytes,config=manifest}={}){
  const json=body=>route=>route.fulfill({contentType:'application/json',body});
  await page.route(url=>url.pathname.endsWith('/events.json'),json(JSON.stringify({...index,events:[...index.events,synthetic.entry]})));
  await page.route(url=>url.pathname.endsWith('/events/synthetic-survey.json'),json(JSON.stringify(config)));
  await page.route(url=>url.pathname.endsWith('/fixture/survey.json'),json(bundle));
}

for(const width of [390,1280]){
  test(`A survey anchor package is refused in words and draws nothing ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    await serve(page);
    await page.goto(base+'/reconstruction.html?event=synthetic-survey');
    const error=page.locator('#replay-error');
    await error.waitFor({state:'visible'});
    assert.equal(await error.textContent(),REFUSAL);
    assert.equal(await page.locator('#replay-content').isHidden(),true);
    assert.equal(await page.locator('#replay-scene').isVisible(),false);
    assert.equal(await page.locator('#replay-event').inputValue(),'synthetic-survey');
    // Nothing left on the page describes published positions or a reconstruction.
    assert.equal(await page.locator('#replay-eyebrow').textContent(),'DOCUMENTARY AVAILABLE / REPLAY NOT DRAWN ON THIS PAGE');
    assert.equal(await page.locator('#replay-title').textContent(),'Synthetic survey fixture: survey time replay');
    assert.equal(await page.locator('#replay-introduction').textContent(),'The documentary is available. This page does not draw the replay registered for this event.');
    assert.doesNotMatch(await page.locator('.replay-intro').textContent(),/published center positions|reconstruction/i);
    // The note about published minute positions belongs to the scene and stays out of view with it.
    assert.equal(await page.locator('#replay-source-note').isVisible(),false);
    assert.equal(await page.locator('#replay-play').isVisible(),false);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
  });
}

test('A survey anchor package whose pin says observed never reaches the page',async t=>{
  const page=await fixture(t);
  const bundle=structuredClone(synthetic.bundle);
  bundle.geometry.features.find(feature=>feature.properties.row==='row-1').properties.basis='observed';
  const raw=Buffer.from(JSON.stringify(bundle)+'\n','utf8');
  await serve(page,{bundle:raw,config:{...synthetic.config,bundle_sha256:createHash('sha256').update(raw).digest('hex')}});
  await page.goto(base+'/reconstruction.html?event=synthetic-survey');
  const error=page.locator('#replay-error');
  await error.waitFor({state:'visible'});
  assert.equal(await error.textContent(),'An anchor position is an estimate and must say so.');
  assert.equal(await page.locator('#replay-content').isHidden(),true);
});
