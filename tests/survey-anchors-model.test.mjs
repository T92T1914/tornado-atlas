// Replay manifest versions 3 and 4 on two authored fixtures. Nothing in them is a historical record or a
// radar reading. The last test reads the published package of Bridge Creek and Moore.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {webcrypto} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {loadEventPackage,validateFeatureShapes,validatePackage,validatePublishedPositions} from '../web/event-package-model.mjs';
import {SURVEY_COVERAGE,RADAR_COVERAGE,RADAR_ROLE,validateSurveyAnchors,prepareSurveyTrack,markerAt,distanceAt,positionAtDistance,radarPointsAt} from '../web/survey-anchors-model.mjs';

const fixture=JSON.parse(await readFile(new URL('fixtures/survey-anchors-synthetic.json',import.meta.url),'utf8'));
// The version 4 fixture is the version 3 fixture with radar sources, radar points and the member radar_track.
const radarFixture=JSON.parse(await readFile(new URL('fixtures/radar-track-synthetic.json',import.meta.url),'utf8'));
// A version 1 package with published positions. The comparison of malformed features covers it as well.
const publishedFixture=JSON.parse(await readFile(new URL('fixtures/package-synthetic.json',import.meta.url),'utf8'));
const elReno=JSON.parse(await readFile(new URL('../web/events/el-reno-2013.json',import.meta.url),'utf8'));
const repository=fileURLToPath(new URL('../',import.meta.url));
const copy=value=>JSON.parse(JSON.stringify(value));
// The fixture after one refusal's steps. Each step sets or deletes the value at a path.
function changed(steps,source=fixture){
  const document={config:copy(source.config),bundle:copy(source.bundle)};
  for(const step of steps){
    const path=step.set??step.delete;
    let target=document;
    for(const key of path.slice(0,-1))target=target[key];
    const last=path.at(-1);
    if(step.delete){if(Array.isArray(target))target.splice(last,1);else delete target[last];}
    else target[last]=step.value;
  }
  return document;
}
// The checks the loader makes, in its order: the manifest, the shape of every feature and the bundle.
function admit({config,bundle},entry=fixture.entry){
  validatePackage({...config,bundle_sha256:'0'.repeat(64)},entry);
  validateFeatureShapes(bundle.geometry);
  if(config.schema_version===1)return validatePublishedPositions(bundle.geometry,config);
  return validateSurveyAnchors(bundle,config);
}
function python(script,timeout=20000){
  const completed=spawnSync(process.env.PYTHON||'python',['-c',script],{cwd:repository,encoding:'utf8',timeout,maxBuffer:16*1024*1024});
  assert.equal(completed.status,0,completed.stderr||String(completed.error));
  return JSON.parse(completed.stdout);
}

