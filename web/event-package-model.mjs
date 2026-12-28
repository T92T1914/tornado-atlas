import {validateChronology} from './chronology-model.mjs';
import {validateCamera} from './camera-model.mjs';
import {validateAppearanceTimeline} from './appearance-timeline-model.mjs';
import {validateReportedWidths} from './reported-widths-model.mjs';
import {validateFunnelEstimate} from './funnel-estimate-model.mjs';
import {SURVEY_COVERAGE,RADAR_COVERAGE,RADAR_ROLE,validateSurveyAnchors} from './survey-anchors-model.mjs';
import {loadVerifiedDossier} from './dossier-file-model.mjs';
import {resolveRadarContext} from './chronology-radar-model.mjs';
import {resolveReadingContext} from './chronology-reading-model.mjs';
// The build validates the historical contract. The loader rejects mixed or
// incomplete publications before any bundle reaches the shared renderer.
const idPattern=/^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const assetPattern=/^(?:[a-z0-9][a-z0-9-]*\/)*[a-z0-9][a-z0-9-]*\.(json|html)$/;
function requireValue(condition,message){if(!condition)throw new Error(message);}
function keys(value,names,label){requireValue(value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===names.sort().join('|'),`Unsupported ${label} fields.`);}
export function selectEvent(index,requested=null){
  keys(index,['schema_version','default_event','events'],'event index');
  requireValue([1,2].includes(index.schema_version)&&Array.isArray(index.events)&&index.events.length,'Unsupported event index.');
  const seen=new Set(),published=new Set();
  for(const row of index.events){
    keys(row,['id','title','documentary','replay',...(index.schema_version===2?['chronology']:[])],'event');
    requireValue(typeof row.id==='string'&&idPattern.test(row.id)&&!seen.has(row.id),'Invalid or duplicate event identity.');
    requireValue(typeof row.title==='string'&&row.title.trim()&&typeof row.documentary==='string'&&assetPattern.test(row.documentary)&&row.documentary.endsWith('.html'),'Invalid event description.');
    requireValue(row.replay===null||row.replay===`events/${row.id}.json`,'Replay path does not match the event.');
    requireValue(row.chronology==null||row.chronology===`events/${row.id}-chronology.json`,'Chronology path does not match the event.');
    requireValue(row.chronology==null||row.replay===null,'Combined chronology and replay synchronization is not supported yet.');
    for(const path of [row.replay,row.chronology])if(path!=null){
      requireValue(!published.has(path),'Event metadata publication paths must be distinct.');
      published.add(path);
    }
    seen.add(row.id);
  }
  requireValue(seen.has(index.default_event),'Default event is absent.');
  const event=index.events.find(row=>row.id===(requested===null?index.default_event:requested));
  requireValue(event,'This event is not in the reviewed replay index. Open the atlas to find its source records.');
  return event;
}
export function displayClock(timeZone){
  const formatter=new Intl.DateTimeFormat('en-US',{timeZone,hour:'numeric',minute:'2-digit',second:'2-digit',timeZoneName:'short'});
  return utc=>formatter.format(new Date(utc));
}
// Read a replay manifest from its text. A parsed 4.0 is the same number as 4 here, and the build refuses it, so the
// version is checked as it is written.
export function readManifest(text){
  const manifest=JSON.parse(text);
  const versions=[...text.matchAll(/"schema_version"\s*:\s*([^\s,}]*)/g)];
  requireValue(versions.length===1&&/^[0-9]+$/.test(versions[0][1]),'The replay version must be written as a whole number.');
  return manifest;
}
// Refuse a feature of another shape before any code reads into it. The build makes the same check in
// atlas/event_package.py. What a role and its fields mean is checked elsewhere.
export function validateFeatureShapes(geometry){
  const object=value=>Boolean(value)&&typeof value==='object'&&!Array.isArray(value);
  const place=point=>Array.isArray(point)&&point.length===2&&point.every(value=>typeof value==='number'&&Number.isFinite(value))&&Math.abs(point[0])<=180&&Math.abs(point[1])<=90;
  requireValue(object(geometry)&&object(geometry.source)&&Array.isArray(geometry.features),'Replay geography needs its source and a list of features.');
  for(const feature of geometry.features){
    requireValue(object(feature)&&object(feature.geometry)&&object(feature.properties),'A geographic feature needs a geometry and properties.');
    const {type,coordinates}=feature.geometry;
    requireValue(['Point','LineString','Polygon'].includes(type),'Unsupported geographic feature role.');
    const places=type==='Point'?[coordinates]:type==='Polygon'&&Array.isArray(coordinates)?coordinates.flatMap(ring=>Array.isArray(ring)?ring:[null]):coordinates;
    requireValue(Array.isArray(places)&&places.every(place),'Invalid geographic coordinates.');
  }
}
// Hold the features of a version 1 or 2 package to their roles, their file and the clock. The survey checks do it for
// versions 3 and 4. The build makes the same checks.
export function validatePublishedPositions(geometry,config){
  const roles={Point:'published_center_position',LineString:'published_center_path',Polygon:'published_tornado_outline'};
  const kinds={Point:[],LineString:[],Polygon:[]},source=config.geography_source;
  for(const {geometry:{type,coordinates},properties} of geometry.features){
    requireValue(properties.role===roles[type],'Unsupported geographic feature role.');
    requireValue(properties.source_sha256===source.sha256&&properties.source_url===source.url,'Geographic feature provenance differs.');
    requireValue(type!=='LineString'||coordinates.length>=2,'Replay path needs at least two coordinates.');
    requireValue(type!=='Polygon'||(coordinates.length===1&&coordinates[0].length>=4&&coordinates[0][0].join()===coordinates[0].at(-1).join()),'Replay outline must retain closed source rings.');
    kinds[type].push(properties);
  }
  requireValue(kinds.Point.length>=2&&kinds.LineString.length===1&&kinds.Polygon.length===1,'Replay requires timed points, one path and one outline.');
  // A date the calendar does not hold is no time. Date.parse would roll it into the next month.
  const minute=value=>{
    const stamp=typeof value==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00(?:Z|\+00:00)$/.test(value)?Date.parse(value):NaN;
    return Number.isFinite(stamp)&&new Date(stamp).toISOString().slice(0,16)===value.slice(0,16)?stamp:NaN;
  };
  const stamps=kinds.Point.map(properties=>minute(properties.utc));
  requireValue(stamps.every(Number.isFinite),'Source positions need whole minute UTC.');
  requireValue(kinds.Point.every(properties=>typeof properties.display_time==='string'&&properties.display_time.trim()),'Source positions need their reviewed display labels.');
  requireValue(stamps[0]===Date.parse(config.clock.start_utc)&&stamps.at(-1)===Date.parse(config.clock.end_utc)&&stamps.every((stamp,index)=>!index||stamp>stamps[index-1]),'Clock does not match ordered source positions.');
}
export function validatePackage(config,event){
  // Version 3 places times a survey printed, and version 4 adds radar points beside them.
  // Versions 1 and 2 keep their fields and their rules.
  const radar=config?.schema_version===4,survey=radar||config?.schema_version===3;
  keys(config,['schema_version','event_id','bundle','bundle_sha256','clock','geography_source','coverage',...(survey?['placement_sources']:[]),...(radar?['radar_sources']:[])],'replay');
  requireValue([1,2,3,4].includes(config.schema_version)&&config.event_id===event.id,'Replay identity or schema differs from the selected event.');
  requireValue(typeof config.bundle==='string'&&assetPattern.test(config.bundle)&&config.bundle.endsWith('.json'),'Invalid bundle path.');
  requireValue(typeof config.bundle_sha256==='string'&&/^[a-f0-9]{64}$/.test(config.bundle_sha256),'Missing bundle integrity record.');
  keys(config.clock,['start_utc','end_utc','time_zone','precision','basis'],'clock');
  const {start_utc:start,end_utc:end,time_zone:zone,precision,basis}=config.clock;
  const utc=value=>typeof value==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00(?:Z|\+00:00)$/.test(value)&&Number.isFinite(Date.parse(value));
  requireValue(utc(start)&&utc(end)&&Date.parse(start)<Date.parse(end)&&precision==='minute'&&typeof basis==='string'&&basis.trim(),'Unsupported historical clock coverage.');
  requireValue(typeof zone==='string'&&/^[A-Za-z_]+(?:\/[A-Za-z_+-]+)*$/.test(zone),'Invalid display time zone.');
  displayClock(zone); // Unknown IANA names fail here, including in CI's Node tests.
  keys(config.coverage,['positions','between_positions','camera','appearance',...(radar?['radar']:[])],'coverage');
  const coverage=config.coverage;
  requireValue(survey?Object.entries(radar?RADAR_COVERAGE:SURVEY_COVERAGE).every(([key,value])=>coverage[key]===value):
    coverage.positions==='published_minute_samples'&&coverage.between_positions==='linear_longitude_latitude'&&coverage.camera==='free_orbit'&&
    coverage.appearance===(config.schema_version===1?'illustrative_symbol':'bounded_timeline'),'Unsupported reconstruction coverage.');
  keys(config.geography_source,['url','sha256'],'geography source');
  requireValue(/^https:\/\//.test(config.geography_source.url)&&/^[a-f0-9]{64}$/.test(config.geography_source.sha256),'Missing geography provenance.');
  return config;
}
export async function loadEventPackage(requested=null,{fetcher=globalThis.fetch,subtle=globalThis.crypto?.subtle,radarTimeoutMs=10000}={}){
  async function retrieve(path){
    let response;
    try{response=await fetcher(path,{cache:'no-cache'});}catch{throw new Error(`Could not load ${path}. Check the connection or open the documentary from the atlas.`);}
    requireValue(response.ok,`Could not load ${path}. The documentary remains available from the atlas.`);
    return response;
  }
  const index=await (await retrieve('events.json')).json(),event=selectEvent(index,requested);
  const chronology=event.chronology?validateChronology(await (await retrieve(event.chronology)).json(),event.id,{readingContext:false}):null;
  let radarContext=null,readingContext=null;
  if([2,3].includes(chronology?.schema_version)){
    requireValue(Number.isInteger(radarTimeoutMs)&&radarTimeoutMs>0&&radarTimeoutMs<=10000,'Unsupported radar request deadline.');
    const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),radarTimeoutMs);
    let verified=null;
    try{verified=await loadVerifiedDossier(chronology.radar_context.reference,event.id,{fetcher:(path,init)=>fetcher(path,{...init,signal:controller.signal}),subtle});}
    catch{} // Each optional consumer below keeps its own unavailable state.
    finally{clearTimeout(timer);}
    try{requireValue(verified,'Retained dossier unavailable.');radarContext=resolveRadarContext(chronology,verified);}
    catch{radarContext=Object.freeze({state:'unavailable',message:'The retained radar context could not be verified. The documentary clock remains usable. Reload to retry or open the documentary figure and source records.'});}
    if(chronology.schema_version===3){
      try{requireValue(verified,'Retained dossier unavailable.');readingContext=resolveReadingContext(chronology,verified);}
      catch{readingContext=Object.freeze({state:'unavailable',message:'The later assessment context could not be verified. The documentary clock remains usable. Open the historical chapter for its qualified accounts and source links.'});}
    }
  }
  if(event.replay===null)return {index,event,config:null,data:null,chronology,radarContext,readingContext};
  const config=validatePackage(readManifest(await (await retrieve(event.replay)).text()),event);
  requireValue(subtle,'Bundle verification requires HTTPS or a localhost preview. The documentary remains available.');
  const bytes=await (await retrieve(config.bundle)).arrayBuffer();
  const hash=Array.from(new Uint8Array(await subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
  requireValue(hash===config.bundle_sha256,'The replay and its evidence bundle are from different revisions. Reload after publication finishes.');
  const data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
  requireValue(data.exhibit?.id===event.id&&data.timeline_media?.event===event.id&&data.footage?.event===event.id,'Evidence identity differs from the selected event.');
  validateFeatureShapes(data.geometry);
  if([1,2].includes(config.schema_version))validatePublishedPositions(data.geometry,config);
  if([3,4].includes(config.schema_version))validateSurveyAnchors(data,config);
  else if(config.schema_version===1)requireValue(!Object.hasOwn(data,'appearance_timeline'),'Version 1 replay cannot publish an appearance timeline.');
  else validateAppearanceTimeline(data.appearance_timeline,event.id,config.clock,data.footage);
  if(data.cameras!=null)validateCamera(data.cameras,event.id);
  if(data.reported_widths!=null)validateReportedWidths(data.reported_widths,event.id,config.clock);
  // An estimate is sized by the reported widths, so it cannot stand without them.
  if(data.funnel_estimate!=null)validateFunnelEstimate(data.funnel_estimate,event.id,data.reported_widths??null);
  requireValue(Object.entries(config.geography_source).every(([key,value])=>data.geometry?.source?.[key]===value),'Geography provenance differs from the reviewed package.');
  // The clock runs from the first pin to the last. A radar point of a version 4 package is no pin.
  const points=data.geometry.features.filter(f=>f.geometry.type==='Point'&&!(config.schema_version===4&&f.properties.role===RADAR_ROLE));
  requireValue(points.length>=2&&Date.parse(points[0].properties.utc)===Date.parse(config.clock.start_utc)&&Date.parse(points.at(-1).properties.utc)===Date.parse(config.clock.end_utc),'Historical positions differ from the declared coverage.');
  return {index,event,config,data,chronology};
}
