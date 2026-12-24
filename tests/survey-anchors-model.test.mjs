// Replay manifest version 3 on an authored fixture. Nothing here is a historical record.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {webcrypto} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {loadEventPackage,validatePackage} from '../web/event-package-model.mjs';
import {SURVEY_COVERAGE,validateSurveyAnchors,prepareSurveyTrack,markerAt,distanceAt,positionAtDistance} from '../web/survey-anchors-model.mjs';

const fixture=JSON.parse(await readFile(new URL('fixtures/survey-anchors-synthetic.json',import.meta.url),'utf8'));
const elReno=JSON.parse(await readFile(new URL('../web/events/el-reno-2013.json',import.meta.url),'utf8'));
const repository=fileURLToPath(new URL('../',import.meta.url));
const copy=value=>JSON.parse(JSON.stringify(value));
// The fixture after one refusal's steps. Each step sets or deletes the value at a path.
function changed(steps){
  const document={config:copy(fixture.config),bundle:copy(fixture.bundle)};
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
// The two checks the loader makes, in its order. The manifest comes first and the bundle second.
function admit({config,bundle}){
  validatePackage({...config,bundle_sha256:'0'.repeat(64)},fixture.entry);
  return validateSurveyAnchors(bundle,config);
}
function python(script){
  const completed=spawnSync(process.env.PYTHON||'python',['-c',script],{cwd:repository,encoding:'utf8',timeout:20000,maxBuffer:4*1024*1024});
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
  const config={...copy(fixture.config),schema_version:4,bundle_sha256:'0'.repeat(64)};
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
