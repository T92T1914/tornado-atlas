import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';

// A replay on survey time anchors, in its own scene. The first package is an
// authored fixture, served in place of the published index, and nothing in it
// is a historical record. The second is the published Bridge Creek and Moore
// package. Every expectation here is read from the package files, never from
// the page modules, so a change to how the page counts time cannot hide.
const synthetic=JSON.parse(readFileSync(new URL('../fixtures/survey-anchors-synthetic.json',import.meta.url),'utf8'));
const index=JSON.parse(readFileSync(new URL('../../web/events.json',import.meta.url),'utf8'));
const bytes=Buffer.from(JSON.stringify(synthetic.bundle)+'\n','utf8');
const manifest={...synthetic.config,bundle_sha256:createHash('sha256').update(bytes).digest('hex')};
const A9='bridge-creek-moore-1999';
const published={config:JSON.parse(readFileSync(new URL(`../../web/events/${A9}.json`,import.meta.url),'utf8')),
  bundle:JSON.parse(readFileSync(new URL(`../../web/events/${A9}-bundle.json`,import.meta.url),'utf8'))};

async function serve(page,{bundle=bytes,config=manifest}={}){
  const json=body=>route=>route.fulfill({contentType:'application/json',body});
  await page.route(url=>url.pathname.endsWith('/events.json'),json(JSON.stringify({...index,events:[...index.events,synthetic.entry]})));
  await page.route(url=>url.pathname.endsWith('/events/synthetic-survey.json'),json(JSON.stringify(config)));
  await page.route(url=>url.pathname.endsWith('/fixture/survey.json'),json(bundle));
}
// What a package says, worked out here from its own fields.
function facts({config,bundle}){
  const start=Date.parse(config.clock.start_utc);
  const seconds=utc=>(Date.parse(utc)-start)/1000;
  const rows=bundle.anchor_rows.rows;
  // A radar point of a version 4 package is a Point too, and it is no pin.
  const pins=bundle.geometry.features.filter(feature=>feature.properties.role==='estimated_anchor_position').map(feature=>({...feature.properties,
    coordinates:feature.geometry.coordinates,seconds:seconds(feature.properties.utc),printed:rows.find(row=>row.id===feature.properties.row)}));
  return {rows,pins,seconds,stretches:rows.filter(row=>row.placement==='stretch'),notes:bundle.clock_notes.notes,duration:seconds(config.clock.end_utc)};
}
async function opened(page,query){
  await page.goto(base+'/reconstruction.html?'+query);
  await page.locator('#anchor-replay').waitFor({state:'visible'});
  await page.waitForFunction(()=>document.getElementById('anchor-scene').dataset.pinsInView!==undefined);
}
async function seek(page,seconds){
  await page.locator('#anchor-time').evaluate((node,value)=>{node.value=String(value);node.dispatchEvent(new Event('input',{bubbles:true}));},seconds);
  await page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),seconds);
  return {state:await page.locator('#anchor-scene').evaluate(node=>({...node.dataset})),status:await page.locator('#anchor-status').textContent()};
}
const named=row=>`${row.label}, ${row.place_as_printed}, printed ${row.time_as_printed}`;
// A sentence ends on one period. A locator that ends on a quoted period keeps it and gets no second one.
const closed=words=>/\."*$/.test(words)?words:words+'.';
// The sentences of a source stand in quotation marks, and a printed figure of a conflict does not.
async function quoted(page,scope){
  return page.locator(scope+' .anchor-note').evaluateAll(nodes=>nodes.map(node=>[node.dataset.note,[...node.querySelectorAll('q')].map(mark=>mark.textContent)]));
}
// A quotation mark is drawn before each such sentence: the element opens with one, and no rule turns the marks off
// or leaves them empty.
const marksDrawn=(page,scope)=>page.locator(scope+' q').evaluateAll(nodes=>nodes.map(node=>
  !['none','normal','""'].includes(getComputedStyle(node,'::before').content)&&!/^(none|(""\s*)+)$/.test(getComputedStyle(node).quotes)));