test('the fixture is admitted',()=>{
  assert.equal(admit(changed([])).exhibit.id,'synthetic-survey');
});
test('each listed change is refused, as the publication validator refuses it',()=>{
  assert.equal(fixture.refusals.length,59);
  for(const refusal of fixture.refusals)
    assert.throws(()=>admit(changed(refusal.steps)),error=>error.message.includes(refusal.browser),refusal.name);
});
test('each change inside a limit is still admitted',()=>{
  assert.equal(fixture.admitted.length,3);
  for(const change of fixture.admitted)assert.doesNotThrow(()=>admit(changed(change.steps)),change.name);
});
test('the word check reads ASCII letters as the publication validator does',()=>{
  for(const [label,refused] of [['Row 1 \u00e9observed',true],['Row 1 ob\u017ferved',false],['Row 1 OBSERVED',true]]){
    const document=changed([]);
    document.bundle.anchor_rows.rows[1].label=label;
    if(refused)assert.throws(()=>admit(document),/may not call its position observed, surveyed or measured/,label);
    else assert.doesNotThrow(()=>admit(document),label);
  }
});
test('an unknown version is refused',()=>{
  // Version 4 is known since the radar points, so the unknown version here is 5.
  const config={...copy(fixture.config),schema_version:5,bundle_sha256:'0'.repeat(64)};
  assert.throws(()=>validatePackage(config,fixture.entry),/Unsupported replay fields/);
  delete config.placement_sources;
  assert.throws(()=>validatePackage(config,fixture.entry),/Replay identity or schema differs from the selected event/);
});
test('the survey checks refuse another coverage on their own',()=>{
  const {config,bundle}=changed([]);
  assert.doesNotThrow(()=>validateSurveyAnchors(bundle,config));
  config.coverage.appearance='bounded_timeline';
  assert.throws(()=>validateSurveyAnchors(bundle,config),/Survey anchors admit one combination/);
});
test('a clock on a day the calendar does not hold is refused',()=>{
  const {config,bundle}=JSON.parse(JSON.stringify({config:fixture.config,bundle:fixture.bundle}).replaceAll('2000-01-01T','2001-02-29T'));
  assert.throws(()=>validateSurveyAnchors(bundle,config),/The clock does not match the ordered anchor positions/);
});
test('a note kind or a geometry type that is not a plain name is refused',()=>{
  for(const kind of ['constructor','toString','__proto__',['source_conflict'],null]){
    const document=changed([]);
    document.bundle.clock_notes.notes[0].kind=kind;
    assert.throws(()=>admit(document),/A clock note gives every value, and a conflict has at least two/,String(kind));
  }
  const document=changed([]);
  document.bundle.geometry.features[0].geometry.type=['Polygon'];
  assert.throws(()=>admit(document),/Unsupported geographic feature role/);
});
// The fixture cut down to its two tips, on a midline of a given length and a clock of a given number of minutes.
function allTipPackage(total=4000,minutes=10){
  const {config,bundle}=changed([]);
  const end=`2000-01-01T${String(Math.floor(minutes/60)).padStart(2,'0')}:${String(minutes%60).padStart(2,'0')}:00Z`;
  config.placement_sources=[];config.clock.end_utc=end;
  const features=bundle.geometry.features,rows=bundle.anchor_rows.rows;
  features[1].properties.cumulative_m[4]=total;
  Object.assign(features.at(-1).properties,{utc:end,along_m:total});
  Object.assign(rows.at(-1),{utc:end,along_m:total});
  bundle.geometry.features=[...features.slice(0,3),features.at(-1)];
  bundle.anchor_rows.rows=[rows[0],rows.at(-1)];
  bundle.anchor_rows.legs=[{from:'start',to:'end',basis:'interpolation',length_m:total}];
  bundle.clock_notes.notes=[];
  return {config,bundle};
}
test('an all tip package needs no placement source',()=>{
  const document=allTipPackage();
  assert.equal(admit(document).anchor_rows.rows.length,2);
});
test('the marker reaches the last pin without passing it',()=>{
  // With this clock and this length, distance times seconds over seconds lands one rounding step past the end.
  const total=59000.03,seconds=4920;
  assert.ok(total*seconds/seconds>total);
  const {config,bundle}=allTipPackage(total,82);
  admit({config,bundle});
  const track=prepareSurveyTrack(bundle,config);
  assert.equal(track.duration,seconds);
  const last=markerAt(track,seconds);
  assert.deepEqual([last.along_m,last.coordinates,last.basis,last.row],[total,[0.04,0.005],'estimate','end']);
  for(let second=0;second<=seconds;second+=1){
    const along=distanceAt(track.pins,second);
    assert.ok(along>=0&&along<=total,`distance at ${second}`);
  }
});
test('El Reno keeps its own version, and earlier versions refuse the new values as before',()=>{
  const entry={id:'el-reno-2013'};
  assert.equal(validatePackage(copy(elReno),entry).schema_version,2);
  assert.throws(()=>validatePackage({...copy(elReno),schema_version:3},entry),/Unsupported replay fields/);
  assert.throws(()=>validatePackage({...copy(elReno),schema_version:3,placement_sources:[]},entry),/Unsupported reconstruction coverage/);
  for(const [key,value] of Object.entries(SURVEY_COVERAGE)){
    if(elReno.coverage[key]===value)continue;
    const config=copy(elReno);config.coverage[key]=value;
    assert.throws(()=>validatePackage(config,entry),/Unsupported reconstruction coverage/,key);
  }
  for(const version of [1,2]){
    const config={...copy(fixture.config),schema_version:version,bundle_sha256:'0'.repeat(64)};
    assert.throws(()=>validatePackage(config,fixture.entry),/Unsupported replay fields/);
    delete config.placement_sources;
    assert.throws(()=>validatePackage(config,fixture.entry),/Unsupported reconstruction coverage/);
  }
});
test('the marker carries the basis of its pin for one second and of its leg at every other second',()=>{
  const track=prepareSurveyTrack(copy(fixture.bundle),fixture.config);
  assert.equal(track.duration,600);
  const at=seconds=>markerAt(track,seconds);
  assert.deepEqual({...at(0),utc:null},{coordinates:[0,0.005],utc:null,along_m:0,basis:'estimate',row:'start',from:'start',to:'row-1',stretches:[]});
  const between=at(60);
  assert.equal(between.basis,'interpolation');assert.equal(between.row,null);
  assert.deepEqual([between.from,between.to,between.along_m],['start','row-1',750]);
  assert.ok(Math.abs(between.coordinates[0]-0.0075)<1e-12&&between.coordinates[1]===0.005);
  assert.equal(between.utc,'2000-01-01T00:01:00.000Z');
  // The first second of the printed minute belongs to the pin, and the next second does not.
  assert.deepEqual([at(120).basis,at(120).row],['estimate','row-1']);
  assert.deepEqual([at(120.5).basis,at(120.5).row,at(120.5).from,at(120.5).to],['estimate','row-1','row-1','row-3']);
  assert.deepEqual([at(121).basis,at(121).row],['interpolation',null]);
  assert.deepEqual([at(119.999).basis,at(119.999).from,at(119.999).to],['interpolation','start','row-1']);
  // An unpinned row is named while the marker is inside its stretch, and its time is never a pin.
  assert.deepEqual([at(240).basis,at(240).stretches,Math.round(at(240).along_m)],['interpolation',['row-2'],2180]);
  assert.deepEqual(at(200).stretches,[]);
  assert.deepEqual([at(600).basis,at(600).row,at(600).coordinates],['estimate','end',[0.04,0.005]]);
  for(const outside of [-1,600.001,NaN,Infinity])assert.equal(at(outside),null);
  assert.ok([...Array(601).keys()].every(second=>['estimate','interpolation'].includes(at(second).basis)));
});
test('position uses the carried distances and not the coordinates',()=>{
  // The second segment is longer in degrees than the first. Its carried length is the same, and that is what counts.
  const coordinates=[[0,0],[0.01,0],[0.03,0.02]],cumulative=[0,1000,2000];
  assert.deepEqual(positionAtDistance(coordinates,cumulative,0),[0,0]);
  assert.deepEqual(positionAtDistance(coordinates,cumulative,1000),[0.01,0]);
  const middle=positionAtDistance(coordinates,cumulative,1500);
  assert.ok(Math.abs(middle[0]-0.02)<1e-12&&Math.abs(middle[1]-0.01)<1e-12);
  assert.deepEqual(positionAtDistance(coordinates,cumulative,2000),[0.03,0.02]);
  for(const outside of [-0.5,2000.5,NaN])assert.throws(()=>positionAtDistance(coordinates,cumulative,outside),RangeError);
  const pins=[{seconds:0,along_m:0},{seconds:120,along_m:1500}];
  for(const outside of [-1,121,NaN])assert.throws(()=>distanceAt(pins,outside),RangeError);
});
test('the build and the browser put the marker at the same place at every sampled second',()=>{
  const expected=python(`import json
from pathlib import Path
from atlas.survey_anchors import distance_at, position_at_distance
bundle = json.loads(Path('tests/fixtures/survey-anchors-synthetic.json').read_text(encoding='utf-8'))['bundle']
features = bundle['geometry']['features']
line = next(f for f in features if f['geometry']['type'] == 'LineString')
pins = [(int(f['properties']['utc'][14:16]) * 60, f['properties']['along_m']) for f in features if f['geometry']['type'] == 'Point']
rows = []
for second in [*range(0, 601, 7), 600]:
    along = distance_at(pins, second)
    rows.append([second, along, position_at_distance(line['geometry']['coordinates'], line['properties']['cumulative_m'], along)])
print(json.dumps(rows))
`);
  const track=prepareSurveyTrack(copy(fixture.bundle),fixture.config);
  assert.equal(expected.length,87);
  assert.equal(expected.at(-1)[0],600);
  for(const [second,along,coordinates] of expected){
    const marker=markerAt(track,second);
    assert.ok(Math.abs(marker.along_m-along)<1e-9,`distance at ${second}`);
    assert.ok(marker.coordinates.every((value,axis)=>Math.abs(value-coordinates[axis])<1e-12),`position at ${second}`);
  }
});
test('a published version 3 packet loads through the shared browser boundary beside El Reno',async()=>{
  const assets=python(`import json, tempfile
from pathlib import Path
from tests.test_survey_anchors import survey_replay_root
from atlas.event_package import build_event_packages
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    packet = build_event_packages(root, survey_replay_root(root))
    print(json.dumps({name: value.decode('utf-8') if isinstance(value, bytes) else json.dumps(value) for name, value in packet.items()}))
`);
  const fetcher=async path=>Object.hasOwn(assets,path)?new Response(assets[path]):new Response('',{status:404});
  const survey=await loadEventPackage('synthetic-survey',{fetcher,subtle:webcrypto.subtle});
  assert.equal(survey.config.schema_version,3);
  assert.deepEqual(survey.config.coverage,{...SURVEY_COVERAGE});
  assert.equal(survey.data.anchor_rows.rows.length,5);
  assert.equal(markerAt(prepareSurveyTrack(survey.data,survey.config),300).basis,'interpolation');
  const first=await loadEventPackage('el-reno-2013',{fetcher,subtle:webcrypto.subtle});
  assert.equal(first.config.schema_version,2);
  // A bundle that gains an appearance member is refused by the loader itself.
  const bundle={...JSON.parse(assets['fixture/survey.json']),reported_widths:null},raw=JSON.stringify(bundle);
  const digest=Array.from(new Uint8Array(await webcrypto.subtle.digest('SHA-256',new TextEncoder().encode(raw))),value=>value.toString(16).padStart(2,'0')).join('');
  const mixed={...assets,'fixture/survey.json':raw,'events/synthetic-survey.json':JSON.stringify({...JSON.parse(assets['events/synthetic-survey.json']),bundle_sha256:digest})};
  await assert.rejects(loadEventPackage('synthetic-survey',{fetcher:async path=>new Response(mixed[path]),subtle:webcrypto.subtle}),/registers no appearance, width or funnel estimate/);
});

