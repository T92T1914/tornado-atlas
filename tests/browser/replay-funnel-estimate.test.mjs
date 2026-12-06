import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fixture,base} from './harness.mjs';
import {preparePositions,positionAt} from '../../web/playback-model.mjs';
import {localPoint,sceneProject,replayFunnel} from '../../web/reconstruction-model.mjs';
import {estimateSurface,ringInk,funnelEstimateTag,funnelEstimateCaption,ESTIMATE_BASIS} from '../../web/funnel-estimate-model.mjs';

// Where each ring belongs is worked out here from the published positions, the
// reported width, the record of the estimate and the scene's own camera. Only
// the camera and the scene size are read from the page.
const bundle=JSON.parse(readFileSync(new URL('../../web/data.json',import.meta.url),'utf8'));
const features=bundle.geometry.features,record=bundle.reported_widths,estimate=bundle.funnel_estimate;
const positions=preparePositions(features.filter(feature=>feature.geometry.type==='Point'));
const path=features.find(feature=>feature.geometry.type==='LineString').geometry.coordinates;
const origin=[0,1].map(axis=>(Math.min(...path.map(point=>point[axis]))+Math.max(...path.map(point=>point[axis])))/2);
const offset=utc=>(Date.parse(utc)-positions[0].stamp)/1000;
const centerAt=seconds=>localPoint(positionAt(positions,seconds).coordinates,origin);
const painted=page=>page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
const [first,second]=record.widths;
// The two reported widths, and the width the design note prints for each
// surface at its top, 450 m above the ground. Stated here so that the page is
// held to these numbers and not only to the model it shares with this file.
assert.deepEqual(record.widths.map(width=>width.metres),[500,800]);
const TOP_METRES=450,PRINTED_TOP_WIDTH={500:1447,800:1751};
const illustrationRings=replayFunnel().rings.length;
const ILLUSTRATION_HELP='Turning this off leaves a position marker. Neither the funnel nor the marker measures the wind field. Orbit views are not recorded chaser viewpoints.';
const ESTIMATE_HELP='While the funnel estimate is drawn the illustration is not. Neither the estimate nor the marker measures the wind field. Orbit views are not recorded chaser viewpoints.';
// The stated tolerance of the ground width: one percent of the reported width.
const TOLERANCE=.01;
// Clocks at the ends and inside each period.
const inside=[[offset(first.start_utc),first],[1244,first],[offset(first.end_utc),first],
  [offset(second.start_utc),second],[1260,second],[offset(second.end_utc),second]];
// Before, between and after the periods. The three seconds between them have no reported width.
const outside=[0,488,offset(first.start_utc)-1,offset(first.end_utc)+1,1252,offset(second.start_utc)-1,
  offset(second.end_utc)+1,offset(second.end_utc)+5,2280];