const statementsOf=notes=>notes.map(note=>[note.id,note.kind==='source_statement'?note.values.map(value=>value.value):[]]);
const visibleNotes=page=>page.locator('#anchor-notes .anchor-note:visible').evaluateAll(nodes=>nodes.map(node=>node.dataset.note));
async function noteText(page,id){return (await page.locator(`#anchor-notes .anchor-note[data-note="${id}"]`).innerText()).replace(/\s+/g,' ');}
async function noFunnel(page){
  // The scene of published minute positions, with its funnel and its width labels, never opens.
  assert.equal(await page.locator('#replay-content').isHidden(),true);
  for(const id of ['replay-scene','replay-funnel-label','replay-width-label','replay-estimate-label','replay-funnel','replay-appearance','replay-play']){
    // Each of them is in the page and hidden. A missing one would prove nothing.
    assert.equal(await page.locator('#'+id).count(),1,id);
    assert.equal(await page.locator('#'+id).isVisible(),false,id);
  }
  assert.equal(await page.locator('#anchor-replay canvas').count(),1);
  assert.equal(await page.locator('#anchor-replay img,#anchor-replay video').count(),0);
  assert.match(await page.locator('#anchor-replay .anchor-boundary').textContent(),/The marker has no size and shows no funnel, no width and no wind\./);
}
// The scene is drawn: some of its pixels differ from its ground.
async function drawn(page){
  return page.locator('#anchor-scene').evaluate(canvas=>{
    const context=canvas.getContext('2d'),{data}=context.getImageData(0,0,canvas.width,canvas.height);
    let other=0;
    for(let i=4;i<data.length;i+=4)if(data[i]!==data[0]||data[i+1]!==data[1]||data[i+2]!==data[2])other+=1;
    return other;
  });
}

