// Checks for version 3 of the replay manifest, which places times a survey
// printed on a published damage outline. No source gives these positions. A pin is an estimate that
// a stated method placed, and every position between two pins is
// interpolation. The package says so on each pin, each row and each leg, and
// these checks refuse a package that says anything else. They hold a package
// to its own declarations. They do not show that a placement is right.
export const SURVEY_COVERAGE=Object.freeze({positions:'survey_time_anchors',between_positions:'outline_midline_constant_speed',camera:'free_orbit',appearance:'none'});
const SURVEY_ROLES={Point:'estimated_anchor_position',LineString:'derived_outline_midline',Polygon:'published_damage_outline'};
const PLACEMENTS=['outline_tip','line_crossing','edge_contact','junction_point','stretch'];
// A version 3 package registers no appearance, so none of these may be present, even as null.
const REFUSED_MEMBERS=['appearance_timeline','reported_widths','funnel_estimate'];
const OUTLINE_FIELDS=['role','source_name','source_sha256','source_url'];
const MIDLINE_FIELDS=['cumulative_m','derivation','role','source_sha256','source_url'];
const PIN_FIELDS=['along_m','basis','display_time','role','row','source_sha256','source_url','utc'];
const ROW_FIELDS=['along_m','basis','id','label','locator','outline_width_m','place_as_printed','placed_from','placement','range_m','reference','time_as_printed','utc'];
const LEG_FIELDS=['basis','from','length_m','to'];
const NOTE_FIELDS=['id','kind','quantity','shown','statement','values'];
// Software tolerances. Neither is a historical uncertainty.
const PIN_TOLERANCE_DEGREES=5e-6,LENGTH_TOLERANCE_M=0.01;
const idPattern=/^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const digestPattern=/^[0-9a-f]{64}$/;
const minutePattern=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00(?:Z|\+00:00)$/;
// Plain addresses only, so the build and the browser read them the same way.
const addressPattern=/^https:\/\/[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:\/[A-Za-z0-9._~%+\/-]*)?$/;
// Words that would turn an estimate into a finding. The museum's own words on a row or a pin may not use them.
const claimsAFinding=/\b(?:observed|surveyed|measured)\b/i;
// Bounded text with no control characters and no characters outside the
// basic plane, which the two validators would count differently.
const readable=(value,maximum=600)=>typeof value==='string'&&value.length>=1&&value.length<=maximum&&value.trim()!==''&&
  !/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202f\u2060\ud800-\udfff\ufeff]/.test(value);
const text=(value,maximum=600)=>readable(value,maximum)&&/[A-Za-z]/.test(value);
const number=value=>typeof value==='number'&&Number.isFinite(value);
const identity=value=>typeof value==='string'&&value.length<=64&&idPattern.test(value);
const fields=(value,names)=>Boolean(value)&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===names.join('|');
const range=(value,total)=>Array.isArray(value)&&value.length===2&&value.every(number)&&0<=value[0]&&value[0]<=value[1]&&value[1]<=total;
const width=value=>value===null||(Array.isArray(value)?value.length===2&&value.every(number)&&0<value[0]&&value[0]<=value[1]:number(value)&&value>0);
// A date the calendar does not hold, such as February 30, is no minute. Date.parse would roll it into the next month.
const minute=value=>{
  if(typeof value!=='string'||!minutePattern.test(value))return NaN;
  const stamp=Date.parse(value);
  return Number.isFinite(stamp)&&new Date(stamp).toISOString().slice(0,16)===value.slice(0,16)?stamp:NaN;
};
const NOTE_KINDS={source_conflict:2,source_statement:1};

// The point of the midline at a distance along it. Linear in longitude and
// latitude inside the segment that holds the distance. The distances come
// from the package and are never worked out again from the coordinates, so
// the build and the browser agree.
export function positionAtDistance(coordinates,cumulative,distance){
  if(!number(distance)||distance<cumulative[0]||distance>cumulative.at(-1))throw new RangeError('Distance lies outside the midline.');
  let index=1;
  while(cumulative[index]<distance)index+=1;
  const before=coordinates[index-1],after=coordinates[index];
  const fraction=(distance-cumulative[index-1])/(cumulative[index]-cumulative[index-1]);
  return [before[0]+(after[0]-before[0])*fraction,before[1]+(after[1]-before[1])*fraction];
}

