import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';

// The radar points of a version 4 replay, in the scene, in the list under it
// and on the page of the event. A radar point is the middle of a velocity
// signature in one sweep of one radar and no position of a storm. Every
// expectation here is read from the package files and from the design note,
// never from the page modules. What the scene draws is read from the calls
// the page makes on its canvas, so a line between two points or a point for a
// sweep in doubt cannot hide behind a record the page writes about itself.
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),'utf8'));
const index=read('../../web/events.json');
const A9='bridge-creek-moore-1999';
const published={config:read(`../../web/events/${A9}.json`),bundle:read(`../../web/events/${A9}-bundle.json`)};
// Two authored fixtures. Nothing in them is a historical record or a radar reading.
const radarFixture=read('../fixtures/radar-track-synthetic.json');
const plainFixture=read('../fixtures/survey-anchors-synthetic.json');
const note=readFileSync(new URL('../../docs/bridge-creek-moore-radar-track.md',import.meta.url),'utf8').replace(/\s+/g,' ');
// The legend as the design note quotes it, and the text on the archive as the note describes it.
const LEGEND='Radar track of the parent circulation. KTLX, lowest sweep. A rule of the museum places each point halfway between the two radar gates, less than 1.85 km apart, whose velocities differ most near the damage path, at the height given. It is not a position of the tornado.';
const ARCHIVE='The archive holds no KTLX volume between 23:00:52 and 23:16:33 UTC. The files of 22:44:04 and 23:00:52 UTC are cut short. A sweep the method leaves in doubt has no point.';
// A velocity, a velocity difference or a wind speed would be a number with one of these units.
const SPEED=/\d\s*(m per second|m\/s|mph|km\/h|knots|kt)\b/i;

const tens=metres=>`${(Math.round(metres/10)*10).toLocaleString('en-US')} m`;
const whole=metres=>metres.toLocaleString('en-US');
const nameTime=name=>`${name.slice(-6,-4)}:${name.slice(-4,-2)}:${name.slice(-2)}`;
// What a package says of its radar points, worked out here from its own fields.
function facts({config,bundle}){
  const start=Date.parse(config.clock.start_utc),duration=(Date.parse(config.clock.end_utc)-start)/1000;
  const entries=bundle.radar_track.entries;
  const points=entries.filter(entry=>entry.result==='placed').map(entry=>({volume:entry.volume,time:`${entry.center.utc.slice(11,19)} UTC`,
    seconds:(Date.parse(entry.center.utc)-start)/1000,height:tens(entry.center.height_above_antenna_m),width:tens(entry.center.beam_width_m),
    longitude:entry.center.coordinates[0],latitude:entry.center.coordinates[1]}));
  return {entries,points,inside:points.filter(point=>point.seconds>=0&&point.seconds<=duration),duration,
    without:entries.filter(entry=>entry.result!=='placed').map(entry=>entry.volume)};
}
const label=point=>`${point.time}, beam center ${point.height}, width ${point.width}`;