// Replay manifest version 4. A radar point is the middle of a velocity signature in one sweep of one radar. It is no pin.
const radarPoints=bundle=>bundle.geometry.features.filter(feature=>feature.properties.role===RADAR_ROLE);
// What the checks of the loader do with a package: admitted, refused with a message of their own, or tripped.
function verdict(document,entry){
  try{admit(document,entry);return 'admitted';}
  catch(error){return error?.constructor===Error?'refused':`tripped ${error?.constructor?.name}: ${error?.message}`;}
}
test('the version 4 fixture is admitted',()=>{
  const document=changed([],radarFixture);
  assert.equal(admit(document).exhibit.id,'synthetic-survey');
  assert.equal(document.config.schema_version,4);
  assert.deepEqual(document.config.coverage,{...RADAR_COVERAGE});
  assert.deepEqual(document.bundle.radar_track.entries.map(entry=>entry.result),['placed','in_doubt','not_placed','not_placed','placed','in_doubt','in_doubt']);
  assert.deepEqual(radarPoints(document.bundle).map(point=>point.properties.volume),[document.bundle.radar_track.entries[0].volume,document.bundle.radar_track.entries[4].volume]);
});
test('each listed change of the version 4 fixture is refused, as the publication validator refuses it',()=>{
  assert.equal(radarFixture.refusals.length,141);
  for(const refusal of radarFixture.refusals)
    assert.throws(()=>admit(changed(refusal.steps,radarFixture)),error=>error.constructor===Error&&error.message.includes(refusal.browser),refusal.name);
});
test('each change of the version 4 fixture inside a limit is still admitted',()=>{
  assert.equal(radarFixture.admitted.length,11);
  for(const change of radarFixture.admitted)assert.doesNotThrow(()=>admit(changed(change.steps,radarFixture)),change.name);
});
test('both validators give the same verdict on a value of another kind at every place of the radar part',()=>{
  const {values,rows}=python(`import json
from tests.test_radar_points import OTHER_KINDS, verdicts
print(json.dumps({'values': OTHER_KINDS, 'rows': verdicts()}))
`,120000);
  assert.ok(rows.length>5000,String(rows.length));
  let admitted=0;
  for(const [path,number,expected] of rows){
    const own=verdict(changed([{set:path,value:copy(values[number])}],radarFixture));
    assert.equal(own,expected,`${JSON.stringify(path)} set to ${JSON.stringify(values[number])}`);
    admitted+=own==='admitted';
  }
  // Most places hold one kind of value. A few are free numbers or free words, and a value of their kind passes.
  assert.ok(admitted>0&&admitted<rows.length/20,String(admitted));
});
test('both validators give the same verdict on every change of the kind of a value in a feature',()=>{
  const {published,survey,radar}=python(`import json
from tests.test_radar_points import FIXTURE, PUBLISHED, SURVEY, feature_verdicts
print(json.dumps({'published': feature_verdicts(PUBLISHED), 'survey': feature_verdicts(SURVEY), 'radar': feature_verdicts(FIXTURE)}))
`,120000);
  for(const [rows,source,count,passing] of [[published,publishedFixture,895,104],[survey,fixture,1707,136],[radar,radarFixture,2155,164]]){
    assert.equal(rows.length,count);
    let admitted=0;
    for(const [step,expected] of rows){
      const own=verdict(changed([copy(step)],source),source.entry);
      assert.equal(own,expected,JSON.stringify(step));
      admitted+=own==='admitted';
    }
    assert.equal(admitted,passing);
  }
});
test('the marker never reads a radar point',()=>{
  const document=changed([],radarFixture);
  const track=prepareSurveyTrack(document.bundle,document.config),before=prepareSurveyTrack(copy(fixture.bundle),fixture.config);
  assert.equal(track.pins.length,4);
  assert.deepEqual(track.pins,before.pins);
  assert.equal(track.duration,600);
  for(let step=0;step<=1200;step+=1)assert.deepEqual(markerAt(track,step/2),markerAt(before,step/2),`marker at ${step/2}`);
  // Every part a version 3 package holds is unchanged, and the radar part stands after it.
  assert.deepEqual(document.bundle.geometry.features.slice(0,6),fixture.bundle.geometry.features);
  assert.deepEqual(Object.keys(document.bundle),[...Object.keys(fixture.bundle),'radar_track']);
  assert.ok(radarPoints(document.bundle)[0].properties.utc<document.config.clock.start_utc);
});
test('the word check of the radar track reads ASCII letters as the publication validator does',()=>{
  for(const [statement,refused] of [['Fixture \u00e9observed',true],['Fixture ob\u017ferved',false],['Fixture OBSERVED',true]]){
    const document=changed([],radarFixture);
    document.bundle.radar_track.archive.statement=statement;
    if(refused)assert.throws(()=>admit(document),/may not call anything observed, surveyed or measured/,statement);
    else assert.doesNotThrow(()=>admit(document),statement);
  }
});
test('earlier versions read no radar part and refuse its fields',()=>{
  const entry={id:'el-reno-2013'};
  // Version 3 has no radar sources, no fifth coverage value and no radar role.
  const {config,bundle}=changed([]);
  assert.throws(()=>validatePackage({...config,bundle_sha256:'0'.repeat(64),radar_sources:radarFixture.config.radar_sources},fixture.entry),/Unsupported replay fields/);
  assert.throws(()=>validatePackage({...config,bundle_sha256:'0'.repeat(64),coverage:{...RADAR_COVERAGE}},fixture.entry),/Unsupported coverage fields/);
  bundle.geometry.features.push(radarPoints(radarFixture.bundle)[0]);
  assert.throws(()=>admit({config,bundle}),/Unsupported geographic feature role/);
  assert.throws(()=>validatePackage({...copy(elReno),radar_sources:radarFixture.config.radar_sources},entry),/Unsupported replay fields/);
  assert.throws(()=>validatePackage({...copy(elReno),coverage:{...elReno.coverage,radar:'lowest_sweep_velocity_couplet'}},entry),/Unsupported coverage fields/);
  assert.throws(()=>validatePackage({...copy(elReno),schema_version:4},entry),/Unsupported replay fields/);
  assert.throws(()=>validatePackage({...copy(elReno),schema_version:4,placement_sources:[],radar_sources:radarFixture.config.radar_sources},entry),/Unsupported coverage fields/);
  // The survey checks refuse the coverage of version 3 for a version 4 package on their own.
  const radar=changed([],radarFixture);
  radar.config.coverage={...SURVEY_COVERAGE};
  assert.throws(()=>validateSurveyAnchors(radar.bundle,radar.config),/Survey anchors admit one combination/);
});
test('a published version 4 packet loads through the shared browser boundary, with its clock read from its pins',async()=>{
  const assets=python(`import json, tempfile
from pathlib import Path
from tests.test_radar_points import radar_replay_root
from atlas.event_package import build_event_packages
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    packet = build_event_packages(root, radar_replay_root(root))
    print(json.dumps({name: value.decode('utf-8') if isinstance(value, bytes) else json.dumps(value) for name, value in packet.items()}))
`);
  const fetcher=async path=>Object.hasOwn(assets,path)?new Response(assets[path]):new Response('',{status:404});
  const radar=await loadEventPackage('synthetic-survey',{fetcher,subtle:webcrypto.subtle});
  assert.equal(radar.config.schema_version,4);
  assert.deepEqual(radar.config.coverage,{...RADAR_COVERAGE});
  assert.deepEqual(radar.config.radar_sources,radarFixture.config.radar_sources);
  // The last Point of the bundle is a radar point 40 seconds before the end of the clock, and the first radar point lies before its start.
  const points=radar.data.geometry.features.filter(feature=>feature.geometry.type==='Point');
  assert.deepEqual([points.length,radarPoints(radar.data).length,points.at(-1).properties.role],[6,2,RADAR_ROLE]);
  assert.deepEqual([points.at(-1).properties.utc,radar.config.clock.end_utc],['2000-01-01T00:09:20Z','2000-01-01T00:10:00Z']);
  assert.equal(markerAt(prepareSurveyTrack(radar.data,radar.config),300).basis,'interpolation');
  assert.equal((await loadEventPackage('el-reno-2013',{fetcher,subtle:webcrypto.subtle})).config.schema_version,2);
});
test('the published Bridge Creek and Moore package holds 12 radar points, and its marker stands where it stood without them',async()=>{
  const read=async name=>JSON.parse(await readFile(new URL(`../web/${name}`,import.meta.url),'utf8'));
  const index=await read('events.json'),config=await read('events/bridge-creek-moore-1999.json');
  const data=await read(config.bundle);
  assert.equal(config.schema_version,4);
  validatePackage(copy(config),index.events.find(event=>event.id===config.event_id));
  validateSurveyAnchors(data,config);
  const entries=data.radar_track.entries,count=result=>entries.filter(entry=>entry.result===result).length;
  assert.deepEqual([entries.length,count('placed'),count('in_doubt'),count('not_placed'),radarPoints(data).length],[20,12,5,3,12]);
  assert.deepEqual(entries.map(entry=>entry.volume),config.radar_sources.volumes.map(volume=>volume.name));
  // Eleven of the twelve points lie inside the clock. The sweep of the first is before the first pin.
  const inside=radarPoints(data).filter(point=>point.properties.utc>=config.clock.start_utc&&point.properties.utc<=config.clock.end_utc);
  assert.deepEqual([inside.length,radarPoints(data)[0].properties.utc],[11,'1999-05-03T23:22:07Z']);
  assert.equal(data.geometry.features.filter(feature=>feature.geometry.type==='LineString').length,1);
  // The same package with its radar part taken out is a version 3 package, and the marker of both is the same at every second.
  const {radar_track:member,...rest}=copy(data);
  const without={...rest,geometry:{...rest.geometry,features:rest.geometry.features.filter(feature=>feature.properties.role!==RADAR_ROLE)}};
  const {radar_sources:sources,...older}=copy(config);
  const before={...older,schema_version:3,coverage:{...SURVEY_COVERAGE}};
  validatePackage(copy(before),index.events.find(event=>event.id===config.event_id));
  validateSurveyAnchors(without,before);
  const track=prepareSurveyTrack(data,config),plain=prepareSurveyTrack(without,before);
  assert.deepEqual([track.pins.length,track.duration],[13,4920]);
  assert.deepEqual(track.pins,plain.pins);
  for(let second=0;second<=track.duration;second+=1)assert.deepEqual(markerAt(track,second),markerAt(plain,second),`marker at ${second}`);
});