// The marker's distance along the midline at a clock offset in seconds.
// Between two neighboring pins the distance is linear in time, which is one speed.
// At a pin's own second it is the pin's own distance, and rounding never carries it past the later pin.
export function distanceAt(pins,seconds){
  if(!number(seconds)||seconds<pins[0].seconds||seconds>pins.at(-1).seconds)throw new RangeError('Time lies outside the survey anchors.');
  let index=1;
  while(pins[index].seconds<seconds)index+=1;
  const early=pins[index-1],late=pins[index];
  if(seconds>=late.seconds)return late.along_m;
  return Math.min(late.along_m,early.along_m+(late.along_m-early.along_m)*(seconds-early.seconds)/(late.seconds-early.seconds));
}

// Check a version 3 bundle before the shared player may open it. The loader
// has already checked the manifest with validatePackage.
export function validateSurveyAnchors(data,config){
  const fail=message=>{throw new Error(message);};
  const eventId=config.event_id,geography=config.geography_source;
  const start=minute(config.clock.start_utc),end=minute(config.clock.end_utc);
  if(!fields(config.coverage,Object.keys(SURVEY_COVERAGE).sort())||Object.entries(SURVEY_COVERAGE).some(([key,value])=>config.coverage[key]!==value))
    fail('Unsupported coverage. Survey anchors admit one combination.');
  if(!data||typeof data!=='object'||REFUSED_MEMBERS.some(member=>Object.hasOwn(data,member)))
    fail('A survey anchor replay registers no appearance, width or funnel estimate.');
  const digests=new Set();
  if(!Array.isArray(config.placement_sources)||config.placement_sources.length>32)fail('Survey anchors need a bounded list of placement sources.');
  for(const source of config.placement_sources){
    if(!fields(source,['sha256','url']))fail('Unsupported placement source fields.');
    if(typeof source.url!=='string'||!addressPattern.test(source.url))fail('A placement source needs a plain HTTPS address.');
    if(typeof source.sha256!=='string'||!digestPattern.test(source.sha256)||digests.has(source.sha256)||source.sha256===geography.sha256)
      fail('Placement sources need distinct digests of their own.');
    digests.add(source.sha256);
  }

  const features=data.geometry?.features;
  if(!Array.isArray(features))fail('Replay requires timed points, one path and one outline.');
  const kinds={Point:[],LineString:[],Polygon:[]};
  const place=point=>Array.isArray(point)&&point.length===2&&point.every(number)&&Math.abs(point[0])<=180&&Math.abs(point[1])<=90;
  for(const feature of features){
    const kind=feature?.geometry?.type,properties=feature?.properties;
    if(typeof kind!=='string'||!Object.hasOwn(kinds,kind)||!properties||properties.role!==SURVEY_ROLES[kind])fail('Unsupported geographic feature role.');
    if(properties.source_sha256!==geography.sha256||properties.source_url!==geography.url)fail('Geographic feature provenance differs.');
    const coordinates=feature.geometry.coordinates;
    const points=kind==='Point'?[coordinates]:kind==='LineString'?coordinates:Array.isArray(coordinates)?coordinates.flat():null;
    if(!Array.isArray(points)||!points.every(place))fail('Invalid geographic coordinates.');
    kinds[kind].push(feature);
  }
  if(kinds.Point.length<2||kinds.LineString.length!==1||kinds.Polygon.length!==1)fail('Replay requires timed points, one path and one outline.');
  const outline=kinds.Polygon[0],midline=kinds.LineString[0];
  const rings=outline.geometry.coordinates;
  if(rings.length!==1||rings[0].length<4||rings[0][0].join()!==rings[0].at(-1).join())fail('Replay outline must retain closed source rings.');
  if(!fields(outline.properties,OUTLINE_FIELDS)||!text(outline.properties.source_name))fail('The damage outline needs its source name.');
  if(!fields(midline.properties,MIDLINE_FIELDS)||!text(midline.properties.derivation,2000))fail('The midline needs a statement of how it was computed.');
  const coordinates=midline.geometry.coordinates,cumulative=midline.properties.cumulative_m;
  if(coordinates.length<2||!Array.isArray(cumulative)||cumulative.length!==coordinates.length||!cumulative.every(number)||cumulative[0]!==0||
    cumulative.some((value,index)=>index&&value<=cumulative[index-1]))fail('Midline distances must start at zero and rise at every vertex.');
  const total=cumulative.at(-1);

  const pins=new Map(),track=[];
  for(const point of kinds.Point){
    const properties=point.properties;
    if(!fields(properties,PIN_FIELDS))fail('Unsupported anchor position fields.');
    if(properties.basis!=='estimate')fail('An anchor position is an estimate and must say so.');
    if(!identity(properties.row)||pins.has(properties.row))fail('Each anchor position names one row of its own.');
    if(!readable(properties.display_time,40)||claimsAFinding.test(properties.display_time))fail('An anchor position needs a plain display label.');
    const along=properties.along_m,stamp=minute(properties.utc);
    if(!Number.isFinite(stamp)||(track.length&&stamp<=track.at(-1).stamp))fail('The clock does not match the ordered anchor positions.');
    if(!number(along)||along<0||along>total||(track.length&&along<=track.at(-1).along_m))fail('Anchor distances must rise along the midline.');
    const expected=positionAtDistance(coordinates,cumulative,along);
    if(point.geometry.coordinates.some((value,axis)=>Math.abs(value-expected[axis])>PIN_TOLERANCE_DEGREES))
      fail('An anchor position does not lie on the midline at its own distance.');
    const pin={row:properties.row,stamp,seconds:(stamp-start)/1000,along_m:along,basis:properties.basis,display_time:properties.display_time,coordinates:point.geometry.coordinates};
    track.push(pin);pins.set(pin.row,pin);
  }
  if(track[0].stamp!==start||track.at(-1).stamp!==end)fail('The clock does not match the ordered anchor positions.');
  if(track[0].along_m!==0||track.at(-1).along_m!==total)fail('The midline must run from the first anchor position to the last.');

  const member=data.anchor_rows;
  if(!fields(member,['event','legs','rows']))fail('Unsupported anchor rows fields.');
  if(member.event!==eventId||!Array.isArray(member.rows)||member.rows.length<2||member.rows.length>64)
    fail('Anchor rows belong to a different event or are not a bounded list.');
  const seen=new Map(),order=[];
  let previous=-Infinity;
  for(const row of member.rows){
    if(!fields(row,ROW_FIELDS))fail('Unsupported anchor row fields.');
    if(!identity(row.id)||seen.has(row.id))fail('Anchor rows need distinct identities.');
    if(row.basis!=='estimate')fail('An anchor row is an estimate and must say so.');
    if(!(text(row.label,40)&&text(row.place_as_printed)&&readable(row.time_as_printed,40)&&text(row.locator)&&text(row.reference)))
      fail('An anchor row needs its printed place and time, a locator and a reference.');
    if(claimsAFinding.test(row.label)||claimsAFinding.test(row.reference))fail('An anchor row may not call its position observed, surveyed or measured.');
    const stamp=minute(row.utc);
    if(!Number.isFinite(stamp)||stamp<start||stamp>end||stamp<previous)fail('Anchor rows must be ordered within the replay clock.');
    previous=stamp;
    if(!PLACEMENTS.includes(row.placement))fail('Unsupported anchor placement.');
    if(!Array.isArray(row.placed_from)||!row.placed_from.length||row.placed_from.length>8)fail('An anchor row names the files it was placed from.');
    const named=new Set();
    for(const item of row.placed_from){
      if(!fields(item,['feature','sha256']))fail('Unsupported placement reference fields.');
      if(item.sha256!==geography.sha256&&!digests.has(item.sha256))fail('A placement reference names a file the package does not declare.');
      if(!text(item.feature))fail('A placement reference names the feature it used.');
      if(claimsAFinding.test(item.feature))fail('An anchor row may not call its position observed, surveyed or measured.');
      named.add(item.sha256);
    }
    if(row.placement==='outline_tip'){
      if(named.size!==1||!named.has(geography.sha256))fail('An outline tip comes from the published outline alone.');
    }else if(![...named].some(digest=>digests.has(digest)))fail('A row placed from a reference line names the file that holds it.');
    if(row.range_m!==null&&!range(row.range_m,total))fail('An anchor range must lie on the midline.');
    if(!width(row.outline_width_m))fail('An outline width is a length or a least and a greatest length.');
    if(row.placement==='stretch'){
      if(row.along_m!==null||row.range_m===null||pins.has(row.id))fail('A stretch carries a range and no pinned position.');
      const held=distanceAt(track,(stamp-start)/1000);
      if(held<row.range_m[0]||held>row.range_m[1])fail('A stretch does not hold the marker at its printed time.');
    }else{
      const pin=pins.get(row.id);
      if(!pin||pin.stamp!==stamp||pin.along_m!==row.along_m)fail('A pinned row and its anchor position differ.');
      if(row.range_m!==null&&(row.along_m<row.range_m[0]||row.along_m>row.range_m[1]))fail('A pinned row lies outside its own range.');
      order.push(row.id);
    }
    seen.set(row.id,row);
  }
  if(order.length!==track.length||order.some((id,index)=>id!==track[index].row))fail('Every anchor position needs its row, in the same order.');

  if(!Array.isArray(member.legs)||member.legs.length!==order.length-1)fail('Each pair of neighboring anchor positions needs one leg.');
  member.legs.forEach((leg,index)=>{
    if(!fields(leg,LEG_FIELDS))fail('Unsupported leg fields.');
    if(leg.from!==order[index]||leg.to!==order[index+1])fail('Legs must join neighboring anchor positions in order.');
    if(leg.basis!=='interpolation')fail('Movement between anchor positions is interpolation and must say so.');
    if(!number(leg.length_m)||Math.abs(leg.length_m-(track[index+1].along_m-track[index].along_m))>LENGTH_TOLERANCE_M)fail('A leg length differs from its anchor distances.');
  });

  const notes=data.clock_notes;
  if(!fields(notes,['event','notes']))fail('Unsupported clock notes fields.');
  if(notes.event!==eventId||!Array.isArray(notes.notes)||notes.notes.length>32)fail('Clock notes belong to a different event or are not a bounded list.');
  const noteIds=new Set();
  for(const note of notes.notes){
    if(!fields(note,NOTE_FIELDS))fail('Unsupported clock note fields.');
    if(!identity(note.id)||noteIds.has(note.id)||!text(note.quantity,80))fail('Clock notes need distinct identities and a named quantity.');
    noteIds.add(note.id);
    if(note.statement!==null&&!text(note.statement))fail('A clock note statement must be readable text or null.');
    const least=typeof note.kind==='string'&&Object.hasOwn(NOTE_KINDS,note.kind)?NOTE_KINDS[note.kind]:0;
    if(!least||!Array.isArray(note.values)||note.values.length<least||note.values.length>8)fail('A clock note gives every value, and a conflict has at least two.');
    for(const value of note.values){
      if(!fields(value,['locator','value']))fail('Unsupported clock note value fields.');
      if(!readable(value.value)||!text(value.locator))fail('Each clock note value needs its locator.');
    }
    if(note.kind==='source_conflict'&&new Set(note.values.map(value=>value.value)).size!==note.values.length)fail('A conflict lists values that differ.');
    const shown=note.shown,when=shown&&typeof shown==='object'&&!Array.isArray(shown)?shown.when:null;
    if(when==='always'){
      if(!fields(shown,['when']))fail('Unsupported clock note display fields.');
    }else if(when==='between_rows'){
      if(!fields(shown,['from','to','when']))fail('Unsupported clock note display fields.');
      if(!pins.has(shown.from)||!pins.has(shown.to)||pins.get(shown.from).stamp>=pins.get(shown.to).stamp)
        fail('A clock note shown between rows names two pinned rows in order.');
    }else if(when==='inside_stretch'){
      if(!fields(shown,['row','when']))fail('Unsupported clock note display fields.');
      if(seen.get(shown.row)?.placement!=='stretch')fail('A clock note shown inside a stretch names that stretch.');
    }else fail('Unsupported clock note display.');
  }
  return data;
}