for(const width of [390,1280]){
  test(`A survey anchor fixture opens in its own scene and labels every basis ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    const errors=[];page.on('pageerror',error=>errors.push(error.message));
    await serve(page);
    await opened(page,'event=synthetic-survey');
    const {rows,pins}=facts({config:synthetic.config,bundle:synthetic.bundle});
    assert.equal(await page.locator('#replay-error').isHidden(),true);
    assert.equal(await page.locator('#replay-event').inputValue(),'synthetic-survey');
    assert.equal(await page.locator('#replay-title').textContent(),'Synthetic survey fixture: survey time replay');
    assert.equal(await page.locator('#replay-eyebrow').textContent(),'PUBLISHED DAMAGE OUTLINE / ESTIMATED TIME ANCHORS');
    assert.doesNotMatch(await page.locator('.replay-intro').textContent(),/published center positions|reconstruction/i);
    assert.equal(await page.title(),'Synthetic survey fixture survey time replay | Tornado Atlas');
    await noFunnel(page);
    // Every printed row is listed with its own words, and each one says estimate.
    const listed=await page.locator('#anchor-rows > li').evaluateAll(nodes=>nodes.map(node=>({row:node.dataset.row,placement:node.dataset.placement,
      basis:node.querySelector('.anchor-basis').textContent,text:node.innerText.replace(/\s+/g,' ')})));
    assert.deepEqual(listed.map(item=>[item.row,item.placement,item.basis.toLowerCase()]),rows.map(row=>[row.id,row.placement,'estimate']));
    for(const [position,row] of rows.entries()){
      assert.ok(listed[position].text.includes(`${row.place_as_printed}. Printed time ${row.time_as_printed}.`),row.id);
      assert.ok(listed[position].text.includes(`Printed in: ${closed(row.locator)}`),row.id);
    }
    // A note is headed one level under the heading of its section, and only a statement is quoted.
    assert.equal(await page.locator('#anchor-notes .anchor-note > h3').count(),synthetic.bundle.clock_notes.notes.length);
    assert.equal(await page.locator('#anchor-notes h4').count(),0);
    assert.deepEqual(await quoted(page,'#anchor-notes'),statementsOf(synthetic.bundle.clock_notes.notes));
    // The menu marks this page by a name that fits any storm, and the skip link names what it skips to.
    assert.deepEqual(await page.locator('.museum-nav a[aria-current="page"]').allTextContents(),['Storm replay and chronology']);
    assert.equal(await page.locator('a.skip').textContent(),'Skip to the replay');
    // At the first second of a pin's printed minute the position is that pin and an estimate.
    for(const pin of pins){
      const {state,status}=await seek(page,pin.seconds);
      assert.equal(state.basis,'estimate',pin.row);
      assert.equal(state.row,pin.row);
      assert.equal(state.marker,pin.coordinates.map(value=>value.toFixed(7)).join(','));
      assert.equal(Number(state.alongM),pin.along_m);
      assert.ok(status.startsWith(`${named(pin.printed)}. Estimate: `),status);
      assert.doesNotMatch(status,/observed|surveyed|measured/i);
    }
    // One second later, and at every second between two pins, it is interpolation between the two.
    for(const [position,pin] of pins.slice(0,-1).entries()){
      const next=pins[position+1];
      for(const seconds of [pin.seconds+1,(pin.seconds+next.seconds)/2,next.seconds-1]){
        const {state,status}=await seek(page,seconds);
        assert.equal(state.basis,'interpolation',`${pin.row} ${seconds}`);
        assert.equal(state.row,'');
        assert.deepEqual([state.from,state.to],[pin.row,next.row]);
        assert.ok(status.startsWith(`Interpolation: the position is interpolated between ${pin.printed.label} (printed ${pin.printed.time_as_printed}) and ${next.printed.label} (printed ${next.printed.time_as_printed})`),status);
        assert.doesNotMatch(status,/observed|surveyed|measured|Estimate:/i);
      }
    }
    // Halfway through the first leg the marker is halfway along it, on the midline of the fixture.
    const half=await seek(page,60);
    assert.equal(Number(half.state.alongM),750);
    assert.equal(half.state.marker,'0.0075000,0.0050000');
    // Inside the stretch the row is named with its printed time, and its note shows every value.
    const inside=await seek(page,240);
    assert.ok(inside.status.includes('The marker is inside the stretch of Row 2, Synthetic place Row 2, printed 0004. That row has no pinned position.'),inside.status);
    assert.deepEqual(await visibleNotes(page),['row-2-time','how-timed']);
    assert.equal(await noteText(page,'row-2-time'),'Synthetic place Row 2 SOURCES DIFFER 0004 Synthetic table, page 1 About 0005 Synthetic paper, page 2');
    assert.equal(await noteText(page,'how-timed'),'How the times were made SOURCE STATEMENT The synthetic table states no margin. Synthetic quotation. Synthetic paper, page 3');
    assert.equal(await page.locator('#anchor-rows > li[aria-current="true"]').getAttribute('data-row'),'row-2');
    // Between the start and the first row the note about the start shows, and the stretch note does not.
    await seek(page,30);
    assert.deepEqual(await visibleNotes(page),['start-time','how-timed']);
    assert.equal(await noteText(page,'start-time'),'Start SOURCES DIFFER 0000 Synthetic table, page 1 0001 Synthetic paper, page 2');
    await seek(page,500);
    assert.deepEqual(await visibleNotes(page),['how-timed']);
    // The scene holds the whole outline, every pin, the stretch and the marker.
    const scene=await page.locator('#anchor-scene').evaluate(node=>({...node.dataset}));
    assert.deepEqual([scene.outlineInView,scene.pinsInView,scene.stretches,scene.markerInView],['true',String(pins.length),'1','true']);
    assert.ok(await drawn(page)>500);
    // A narrow scene writes no label beside a pin. The list under it carries every row.
    if(width===390)assert.equal(scene.pinLabels,'0');else assert.ok(Number(scene.pinLabels)>=pins.length-1,scene.pinLabels);
    assert.equal(await page.locator('#anchor-legend').innerText().then(text=>/Midline computed by Tornado Atlas\. It is not a surveyed center line/.test(text)),true);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    assert.deepEqual(errors,[]);
  });

  test(`The Bridge Creek and Moore replay shows every pin as an estimate and every note ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    const errors=[];page.on('pageerror',error=>errors.push(error.message));
    await opened(page,'event='+A9);
    const {rows,pins,stretches,notes,seconds,duration}=facts(published);
    assert.deepEqual([rows.length,pins.length,stretches.map(row=>row.id)],[15,13,['row-2','row-12']]);
    assert.equal(await page.locator('#replay-title').textContent(),'Bridge Creek and Moore · 1999: survey time replay');
    assert.equal(await page.locator('#replay-documentary').getAttribute('href'),'bridge-creek-moore.html');
    assert.equal(await page.locator('#replay-documentary').textContent(),'Read the page of printed times for Bridge Creek and Moore · 1999');
    assert.equal(await page.locator('#anchor-time').getAttribute('max'),String(duration));
    assert.equal(await page.locator('#replay-eyebrow').textContent(),'PUBLISHED DAMAGE OUTLINE / ESTIMATED TIME ANCHORS');
    assert.doesNotMatch(await page.locator('.replay-intro').textContent(),/published center positions|reconstruction/i);
    assert.deepEqual(await page.locator('.museum-nav a[aria-current="page"]').allTextContents(),['Storm replay and chronology']);
    assert.equal(await page.locator('a.skip').textContent(),'Skip to the replay');
    await noFunnel(page);
    const listed=await page.locator('#anchor-rows > li').evaluateAll(nodes=>nodes.map(node=>({row:node.dataset.row,
      basis:node.querySelector('.anchor-basis').textContent,text:node.innerText.replace(/\s+/g,' ')})));
    assert.deepEqual(listed.map(item=>[item.row,item.basis.toLowerCase()]),rows.map(row=>[row.id,'estimate']));
    for(const [position,row] of rows.entries()){
      assert.ok(listed[position].text.includes(`${row.place_as_printed}. Printed time ${row.time_as_printed}.`),row.id);
      assert.ok(listed[position].text.includes(row.reference),row.id);
      assert.ok(listed[position].text.includes(`Printed in: ${closed(row.locator)}`),row.id);
      assert.doesNotMatch(listed[position].text,/\.\.|\."\./,row.id);
      assert.doesNotMatch(listed[position].text,/observed|surveyed position|measured/i);
    }
    // A stretch has no pin. Its row still shows the clock label of its printed minute, 2347 and 0040 UTC.
    assert.deepEqual(stretches.map(row=>row.time_as_printed),['2347','0040']);
    for(const [row,label] of [['row-2','6:47 PM CDT'],['row-12','7:40 PM CDT']])
      assert.ok(listed.find(entry=>entry.row===row).text.includes(`Clock label ${label}.`),row);
    assert.equal(await page.locator('#anchor-notes .anchor-note > h3').count(),notes.length);
    assert.deepEqual(await quoted(page,'#anchor-notes'),statementsOf(notes));
    assert.equal((await quoted(page,'#anchor-notes')).flatMap(([,marks])=>marks).length,3);
    assert.deepEqual(await marksDrawn(page,'#anchor-notes'),[true,true,true]);
    // The notice and the layout of this replay have classes of their own. The tests of the El Reno replay
    // select its notice and its layout by class, and each of those classes stays on one element of the page.
    assert.deepEqual(await page.evaluate(()=>['.replay-boundary','.replay-layout','.anchor-boundary','.anchor-layout'].map(selector=>document.querySelectorAll(selector).length)),[1,1,1,1]);
    assert.deepEqual(await page.locator('.anchor-boundary').evaluate(node=>{const style=getComputedStyle(node);return [style.borderLeftStyle,style.paddingLeft];}),['solid','20px']);
    assert.equal(await page.locator('.anchor-layout').evaluate(node=>getComputedStyle(node).display),'grid');
    // The scene and the clock stand beside the scene controls on a wide page and above them on a narrow one.
    assert.equal(await page.locator('.anchor-layout').evaluate(node=>getComputedStyle(node).gridTemplateColumns.split(' ').length),width===390?1:2);
    // The footer of the shared page speaks of this replay and not of a reconstruction.
    assert.equal(await page.locator('#replay-footer-note').textContent(),'A published damage outline with estimated time anchors. No funnel, no width and no wind.');
    assert.doesNotMatch(await page.locator('main').innerText()+await page.locator('footer').innerText(),/reconstruction/i);
    // The legend names the filled pin the scene draws beside the marker.
    assert.match(await page.locator('#anchor-legend').innerText(),/Pinned row beside the marker, or the row the marker is on/);
    for(const pin of pins){
      const item=listed.find(entry=>entry.row===pin.row);
      assert.ok(item.text.includes(`Clock label ${pin.display_time}.`),pin.row);
      const {state,status}=await seek(page,pin.seconds);
      assert.deepEqual([state.basis,state.row],['estimate',pin.row]);
      assert.equal(state.marker,pin.coordinates.map(value=>value.toFixed(7)).join(','));
      assert.ok(status.startsWith(`${named(pin.printed)}. Estimate: `),status);
      assert.doesNotMatch(status,/observed/i);
      assert.equal(await page.locator('#anchor-clock').textContent(),`${pin.display_time.replace(/^(\d+:\d\d) /,'$1:00 ')} · ${pin.utc.slice(11,19)} UTC`);
    }
    for(const [position,pin] of pins.slice(0,-1).entries()){
      const next=pins[position+1];
      for(const moment of [pin.seconds+1,Math.floor((pin.seconds+next.seconds)/2),next.seconds-1]){
        const {state,status}=await seek(page,moment);
        assert.deepEqual([state.basis,state.row,state.from,state.to],['interpolation','',pin.row,next.row],String(moment));
        assert.ok(status.startsWith(`Interpolation: the position is interpolated between ${pin.printed.label} (printed ${pin.printed.time_as_printed}) and ${next.printed.label} (printed ${next.printed.time_as_printed})`),status);
        assert.doesNotMatch(status,/observed|Estimate:/i);
        // Between two pins the marker is the same share of the way along the midline as of the way through the time.
        const along=pin.along_m+(next.along_m-pin.along_m)*(moment-pin.seconds)/(next.seconds-pin.seconds);
        assert.ok(Math.abs(Number(state.alongM)-along)<0.002,`${moment}: ${state.alongM} against ${along}`);
      }
    }
    // One row is held against the paper and not against the package. Table 2 of Speheger and
    // colleagues prints 0002 UTC for Newcastle, 36 minutes after the start their Table 1 prints.
    const newcastle=await seek(page,2160);
    assert.deepEqual([newcastle.state.basis,newcastle.state.row],['estimate','row-4']);
    assert.ok(newcastle.status.startsWith('Row 4, Newcastle (near Interstate 44 and State Highway 76), printed 0002. Estimate: '),newcastle.status);
    assert.equal(await page.locator('#anchor-clock').textContent(),'7:02:00 PM CDT · 00:02:00 UTC');
    assert.equal((await seek(page,2220)).state.basis,'interpolation');
    // Each stretch holds the marker at its printed minute and is named there with its printed time.
    for(const row of stretches){
      const {state,status}=await seek(page,seconds(row.utc));
      assert.equal(state.basis,'interpolation',row.id);
      assert.ok(Number(state.alongM)>=row.range_m[0]&&Number(state.alongM)<=row.range_m[1],row.id);
      assert.ok(status.includes(`The marker is inside the stretch of ${named(row)}. That row has no pinned position. The stretch is placed from this feature: ${closed(row.reference)}`),status);
    }
    // Row 2 names an area. Its stretch is what the outer limit of the 2010 Census town encloses, and the status says so.
    const bridgeCreek=await seek(page,21*60);
    assert.ok(bridgeCreek.status.includes('inside the stretch of Row 2, Bridge Creek, printed 2347. That row has no pinned position. '
      +'The stretch is placed from this feature: Outer limit of the Bridge Creek town in the place file of the 2010 Census, the part of the midline that limit encloses.'),bridgeCreek.status);
    assert.doesNotMatch(bridgeCreek.status,/inside the town boundary/i);
    // The status is far longer inside the stretch. The scene stands above it and does not move.
    const top=()=>page.locator('#anchor-scene').evaluate(node=>Math.round(node.getBoundingClientRect().top+scrollY));
    const insideTop=await top(),insideLength=bridgeCreek.status.length;
    const outside=await seek(page,10*60);
    assert.ok(insideLength>outside.status.length+150,`${insideLength} against ${outside.status.length}`);
    assert.equal(await top(),insideTop);
    assert.ok(await page.locator('#anchor-status').evaluate(node=>node.getBoundingClientRect().top>document.getElementById('anchor-scene').getBoundingClientRect().bottom));
    // Every note shows every value with its locator at a second its rule names, and no value is preferred.
    const when=note=>note.shown.when==='always'?600:note.shown.when==='between_rows'?
      Math.floor((seconds(rows.find(row=>row.id===note.shown.from).utc)+seconds(rows.find(row=>row.id===note.shown.to).utc))/2):
      seconds(rows.find(row=>row.id===note.shown.row).utc);
    for(const note of notes){
      await seek(page,when(note));
      assert.ok((await visibleNotes(page)).includes(note.id),note.id);
      const text=await noteText(page,note.id);
      assert.ok(text.startsWith(note.quantity),note.id);
      for(const value of note.values)assert.ok(text.includes(`${value.value} ${value.locator}`.replace(/\s+/g,' ')),`${note.id}: ${value.value}`);
      if(note.statement!==null)assert.ok(text.includes(note.statement),note.id);
      assert.doesNotMatch(text,/preferred|correct|adopted/i);
    }
    await seek(page,3000);
    assert.deepEqual(await visibleNotes(page),notes.filter(note=>note.shown.when==='always').map(note=>note.id));
    const scene=await page.locator('#anchor-scene').evaluate(node=>({...node.dataset}));
    assert.deepEqual([scene.outlineInView,scene.pinsInView,scene.stretches,scene.markerInView],['true','13','2','true']);
    assert.ok(await drawn(page)>500);
    if(width===390)assert.equal(scene.pinLabels,'0');else assert.ok(Number(scene.pinLabels)>=8,scene.pinLabels);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    assert.deepEqual(errors,[]);
  });
}

