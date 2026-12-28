import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {webcrypto} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {loadEventPackage,selectEvent,validatePackage,readManifest,displayClock} from '../web/event-package-model.mjs';
import {preparePositions} from '../web/playback-model.mjs';
import {anchorAt} from '../web/footage-model.mjs';
const root=new URL('../web/',import.meta.url);
const index=JSON.parse(await readFile(new URL('events.json',root),'utf8'));
const config=JSON.parse(await readFile(new URL('events/el-reno-2013.json',root),'utf8'));
const chronology=await readFile(new URL('events/joplin-2011-chronology.json',root));
const radarReference=JSON.parse(chronology).radar_context.reference;
const radarDossier=await readFile(new URL(radarReference.file,root));
const bundle=await readFile(new URL('data.json',root));

test('Python publication packet loads two independent replay inputs through the existing browser boundary',async()=>{
  const script=`import json, tempfile
from pathlib import Path
from tests.test_event_publication import two_replay_root
from atlas.event_package import build_event_packages
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    packet = build_event_packages(root, two_replay_root(root))
    print(json.dumps({name: value.decode('utf-8') if isinstance(value, bytes) else json.dumps(value) for name, value in packet.items()}))
`;
  const completed=spawnSync(process.env.PYTHON||'python',['-c',script],{
    cwd:fileURLToPath(new URL('../',import.meta.url)),encoding:'utf8',timeout:20000,maxBuffer:4*1024*1024,
  });
  assert.equal(completed.status,0,completed.stderr||String(completed.error));
  const assets=JSON.parse(completed.stdout),calls=[];
  const fetcher=async path=>{calls.push(path);return Object.hasOwn(assets,path)?new Response(assets[path]):new Response('',{status:404});};
  const first=await loadEventPackage('el-reno-2013',{fetcher,subtle:webcrypto.subtle});
  const second=await loadEventPackage('synthetic-package',{fetcher,subtle:webcrypto.subtle});
  assert.equal(first.data.exhibit.id,'el-reno-2013');
  assert.equal(second.data.exhibit.id,'synthetic-package');
  assert.equal(second.config.bundle,'fixture/observations.json');
  assert.equal(second.config.clock.start_utc,'2000-01-01T00:00:00Z');
  assert.equal(second.data.geometry.features.filter(row=>row.geometry.type==='Point').length,2);
  assert.deepEqual(calls,['events.json','events/el-reno-2013.json','data.json','events.json','events/synthetic-package.json','fixture/observations.json']);
  assert.notDeepEqual(first.config.geography_source,second.config.geography_source);
  const mixed={...assets,'fixture/observations.json':assets['data.json']};
  await assert.rejects(loadEventPackage('synthetic-package',{
    fetcher:async path=>new Response(mixed[path]),subtle:webcrypto.subtle,
  }),/different revisions/);
});
function fixture(overrides={}){
  const calls=[],assets={'events.json':JSON.stringify(index),'events/el-reno-2013.json':JSON.stringify(config),'data.json':bundle,'events/joplin-2011-chronology.json':chronology,[radarReference.file]:radarDossier,...overrides};
  return {calls,fetcher:async(path)=>{calls.push(path);return assets[path]===null?new Response('',{status:404}):new Response(assets[path]);},subtle:webcrypto.subtle};
}
test('published package loads its exact event, source and clock',async()=>{
  const result=await loadEventPackage(null,fixture());
  assert.equal(result.event.id,'el-reno-2013');
  assert.equal(result.data.exhibit.id,result.event.id);
  assert.equal(result.config.clock.start_utc,'2013-05-31T23:04:00+00:00');
  assert.match(displayClock(result.config.clock.time_zone)(result.config.clock.start_utc),/6:04:00 PM CDT/);
});
test('documentary-only event loads its own retained radar record without borrowing geographic replay',async()=>{
  const env=fixture(),result=await loadEventPackage('joplin-2011',env);
  assert.equal(result.data,null);assert.equal(result.config,null);
  assert.equal(result.event.documentary,'joplin.html');assert.deepEqual(env.calls,['events.json','events/joplin-2011-chronology.json',radarReference.file]);assert.equal(result.chronology.event_id,'joplin-2011');
  assert.equal(result.radarContext.state,'available');assert.equal(result.radarContext.reference.dossier_sha256,radarReference.dossier_sha256);
});
test('explicit unknown and empty event do not silently default',()=>{
  for(const id of ['unknown','', '../el-reno-2013'])assert.throws(()=>selectEvent(index,id),/not in/);
});
test('mixed deployment and missing assets fail before rendering',async()=>{
  await assert.rejects(loadEventPackage(null,fixture({'data.json':Buffer.concat([bundle,Buffer.from(' ')] )})),/different revisions/);
  for(const path of ['events.json','events/el-reno-2013.json','data.json'])await assert.rejects(loadEventPackage(null,fixture({[path]:null})),/Could not load/);
  await assert.rejects(loadEventPackage(null,{...fixture(),subtle:null}),/HTTPS/);
  await assert.rejects(loadEventPackage(null,{...fixture(),fetcher:async()=>{throw new TypeError('Failed to fetch');}}),/Check the connection or open the documentary/);
});
test('a replay version is read as it is written',async()=>{
  const written=JSON.stringify(config);
  assert.deepEqual(readManifest(written),config);
  for(const version of ['2.0','2.5','2e0','"2"','null','true','-2'])
    assert.throws(()=>readManifest(written.replace('"schema_version":2','"schema_version":'+version)),/written as a whole number/,version);
  assert.throws(()=>readManifest(written.replace('"schema_version":2,','')),/written as a whole number/);
  assert.throws(()=>readManifest(written.replace('"schema_version":2','"schema_version":2,"schema_version":2')),/written as a whole number/);
  // A page sent in place of the manifest is no manifest at all, and the message says nothing of a version.
  for(const text of ['','<!DOCTYPE html>'])assert.throws(()=>readManifest(text),SyntaxError,text);
  await assert.rejects(loadEventPackage(null,fixture({'events/el-reno-2013.json':written.replace('"schema_version":2','"schema_version":2.0')})),/written as a whole number/);
});
test('a malformed feature of a version 2 package is refused with a message',async()=>{
  const first=(g,type)=>g.features.find(f=>f.geometry.type===type);
  const cases=[[/list of features/,g=>g.features=null],[/list of features/,g=>g.source='text'],[/geometry and properties/,g=>g.features[0]=null],
    [/geometry and properties/,g=>g.features[0].geometry=[]],[/geometry and properties/,g=>g.features[0].properties='text'],
    [/feature role/,g=>g.features[0].geometry.type=['Point']],[/geographic coordinates/,g=>delete g.features[0].geometry.coordinates],
    [/geographic coordinates/,g=>first(g,'Polygon').geometry.coordinates=[0,0]],
    [/geographic coordinates/,g=>first(g,'LineString').geometry.coordinates[1][0]=null],
    [/closed source rings/,g=>first(g,'Polygon').geometry.coordinates=[]],[/at least two coordinates/,g=>first(g,'LineString').geometry.coordinates=[]],
    [/one path and one outline/,g=>g.features=g.features.filter(f=>f.geometry.type!=='Polygon')],[/one path and one outline/,g=>g.features=g.features.filter(f=>f.geometry.type!=='LineString')],
    [/feature role/,g=>g.features[0].properties.role='other'],[/provenance differs/,g=>g.features[0].properties.source_url='https://example.test/other'],
    [/whole minute UTC/,g=>delete g.features.filter(f=>f.geometry.type==='Point')[1].properties.utc],[/display labels/,g=>first(g,'Point').properties.display_time=' ']];
  for(const [message,change] of cases){
    const data=JSON.parse(bundle);change(data.geometry);
    const bytes=Buffer.from(JSON.stringify(data)),manifest={...config,bundle_sha256:Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex')};
    await assert.rejects(loadEventPackage(null,fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':bytes})),
      error=>error.constructor===Error&&message.test(error.message),String(change));
  }
});
test('unsupported schema, historical appearance, zone and mixed identity fail',()=>{
  for(const mutate of [c=>c.schema_version=3,c=>c.coverage.appearance='observed',c=>c.event_id='joplin-2011',c=>c.clock.time_zone='Mars/Olympus',c=>c.bundle='../private.json',c=>c.clock.precision='second',c=>c.clock.end_utc=c.clock.start_utc]){
    const copy=structuredClone(config);mutate(copy);assert.throws(()=>validatePackage(copy,index.events[0]));
  }
});
test('clock bounds share the publication validator UTC string contract',()=>{
  for(const suffix of ['Z','+00:00']){
    const copy=structuredClone(config);
    for(const bound of ['start_utc','end_utc'])copy.clock[bound]=copy.clock[bound].replace('+00:00',suffix);
    assert.doesNotThrow(()=>validatePackage(copy,index.events[0]));
  }
  for(const value of ['20130531T230400Z','2013-05-31 23:04:00+00:00','2013-05-31T23:04+00:00','2013-05-31T23:04:00+0000','2013-05-31T23:04:00-00:00']){
    const copy=structuredClone(config);copy.clock.start_utc=value;
    assert.throws(()=>validatePackage(copy,index.events[0]),/historical clock/);
  }
});
test('normalized evidence UTC forms preserve geographic minutes and footage seconds',()=>{
  for(const suffix of ['Z','+00:00']){
    const data=JSON.parse(bundle);
    const points=data.geometry.features.filter(feature=>feature.geometry.type==='Point');
    for(const point of points)point.properties.utc=point.properties.utc.replace(/(?:Z|\+00:00)$/,suffix);
    const positions=preparePositions(points);
    assert.equal(positions[1].stamp,Date.parse('2013-05-31T23:05:00Z'));
    for(const anchor of data.footage.anchors){
      anchor.utc=anchor.utc.replace(/(?:Z|\+00:00)$/,suffix);
      assert.equal(anchorAt(data.footage.anchors,new Date(Date.parse(anchor.utc)).toISOString()),anchor);
    }
  }
});
test('index rejects duplicate IDs and unsafe documentary links',()=>{
  const duplicate=structuredClone(index);duplicate.events.push(duplicate.events[0]);assert.throws(()=>selectEvent(duplicate),/duplicate/);
  for(const path of ['https://example.test/','../private.html','//example.test/a.html']){
    const unsafe=structuredClone(index);unsafe.events[0].documentary=path;assert.throws(()=>selectEvent(unsafe),/description/);
  }
});
test('a replay identity cannot claim another event chronology publication path',()=>{
  const collision=structuredClone(index);
  collision.events.push({id:'joplin-2011-chronology',title:'Synthetic conflict',documentary:'fixture.html',
    replay:'events/joplin-2011-chronology.json',chronology:null});
  assert.throws(()=>selectEvent(collision),/metadata publication paths/);
});
test('synthetic second event uses the shared loader without historical claims',async()=>{
  const next=structuredClone(index),manifest=structuredClone(config),data=JSON.parse(bundle);
  manifest.schema_version=1;manifest.coverage.appearance='illustrative_symbol';
  delete data.appearance_timeline;
  next.schema_version=1;next.default_event='synthetic-test';next.events=[{id:'synthetic-test',title:'Synthetic fixture',documentary:'fixture.html',replay:'events/synthetic-test.json'}];
  manifest.event_id='synthetic-test';manifest.clock.time_zone='UTC';
  data.exhibit.id='synthetic-test';data.timeline_media.event='synthetic-test';data.footage.event='synthetic-test';data.cameras.event='synthetic-test';data.reported_widths.event='synthetic-test';data.funnel_estimate.event='synthetic-test';
  const bytes=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex');
  const result=await loadEventPackage(null,fixture({'events.json':JSON.stringify(next),'events/synthetic-test.json':JSON.stringify(manifest),'data.json':bytes}));
  assert.equal(result.event.id,'synthetic-test');assert.match(displayClock('UTC')(manifest.clock.start_utc),/11:04:00 PM UTC/);
});

test('reported widths that belong to another event stop the package before it reaches the player',async()=>{
  const manifest=structuredClone(config),data=JSON.parse(bundle);
  data.reported_widths.event='joplin-2011';
  const bytes=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex');
  await assert.rejects(loadEventPackage('el-reno-2013',fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':bytes})),/Reported widths belong to a different event/);
  // An estimate is sized by the reported widths, so it cannot stay without them.
  delete data.reported_widths;
  const alone=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',alone)).toString('hex');
  await assert.rejects(loadEventPackage('el-reno-2013',fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':alone})),/needs the reported widths it is sized by/);
  // A package with neither record still loads.
  delete data.funnel_estimate;
  const plain=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',plain)).toString('hex');
  const loaded=await loadEventPackage('el-reno-2013',fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':plain}));
  assert.equal(Object.hasOwn(loaded.data,'reported_widths'),false);
  assert.equal(Object.hasOwn(loaded.data,'funnel_estimate'),false);
});

test('a funnel estimate that belongs to another event stops the package before it reaches the player',async()=>{
  const manifest=structuredClone(config),data=JSON.parse(bundle);
  data.funnel_estimate.event='joplin-2011';
  const bytes=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex');
  await assert.rejects(loadEventPackage('el-reno-2013',fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':bytes})),/funnel estimate belongs to a different event/);
  // The reported widths stay a package of their own without the estimate.
  delete data.funnel_estimate;
  const plain=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',plain)).toString('hex');
  const loaded=await loadEventPackage('el-reno-2013',fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':plain}));
  assert.equal(loaded.data.reported_widths.widths.length,2);
});

test('chronology failure leaves no borrowed replay or partially accepted documentary data',async()=>{
  await assert.rejects(loadEventPackage('joplin-2011',fixture({'events/joplin-2011-chronology.json':null})),/Could not load/);
  const invalid=JSON.parse(chronology);invalid.event_id='blackwell-1955';
  await assert.rejects(loadEventPackage('joplin-2011',fixture({'events/joplin-2011-chronology.json':JSON.stringify(invalid)})),/identity/);
  const env=fixture(),result=await loadEventPackage('blackwell-1955',env);
  assert.equal(result.chronology,null);assert.deepEqual(env.calls,['events.json']);
});

test('combined modes require a reviewed synchronization contract',()=>{
  const copy=structuredClone(index);copy.events[1].replay='events/joplin-2011.json';
  assert.throws(()=>selectEvent(copy,'joplin-2011'),/synchronization/);
});

test('camera evidence identity is checked even when bundle hash matches its package',async()=>{
  const manifest=structuredClone(config),data=JSON.parse(bundle);
  data.cameras.event='another-event';
  const bytes=Buffer.from(JSON.stringify(data));
  manifest.bundle_sha256=Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex');
  await assert.rejects(loadEventPackage(null,fixture({'events/el-reno-2013.json':JSON.stringify(manifest),'data.json':bytes})),/Camera evidence belongs/);
});

test('reading and radar reuse one verified dossier while invalid optional reading keeps the clock',async()=>{
  const env=fixture(),result=await loadEventPackage('joplin-2011',env);
  assert.equal(result.readingContext.state,'available');assert.equal(result.radarContext.state,'available');
  assert.deepEqual(env.calls,['events.json','events/joplin-2011-chronology.json',radarReference.file]);
  for(const mutate of [
    d=>d.reading_context.associations[0].entry_id='missing',
    d=>d.reading_context.reference.file_sha256='0'.repeat(64),
    d=>d.reading_context=null,
    d=>delete d.reading_context
  ]){
    const bad=JSON.parse(chronology);mutate(bad);
    const changed=fixture({'events/joplin-2011-chronology.json':JSON.stringify(bad)});
    const loaded=await loadEventPackage('joplin-2011',changed);
    assert.equal(loaded.chronology.entries.length,7);assert.equal(loaded.radarContext.state,'available');assert.equal(loaded.readingContext.state,'unavailable');
    assert.deepEqual(changed.calls,['events.json','events/joplin-2011-chronology.json',radarReference.file]);
  }
  const failed=fixture({[radarReference.file]:null}),unavailable=await loadEventPackage('joplin-2011',failed);
  assert.equal(unavailable.readingContext.state,'unavailable');assert.equal(unavailable.radarContext.state,'unavailable');assert.equal(unavailable.chronology.entries.length,7);
});

test('an incompatible radar record does not erase independently qualified assessment reading',async()=>{
  const changed=JSON.parse(chronology),synthetic=JSON.parse(radarDossier);
  synthetic.media.find(row=>row.id===changed.radar_context.media_id).kind='synthetic-incompatible-radar';
  const bytes=Buffer.from(JSON.stringify(synthetic));
  const fileHash=Buffer.from(await webcrypto.subtle.digest('SHA-256',bytes)).toString('hex');
  changed.radar_context.reference.file_sha256=fileHash;changed.reading_context.reference.file_sha256=fileHash;
  // A synthetic metadata/byte pair exercises consumer independence, not source truth.
  const env=fixture({'events/joplin-2011-chronology.json':JSON.stringify(changed),[radarReference.file]:bytes});
  const loaded=await loadEventPackage('joplin-2011',env);
  assert.equal(loaded.radarContext.state,'unavailable');assert.equal(loaded.readingContext.state,'available');
  assert.equal(loaded.chronology.entries.length,7);
  assert.deepEqual(env.calls,['events.json','events/joplin-2011-chronology.json',radarReference.file]);
});