// Record what a frame fills below full opacity, every dashed stroke and every
// other stroke of a longer outline below full opacity.
async function watchScene(page){
  await page.addInitScript(()=>{
    const get=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(kind,...args){
      const context=get.call(this,kind,...args);
      if(this.id!=='replay-scene'||kind!=='2d'||!context||context.estimateWatched)return context;
      context.estimateWatched=true;
      const {fillRect,beginPath,moveTo,lineTo,fill,stroke}=context;
      let outline=[];
      context.fillRect=function(...values){if(values[0]===0&&values[1]===0)window.estimateFrame={fills:[],dashed:[],strokes:[]};return fillRect.apply(this,values);};
      context.beginPath=function(){outline=[];return beginPath.call(this);};
      context.moveTo=function(x,y){outline.push([x,y]);return moveTo.call(this,x,y);};
      context.lineTo=function(x,y){outline.push([x,y]);return lineTo.call(this,x,y);};
      context.fill=function(...values){
        const frame=window.estimateFrame;
        if(frame&&this.globalAlpha<1)frame.fills.push({alpha:this.globalAlpha,points:outline.slice()});
        return fill.apply(this,values);
      };
      context.stroke=function(...values){
        const frame=window.estimateFrame;
        if(frame&&this.getLineDash().length)frame.dashed.push(outline.slice());
        else if(frame&&this.globalAlpha<1&&outline.length>4)frame.strokes.push(outline.slice());
        return stroke.apply(this,values);
      };
      return context;
    };
  });
}
const sceneView=page=>page.evaluate(()=>{
  const rect=document.querySelector('#replay-scene').getBoundingClientRect(),value=id=>Number(document.querySelector(id).value);
  return {width:rect.width,height:rect.height,follow:document.querySelector('#replay-follow').checked,
    azimuth:value('#replay-azimuth'),elevation:value('#replay-elevation'),distance:value('#replay-distance')};
});
async function projection(page,seconds){
  const view=await sceneView(page),center=centerAt(seconds);
  const camera={azimuth:view.azimuth,elevation:view.elevation,distance:view.distance,focus:view.follow?center:[0,0,0]};
  return {view,center,project:point=>sceneProject(point,camera,view.width,view.height)};
}
async function open(page,address='/reconstruction.html?event=el-reno-2013'){
  await page.goto(base+address);
  await page.locator('#replay-scene').waitFor();
  await page.waitForFunction(()=>!document.querySelector('#replay-time').disabled&&document.querySelector('#replay-scene').hasAttribute('data-funnel-estimate'));
  await painted(page);
}
// The recorded estimate can still be the earlier clock's when this resolves.
// The two frames that follow paint the new clock before anything is read.
async function seekTo(page,seconds,estimateId){
  await page.locator('#replay-time').fill(String(seconds));
  await page.waitForFunction(({seconds,estimateId})=>document.querySelector('#replay-time').value===String(seconds)&&
    document.querySelector('#replay-scene').dataset.funnelEstimate===estimateId,{seconds,estimateId});
  await painted(page);
}
const frameOf=page=>page.evaluate(()=>window.estimateFrame);
const contains=(outer,inner)=>inner.x>=outer.x&&inner.x+inner.width<=outer.x+outer.width&&inner.y>=outer.y&&inner.y+inner.height<=outer.y+outer.height;
const apart=(a,b)=>a.x+a.width<=b.x||b.x+b.width<=a.x||a.y+a.height<=b.y||b.y+b.height<=a.y;
const span=points=>Math.max(...points.map(point=>point[0]))-Math.min(...points.map(point=>point[0]));

// The frame holds the estimate for this width: every ring where the model puts
// it, the ground ring of the reported width, and the outlined top.
async function expectEstimate(page,seconds,reported,detail){
  const {view,center,project}=await projection(page,seconds),frame=await frameOf(page),where=`at ${seconds} s`;
  assert.equal(frame.fills.length,detail.rings,`${detail.rings} rings ${where}.`);
  const surface=estimateSurface(estimate,reported.metres,detail.rings),middle=project(center);
  frame.fills.forEach((ring,index)=>{
    assert.equal(ring.points.length,detail.segments,`Ring ${index} has ${detail.segments} points ${where}.`);
    assert.ok(Math.abs(ring.alpha-ringInk(detail.rings))<1e-6,`Ring ${index} carries its share of the ink ${where}.`);
    const {height,radius}=surface.rings[index];
    const east=project([center[0]+radius/1000,center[1],height/1000]),west=project([center[0]-radius/1000,center[1],height/1000]);
    const half=detail.segments/2;
    assert.ok(Math.abs(ring.points[0][0]-east.x)<=.5&&Math.abs(ring.points[0][1]-east.y)<=.5,`Ring ${index} reaches east as far as the model puts it ${where}.`);
    assert.ok(Math.abs(ring.points[half][0]-west.x)<=.5&&Math.abs(ring.points[half][1]-west.y)<=.5,`Ring ${index} reaches west as far as the model puts it ${where}.`);
  });
  // The ground ring, measured in metres at the scale of the scene at the center.
  const ground=frame.fills[0].points,metres=span(ground)/middle.scale*1000;
  assert.ok(span(ground)>20,`The ground ring is large enough to measure, ${span(ground).toFixed(1)} px.`);
  assert.ok(Math.abs(metres-reported.metres)<=reported.metres*TOLERANCE,
    `The ground ring is ${metres.toFixed(1)} m wide ${where}, within ${TOLERANCE*100} percent of ${reported.metres} m.`);
  const mean=axis=>ground.reduce((sum,point)=>sum+point[axis],0)/ground.length;
  assert.ok(Math.abs(mean(0)-middle.x)<=1&&Math.abs(mean(1)-middle.y)<=1,`The ground ring stands on the center position ${where}.`);
  // It widens upward to the top, 450 m above the ground, and the top is outlined.
  for(let index=1;index<frame.fills.length;index++)
    assert.ok(span(frame.fills[index].points)>span(frame.fills[index-1].points),`Ring ${index} is wider than the ring under it ${where}.`);
  assert.equal(surface.rings.at(-1).height,TOP_METRES);
  const top=frame.fills.at(-1).points;
  // The top ring against the printed width, without the model: 450 m up and that wide.
  const printed=PRINTED_TOP_WIDTH[reported.metres]/2000;
  for(const [index,side] of [[0,1],[detail.segments/2,-1]]){
    const expected=project([center[0]+side*printed,center[1],TOP_METRES/1000]);
    assert.ok(Math.abs(top[index][0]-expected.x)<=1&&Math.abs(top[index][1]-expected.y)<=1,
      `The top ring is ${PRINTED_TOP_WIDTH[reported.metres]} m wide and ${TOP_METRES} m up ${where}.`);
  }
  assert.ok(frame.strokes.some(points=>points.length===top.length&&points.every((point,i)=>point[0]===top[i][0]&&point[1]===top[i][1])),`The top ring is outlined ${where}.`);
  return {view,frame,ground};
}