// What the scene reads of the radar points. Every expectation is worked out here from the package.
const secondsOf=(utc,config)=>(Date.parse(utc)-Date.parse(config.clock.start_utc))/1000;
test('the scene takes a radar point from the second of its sweep on, and a point outside the clock never',()=>{
  const document=changed([],radarFixture);
  const track=prepareSurveyTrack(document.bundle,document.config);
  const points=radarPoints(document.bundle);
  // The first point of the fixture lies 99 seconds before the clock, and the second 560 seconds into it.
  assert.deepEqual(track.radar.map(point=>[point.volume,point.seconds,point.in_clock]),
    points.map(point=>[point.properties.volume,secondsOf(point.properties.utc,document.config),secondsOf(point.properties.utc,document.config)>=0]));
  assert.deepEqual(track.radar.map(point=>[point.seconds,point.in_clock]),[[-99,false],[560,true]]);
  for(const [position,point] of points.entries()){
    const {volume,utc,height_above_antenna_m,beam_height_m,beam_width_m,range_m}=point.properties;
    assert.deepEqual({...track.radar[position]},{volume,utc,seconds:secondsOf(utc,document.config),in_clock:position===1,
      height_above_antenna_m,beam_height_m,beam_width_m,range_m,coordinates:point.geometry.coordinates});
  }
  assert.deepEqual(radarPointsAt(track,0),[]);
  assert.deepEqual(radarPointsAt(track,559.999),[]);
  assert.deepEqual(radarPointsAt(track,560).map(point=>point.volume),['KSYN20000101_000900']);
  // A point stays once the clock has reached it, and the point before the clock is drawn at no second.
  for(let second=560;second<=track.duration;second+=1)assert.deepEqual(radarPointsAt(track,second).map(point=>point.volume),['KSYN20000101_000900']);
  assert.deepEqual(radarPointsAt(track,Number.NaN),[]);
  // A sweep in doubt has a center in its entry and no point, so the scene has nothing to draw for it.
  const doubted=document.bundle.radar_track.entries.filter(entry=>entry.result==='in_doubt');
  assert.equal(doubted.length,3);
  for(const entry of doubted){
    assert.ok(entry.center);
    assert.ok(!track.radar.some(point=>point.volume===entry.volume));
  }
  // The list of points cannot be changed by the scene, and a version 3 package has none.
  assert.throws(()=>track.radar.push({}),TypeError);
  assert.throws(()=>{track.radar[1].seconds=0;},TypeError);
  assert.deepEqual(prepareSurveyTrack(copy(fixture.bundle),fixture.config).radar,[]);
});
test('a radar point after the end of the clock is kept for the list and never drawn',()=>{
  const document=changed([],radarFixture);
  // The clock of the fixture ends at its last pin. A copy of the track with the first point moved past that end stands in for such a package.
  const track=prepareSurveyTrack(document.bundle,document.config);
  const late={...track,radar:[{...track.radar[0],seconds:track.duration+1,in_clock:false},track.radar[1]]};
  assert.deepEqual(radarPointsAt(late,track.duration).map(point=>point.volume),['KSYN20000101_000900']);
});
test('the published package gives the scene 11 radar points, each from its own second, in the order of their sweeps',async()=>{
  const read=async name=>JSON.parse(await readFile(new URL(`../web/${name}`,import.meta.url),'utf8'));
  const config=await read('events/bridge-creek-moore-1999.json'),data=await read(config.bundle);
  const track=prepareSurveyTrack(data,config);
  const placed=data.radar_track.entries.filter(entry=>entry.result==='placed');
  assert.deepEqual(track.radar.map(point=>point.volume),placed.map(entry=>entry.volume));
  assert.deepEqual(track.radar.map(point=>point.seconds),placed.map(entry=>secondsOf(entry.center.utc,config)));
  assert.deepEqual(track.radar.map(point=>point.in_clock),[false,...Array(11).fill(true)]);
  assert.equal(track.radar[0].seconds,-233);
  const inside=track.radar.filter(point=>point.in_clock);
  for(const [position,point] of inside.entries()){
    assert.deepEqual(radarPointsAt(track,point.seconds-1).map(item=>item.volume),inside.slice(0,position).map(item=>item.volume),point.volume);
    assert.deepEqual(radarPointsAt(track,point.seconds).map(item=>item.volume),inside.slice(0,position+1).map(item=>item.volume),point.volume);
  }
  assert.equal(radarPointsAt(track,track.duration).length,11);
  // No sweep in doubt and no sweep that is not placed gives the scene a point at any second.
  const without=new Set(data.radar_track.entries.filter(entry=>entry.result!=='placed').map(entry=>entry.volume));
  assert.equal(without.size,8);
  for(let second=0;second<=track.duration;second+=1)assert.ok(!radarPointsAt(track,second).some(point=>without.has(point.volume)),String(second));
});
