import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';

// The chapters of a survey time replay. Every expectation is read from the
// package files, never from the page modules. The fixtures are authored, and
// nothing in them is a historical record.
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),'utf8'));
const index=read('../../web/events.json');
const A9='bridge-creek-moore-1999';
const {clock}=read(`../../web/events/${A9}.json`),{history,geometry,anchor_rows:{rows}}=read(`../../web/events/${A9}-bundle.json`);
const plain=read('../fixtures/survey-anchors-synthetic.json'),authored=read('../fixtures/survey-history-synthetic.json').history;
const secondsOf=(utc,start)=>(Date.parse(utc)-Date.parse(start))/1000;

async function serve(page,bundle){
  const bytes=Buffer.from(JSON.stringify(bundle)+'\n','utf8');
  const manifest={...plain.config,bundle_sha256:createHash('sha256').update(bytes).digest('hex')};
  const json=body=>route=>route.fulfill({contentType:'application/json',body});
  await page.route(url=>url.pathname.endsWith('/events.json'),json(JSON.stringify({...index,events:[...index.events,plain.entry]})));
  await page.route(url=>url.pathname.endsWith('/'+plain.entry.replay),json(JSON.stringify(manifest)));
  await page.route(url=>url.pathname.endsWith('/'+plain.config.bundle),json(bytes));
}
async function opened(page,query){
  await page.goto(base+'/reconstruction.html?'+query);
  await page.locator('#anchor-replay').waitFor({state:'visible'});
  await page.waitForFunction(()=>document.getElementById('anchor-scene').dataset.pinsInView!==undefined);
}
const atSecond=(page,seconds)=>page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),seconds);
async function seek(page,seconds){
  await page.locator('#anchor-time').evaluate((node,value)=>{node.value=String(value);node.dispatchEvent(new Event('input',{bubbles:true}));},seconds);
  await atSecond(page,seconds);
}
const listed=page=>page.locator('#anchor-chapters > li').evaluateAll(nodes=>nodes.map(node=>({id:node.dataset.chapter,title:node.querySelector('h3').textContent,
  words:[...node.querySelectorAll('p')].map(line=>line.textContent),button:node.querySelector('button').textContent,current:node.getAttribute('aria-current')})));
const current=async page=>(await listed(page)).filter(item=>item.current==='true').map(item=>item.id);
const previous=page=>page.getByRole('button',{name:'Previous chapter',exact:true});
const next=page=>page.getByRole('button',{name:'Next chapter',exact:true});