for(const width of [390,1280]){
  test(`the funnel estimate is drawn inside the two reported periods only and stands on each reported width at ${width}px`,async t=>{
    const page=await fixture(t,{viewport:{width,height:900}});
    await watchScene(page);
    await open(page);
    const tag=page.locator('#replay-estimate-label'),caption=page.locator('#replay-estimate-status'),scene=page.locator('#replay-scene');
    const view=await sceneView(page);
    assert.equal(view.azimuth,0,'The scene looks north, so east to west is level on screen.');
    // A phone gets the lighter drawing. Both have the same ground ring and the same top.
    const detail=width===390?{rings:13,segments:24}:{rings:25,segments:48};
    assert.equal(view.width<600,width===390,`The scene is ${view.width} px wide.`);
    assert.match(await scene.getAttribute('aria-describedby'),/(^| )replay-estimate-status( |$)/);
    assert.equal(await page.locator('#replay-estimate-control').isVisible(),true);
    assert.equal(await page.locator('#replay-estimate').isChecked(),true);
    for(const [seconds,reported] of inside){
      await seekTo(page,seconds,reported.id);
      const {frame,ground}=await expectEstimate(page,seconds,reported,detail);
      // The dashed circle of the reported width is still there, and the fixed illustration is not.
      assert.equal(frame.dashed.length,1,`The reported width keeps its dashed circle at ${seconds} s.`);
      assert.ok(Math.abs(span(frame.dashed[0])-span(ground))<=1,`The dashed circle and the ground ring are one size at ${seconds} s.`);
      assert.equal(await page.locator('#replay-funnel-help').textContent(),ESTIMATE_HELP);
      assert.equal(await scene.getAttribute('data-funnel-base'),'');
      assert.equal(await page.locator('#replay-funnel-label').isVisible(),false);
      // The label on the scene says estimate and names the source and the assumption.
      assert.equal(await tag.isVisible(),true);
      const tagWords=(await tag.textContent()).trim();
      assert.equal(tagWords,funnelEstimateTag(estimate));
      assert.match(tagWords,/^Estimate from the vortex fit of Bluestein and colleagues \(2018\)\. Assumed to meet the ground at the reported width\.$/);
      // The caption is what a screen reader hears for the scene.
      assert.equal(await caption.isVisible(),true);
      const words=(await caption.textContent()).trim();
      assert.equal(words,funnelEstimateCaption(estimate,reported));
      assert.match(words,/^Shaded surface: An estimate of where condensation could reach, not an observed shape\./);
      assert.match(words,/Bluestein and colleagues \(2018\)/);
      assert.match(words,/assumed to be symmetric and in cyclostrophic balance/);
      assert.match(words,new RegExp(`For this period that width is about ${reported.metres} m\\.`));
      const basis=await page.locator('#replay-basis').textContent(),kind=await page.locator('#replay-stage-kind').textContent();
      assert.ok(basis.endsWith(ESTIMATE_BASIS),`The caption of the path says what is drawn at ${seconds} s: ${basis}`);
      assert.equal(kind,'DOCUMENTED PATH / FUNNEL ESTIMATE');
      // Nothing that describes the estimate calls it a reconstruction.
      for(const said of [tagWords,words,basis,kind,await page.locator('#replay-estimate-help').textContent()])assert.doesNotMatch(said,/reconstruct/i);
      const box=await scene.boundingBox(),tagBox=await tag.boundingBox(),captionBox=await caption.boundingBox(),widthTag=await page.locator('#replay-width-label').boundingBox();
      assert.ok(contains(box,tagBox),`The tag stays inside the scene at ${seconds} s.`);
      assert.ok(apart(tagBox,widthTag),`The tag and the width tag do not cover each other at ${seconds} s.`);
      assert.ok(captionBox.y>=box.y+box.height-1,`The caption sits under the scene at ${seconds} s.`);
      const xs=ground.map(point=>point[0]),ys=ground.map(point=>point[1]);
      const ring={x:box.x+Math.min(...xs),y:box.y+Math.min(...ys),width:Math.max(...xs)-Math.min(...xs),height:Math.max(...ys)-Math.min(...ys)};
      assert.ok(apart(ring,tagBox),`The tag leaves the ground ring uncovered at ${seconds} s.`);
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true,`No sideways scroll with the caption shown at ${seconds} s.`);
    }
    // The published 23:25:00 position is inside the second period, so both kinds of position were read.
    assert.equal(positionAt(positions,1260).published,true);assert.equal(positionAt(positions,1244).published,false);
    // Outside the periods the scene fills only the rings of the fixed illustration.
    for(const seconds of outside){
      await seekTo(page,seconds,'');
      const frame=await frameOf(page);
      assert.equal(frame.fills.length,illustrationRings,`Only the illustration is filled at ${seconds} s.`);
      assert.notEqual(await scene.getAttribute('data-funnel-base'),'');
      assert.equal(await tag.isVisible(),false,`No tag at ${seconds} s.`);
      assert.equal(await caption.isVisible(),false,`No caption at ${seconds} s.`);
      assert.equal(await tag.textContent()+await caption.textContent(),'');
      assert.doesNotMatch(await page.locator('#replay-basis').textContent(),/estimate/i);
      assert.equal(await page.locator('#replay-stage-kind').textContent(),'DOCUMENTED PATH / ILLUSTRATIVE FUNNEL');
      assert.equal(await page.locator('#replay-funnel-help').textContent(),ILLUSTRATION_HELP);
    }
    // With the illustration off nothing at all is filled below full opacity there.
    await page.locator('#replay-funnel').uncheck();
    for(const seconds of outside){
      await seekTo(page,seconds,'');
      const frame=await frameOf(page);
      assert.deepEqual(frame.fills,[],`No surface is drawn at ${seconds} s.`);
      assert.deepEqual(frame.dashed,[],`No width is drawn at ${seconds} s.`);
    }
    // The estimate does not depend on the illustration's control.
    await seekTo(page,1244,first.id);
    await expectEstimate(page,1244,first,detail);
  });
}