// Runs in the page before its scripts. It keeps the paths and the words of the
// newest frame of the scene. The scene begins every frame by filling its ground.
function recordScene(){
  const proto=CanvasRenderingContext2D.prototype,frame={paths:[],texts:[],places:[]};
  let steps=[];
  const wrap=(name,keep)=>{
    const original=proto[name];
    proto[name]=function(...values){if(this.canvas.id==='anchor-scene')keep(this,values);return original.apply(this,values);};
  };
  wrap('fillRect',(context,[x,y])=>{if(x===0&&y===0){frame.paths=[];frame.texts=[];frame.places=[];}});
  wrap('beginPath',()=>{steps=[];});
  wrap('moveTo',(context,[x,y])=>{steps.push(['M',x,y]);});
  wrap('lineTo',(context,[x,y])=>{steps.push(['L',x,y]);});
  wrap('closePath',()=>{steps.push(['Z']);});
  wrap('arc',(context,[x,y,radius])=>{steps.push(['A',x,y,radius]);});
  wrap('stroke',context=>{frame.paths.push({paint:'stroke',style:String(context.strokeStyle),width:context.lineWidth,steps:steps.slice()});});
  wrap('fill',context=>{frame.paths.push({paint:'fill',style:String(context.fillStyle),width:0,steps:steps.slice()});});
  wrap('fillText',(context,[words,x,y])=>{frame.texts.push(String(words));frame.places.push([String(words),x,y,context.measureText(words).width]);});
  window.sceneFrame=frame;
}
async function serve(page,source){
  const bytes=Buffer.from(JSON.stringify(source.bundle)+'\n','utf8');
  const manifest={...source.config,bundle_sha256:createHash('sha256').update(bytes).digest('hex')};
  const json=body=>route=>route.fulfill({contentType:'application/json',body});
  await page.route(url=>url.pathname.endsWith('/events.json'),json(JSON.stringify({...index,events:[...index.events,source.entry]})));
  await page.route(url=>url.pathname.endsWith('/'+source.entry.replay),json(JSON.stringify(manifest)));
  await page.route(url=>url.pathname.endsWith('/'+source.config.bundle),json(bytes));
}
async function opened(page,query){
  await page.addInitScript(recordScene);
  await page.goto(base+'/reconstruction.html?'+query);
  await page.locator('#anchor-replay').waitFor({state:'visible'});
  await page.waitForFunction(()=>document.getElementById('anchor-scene').dataset.pinsInView!==undefined);
}
// The scene at one second of the clock: the record the page writes, and the frame it drew.
async function sceneAt(page,seconds){
  await page.locator('#anchor-time').evaluate((node,value)=>{node.value=String(value);node.dispatchEvent(new Event('input',{bubbles:true}));},seconds);
  await page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),seconds);
  return drawnFrame(page);
}
async function drawnFrame(page){
  // The clock asks for a frame, and the frame is drawn before the second of two animation frames ends.
  await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
  const {state,frame}=await page.evaluate(()=>({state:{...document.getElementById('anchor-scene').dataset},frame:window.sceneFrame}));
  // A radar point is a closed path of four straight sides. Nothing else in the scene has that shape.
  const diamonds=frame.paths.filter(path=>path.steps.map(step=>step[0]).join('')==='MLLLZ').map(path=>{
    const [top,right,bottom,left]=path.steps;
    return {paint:path.paint,style:path.style,width:path.width,x:(left[1]+right[1])/2,y:(top[2]+bottom[2])/2,
      reach:[right[1]-left[1],bottom[2]-top[2],Math.abs(top[1]-bottom[1]),Math.abs(left[2]-right[2])]};
  });
  return {state,diamonds,paths:frame.paths,texts:frame.texts,places:frame.places};
}
// Where a place stands in the scene, worked out here from its coordinates, the box of the outline and the controls of
// the camera. The scene lies on a flat plane, so a height of the beam moves no point.
async function placed(page,config,bundle){
  const ring=bundle.geometry.features.find(feature=>feature.geometry.type==='Polygon').geometry.coordinates[0];
  const middle=[0,1].map(axis=>(Math.min(...ring.map(point=>point[axis]))+Math.max(...ring.map(point=>point[axis])))/2);
  const view=await page.evaluate(()=>{
    const box=document.getElementById('anchor-scene').getBoundingClientRect(),value=id=>Number(document.getElementById(id).value);
    return {width:box.width,height:box.height,azimuth:value('anchor-azimuth'),elevation:value('anchor-elevation'),distance:value('anchor-distance')};
  });
  assert.equal(view.azimuth,0);
  const tilt=view.elevation*Math.PI/180,degree=111.195;
  return ({longitude,latitude})=>{
    const east=(longitude-middle[0])*degree*Math.cos(middle[1]*Math.PI/180),north=(latitude-middle[1])*degree;
    const scale=1.1*view.height/(view.distance+north*Math.cos(tilt));
    return {x:view.width/2+east*scale,y:view.height/2-north*Math.sin(tilt)*scale};
  };
}
// Every straight piece of every path of a frame that runs from one radar point to another.
function joins({diamonds,paths}){
  const at=(x,y)=>diamonds.findIndex(mark=>Math.hypot(mark.x-x,mark.y-y)<=3);
  const found=[];
  for(const path of paths){
    let before=null;
    for(const step of path.steps){
      if(step[0]!=='M'&&step[0]!=='L'){before=null;continue;}
      const here=at(step[1],step[2]);
      if(step[0]==='L'&&before!==null&&before>=0&&here>=0&&here!==before)found.push([before,here]);
      before=here;
    }
  }
  return found;
}
const circles=({paths},radius)=>paths.filter(path=>path.paint==='stroke'&&path.steps.length===1&&path.steps[0][0]==='A'&&path.steps[0][3]===radius);
const listOf=page=>page.locator('#anchor-radar > li').evaluateAll(nodes=>nodes.map(node=>({volume:node.dataset.volume,inClock:node.dataset.inClock,
  current:node.getAttribute('aria-current'),text:node.innerText.replace(/\s+/g,' '),buttons:[...node.querySelectorAll('button')].map(button=>button.textContent)})));
