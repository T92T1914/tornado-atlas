import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {GRAVITY,PEAK_CONSTANT,profileSpeed,pressureDeficit,condensationLevel,surfaceRadius,estimateSurface,estimateDetail,
  ESTIMATE_INK,ringInk,estimateRings,validateFunnelEstimate,funnelEstimateTag,funnelEstimateCaption,ESTIMATE_BASIS} from '../web/funnel-estimate-model.mjs';
import {sceneProject} from '../web/reconstruction-model.mjs';

const bundle=JSON.parse(readFileSync(new URL('../web/data.json',import.meta.url),'utf8'));
const estimate=bundle.funnel_estimate,widths=bundle.reported_widths,profile=estimate.profile;
const copy=()=>structuredClone(estimate);
const valid=(value,reported=widths)=>validateFunnelEstimate(value,'el-reno-2013',reported);

test('the published El Reno record is an estimate from the fitted vortex and nothing else',()=>{
  assert.equal(valid(estimate),estimate);
  assert.equal(estimate.kind,'estimate');
  assert.deepEqual([profile.form,profile.peak_speed_m_s,profile.peak_radius_m,profile.source_id],['burgers_rott',81.5,800,'bluestein-2018']);
  assert.equal(estimate.top_metres,450);
  assert.deepEqual(estimate.sources.map(source=>source.url),['https://doi.org/10.1175/MWR-D-18-0073.1']);
  // The same file the exhibit holds, unchanged.
  assert.deepEqual(estimate,JSON.parse(readFileSync(new URL('../exhibits/el-reno-2013/funnel-estimate.json',import.meta.url),'utf8')));
});

test('the profile has its greatest speed, 81.5 m per second, at 800 m',()=>{
  assert.ok(Math.abs(Math.exp(PEAK_CONSTANT)-1-2*PEAK_CONSTANT)<1e-12);
  assert.ok(Math.abs(PEAK_CONSTANT-1.2564312)<1e-7);
  assert.ok(Math.abs(profileSpeed(profile,800)-81.5)<1e-9);
  let greatest=0,at=0;
  for(let radius=1;radius<=4000;radius++){const speed=profileSpeed(profile,radius);if(speed>greatest){greatest=speed;at=radius;}}
  assert.equal(at,800);
  assert.equal(profileSpeed(profile,0),0);
  // Far from the center it is a potential vortex, speed falling as one over the radius.
  assert.ok(Math.abs(profileSpeed(profile,8000)*8000/(profileSpeed(profile,16000)*16000)-1)<1e-9);
  for(const bad of [-1,NaN,Infinity])assert.throws(()=>profileSpeed(profile,bad),RangeError);
  assert.throws(()=>profileSpeed({peak_speed_m_s:0,peak_radius_m:800},100),RangeError);
});

test('the closed form of the pressure matches a direct integral of the speed squared over the radius',()=>{
  // Midpoint rule in s = radius / x, which brings the far end of the integral to zero.
  const direct=radius=>{
    const strips=200000;let sum=0;
    for(let i=0;i<strips;i++){const s=(i+.5)/strips,x=radius/s;sum+=profileSpeed(profile,x)**2/x*radius/(s*s)/strips;}
    return sum;
  };
  for(const radius of [100,250,400,800,1600]){
    const closed=pressureDeficit(profile,radius);
    assert.ok(Math.abs(closed/direct(radius)-1)<1e-6,`at ${radius} m: ${closed} against ${direct(radius)}`);
  }
  // At the axis the deficit is 2 ln 2 times the scale, about 1.702 times the speed squared.
  assert.ok(Math.abs(pressureDeficit(profile,0)/81.5**2-1.7019588)<1e-6);
  let previous=Infinity;
  for(let radius=0;radius<=5000;radius+=50){const deficit=pressureDeficit(profile,radius);assert.ok(deficit<previous);previous=deficit;}
});

test('the condensation level is fitted so that the surface meets the ground at each reported width',()=>{
  const expected={500:1056.71,800:928.05};
  for(const width of widths.widths){
    const level=condensationLevel(profile,width.metres);
    assert.ok(Math.abs(level-expected[width.metres])<.01,`${width.metres} m gives ${level.toFixed(2)} m`);
    // The model returns the reported width at the ground within a millimetre.
    assert.ok(Math.abs(2*surfaceRadius(profile,level,0)-width.metres)<1e-3);
    assert.ok(Math.abs(GRAVITY*level/pressureDeficit(profile,width.metres/2)-1)<1e-12);
  }
  for(const bad of [0,-500,NaN])assert.throws(()=>condensationLevel(profile,bad),RangeError);
});