test('the estimate keeps its ground width when the view changes and leaves with its control',async t=>{
  const page=await fixture(t);
  await watchScene(page);
  await open(page);
  const scene=page.locator('#replay-scene'),tag=page.locator('#replay-estimate-label'),caption=page.locator('#replay-estimate-status');
  const detail={rings:25,segments:48};
  // Closer, lower and turned: every ring is still where the model puts it.
  await page.locator('#replay-distance').fill('5');
  await page.locator('#replay-elevation').fill('25');
  await seekTo(page,1260,second.id);
  const closer=await expectEstimate(page,1260,second,detail);
  assert.equal(closer.view.distance,5);assert.equal(closer.view.elevation,25);
  assert.equal(await page.locator('#replay-basis').textContent(),`Published source minute position. ${ESTIMATE_BASIS}`);
  // Turned, the ground ring is still a circle of the reported width around the center.
  await page.locator('#replay-azimuth').fill('40');
  await painted(page);
  const {center,project}=await projection(page,1260),turned=(await frameOf(page)).fills;
  assert.equal(turned.length,25);
  const surface=estimateSurface(estimate,second.metres,25);
  turned.forEach((ring,index)=>ring.points.forEach((point,i)=>{
    const angle=i/48*Math.PI*2,radius=surface.rings[index].radius/1000;
    const expected=project([center[0]+radius*Math.cos(angle),center[1]+radius*Math.sin(angle),surface.rings[index].height/1000]);
    assert.ok(Math.abs(point[0]-expected.x)<=.5&&Math.abs(point[1]-expected.y)<=.5,`Point ${i} of ring ${index} follows the camera.`);
  }));
  // The ground ring against the reported width alone, without the model.
  turned[0].points.forEach((point,i)=>{
    const angle=i/48*Math.PI*2,expected=project([center[0]+second.metres/2000*Math.cos(angle),center[1]+second.metres/2000*Math.sin(angle),0]);
    assert.ok(Math.abs(point[0]-expected.x)<=.5&&Math.abs(point[1]-expected.y)<=.5,`Point ${i} of the ground ring lies on a circle ${second.metres} m across.`);
  });
  // Off: the illustration and its label come back, the reported width stays.
  await page.locator('#replay-azimuth').fill('0');
  await seekTo(page,1244,first.id);
  await page.locator('#replay-estimate').uncheck();
  await page.waitForFunction(()=>document.querySelector('#replay-scene').dataset.funnelEstimate===''&&document.querySelector('#replay-scene').dataset.funnelBase!=='');
  await painted(page);
  let frame=await frameOf(page);
  assert.equal(frame.fills.length,illustrationRings,'Only the illustration is filled with the estimate off.');
  assert.equal(frame.dashed.length,1,'The reported width does not leave with the estimate.');
  assert.equal(await tag.isVisible(),false);assert.equal(await caption.isVisible(),false);
  assert.equal(await page.locator('#replay-funnel-label').isVisible(),true);
  assert.equal(await page.locator('#replay-width-label').isVisible(),true);
  assert.match(await page.locator('#replay-basis').textContent(),/Funnel appearance is not registered\.$/);
  assert.equal(await page.locator('#replay-stage-kind').textContent(),'DOCUMENTED PATH / ILLUSTRATIVE FUNNEL');
  assert.equal(await page.locator('#replay-funnel-help').textContent(),ILLUSTRATION_HELP);
  // On again from the keyboard.
  await page.locator('#replay-estimate').focus();await page.keyboard.press('Space');
  await page.waitForFunction(id=>document.querySelector('#replay-scene').dataset.funnelEstimate===id,first.id);
  await painted(page);
  await expectEstimate(page,1244,first,detail);
  assert.equal(await scene.getAttribute('data-funnel-base'),'');
  assert.equal(await tag.isVisible(),true);
});