const sentencesOf=words=>words.match(/[^.]+(?:\.\d+[^.]*)*\./g).map(sentence=>sentence.trim());

for(const width of [390,1280]){
  test(`The Bridge Creek and Moore replay draws each radar point from the second of its sweep on and joins none ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    await opened(page,'event='+A9);
    const {entries,points,inside,duration,without}=facts(published);
    assert.deepEqual([entries.length,points.length,inside.length,without.length],[20,12,11,8]);

    // The legend, word for word as the design note quotes it. Only its last sentence names what a radar point is not.
    assert.ok(note.includes(`in these words: "${LEGEND}"`));
    assert.equal(await page.locator('#anchor-radar-legend').isVisible(),true);
    const legend=await page.locator('#anchor-radar-legend-text').textContent();
    assert.equal(legend,LEGEND);
    assert.equal((await page.locator('#anchor-radar-legend').innerText()).trim(),LEGEND);
    const sentences=sentencesOf(legend);
    assert.equal(sentences.join(' '),legend);
    assert.match(sentences.at(-1),/^It is not a position of the tornado\.$/);
    for(const sentence of sentences.slice(0,-1))assert.doesNotMatch(sentence,/tornado/i);
    assert.equal(await page.locator('#anchor-scene').getAttribute('aria-describedby'),'anchor-status anchor-legend anchor-radar-legend');
    // The key of a radar point is a square on its corner in a color of its own. The key of a pin is round.
    const keys=await page.evaluate(()=>['.anchor-key-radar','.anchor-key-pin'].map(selector=>{
      const style=getComputedStyle(document.querySelector('#anchor-stage '+selector));
      return {color:style.borderTopColor,radius:style.borderTopLeftRadius,turned:style.transform!=='none',shown:style.display!=='none'&&parseFloat(style.borderTopWidth)>0};
    }));
    assert.deepEqual([keys[0].radius,keys[0].turned,keys[0].shown,keys[1].turned],['0px',true,true,false]);
    assert.notEqual(keys[0].color,keys[1].color);

    // The scene is a flat plane. The help text says that a point is not drawn at its height, and the name of the scene has the points in it.
    assert.ok((await page.locator('#anchor-radar-section').innerText()).includes('It draws each point on the flat plane and not at its height.'));
    assert.match(await page.locator('#anchor-scene').getAttribute('aria-label'),/with estimated time anchors and radar points\. /);
    // The list ends on the statement the terms of the archive ask for.
    assert.equal(await page.locator('#anchor-radar-source').textContent(),published.bundle.radar_track.archive.statement);
    assert.equal(await page.locator('#anchor-radar-archive h3').textContent(),'Radar volumes in the NOAA archive');

    // The text on the archive always shows with the notes, in the times its package gives.
    const archive=published.bundle.radar_track.archive,volumes=published.config.radar_sources.volumes.map(volume=>volume.name);
    const gaps=archive.gaps.filter(gap=>volumes.includes(gap.after)||volumes.includes(gap.before));
    assert.equal(gaps.length,1);
    assert.equal(`The archive holds no ${published.bundle.radar_track.radar.id} volume between ${nameTime(gaps[0].after)} and ${nameTime(gaps[0].before)} UTC. `+
      `The files of ${archive.short_files.map(file=>nameTime(file.name)).join(' and ')} UTC are cut short. A sweep the method leaves in doubt has no point.`,ARCHIVE);
    assert.equal(await page.locator('#anchor-radar-archive-text').textContent(),ARCHIVE);
    assert.equal(await page.locator('#anchor-notes-section #anchor-radar-archive').count(),1);
    assert.equal(await page.locator('#anchor-radar-volumes').getAttribute('href'),'bridge-creek-moore.html#radar-volumes');

    // The list under the scene holds every radar point with its time, its height and its beam width, and no other sweep.
    const listed=await listOf(page);
    assert.deepEqual(listed.map(item=>item.volume),points.map(point=>point.volume));
    for(const [position,point] of points.entries()){
      const item=listed[position],drawn=inside.includes(point);
      assert.ok(item.text.startsWith(point.time+' '),item.text);
      assert.ok(item.text.includes(`Beam center ${point.height} above the antenna.`),item.text);
      assert.ok(item.text.includes(`Beam ${point.width} from side to side.`),item.text);
      assert.equal(item.inClock,String(drawn));
      assert.deepEqual(item.buttons,drawn?[`Go to ${point.time}`]:[]);
      assert.equal(item.text.includes('The point is listed and not drawn.'),!drawn,item.text);
    }
    assert.equal(listed[0].text.includes('The sweep lies before the clock of this replay.'),true);
    for(const volume of without)assert.equal(await page.locator(`#anchor-radar [data-volume="${volume}"]`).count(),0,volume);
    // The word tornado stands in no label and nowhere in the text of the radar points but the last sentence of the legend.
    const radarText=(await page.locator('#anchor-radar-section').innerText())+' '+(await page.locator('#anchor-radar-archive').innerText());
    assert.doesNotMatch(radarText,/tornado/i);
    // Neither the scene nor its lists give a velocity, a velocity difference or a wind.
    assert.doesNotMatch((await page.locator('#anchor-replay').innerText()),SPEED);

    // Before the first sweep inside the clock the scene draws no radar point.
    const first=await sceneAt(page,inside[0].seconds-1);
    assert.equal(first.diamonds.length,0);
    assert.equal(first.state.radarInView,'');
    assert.equal(await page.locator('#anchor-radar-shown').textContent(),'Reached by the clock: 0 of 11 radar points.');
    const pinStyle=circles(first,4)[0].style;
    assert.equal(circles(first,4).length,Number(first.state.pinsInView));
    let pointStyle=null;
    for(const [position,point] of inside.entries()){
      // One second before its sweep the point is not drawn, and from that second on it is.
      const before=await sceneAt(page,point.seconds-1);
      assert.equal(before.diamonds.length,position,point.volume);
      const frame=await sceneAt(page,point.seconds);
      assert.equal(frame.diamonds.length,position+1,point.volume);
      assert.equal(frame.state.radarInView,inside.slice(0,position+1).map(item=>item.volume).join(' '));
      assert.equal(await page.locator('#anchor-radar-shown').textContent(),`Reached by the clock: ${position+1} of 11 radar points.`);
      // Every point is an outline of one size in one color, so none is marked as the current one, and no pin is drawn in that color.
      pointStyle??=frame.diamonds[0].style;
      for(const mark of frame.diamonds)assert.deepEqual([mark.paint,mark.style,mark.width,...mark.reach],['stroke',pointStyle,2,14,14,0,0]);
      assert.notEqual(pointStyle,pinStyle);
      assert.ok(circles(frame,4).every(pin=>pin.style===pinStyle));
      // No path of the frame runs from one radar point to another.
      assert.deepEqual(joins(frame),[],point.volume);
      // No list item is marked as current at any time.
      assert.deepEqual((await listOf(page)).map(item=>item.current),Array(12).fill(null));
      assert.equal(await page.locator('#anchor-radar-archive').isVisible(),true);
    }
    const last=await sceneAt(page,duration);
    assert.equal(last.diamonds.length,11);
    assert.equal(last.state.radarInView,inside.map(point=>point.volume).join(' '));
    assert.deepEqual(joins(last),[]);
    // Each point stands where its own coordinates put it on the flat plane, in the view that holds the whole outline.
    const where=await placed(page,published.config,published.bundle);
    for(const [position,point] of inside.entries()){
      const mark=last.diamonds[position],expected=where(point);
      assert.ok(Math.hypot(mark.x-expected.x,mark.y-expected.y)<.5,`${point.volume} at ${mark.x},${mark.y} and not ${expected.x},${expected.y}`);
    }
    // A wide scene writes the three numbers beside a point where there is room. A narrow one leaves them to the list.
    const written=last.texts.filter(words=>/^\d\d:\d\d:\d\d UTC/.test(words));
    const labels=new Map(inside.map(point=>[point.volume,label(point)]));
    assert.deepEqual(written,last.state.radarLabels.split(' ').filter(Boolean).map(volume=>labels.get(volume)));
    // The words of a label begin or end 13 px from the middle of its own diamond, just above it or just below it.
    for(const [words,x,y,wide] of last.places.filter(([words])=>labels.has(inside.find(point=>label(point)===words)?.volume))){
      const mark=last.diamonds[inside.findIndex(point=>label(point)===words)];
      assert.ok(Math.min(Math.abs(x-mark.x-13),Math.abs(mark.x-13-x-wide))<.5,`${words} stands ${x-mark.x} px from its diamond`);
      assert.ok(y-mark.y>=-8&&y-mark.y<=16,`${words} stands ${y-mark.y} px under its diamond`);
    }
    if(width<600)assert.deepEqual(written,[]);else assert.ok(written.length>=1,'no radar label had room');
    for(const words of last.texts){
      assert.doesNotMatch(words,/tornado/i);
      assert.doesNotMatch(words,SPEED);
    }
    // The clock taken back before a sweep takes its point out of the scene again.
    assert.equal((await sceneAt(page,inside[1].seconds-1)).diamonds.length,1);
    // The button of a listed point takes the clock to its sweep.
    await page.locator(`#anchor-radar [data-volume="${inside[4].volume}"] button`).click();
    await page.waitForFunction(value=>document.getElementById('anchor-scene').dataset.second===String(value),inside[4].seconds);
    assert.equal((await drawnFrame(page)).diamonds.length,5);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    assert.equal(await page.locator('#replay-error').isHidden(),true);
  });

  test(`The Bridge Creek and Moore page lists every radar volume with its result ${width}`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    await page.goto(base+'/bridge-creek-moore.html');
    const {entries}=facts(published);
    const method=published.bundle.radar_track.method;
    const rows=await page.locator('#radar-volumes #radar-volume-rows tbody tr').evaluateAll(nodes=>nodes.map(node=>({volume:node.dataset.volume,result:node.dataset.result,
      cells:[...node.children].map(cell=>cell.textContent),labels:[...node.children].map(cell=>cell.dataset.label)})));
    assert.deepEqual(rows.map(row=>row.volume),published.config.radar_sources.volumes.map(volume=>volume.name));
    assert.equal(rows.length,20);
    const words={placed:'Placed',in_doubt:'In doubt',not_placed:'Not placed'};
    for(const [position,entry] of entries.entries()){
      const row=rows[position],cell=row.cells[3];
      assert.deepEqual([row.cells[0],row.result,row.cells[2]],[entry.volume,entry.result,words[entry.result]]);
      assert.deepEqual(row.labels,['Volume','Lowest velocity sweep, UTC','Result','Radar point']);
      assert.match(row.cells[1],/^\d\d:\d\d:\d\d to \d\d:\d\d:\d\d$/);
      if(entry.result==='placed'){
        const center=entry.center;
        assert.equal(cell,`${center.utc.slice(11,19)} UTC. Beam center ${whole(center.height_above_antenna_m)} m above the antenna. `+
          `Beam ${whole(center.beam_height_m)} m from top to bottom and ${whole(center.beam_width_m)} m from side to side. Range ${(center.range_m/1000).toFixed(2)} km.`);
        continue;
      }
      // A sweep with no radar point gives its reason and none of the numbers of a point.
      assert.ok(cell.startsWith('None. '),cell);
      assert.doesNotMatch(cell,/Beam|Range|above the antenna/);
      if(entry.result==='not_placed'){assert.ok(cell.includes(`below the floor of ${method.floor_ms} m per second`),cell);continue;}
      const far=entry.variants.filter(variant=>variant.away_m>method.doubt_m),low=entry.variants.filter(variant=>variant.difference_ms<method.floor_ms);
      assert.ok(far.length+low.length>=1,entry.volume);
      for(const variant of far)assert.ok(cell.includes(`the center moves by ${whole(variant.away_m)} m`),cell);
      assert.equal((cell.match(/the center moves by /g)??[]).length,far.length,cell);
      assert.equal((cell.match(/below the floor/g)??[]).length,low.length,cell);
    }
    const section=(await page.locator('#radar-volumes').innerText()).replace(/\s+/g,' ');
    assert.ok(section.includes('Of the 20 sweeps, 12 are placed, 5 are in doubt and 3 are not placed.'));
    assert.ok(section.includes('It is not a position of the tornado, and no funnel, width or wind is taken from it.'));
    assert.ok(section.includes('The archive holds no KTLX volume between 23:00:52 and 23:16:33 UTC, and its files of 22:44:04 and 23:00:52 UTC are cut short.'));
    assert.ok(section.includes('The point of 23:22:07 UTC lies before the clock starts.'));
    // The only speed the section prints is the floor of the method. No velocity of a sweep is printed.
    assert.deepEqual([...new Set([...section.matchAll(/([\d.,]+) m per second/g)].map(match=>match[1]))],[String(method.floor_ms)]);
    assert.doesNotMatch(section,/\bobserved\b|\bmeasured\b|\bsurveyed\b/i);
    // A narrow screen stacks the cells of a row and names each one. A wide one keeps the column heads.
    const named=await page.locator('#radar-volume-rows tbody tr:first-child td').first().evaluate(cell=>getComputedStyle(cell,'::before').content);
    assert.equal(named,width<600?'"Lowest velocity sweep, UTC"':'none');
    assert.deepEqual(await page.locator('#radar-volume-rows thead th').allTextContents(),['Volume','Lowest velocity sweep, UTC','Result','Radar point']);
    // The sources name the archive with its statement, and the contents lead to the section.
    const source=(await page.locator('#source-radar-archive').innerText()).replace(/\s+/g,' ');
    assert.ok(source.includes(published.bundle.radar_track.archive.statement));
    assert.ok((await page.locator('#source-radar-position').innerText()).includes(published.bundle.radar_track.radar.assumption));
    assert.equal(await page.locator('.documentary-contents a[href="#radar-volumes"]').textContent(),'The radar volumes');
    assert.equal(await page.locator('#radar-volumes > h2').textContent(),'The radar volumes');
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth),true);
    // The link of the replay beside its notes arrives at this section.
    await page.goto(base+'/reconstruction.html?event='+A9);
    await page.locator('#anchor-replay').waitFor({state:'visible'});
    await page.locator('#anchor-radar-volumes').click();
    await page.waitForURL(url=>url.pathname.endsWith('/bridge-creek-moore.html')&&url.hash==='#radar-volumes');
    assert.equal(await page.locator('#radar-volumes').isVisible(),true);
  });
}