test('The Bridge Creek and Moore replay plays, pauses, links a moment and steps to a row',async t=>{
  const page=await fixture(t);
  const {pins,seconds,rows}=facts(published);
  const row2=rows.find(row=>row.id==='row-2');
  await opened(page,`event=${A9}&t=${seconds(row2.utc)}`);
  assert.equal(await page.locator('#anchor-scene').getAttribute('data-second'),String(seconds(row2.utc)));
  assert.equal(await page.locator('#anchor-rate').inputValue(),'60');
  assert.ok((await page.locator('#anchor-status').textContent()).includes('inside the stretch of Row 2, Bridge Creek, printed 2347'));
  // A row's button moves the clock to the first second of its printed minute and writes the link.
  await page.locator('#anchor-rows > li[data-row="row-8"] button').click();
  const row8=pins.find(pin=>pin.row==='row-8');
  await page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),row8.seconds);
  assert.equal(new URL(page.url()).searchParams.get('t'),String(row8.seconds));
  assert.equal(new URL(await page.locator('#anchor-link').evaluate(node=>node.href)).searchParams.get('t'),String(row8.seconds));
  await page.goBack();
  await page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),seconds(row2.utc));
  // Playing moves the clock forward, and pausing holds it.
  await page.locator('#anchor-play').click();
  assert.equal(await page.locator('#anchor-play').textContent(),'Pause timeline');
  await page.waitForFunction(value=>Number(document.getElementById('anchor-scene').dataset.second)>value+60,seconds(row2.utc));
  await page.locator('#anchor-play').click();
  assert.equal(await page.locator('#anchor-play').textContent(),'Play timeline');
  const held=await page.locator('#anchor-scene').getAttribute('data-second');
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  assert.equal(await page.locator('#anchor-scene').getAttribute('data-second'),held);
  // The keyboard turns the scene, and Home restores the whole outline.
  await page.locator('#anchor-scene').focus();
  await page.keyboard.press('ArrowRight');
  assert.equal(await page.locator('#anchor-azimuth').inputValue(),'5');
  // A key held with Control is left to the browser, which zooms the page with it. The same key alone zooms the scene.
  const distance=await page.locator('#anchor-distance').inputValue();
  const left=await page.locator('#anchor-scene').evaluate(node=>{
    const event=new KeyboardEvent('keydown',{key:'=',ctrlKey:true,bubbles:true,cancelable:true});
    node.dispatchEvent(event);return !event.defaultPrevented;
  });
  assert.equal(left,true);
  assert.equal(await page.locator('#anchor-distance').inputValue(),distance);
  await page.keyboard.press('Equal');
  assert.ok(Number(await page.locator('#anchor-distance').inputValue())<Number(distance));
  await page.keyboard.press('Home');
  assert.equal(await page.locator('#anchor-azimuth').inputValue(),'0');
  await page.waitForFunction(()=>document.getElementById('anchor-scene').dataset.outlineInView==='true');
  // A view nobody has turned is fitted again when the scene narrows, so the whole outline stays in it.
  await page.setViewportSize({width:390,height:900});
  await page.waitForFunction(()=>{
    const scene=document.getElementById('anchor-scene');
    return scene.getBoundingClientRect().width<400&&scene.dataset.outlineInView==='true'&&scene.dataset.pinsInView==='13'&&scene.dataset.pinLabels==='0';
  });
  // A view a visitor has turned is kept through a change of size.
  await page.locator('#anchor-scene').focus();
  await page.keyboard.press('ArrowLeft');
  const turned=await page.locator('#anchor-distance').inputValue();
  await page.setViewportSize({width:1280,height:900});
  await page.waitForFunction(()=>document.getElementById('anchor-scene').getBoundingClientRect().width>600&&Number(document.getElementById('anchor-scene').dataset.pinLabels)>0);
  assert.equal(await page.locator('#anchor-distance').inputValue(),turned);
  assert.equal(await page.locator('#anchor-azimuth').inputValue(),'-5');
});