test('the surface widens with height and has the widths the design note prints',()=>{
  // Widths in metres at 100, 200, 300 and 450 m above the ground.
  const printed={500:[739,944,1140,1447],800:[1001,1197,1401,1751]};
  for(const width of widths.widths){
    const level=condensationLevel(profile,width.metres);
    assert.deepEqual([100,200,300,450].map(height=>Math.round(2*surfaceRadius(profile,level,height))),printed[width.metres]);
    let previous=0;
    for(let height=0;height<=450;height+=10){const radius=surfaceRadius(profile,level,height);assert.ok(radius>previous);previous=radius;}
    assert.throws(()=>surfaceRadius(profile,level,level),RangeError);
    assert.throws(()=>surfaceRadius(profile,level,-1),RangeError);
  }
  // A level above what the vortex can hold leaves the surface off the ground.
  const tooHigh=pressureDeficit(profile,0)/GRAVITY+100;
  assert.equal(surfaceRadius(profile,tooHigh,0),0);
  assert.equal(surfaceRadius(profile,tooHigh,99),0);
  assert.ok(surfaceRadius(profile,tooHigh,101)>0);
});

test('both drawings stand on the reported width, end at the same top and carry the same ink',()=>{
  assert.deepEqual(estimateDetail(1280),{rings:25,segments:48});
  assert.deepEqual(estimateDetail(600),{rings:25,segments:48});
  assert.deepEqual(estimateDetail(599),{rings:13,segments:24});
  assert.deepEqual(estimateDetail(350),{rings:13,segments:24});
  for(const bad of [0,-1,NaN])assert.throws(()=>estimateDetail(bad),RangeError);
  for(const width of widths.widths){
    const full=estimateSurface(estimate,width.metres,25),light=estimateSurface(estimate,width.metres,13);
    assert.equal(estimateSurface(estimate,width.metres,25),full,'The surface of a width is worked out once.');
    for(const surface of [full,light]){
      assert.equal(surface.rings[0].height,0);
      assert.ok(Math.abs(2*surface.rings[0].radius-width.metres)<1e-3);
      assert.equal(surface.rings.at(-1).height,450);
    }
    assert.equal(full.rings.at(-1).radius,light.rings.at(-1).radius);
    assert.equal(full.level,light.level);
  }
  for(const rings of [13,25])assert.ok(Math.abs(1-(1-ringInk(rings))**rings-ESTIMATE_INK)<1e-12);
  assert.ok(ringInk(13)>ringInk(25));
  for(const bad of [1,61,2.5])assert.throws(()=>ringInk(bad),RangeError);
  assert.throws(()=>estimateSurface(estimate,500,1),RangeError);
  assert.throws(()=>estimateSurface({...estimate,top_metres:1100},500,13),/pass the condensation level/);
});

test('the rings are level circles in the km of the stage and project to the reported width',()=>{
  const center=[1.25,-3.5,0];
  for(const width of widths.widths)for(const segments of [24,48]){
    const surface=estimateSurface(estimate,width.metres,13),rings=estimateRings(center,surface,segments);
    assert.equal(rings.length,13);
    rings.forEach((ring,index)=>{
      assert.equal(ring.length,segments);
      for(const point of ring){
        assert.ok(Math.abs(Math.hypot(point[0]-center[0],point[1]-center[1])-surface.rings[index].radius/1000)<1e-12);
        assert.ok(Math.abs(point[2]-surface.rings[index].height/1000)<1e-15);
      }
    });
    // Looking north, the east and west ends of the ground ring are as deep as
    // the center, so their distance on screen is the width at the scale there.
    const camera={azimuth:0,elevation:48,distance:8,focus:center},project=point=>sceneProject(point,camera,800,520);
    const east=project(rings[0][0]),west=project(rings[0][segments/2]),middle=project(center);
    assert.ok(Math.abs((east.x-west.x)/middle.scale*1000-width.metres)<1e-3);
  }
  for(const bad of [[[0,0],13],[[0,0,0],11],[[0,0,0],25],[[0,0,NaN],24]])
    assert.throws(()=>estimateRings(bad[0],estimateSurface(estimate,500,13),bad[1]),RangeError);
});

test('the words say estimate, name the source and the assumption and never say reconstruction',()=>{
  const tag=funnelEstimateTag(estimate);
  assert.equal(tag,'Estimate from the vortex fit of Bluestein and colleagues (2018). Assumed to meet the ground at the reported width.');
  for(const width of widths.widths){
    const caption=funnelEstimateCaption(estimate,width);
    assert.match(caption,/^Shaded surface: An estimate of where condensation could reach, not an observed shape\./);
    assert.match(caption,/Bluestein and colleagues \(2018\)/);
    assert.match(caption,/81\.5 m per second at about 800 m from the center\./);
    assert.match(caption,/assumed to be symmetric and in cyclostrophic balance/);
    assert.match(caption,new RegExp(`For this period that width is about ${width.metres} m\\.`));
    assert.match(caption,/It is not a wind field, a footprint or a damage width\.$/);
    assert.match(funnelEstimateCaption(estimate,width,{inView:false}),/ The surface is outside this view\.$/);
    for(const words of [tag,caption,ESTIMATE_BASIS]){
      assert.match(words,/\bestimate\b/i);
      assert.doesNotMatch(words,/reconstruct/i);
      assert.doesNotMatch(words,/\bEF\d|rating/i);
    }
  }
});