// Everything the player needs to move the marker, taken from a checked bundle.
export function prepareSurveyTrack(data,config){
  validateSurveyAnchors(data,config);
  const start=Date.parse(config.clock.start_utc);
  const midline=data.geometry.features.find(feature=>feature.geometry.type==='LineString');
  const rows=new Map(data.anchor_rows.rows.map(row=>[row.id,row]));
  const pins=data.geometry.features.filter(feature=>feature.geometry.type==='Point').map(point=>({
    row:point.properties.row,seconds:(Date.parse(point.properties.utc)-start)/1000,along_m:point.properties.along_m,
    basis:point.properties.basis,display_time:point.properties.display_time,coordinates:point.geometry.coordinates}));
  return Object.freeze({start,duration:pins.at(-1).seconds,coordinates:midline.geometry.coordinates,cumulative:midline.properties.cumulative_m,
    pins,rows,legs:data.anchor_rows.legs,stretches:data.anchor_rows.rows.filter(row=>row.placement==='stretch')});
}

// The marker at a clock offset. During the first second of a pin's printed
// minute the basis is the pin's own, which the checks hold to estimate. At
// every other second it is the basis of the leg between the two pins around
// it, which the checks hold to interpolation.
export function markerAt(track,seconds){
  if(!number(seconds)||seconds<0||seconds>track.duration)return null;
  const {pins}=track;
  let after=1;
  while(pins[after].seconds<seconds)after+=1;
  const before=after-1,along=distanceAt(pins,seconds);
  const pin=pins.find(candidate=>candidate.seconds===Math.floor(seconds))??null;
  const leg=track.legs[before];
  return {coordinates:positionAtDistance(track.coordinates,track.cumulative,along),utc:new Date(track.start+seconds*1000).toISOString(),along_m:along,
    basis:pin?pin.basis:leg.basis,row:pin?pin.row:null,from:leg.from,to:leg.to,
    stretches:track.stretches.filter(row=>row.range_m[0]<=along&&along<=row.range_m[1]).map(row=>row.id)};
}