test('The speed control shows the rate the clock starts with when a browser restores another choice',async t=>{
  const page=await fixture(t);
  // A browser that restores a form after a reload hands the page its control with another option chosen.
  await page.route(url=>url.pathname.endsWith('/reconstruction.html'),async route=>{
    const response=await route.fetch(),html=await response.text();
    const restored=html.replace(/(<select id="anchor-rate">.*?)<option value="15">(.*?)<option value="60" selected>/s,'$1<option value="15" selected>$2<option value="60">');
    assert.notEqual(restored,html,'The restored choice was written into the page');
    await route.fulfill({response,body:restored});
  });
  await opened(page,'event='+A9);
  assert.equal(await page.locator('#anchor-rate').inputValue(),'60');
  assert.deepEqual(await page.locator('#anchor-rate option:checked').evaluateAll(nodes=>nodes.map(node=>node.value)),['60']);
});

// The swatch of the filled pin is filled with the color of the text, and the swatch of the open pin is not.
// In forced colors that color is a system color, which the browser leaves in place.
async function pinSwatches(page){
  return page.evaluate(()=>{
    const fill=selector=>getComputedStyle(document.querySelector(selector)).backgroundColor;
    const probe=document.createElement('span');probe.style.cssText='forced-color-adjust:none;color:CanvasText';document.body.append(probe);
    const ink=document.createElement('span');ink.style.color='var(--text)';document.body.append(ink);
    return {open:fill('#anchor-legend .anchor-key-pin:not(.anchor-key-beside)'),filled:fill('#anchor-legend .anchor-key-beside'),
      text:getComputedStyle(ink).color,systemText:getComputedStyle(probe).color};
  });
}
test('The legend fills the swatch of the filled pin and leaves the swatch of the open pin empty',async t=>{
  const page=await fixture(t);
  await opened(page,'event='+A9);
  const {open,filled,text}=await pinSwatches(page);
  assert.match(open,/^rgba\(\d+, \d+, \d+, 0\)$/);
  // The fill is the color of the text of the page, the color the scene draws a pin in, and it is opaque.
  assert.match(filled,/^rgb\(/);
  assert.equal(filled,text);
});
test('The legend keeps its filled pin apart from its open pin in forced colors',
  {skip:process.env.ATLAS_BROWSER_ENGINE==='webkit'?'This WebKit fixture cannot emulate forced colors':false},async t=>{
  const page=await fixture(t,{forcedColors:'active'});
  await opened(page,'event='+A9);
  const {open,filled,systemText}=await pinSwatches(page);
  assert.equal(filled,systemText);
  assert.notEqual(filled,open);
});
test('The notice above the survey scene has a border on every side in forced colors',
  {skip:process.env.ATLAS_BROWSER_ENGINE==='webkit'?'This WebKit fixture cannot emulate forced colors':false},async t=>{
  const page=await fixture(t,{forcedColors:'active'});
  await opened(page,'event='+A9);
  // The notice of the El Reno replay has the same border there, from the same rule.
  assert.deepEqual(await page.locator('.anchor-boundary').evaluate(node=>{
    const style=getComputedStyle(node);
    return ['Top','Right','Bottom','Left'].map(side=>[style[`border${side}Style`],style[`border${side}Width`]]);
  }),Array(4).fill(['solid','1px']));
});

test('A reference that ends on a period of its own gets no second one in the row list or beside the clock',async t=>{
  const page=await fixture(t);
  const bundle=structuredClone(synthetic.bundle);
  const row=bundle.anchor_rows.rows.find(candidate=>candidate.placement==='stretch');
  row.reference='Limit of the town, east of Main Rd.';
  const raw=Buffer.from(JSON.stringify(bundle)+'\n','utf8');
  const config={...synthetic.config,bundle_sha256:createHash('sha256').update(raw).digest('hex')};
  await serve(page,{bundle:raw,config});
  await opened(page,'event=synthetic-survey');
  const placed=await page.locator(`#anchor-rows > li[data-row="${row.id}"] .anchor-row-placed`).textContent();
  assert.ok(placed.includes('. Limit of the town, east of Main Rd. '),placed);
  assert.doesNotMatch(placed,/\.\./);
  const {status}=await seek(page,facts({config,bundle}).seconds(row.utc));
  assert.ok(status.endsWith('The stretch is placed from this feature: Limit of the town, east of Main Rd.'),status);
});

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
  assert.equal(await page.locator('#anchor-replay').isHidden(),true);
});