test('records that drop the label, the source, the numbers or the reported widths are refused',()=>{
  const set=(key,value)=>record=>{record[key]=value;};
  const inProfile=(key,value)=>record=>{record.profile[key]=value;};
  const inSource=(key,value)=>record=>{record.sources[0][key]=value;};
  const swap=(key,old,next)=>record=>{assert.ok(record[key].includes(old),old);record[key]=record[key].replace(old,next);};
  const cases=[
    ['another event',/different event or schema/,set('event','joplin-2011')],
    ['an unknown top field',/different event or schema/,set('note','x')],
    ['another schema',/different event or schema/,set('schema',2)],
    ['another kind',/its kind, its surface/,set('kind','reconstruction')],
    ['another surface',/its kind, its surface/,set('surface','maximum_wind')],
    ['a width from a rating',/its kind, its surface/,set('sized_by','rating')],
    ['another placement',/its kind, its surface/,set('placement','surveyed_position')],
    ['no sources',/bounded source list/,set('sources',[])],
    ['an unknown source field',/Unsupported funnel estimate source fields/,inSource('title','x')],
    ['a repeated source',/distinct identities/,record=>{record.sources.push(structuredClone(record.sources[0]));}],
    ['a plain HTTP source address',/plain HTTPS address/,inSource('url','http://doi.org/10.1175/MWR-D-18-0073.1')],
    ['a source without a citation',/plain HTTPS address/,inSource('citation','')],
    ['another profile form',/Unsupported funnel estimate profile/,inProfile('form','rankine')],
    ['an unknown profile field',/Unsupported funnel estimate profile/,inProfile('rating','EF3')],
    ['a speed in hundredths',/tenths of a metre per second/,inProfile('peak_speed_m_s',81.55)],
    ['a speed given as text',/tenths of a metre per second/,inProfile('peak_speed_m_s','81.5')],
    ['a speed past the bound',/tenths of a metre per second/,inProfile('peak_speed_m_s',151)],
    ['a fractional radius',/whole metres/,inProfile('peak_radius_m',800.5)],
    ['an undeclared profile source',/does not declare/,inProfile('source_id','someone-else')],
    ['no place in the source',/does not declare/,inProfile('locator',' ')],
    ['a fractional top',/height of its top/,set('top_metres',450.5)],
    ['a top below the bound',/height of its top/,set('top_metres',10)],
    ['no assumption',/tag, statement, assumption and limits/,set('assumption','')],
    ['a tag with a character that does not show',/tag, statement, assumption and limits/,set('tag','Estimate\u200b')],
    ['a tag that drops the word estimate',/must say estimate/,swap('tag','Estimate from','Surface from')],
    ['a statement that drops the word estimate',/must say estimate/,swap('statement','An estimate of','A picture of')],
    ['a tag that drops the source',/must say estimate/,swap('tag','Bluestein and colleagues (2018)','a radar study')],
    ['a tag that drops the assumption',/what is assumed/,swap('tag','Assumed to meet','Meets')],
    ['an assumption that assumes nothing',/what is assumed/,record=>{record.assumption=record.assumption.replaceAll('assumed','known');}],
    ['a statement with another speed',/speed and the radius/,swap('statement','81.5 m per second','70 m per second')],
    ['a statement with another radius',/speed and the radius/,swap('statement','about 800 m ','about 600 m ')],
    ['limits with another top',/height the drawing stops at/,swap('limits','drawn to 450 m','drawn to 300 m')],
    ['a tag that says reconstruction',/never called a reconstruction/,record=>{record.tag+=' A reconstruction.';}],
    ['limits that say reconstructed',/never called a reconstruction/,record=>{record.limits+=' Reconstructed from radar.';}],
    // The build and the browser have to refuse the same records, so the two
    // cases their own rules once read differently are held here and in Python.
    ['a tag whose estimate holds a long s',/must say estimate/,swap('tag','Estimate from','E'+String.fromCharCode(0x17f)+'timate from')],
    ['an impossible review date',/review date/,set('reviewed_on','2026-02-30')],
    ['a review date in year 0',/review date/,set('reviewed_on','0000-01-01')],
    ['a top above the fitted level',/below the fitted condensation level/,record=>{record.top_metres=950;record.limits=record.limits.replace('drawn to 450 m','drawn to 950 m');}],
  ];
  // Each case is refused for its own reason, so a missing rule cannot hide behind another.
  for(const [name,reason,edit] of cases){const record=copy();edit(record);assert.throws(()=>valid(record),reason,name);}
  for(const bad of [null,[],'record'])assert.throws(()=>valid(bad),/different event or schema/);
  for(const reported of [null,undefined,{},{widths:[]}])assert.throws(()=>validateFunnelEstimate(copy(),'el-reno-2013',reported),/needs the reported widths it is sized by/);
});