// At 390 px no label of a radar point is short enough to fit, so the limit of 600 px is tested on both sides of it.
test('A scene under 600 px writes no label beside a radar point and a wider one does',async t=>{
  const page=await fixture(t,{viewport:{width:620,height:900}});
  await opened(page,'event='+A9);
  const {duration}=facts(published),wide=()=>page.locator('#anchor-scene').evaluate(node=>node.getBoundingClientRect().width);
  const under=await sceneAt(page,duration);
  assert.ok(await wide()<600&&await wide()>540,String(await wide()));
  assert.equal(under.diamonds.length,11);
  assert.deepEqual([under.state.radarLabels,under.state.pinLabels],['','0']);
  await page.setViewportSize({width:700,height:900});
  await page.waitForFunction(()=>document.getElementById('anchor-scene').getBoundingClientRect().width>=600);
  const over=await sceneAt(page,duration-1);
  assert.equal(over.diamonds.length,11);
  assert.ok(over.state.radarLabels.split(' ').filter(Boolean).length>=1,'no radar label had room');
});

test('A version 4 fixture lists both of its radar points and draws only the one inside its clock',async t=>{
  const page=await fixture(t,{viewport:{width:1280,height:900}});
  await serve(page,radarFixture);
  await opened(page,'event=synthetic-survey');
  const {points,inside,duration,without}=facts(radarFixture);
  assert.deepEqual([points.length,inside.length,without.length],[2,1,5]);
  // The radar and the pair limit of the legend come from the package, and so do the times of the text on the archive.
  assert.equal(await page.locator('#anchor-radar-legend-text').textContent(),LEGEND.replace('KTLX','KSYN'));
  assert.equal(await page.locator('#anchor-radar-archive-text').textContent(),
    'The archive holds no KSYN volume between 23:58:00 and 00:03:00 UTC. The file of 23:53:00 UTC is cut short. A sweep the method leaves in doubt has no point.');
  const listed=await listOf(page);
  assert.deepEqual(listed.map(item=>[item.volume,item.inClock,item.buttons.length]),[[points[0].volume,'false',0],[points[1].volume,'true',1]]);
  assert.ok(listed[0].text.includes('The sweep lies before the clock of this replay. The point is listed and not drawn.'));
  for(const [position,point] of points.entries())assert.ok(listed[position].text.includes(`Beam center ${point.height} above the antenna. Beam ${point.width} from side to side.`),listed[position].text);
  // The point before the clock is drawn at no second. The other appears at the second of its sweep.
  for(const [seconds,count] of [[0,0],[inside[0].seconds-1,0],[inside[0].seconds,1],[duration,1]]){
    const frame=await sceneAt(page,seconds);
    assert.equal(frame.diamonds.length,count,String(seconds));
    assert.equal(frame.state.radarInView,count?inside[0].volume:'');
    assert.deepEqual(joins(frame),[]);
  }
  // A sweep in doubt has a center in the package, and neither the scene nor the list shows it.
  const doubted=radarFixture.bundle.radar_track.entries.filter(entry=>entry.result==='in_doubt');
  assert.equal(doubted.length,3);
  for(const entry of doubted){
    assert.ok(entry.center);
    assert.equal(await page.locator(`#anchor-radar [data-volume="${entry.volume}"]`).count(),0);
  }
  assert.equal(await page.locator('#replay-error').isHidden(),true);
});

test('A version 3 replay shows no radar legend, no radar list and no text on a radar archive',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:900}});
  await serve(page,plainFixture);
  await opened(page,'event=synthetic-survey');
  assert.equal(plainFixture.config.schema_version,3);
  for(const id of ['anchor-radar-legend','anchor-radar-archive','anchor-radar-section']){
    // Each of them is in the page and hidden. A missing one would prove nothing.
    assert.equal(await page.locator('#'+id).count(),1,id);
    assert.equal(await page.locator('#'+id).isVisible(),false,id);
  }
  assert.equal(await page.locator('#anchor-radar > li').count(),0);
  assert.equal(await page.locator('#anchor-radar-source').textContent(),'');
  assert.doesNotMatch(await page.locator('#anchor-scene').getAttribute('aria-label'),/radar/);
  assert.equal(await page.locator('#anchor-scene').getAttribute('aria-describedby'),'anchor-status anchor-legend');
  const frame=await sceneAt(page,300);
  assert.equal(frame.diamonds.length,0);
  assert.equal(frame.state.radarInView,'');
  // The notes of the package still show.
  assert.equal(await page.locator('#anchor-notes-section').isVisible(),true);
});