test('the whole second the clock shows decides, as in the link to this moment',async t=>{
  const page=await fixture(t);
  await watchScene(page);
  const cases=[[offset(first.end_utc)+.4,first.id],[offset(first.end_utc)+1,''],[offset(second.start_utc)-.1,''],[offset(second.start_utc),second.id]];
  for(const [seconds,id] of cases){
    await open(page,'/reconstruction.html?event=el-reno-2013&t='+seconds);
    assert.equal(await page.locator('#replay-scene').getAttribute('data-funnel-estimate'),id,`The estimate at ${seconds} s.`);
    assert.equal((await frameOf(page)).fills.length,id?25:illustrationRings,`The filled rings at ${seconds} s.`);
    assert.equal(await page.locator('#replay-estimate-label').isVisible(),Boolean(id));
    // The shared link floors the clock. It has to open the same state.
    const shared=new URL(await page.locator('#replay-link').getAttribute('href'),base+'/');
    await open(page,shared.pathname+shared.search);
    assert.equal(await page.locator('#replay-scene').getAttribute('data-funnel-estimate'),id,`The link to ${seconds} s opens the same state.`);
  }
});

test('the caption waits while the timeline runs faster than real time, and the tag does not',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:900}});
  await watchScene(page);
  await open(page,'/reconstruction.html?event=el-reno-2013&t=1230');
  await page.locator('#replay-rate').selectOption('15');
  await page.locator('#replay-play').click();
  await page.waitForFunction(id=>{
    const scene=document.querySelector('#replay-scene');
    return document.querySelector('#replay-play').textContent==='Pause timeline'&&scene.dataset.funnelEstimate===id&&
      !document.querySelector('#replay-estimate-label').hidden&&document.querySelector('#replay-estimate-status').hidden;
  },first.id);
  await page.locator('#replay-play').click();
  await page.waitForFunction(()=>document.querySelector('#replay-play').textContent==='Play timeline');
  await seekTo(page,1240,first.id);
  assert.equal((await page.locator('#replay-estimate-status').textContent()).trim(),funnelEstimateCaption(estimate,first));
});