test('A browser that cannot draw the scene is told so in the words of this replay',async t=>{
  const page=await fixture(t);
  await page.addInitScript(()=>{HTMLCanvasElement.prototype.getContext=()=>null;});
  await page.goto(base+'/reconstruction.html?event='+A9);
  const error=page.locator('#replay-error');
  await error.waitFor({state:'visible'});
  assert.equal(await error.textContent(),'The scene cannot start in this browser. The page of printed times remains available.');
  // The opening words were replaced before the scene failed, so none of them describes a replay of published positions.
  assert.equal(await page.locator('#replay-title').textContent(),'Bridge Creek and Moore · 1999: survey time replay');
  assert.doesNotMatch(await page.locator('.replay-intro').textContent(),/published center positions|reconstruction/i);
  assert.equal(await page.locator('#replay-documentary').getAttribute('href'),'bridge-creek-moore.html');
  assert.equal(await page.locator('#replay-content').isHidden(),true);
  assert.equal(await page.locator('#anchor-replay').isHidden(),true);
});

for(const width of [390,1280]){
  test(`The Bridge Creek and Moore page lists every printed row as an estimate and every note ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    await page.goto(base+'/bridge-creek-moore.html');
    const {rows,notes}=facts(published);
    assert.equal(await page.locator('h1').innerText().then(text=>text.replace(/\s+/g,' ')),'Bridge Creek and Moore May 3, 1999');
    const table=await page.locator('#printed-rows tbody tr').evaluateAll(nodes=>nodes.map(node=>({row:node.dataset.row,
      cells:[...node.children].map(cell=>cell.textContent)})));
    assert.deepEqual(table.map(item=>item.row),rows.map(row=>row.id));
    for(const [position,row] of rows.entries()){
      const cells=table[position].cells;
      assert.deepEqual([cells[0],cells[1],cells[2],cells[5]],[row.label,row.place_as_printed,row.time_as_printed,'Estimate']);
      assert.ok(cells[4].includes(row.reference),row.id);
      assert.equal(cells[6],closed(row.locator));
    }
    // The county segments are the chapters of the package, with the counts printed for each.
    const segments=await page.locator('#county-segments #county-segment-rows tbody tr').evaluateAll(nodes=>nodes.map(node=>({id:node.dataset.segment,
      cells:[...node.children].map(cell=>cell.textContent),labels:[...node.children].map(cell=>cell.dataset.label)})));
    assert.deepEqual(segments.map(item=>[item.id,...item.cells.slice(0,3),...item.cells.slice(4)]),published.bundle.history.chapters.map(chapter=>
      [chapter.id,chapter.title,chapter.place_as_printed,`${chapter.begins_as_printed} to ${chapter.ends_as_printed}`,String(chapter.killed),String(chapter.injured),closed(chapter.locator)]));
    assert.deepEqual(segments.map(item=>item.cells[3]),['6:26 PM CDT','7:00 PM CDT','7:12 PM CDT','7:30 PM CDT']);
    assert.deepEqual(segments[0].labels,['County','Places as printed','Times as printed, in CST','Clock label at the start','Killed','Injured','Printed in']);
    assert.equal(await page.locator('.documentary-contents a[href="#county-segments"]').textContent(),'The county segments');
    const text=(await page.locator('#source-differences').innerText()).replace(/\s+/g,' ');
    for(const note of notes)for(const value of note.values)assert.ok(text.includes(`${value.value} ${closed(value.locator)}`.replace(/\s+/g,' ')),`${note.id}: ${value.value}`);
    assert.doesNotMatch(text,/\.\.|\."\./);
    // The notes are styled by a stylesheet this page loads: a card, with each value above the place that prints it.
    const styles=await page.locator('#source-differences .anchor-note').first().evaluate(node=>{
      const of=target=>getComputedStyle(target);
      return [of(node).borderTopStyle,of(node.querySelector('.anchor-note-value')).display,of(node.querySelector('.anchor-note-value')).fontWeight,
        of(node.querySelector('.anchor-note-locator')).display];
    });
    assert.deepEqual(styles,['solid','block','600','block']);
    // A sentence of a paper stands in quotation marks, with the marks drawn. A printed figure does not.
    const marks=await quoted(page,'#source-differences');
    assert.deepEqual(marks,[...statementsOf(notes.filter(note=>note.kind==='source_conflict')),...statementsOf(notes.filter(note=>note.kind==='source_statement'))]);
    assert.deepEqual(await marksDrawn(page,'#source-differences'),[true,true,true]);
    assert.deepEqual(await page.locator('#source-differences :is(h2,h3,h4)').evaluateAll(nodes=>nodes.map(node=>node.localName)),
      ['h2','h3','h3','h3','h3','h3','h3','h4','h4']);
    assert.equal(await page.locator('a.skip').textContent(),'Skip to the printed times');
    assert.doesNotMatch(await page.locator('main').innerText(),/\bobserved\b/i);
    assert.equal(await page.locator('.documentary-intro .anchor-replay-link a').getAttribute('href'),'reconstruction.html?event='+A9);
    // The menu lists the page, and the laboratory links carry no event the laboratory does not hold.
    const menu=await page.locator('.museum-nav a').evaluateAll(links=>links.map(link=>[link.getAttribute('href'),link.textContent.trim(),link.getAttribute('aria-current')]));
    assert.ok(menu.some(([href,label,current])=>href==='bridge-creek-moore.html'&&label==='Bridge Creek and Moore · 1999'&&current==='page'));
    assert.ok(menu.some(([href])=>href==='study.html')&&menu.some(([href])=>href==='wind.html'));
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    await page.locator('.documentary-intro .anchor-replay-link a').click();
    await page.locator('#anchor-replay').waitFor({state:'visible'});
    assert.equal(await page.locator('#replay-event').inputValue(),A9);
  });
}

// The Linux runners draw wider fonts than a desktop browser, and a line that fits here can
// overflow there. A wide font at doubled text stands in for them, as it does for the headers.
test('The Bridge Creek and Moore page and replay fit 320 CSS pixels at doubled text in a wide font',async t=>{
  const page=await fixture(t,{viewport:{width:320,height:900}});
  for(const route of ['bridge-creek-moore.html','reconstruction.html?event='+A9+'&t=1260']){
    await page.goto(base+'/'+route);
    if(route.startsWith('reconstruction'))await page.locator('#anchor-replay').waitFor({state:'visible'});
    await page.addStyleTag({content:'*{font-family:Verdana,"DejaVu Sans",sans-serif!important}'});
    const width=await page.evaluate(()=>{
      const nodes=[document.body,...document.body.querySelectorAll('*')];
      const sizes=nodes.map(node=>parseFloat(getComputedStyle(node).fontSize));
      nodes.forEach((node,index)=>{node.style.fontSize=sizes[index]*2+'px';});
      return document.documentElement.scrollWidth;
    });
    assert.ok(width<=321,route+' is '+width+' CSS pixels wide');
  }
});