for(const width of [390,1280]){
  test(`The Bridge Creek and Moore replay lists each county segment and steps between their openings ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    const errors=[];page.on('pageerror',error=>errors.push(error.message));
    await opened(page,`event=${A9}`);
    const section=page.getByRole('region',{name:'Chapters along the path',exact:true});
    assert.equal(await section.isVisible(),true);
    const items=await listed(page);
    assert.deepEqual(items.map(item=>item.title),['Grady County','McClain County','Cleveland County','Oklahoma County']);
    items.forEach((item,position)=>{
      const chapter=history.chapters[position],row=rows.find(candidate=>candidate.utc===chapter.utc&&candidate.placement!=='stretch');
      const pin=geometry.features.find(feature=>feature.properties.role==='estimated_anchor_position'&&feature.properties.row===row.id).properties;
      assert.equal(item.id,chapter.id);
      assert.deepEqual(item.words,[
        `${chapter.place_as_printed}. Printed times ${chapter.begins_as_printed} and ${chapter.ends_as_printed}. Clock label at the start ${pin.display_time}.`,
        `${chapter.killed} killed and ${chapter.injured} injured in this segment.`,
        `Opens at ${chapter.utc.slice(11,16)} UTC on ${row.label}. Position: estimate.`,
        `Printed in: ${chapter.locator}.`]);
      assert.equal(item.button,`Go to ${chapter.title}`);
    });
    // Both counts of the whole path stand there with the place that prints each, and neither is marked as preferred.
    const counts=await page.locator('#anchor-injured > li').evaluateAll(nodes=>nodes.map(node=>[node.querySelector('span').textContent,node.querySelector('a').textContent,node.querySelector('a').getAttribute('href')]));
    assert.deepEqual(counts,history.injured.map(item=>[String(item.count),item.locator,item.url]));
    assert.match(await page.locator('#anchor-injured-help').textContent(),/None is preferred\.$/);
    const source=page.locator('#anchor-chapters-source');
    assert.deepEqual([await source.textContent(),await source.getAttribute('href')],[history.source.name,history.source.url]);
    assert.equal(await page.locator('#anchor-chapters-digest').textContent(),`SHA-256 ${history.source.sha256}`);

    // The first chapter opens with the clock, so nothing lies before it.
    assert.deepEqual(await current(page),['grady-county']);
    assert.deepEqual([await previous(page).isDisabled(),await next(page).isDisabled()],[true,false]);
    const openings=history.chapters.map(chapter=>secondsOf(chapter.utc,clock.start_utc));
    for(const [position,opening] of openings.entries()){
      if(position){await next(page).click();await atSecond(page,opening);}
      assert.deepEqual(await current(page),[history.chapters[position].id]);
      assert.equal(await page.locator('#anchor-scene').getAttribute('data-basis'),'estimate');
      assert.equal(await page.locator('#anchor-chapter-now').textContent(),`At this time: ${history.chapters[position].title}, printed times ${history.chapters[position].begins_as_printed} and ${history.chapters[position].ends_as_printed}.`);
      assert.equal(new URL(page.url()).searchParams.get('t'),position?String(opening):null);
    }
    // The last press leaves no chapter ahead. The button goes out of use and the focus moves to the other one.
    assert.equal(await next(page).isDisabled(),true);
    assert.equal(await page.evaluate(()=>document.activeElement.id),'anchor-chapter-previous');
    // Inside a chapter the button goes back to its own opening first.
    await seek(page,openings[2]+61);
    assert.deepEqual(await current(page),['cleveland-county']);
    await previous(page).click();await atSecond(page,openings[2]);
    await seek(page,openings[2]-1);
    assert.deepEqual(await current(page),['mcclain-county']);
    await page.getByRole('button',{name:'Go to Oklahoma County',exact:true}).click();await atSecond(page,openings[3]);
    assert.deepEqual(await current(page),['oklahoma-county']);
    // The row the chapter opens on is the one the list of rows marks.
    assert.deepEqual(await page.locator('#anchor-rows > li[aria-current="true"]').evaluateAll(nodes=>nodes.map(node=>node.dataset.row)),['row-10']);

    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    const boxes=await section.locator('button,li,a').evaluateAll(nodes=>nodes.map(node=>{const box=node.getBoundingClientRect();return [box.left>=0,box.right<=innerWidth,node.tagName!=='BUTTON'||box.height>=44];}));
    assert.ok(boxes.length>=12&&boxes.every(box=>box.every(Boolean)),JSON.stringify(boxes));
    // No size, no scale and no wind stands in the section, because the package holds none for a segment.
    assert.doesNotMatch(await section.innerText(),/\b(yards?|miles?|width|wind|F[0-5])\b/i);
    assert.deepEqual(errors,[]);
  });
}

test('A chapter link opens the replay inside its chapter and the browser history steps back through them',async t=>{
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  const opening=secondsOf(history.chapters[1].utc,clock.start_utc);
  await opened(page,`event=${A9}&t=${opening+30}`);
  assert.deepEqual(await current(page),['mcclain-county']);
  await next(page).press('Enter');await atSecond(page,secondsOf(history.chapters[2].utc,clock.start_utc));
  await page.goBack();await atSecond(page,opening+30);
  assert.deepEqual(await current(page),['mcclain-county']);
});

test('A package whose first chapter opens late says that none has opened yet',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:900}});
  await serve(page,{...plain.bundle,history:{...authored,chapters:authored.chapters.slice(1),injured:authored.injured.slice(0,1)}});
  await opened(page,'event=synthetic-survey');
  assert.deepEqual(await current(page),[]);
  assert.equal(await page.locator('#anchor-chapter-now').textContent(),'No chapter has opened at this time.');
  assert.deepEqual([await previous(page).isDisabled(),await next(page).isDisabled()],[true,false]);
  assert.equal(await page.locator('#anchor-injured-help').textContent(),'The count is shown with the place that prints it.');
  await seek(page,120);
  assert.deepEqual(await current(page),['second-segment']);
});

test('With one chapter that opens at the start the focus moves to its own button',async t=>{
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  await serve(page,{...plain.bundle,history:{...authored,chapters:authored.chapters.slice(0,1)}});
  await opened(page,'event=synthetic-survey&t=60');
  assert.deepEqual([await previous(page).isDisabled(),await next(page).isDisabled()],[false,true]);
  await previous(page).press('Enter');await atSecond(page,0);
  assert.deepEqual([await previous(page).isDisabled(),await next(page).isDisabled()],[true,true]);
  assert.equal(await page.evaluate(()=>document.activeElement.textContent),`Go to ${authored.chapters[0].title}`);
});

test('A package with no chapters shows no chapter section',async t=>{
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  await serve(page,plain.bundle);
  await opened(page,'event=synthetic-survey');
  assert.equal(await page.locator('#anchor-chapters-section').isHidden(),true);
  assert.equal(await page.locator('#anchor-chapters > li').count(),0);
});

test('A chapter between two pins never reaches the page',async t=>{
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  await serve(page,{...plain.bundle,history:{...authored,chapters:authored.chapters.map((chapter,position)=>position===1?{...chapter,utc:'2000-01-01T00:03:00Z'}:chapter)}});
  await page.goto(base+'/reconstruction.html?event=synthetic-survey');
  await page.locator('#replay-error').waitFor({state:'visible'});
  assert.equal(await page.locator('#replay-error').textContent(),'A chapter begins on the printed minute of a pinned row.');
  assert.equal(await page.locator('#anchor-replay').isHidden(),true);
});