test('photograph mode and a study mode draw no estimate inside a reported period',async t=>{
  const page=await fixture(t);
  await watchScene(page);
  for(const mode of ['appearance_view=photo&appearance_photo=wakimoto-visible-condensation','appearance_view=ground&ground_view=synthetic-front']){
    await page.goto(base+'/reconstruction.html?event=el-reno-2013&t=1241&'+mode);
    await page.locator('#replay-scene').waitFor();
    await page.waitForFunction(()=>document.querySelector('#replay-estimate').disabled&&document.querySelector('#replay-scene').hasAttribute('data-funnel-estimate'));
    await painted(page);
    assert.equal(Number(await page.locator('#replay-time').inputValue()),1241,mode);
    assert.equal(await page.locator('#replay-scene').getAttribute('data-funnel-estimate'),'',mode);
    assert.deepEqual((await frameOf(page)).fills,[],mode);
    assert.equal(await page.locator('#replay-estimate-label').isVisible(),false,mode);
    assert.equal(await page.locator('#replay-estimate-status').isVisible(),false,mode);
    assert.doesNotMatch(await page.locator('#replay-basis').textContent(),/estimate/i,mode);
  }
});

test('a package without the record draws no estimate, offers no control for one and keeps its reported width',async t=>{
  const page=await fixture(t);
  await watchScene(page);
  // The same package with the estimate taken out, under its own digest.
  const data=structuredClone(bundle);
  delete data.funnel_estimate;
  const bytes=Buffer.from(JSON.stringify(data));
  const config=JSON.parse(readFileSync(new URL('../../web/events/el-reno-2013.json',import.meta.url),'utf8'));
  config.bundle_sha256=createHash('sha256').update(bytes).digest('hex');
  await page.route(url=>url.pathname.endsWith('/data.json'),route=>route.fulfill({contentType:'application/json',body:bytes}));
  await page.route(url=>url.pathname.endsWith('/events/el-reno-2013.json'),route=>route.fulfill({contentType:'application/json',body:JSON.stringify(config)}));
  await open(page,'/reconstruction.html?event=el-reno-2013&t=1244');
  assert.equal(await page.locator('#replay-error').isVisible(),false);
  assert.equal(await page.locator('#replay-estimate-control').isVisible(),false);
  assert.equal(await page.locator('#replay-estimate-help').isVisible(),false);
  assert.equal(await page.locator('#replay-scene').getAttribute('data-funnel-estimate'),'');
  assert.equal(await page.locator('#replay-estimate-label').isVisible(),false);
  assert.equal(await page.locator('#replay-estimate-status').isVisible(),false);
  const frame=await frameOf(page);
  assert.equal(frame.fills.length,illustrationRings,'Only the illustration is filled.');
  assert.equal(frame.dashed.length,1,'The reported width keeps its dashed circle.');
  assert.equal(await page.locator('#replay-scene').getAttribute('data-reported-width'),first.id);
  assert.equal(await page.locator('#replay-funnel-label').isVisible(),true);
  assert.equal(await page.locator('#replay-stage-kind').textContent(),'DOCUMENTED PATH / ILLUSTRATIVE FUNNEL');
});
