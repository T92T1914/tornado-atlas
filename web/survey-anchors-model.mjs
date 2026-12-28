// Checks for versions 3 and 4 of the replay manifest, which place times a survey
// printed on a published damage outline. No source gives these positions. A pin is an estimate that
// a stated method placed, and every position between two pins is
// interpolation. The package says so on each pin, each row and each leg, and
// these checks refuse a package that says anything else. They hold a package
// to its own declarations. They do not show that a placement is right.
//
// Version 4 adds radar points beside the pins. A radar point is the middle of
// a velocity signature in one sweep of one radar, at the height of the beam
// there. It is not a position of a tornado, and the marker never reads it.
// The checks hold every radar point to the entry of its sweep in the member
// radar_track, and every entry to its own numbers.
//
// Either version may also hold a member history with the chapters of the path.
// A chapter begins on the UTC minute of a pin, so the marker stands on a
// printed row when a chapter opens. The member gives every count of injured
// the sources print and prefers none.
export const SURVEY_COVERAGE=Object.freeze({positions:'survey_time_anchors',between_positions:'outline_midline_constant_speed',camera:'free_orbit',appearance:'none'});
export const RADAR_COVERAGE=Object.freeze({...SURVEY_COVERAGE,radar:'lowest_sweep_velocity_couplet'});
export const RADAR_ROLE='radar_couplet_center';
const RADAR_BASIS='radar_signature',RADAR_RESULTS=['placed','in_doubt','not_placed'];
// The three placements with one rule changed, in the order step 13 of the note gives them.
const RADAR_VARIANTS=['diagonals_joined','no_mending','pair_limit'];
const RADAR_SOURCE_FIELDS=['archive','radar_position','volumes'];
const VOLUME_FIELDS=['bytes','key','name','sha256'],FILE_FIELDS=['bytes','key','sha256'];
// A radar point has no field for words, so it carries no label, name, title or note.
const RADAR_POINT_FIELDS=['basis','beam_height_m','beam_width_m','height_above_antenna_m','range_m','role','utc','volume'];
const CENTER_LENGTHS=['height_above_antenna_m','beam_height_m','beam_width_m','range_m'];
const CENTER_FIELDS=['beam_height_m','beam_width_m','coordinates','height_above_antenna_m','range_m','utc'];
const TRACK_FIELDS=['archive','entries','event','method','radar'];
const METHOD_FIELDS=['beam_degrees','box_gates','box_radials','doubt_m','doubt_pair_limit_m','earth_factor','earth_radius_m','effective_beam_degrees',
  'floor_ms','margin_m','mending_passes','pair_limit_m','turn_left_out_degrees'];
const RADAR_FIELDS=['assumption','feedhorn_above_ground_m','id','latitude','longitude','site_above_sea_level_m','source'];
const ARCHIVE_FIELDS=['gaps','short_files','statement'];
const RADAR_FILE_FIELDS=['bytes','key','retrieved','sha256','stored_latitude','stored_longitude'];
const ENTRY_FIELDS=['bytes','pair','result','sha256','sweep','volume'];
const ENTRY_FIELDS_ABOVE=['bytes','center','pair','result','sha256','sweep','variants','volume'];
const SWEEP_FIELDS=['end','nyquist_ms','seam_azimuth','start'];
const PAIR_FIELDS=['apart_m','difference_ms','first','second'];
const GATE_FIELDS=['azimuth','elevation','slant_range_m','stored_ms','time','unfolded_ms'];
// The numbers of the method that count something.
const METHOD_COUNTS=['box_radials','box_gates','mending_passes'];
const VARIANT_FIELDS=['away_m','coordinates','difference_ms','name'];
// Software tolerances of the radar checks. None is an uncertainty of a wind, of a place or of a beam.
// The first is for the difference of two velocities the package gives in hundredths.
const VELOCITY_TOLERANCE_MS=0.005;
// The checks work a distance out again on a sphere, from places the package rounds, where the build worked on the
// ellipsoid. The two differ by 0.56 percent at most, at the equator. A distance may differ from the one worked out
// again by this share of it and by this many meters. The place of a center may lie this share of its range and this
// many meters from the place halfway between its gates, which is about 600 m at a range of 60 km.
const DISTANCE_SHARE=0.01,DISTANCE_SLACK_M=3;
// A beam size is a slant range times an angle, and the package gives it in whole meters.
const BEAM_TOLERANCE_M=1;
// The position of a radar is the one its file stores, to five decimals of a degree.
const STORED_TOLERANCE_DEGREES=5.5e-6;
// Bounds that keep every number the checks compute finite, in the build and in the browser alike. They are wider
// than any radar. They hold a number of the method, a slant range in meters, a velocity in meters per second and
// the least earth radius and Nyquist velocity the checks divide by.
const METHOD_LIMIT=1e9,SLANT_LIMIT_M=1e6,VELOCITY_LIMIT_MS=1000,LEAST_EARTH_RADIUS_M=1e6,LEAST_NYQUIST_MS=1,SITE_LIMIT_M=1e5;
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
// Schema 1 of a history member is the one of El Reno, which the build checks in atlas/history.py.
const HISTORY_SCHEMA=2,HISTORY_FIELDS=['chapters','event','injured','schema','source'],HISTORY_SOURCE_FIELDS=['name','sha256','url'];
const CHAPTER_FIELDS=['begins_as_printed','ends_as_printed','id','injured','killed','locator','place_as_printed','title','utc'],COUNT_FIELDS=['count','locator','url'];
// Software tolerances. Neither is a historical uncertainty.
const PIN_TOLERANCE_DEGREES=5e-6,LENGTH_TOLERANCE_M=0.01;
const idPattern=/^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const digestPattern=/^[0-9a-f]{64}$/;
const minutePattern=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:00(?:Z|\+00:00)$/;
// Plain addresses only, so the build and the browser read them the same way.
const addressPattern=/^https:\/\/[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:\/[A-Za-z0-9._~%+\/-]*)?$/;
const volumePattern=/^[A-Z]{4}[0-9]{8}_[0-9]{6}$/;
const keyPattern=/^[A-Za-z0-9._-]+(?:\/[A-Za-z0-9._-]+)*$/;
const secondPattern=/^(?:19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$/;
const retrievedPattern=/^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z$/;
const millisecondPattern=/^(?:19|20)[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z$/;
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
// A count above zero that both validators read as the same whole number.
const whole=value=>Number.isSafeInteger(value)&&value>0;
// A count of people, which may be zero.
const count=value=>Number.isSafeInteger(value)&&value>=0;
const place=point=>Array.isArray(point)&&point.length===2&&point.every(number)&&Math.abs(point[0])<=180&&Math.abs(point[1])<=90;
// The milliseconds since 1970 that a UTC text of one exact form names, or null for any other text.
// A date the calendar does not hold is no time. Date.parse would roll it into the next day or month.
const instant=(value,pattern)=>{
  if(typeof value!=='string'||!pattern.test(value))return null;
  const stamp=Date.parse(value);
  return Number.isFinite(stamp)&&new Date(stamp).toISOString().slice(0,value.length-1)===value.slice(0,-1)?stamp:null;
};
// Every text a member holds, at any depth. The walk keeps a list of its own, so no depth of a member stops it.
function* texts(value){
  const waiting=[value];
  while(waiting.length){
    const item=waiting.pop();
    if(typeof item==='string')yield item;
    else if(Array.isArray(item))for(let index=item.length-1;index>=0;index--)waiting.push(item[index]);
    else if(item&&typeof item==='object'){const values=Object.values(item);for(let index=values.length-1;index>=0;index--)waiting.push(values[index]);}
  }
}
const radians=degrees=>degrees*Math.PI/180;
// The distance between two places on a sphere of a stated radius, in meters.
const greatCircle=(first,second,radius)=>{
  const lat1=radians(first[1]),lat2=radians(second[1]);
  const half=Math.sin((lat2-lat1)/2)**2+Math.cos(lat1)*Math.cos(lat2)*Math.sin(radians(second[0]-first[0])/2)**2;
  return 2*radius*Math.asin(Math.min(1,Math.sqrt(half)));
};
// The place a stated distance from a start at a stated azimuth, on a sphere of a stated radius.
const reachedFrom=(start,azimuth,distance,radius)=>{
  const lon=radians(start[0]),lat=radians(start[1]),turn=radians(azimuth),arc=distance/radius;
  const latitude=Math.asin(Math.min(1,Math.max(-1,Math.sin(lat)*Math.cos(arc)+Math.cos(lat)*Math.sin(arc)*Math.cos(turn))));
  const longitude=lon+Math.atan2(Math.sin(turn)*Math.sin(arc)*Math.cos(lat),Math.cos(arc)-Math.sin(lat)*Math.sin(latitude));
  return [longitude*180/Math.PI,latitude*180/Math.PI];
};
// Whether a distance the package gives agrees with the same distance worked out again on a sphere.
const near=(value,computed)=>Math.abs(value-computed)<=DISTANCE_SHARE*computed+DISTANCE_SLACK_M;
const file=(value,names)=>fields(value,names)&&typeof value.key==='string'&&value.key.length<=200&&keyPattern.test(value.key)&&whole(value.bytes)&&
  typeof value.sha256==='string'&&digestPattern.test(value.sha256);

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

// Check a version 3 or version 4 bundle before the shared player may open it.
// The loader has already checked the manifest with validatePackage. In a
// version 4 package the radar points are no pins. They are set apart here and
// checked last, with the member radar_track.
export function validateSurveyAnchors(data,config){
  const fail=message=>{throw new Error(message);};
  const eventId=config.event_id,geography=config.geography_source;
  const start=minute(config.clock.start_utc),end=minute(config.clock.end_utc);
  const radar=config.schema_version===4,coverage=radar?RADAR_COVERAGE:SURVEY_COVERAGE,radarPoints=[];
  if(!fields(config.coverage,Object.keys(coverage).sort())||Object.entries(coverage).some(([key,value])=>config.coverage[key]!==value))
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
  for(const feature of features){
    const kind=feature?.geometry?.type,properties=feature?.properties;
    if(radar&&kind==='Point'&&properties?.role===RADAR_ROLE){
      // A radar point is no pin and comes from no file of the geography. The radar checks hold it to its sweep.
      if(!place(feature.geometry.coordinates))fail('Invalid geographic coordinates.');
      radarPoints.push(feature);continue;
    }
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
  if(Object.hasOwn(data,'history'))validateSegmentHistory(data.history,eventId,new Set([...pins.values()].map(pin=>pin.stamp)));
  if(radar)validateRadarTrack(data,config,radarPoints);
  return data;
}

// Check the chapters of a version 3 or version 4 package and its counts of
// injured. minutes holds the printed minute of every pin. A chapter that
// begins at any other time is refused, because the marker would stand between
// two rows there and its place would be interpolated. Each count of injured is
// listed once.
function validateSegmentHistory(member,eventId,minutes){
  const fail=message=>{throw new Error(message);};
  if(!fields(member,HISTORY_FIELDS))fail('Unsupported history fields.');
  if(member.schema!==HISTORY_SCHEMA||member.event!==eventId)fail('The history belongs to a different event or needs a schema review.');
  const source=member.source;
  if(!fields(source,HISTORY_SOURCE_FIELDS))fail('Unsupported history source fields.');
  if(!text(source.name)||typeof source.url!=='string'||!addressPattern.test(source.url)||typeof source.sha256!=='string'||!digestPattern.test(source.sha256))
    fail('The chapters need the name, the plain HTTPS address and the SHA-256 of their source.');
  if(!Array.isArray(member.chapters)||member.chapters.length<1||member.chapters.length>32)fail('A history needs a bounded list of chapters.');
  const seen=new Set();
  let previous=-Infinity;
  for(const chapter of member.chapters){
    if(!fields(chapter,CHAPTER_FIELDS))fail('Unsupported chapter fields.');
    if(!identity(chapter.id)||seen.has(chapter.id))fail('Chapters need distinct identities.');
    seen.add(chapter.id);
    if(!text(chapter.title,80)||claimsAFinding.test(chapter.title))fail('A chapter needs a plain title.');
    if(!readable(chapter.begins_as_printed,40)||!readable(chapter.ends_as_printed,40)||!text(chapter.place_as_printed)||!text(chapter.locator))
      fail('A chapter needs its printed times, its printed place and a locator.');
    const stamp=minute(chapter.utc);
    if(Number.isNaN(stamp))fail('Survey anchor times need whole minute UTC.');
    if(!minutes.has(stamp))fail('A chapter begins on the printed minute of a pinned row.');
    if(stamp<=previous)fail('Chapters must be ordered and begin at different times.');
    previous=stamp;
    if(!count(chapter.killed)||!count(chapter.injured))fail('A chapter gives its killed and its injured as whole numbers.');
  }
  const counts=member.injured;
  if(!Array.isArray(counts)||counts.length<1||counts.length>8)fail('A history gives every count of injured in a bounded list.');
  for(const item of counts){
    if(!fields(item,COUNT_FIELDS))fail('Unsupported count of injured fields.');
    if(!count(item.count)||!text(item.locator)||typeof item.url!=='string'||!addressPattern.test(item.url))
      fail('A count of injured needs a whole number, a locator and a plain HTTPS address.');
  }
  if(new Set(counts.map(item=>item.count)).size!==counts.length)fail('Counts of injured are listed once each.');
}

// Check the radar part of a version 4 package: its sources, the member
// radar_track and every radar point. Each entry of the member is one sweep.
// The checks work its result out again from the floor and the doubt rule of
// the method the member states. They hold the center of a sweep to its two
// gates, its beam sizes to their slant range and each radar point to the
// center of a placed sweep. They read no radar data, so they cannot show that
// the two gates are the ones the method takes.
function validateRadarTrack(data,config,radarPoints){
  const fail=message=>{throw new Error(message);};
  const sources=config.radar_sources;
  if(!fields(sources,RADAR_SOURCE_FIELDS))fail('Unsupported radar source fields.');
  if(typeof sources.archive!=='string'||!addressPattern.test(sources.archive))fail('The radar archive needs a plain HTTPS address.');
  const volumes=sources.volumes;
  if(!Array.isArray(volumes)||volumes.length<1||volumes.length>64)fail('Radar sources need a bounded list of volumes.');
  const digests=new Set();
  volumes.forEach((volume,index)=>{
    if(!fields(volume,VOLUME_FIELDS))fail('Unsupported radar volume fields.');
    if(!file(volume,VOLUME_FIELDS))fail('A radar volume needs its object key, its size and its SHA-256.');
    const name=volume.name;
    if(typeof name!=='string'||!volumePattern.test(name)||!volume.key.endsWith(`/${name}.gz`)||(index&&name<=volumes[index-1].name)||digests.has(volume.sha256))
      fail('Radar volumes are named in order of time, each once, with a key that ends in its name.');
    digests.add(volume.sha256);
  });
  if(!fields(sources.radar_position,FILE_FIELDS))fail('Unsupported radar position file fields.');
  if(!file(sources.radar_position,FILE_FIELDS))fail('A radar position file needs its object key, its size and its SHA-256.');

  const member=data.radar_track;
  if(!fields(member,TRACK_FIELDS))fail('Unsupported radar track fields.');
  if(member.event!==config.event_id)fail('The radar track belongs to a different event.');
  for(const value of texts(member)){
    if(!readable(value,2000))fail('Every text of the radar track must be readable and bounded.');
    if(claimsAFinding.test(value))fail('The radar track may not call anything observed, surveyed or measured.');
  }
  const method=member.method;
  if(!fields(method,METHOD_FIELDS))fail('Unsupported radar method fields.');
  if(Object.values(method).some(value=>!number(value)||value<=0||value>METHOD_LIMIT)||METHOD_COUNTS.some(name=>!whole(method[name])))
    fail('Every number of the radar method must be above zero and bounded, and a count is whole.');
  if(method.earth_radius_m<LEAST_EARTH_RADIUS_M)fail('The earth radius of the radar method must be a million meters or more.');
  const radar=member.radar;
  if(!fields(radar,RADAR_FIELDS))fail('Unsupported radar fields.');
  if(!fields(radar.source,RADAR_FILE_FIELDS))fail('Unsupported radar position file fields.');
  if(!file(radar.source,RADAR_FILE_FIELDS))fail('A radar position file needs its object key, its size and its SHA-256.');
  if(FILE_FIELDS.some(name=>radar.source[name]!==sources.radar_position[name]))fail('The radar track and the manifest name different files for the position of the radar.');
  const station=[radar.longitude,radar.latitude];
  if(typeof radar.id!=='string'||!/^[A-Z]{4}$/.test(radar.id)||!place(station)||!place([radar.source.stored_longitude,radar.source.stored_latitude])||
    ['site_above_sea_level_m','feedhorn_above_ground_m'].some(name=>!number(radar[name])||Math.abs(radar[name])>SITE_LIMIT_M)||
    typeof radar.source.retrieved!=='string'||!retrievedPattern.test(radar.source.retrieved)||!text(radar.assumption))
    fail('The radar needs its name, its position with the file it was read from and what the position assumes.');
  if(Math.abs(radar.latitude-radar.source.stored_latitude)>STORED_TOLERANCE_DEGREES||Math.abs(radar.longitude-radar.source.stored_longitude)>STORED_TOLERANCE_DEGREES)
    fail('The position of the radar differs from the one its file stores.');
  if(volumes.some(volume=>!volume.name.startsWith(radar.id)))fail('A radar volume is named for another radar.');
  const archive=member.archive;
  if(!fields(archive,ARCHIVE_FIELDS))fail('Unsupported radar archive fields.');
  const gaps=archive.gaps,short=archive.short_files;
  if(!text(archive.statement,2000))fail('The radar track carries the statement of its archive.');
  if(!Array.isArray(gaps)||!Array.isArray(short)||gaps.length>16||short.length>16)fail('The gaps and the short files of the archive are bounded lists.');
  for(const gap of gaps){
    if(!fields(gap,['after','before']))fail('Unsupported archive gap fields.');
    if(!['after','before'].every(key=>typeof gap[key]==='string'&&volumePattern.test(gap[key]))||gap.after>=gap.before)
      fail('A gap of the archive lies between two volume names in order.');
  }
  for(const item of short){
    if(!fields(item,['name','radials']))fail('Unsupported short file fields.');
    if(typeof item.name!=='string'||!volumePattern.test(item.name)||!whole(item.radials))fail('A short file is given by its name and its count of radials.');
  }

  const entries=member.entries;
  if(!Array.isArray(entries)||entries.length!==volumes.length)fail('The radar track gives one entry for every volume read, in order.');
  const floor=method.floor_ms,radius=method.earth_radius_m,results=new Map(),placed=new Map();
  entries.forEach((entry,index)=>{
    const volume=volumes[index],names=entry&&typeof entry==='object'&&!Array.isArray(entry)?Object.keys(entry):null;
    if(!names||!ENTRY_FIELDS.every(name=>names.includes(name))||!names.every(name=>ENTRY_FIELDS_ABOVE.includes(name)))fail('Unsupported radar entry fields.');
    if(entry.volume!==volume.name||entry.bytes!==volume.bytes||entry.sha256!==volume.sha256)fail('The radar track gives one entry for every volume read, in order.');
    const sweep=entry.sweep;
    if(!fields(sweep,SWEEP_FIELDS))fail('Unsupported radar sweep fields.');
    const start=instant(sweep.start,millisecondPattern),end=instant(sweep.end,millisecondPattern);
    if(start===null||end===null||start>=end||!number(sweep.seam_azimuth)||sweep.seam_azimuth<0||sweep.seam_azimuth>=360||
      !number(sweep.nyquist_ms)||sweep.nyquist_ms<LEAST_NYQUIST_MS||sweep.nyquist_ms>VELOCITY_LIMIT_MS)
      fail('A radar sweep needs its first and its last time in order, the azimuth of its seam and its Nyquist velocity.');
    const interval=2*sweep.nyquist_ms;
    if(typeof entry.result!=='string'||!RADAR_RESULTS.includes(entry.result))fail('Unsupported radar result.');
    results.set(entry.volume,entry.result);
    const pair=entry.pair,times=[];
    if(pair!==null){
      if(!fields(pair,PAIR_FIELDS))fail('Unsupported radar pair fields.');
      for(const gate of [pair.first,pair.second]){
        if(!fields(gate,GATE_FIELDS))fail('Unsupported radar gate fields.');
        if(['azimuth','elevation'].some(name=>!number(gate[name])||gate[name]<0||gate[name]>=360)||
          !number(gate.slant_range_m)||gate.slant_range_m<=0||gate.slant_range_m>SLANT_LIMIT_M||
          ['stored_ms','unfolded_ms'].some(name=>!number(gate[name])||Math.abs(gate[name])>VELOCITY_LIMIT_MS))
          fail('A radar gate needs its azimuth, its elevation, its slant range and its two velocities.');
        // Unfolding moves a stored velocity by whole Nyquist intervals and by nothing else.
        const moved=gate.unfolded_ms-gate.stored_ms;
        if(Math.abs(moved-Math.floor(moved/interval+0.5)*interval)>VELOCITY_TOLERANCE_MS)
          fail('The unfolded velocity of a gate differs from its stored one by other than whole Nyquist intervals.');
        const moment=instant(gate.time,millisecondPattern);
        if(moment===null||moment<start||moment>end)fail('A radar gate lies outside the time of its sweep.');
        times.push(moment);
      }
      if(times[1]<times[0])fail('The two gates of a pair lie across the seam of their sweep.');
      const {first,second}=pair;
      const across=Math.sqrt(Math.max(0,first.slant_range_m**2+second.slant_range_m**2-
        2*first.slant_range_m*second.slant_range_m*Math.cos(radians(second.azimuth-first.azimuth))));
      if(!number(pair.apart_m)||pair.apart_m<=0||pair.apart_m>=method.pair_limit_m)fail('The two gates of a pair lie closer together than the pair limit of the method.');
      if(!near(pair.apart_m,across))fail('The distance between the two gates of a pair differs from their azimuths and slant ranges.');
      if(!number(pair.difference_ms)||pair.difference_ms<=0||Math.abs(pair.difference_ms-(second.unfolded_ms-first.unfolded_ms))>VELOCITY_TOLERANCE_MS)
        fail('The velocity difference of a pair differs from its two gates.');
    }
    if(pair===null||pair.difference_ms<floor){
      if(entry.result!=='not_placed'||names.length!==ENTRY_FIELDS.length)fail('A sweep below the floor is not placed and has no center.');
      return;
    }
    if(names.length!==ENTRY_FIELDS_ABOVE.length)fail('A sweep above the floor needs its center and its three variants.');
    const center=entry.center,{first,second}=pair;
    if(!fields(center,CENTER_FIELDS))fail('Unsupported radar center fields.');
    if(!place(center.coordinates)||CENTER_LENGTHS.some(name=>!number(center[name])||center[name]<=0))fail('A radar center needs its place, its height, both beam sizes and its range.');
    if(instant(center.utc,secondPattern)!==Math.floor((times[0]+times[1]+1000)/2000)*1000)fail('The time of a radar center is halfway between its two gates, to the nearest second.');
    const reached=[first,second].map(gate=>reachedFrom(station,gate.azimuth,gate.slant_range_m,radius));
    const halfway=[(reached[0][0]+reached[1][0])/2,(reached[0][1]+reached[1][1])/2];
    if(greatCircle(center.coordinates,halfway,radius)>DISTANCE_SHARE*center.range_m+DISTANCE_SLACK_M)fail('A radar center lies away from the place halfway between its two gates.');
    if(!near(center.range_m,greatCircle(station,center.coordinates,radius)))fail('The range of a radar center differs from its place and the place of the radar.');
    const slant=(first.slant_range_m+second.slant_range_m)/2;
    if(Math.abs(center.beam_height_m-slant*radians(method.beam_degrees))>BEAM_TOLERANCE_M||
      Math.abs(center.beam_width_m-slant*radians(method.effective_beam_degrees))>BEAM_TOLERANCE_M)
      fail('A beam size of a radar center differs from its slant range and the beam angle of the method.');
    // The height of the beam center over an Earth of the radius of the method times its factor.
    const swollen=method.earth_factor*radius,lifted=Math.sin(radians((first.elevation+second.elevation)/2));
    const height=Math.sqrt(Math.max(0,slant*slant+swollen*swollen+2*slant*swollen*lifted))-swollen;
    if(Math.abs(center.height_above_antenna_m-height)>BEAM_TOLERANCE_M)
      fail('The height of a radar center differs from its slant range and the elevation of its gates.');
    const variants=entry.variants;
    if(!Array.isArray(variants)||variants.length!==RADAR_VARIANTS.length)fail('A sweep above the floor needs its center and its three variants.');
    let doubt=false;
    variants.forEach((variant,order)=>{
      if(!fields(variant,VARIANT_FIELDS))fail('Unsupported radar variant fields.');
      if(variant.name!==RADAR_VARIANTS[order])fail('The variants of a sweep are the three of the method, in its order.');
      if(variant.coordinates===null){
        // A variant that finds no pair counts as one below the floor.
        if(variant.away_m!==null||variant.difference_ms!==null)fail('A variant with no pair has no distance and no velocity difference.');
        doubt=true;return;
      }
      if(!place(variant.coordinates)||!number(variant.away_m)||variant.away_m<0||!number(variant.difference_ms)||variant.difference_ms<=0||variant.difference_ms>2*VELOCITY_LIMIT_MS)
        fail('A variant needs its center, its distance from the center of the method and its velocity difference.');
      if(!near(variant.away_m,greatCircle(center.coordinates,variant.coordinates,radius)))fail('The distance of a variant differs from its center and the center of the method.');
      doubt=doubt||variant.difference_ms<floor||variant.away_m>method.doubt_m;
    });
    if(entry.result==='not_placed')fail('A sweep above the floor is placed or in doubt.');
    if(entry.result==='placed'&&doubt)fail('A placed sweep is put in doubt by its own variants.');
    if(entry.result==='in_doubt'&&!doubt)fail('A sweep in doubt needs a variant that puts it in doubt.');
    if(entry.result==='placed')placed.set(entry.volume,{center,start,end});
  });

  const seen=new Set();
  let previous=null;
  for(const point of radarPoints){
    const properties=point.properties;
    if(!fields(properties,RADAR_POINT_FIELDS))fail('Unsupported radar point fields.');
    if(properties.basis!==RADAR_BASIS)fail('A radar point is the middle of a radar signature and must say so.');
    const volume=properties.volume;
    if(typeof volume!=='string'||!results.has(volume)||seen.has(volume))fail('Each radar point names one sweep of the radar track, and no sweep twice.');
    if(results.get(volume)!=='placed')fail('A radar point stands for a sweep that is in doubt or not placed.');
    seen.add(volume);
    const {center,start,end}=placed.get(volume);
    if(CENTER_LENGTHS.some(name=>!number(properties[name])||properties[name]<=0))fail('A radar point needs its height, both beam sizes and its range.');
    const moment=instant(properties.utc,secondPattern);
    if(moment===null||moment<Math.floor(start/1000)*1000||moment>Math.ceil(end/1000)*1000)fail('A radar point lies outside the time of its sweep.');
    if(properties.utc!==center.utc||point.geometry.coordinates.some((value,axis)=>value!==center.coordinates[axis])||CENTER_LENGTHS.some(name=>properties[name]!==center[name]))
      fail('A radar point and the center of its sweep differ.');
    if(previous!==null&&moment<=previous)fail('Radar points must be ordered by time.');
    previous=moment;
  }
  if(seen.size!==placed.size)fail('A placed sweep needs its radar point.');
}

// Everything the player needs to move the marker, taken from a checked bundle.
export function prepareSurveyTrack(data,config){
  validateSurveyAnchors(data,config);
  const start=Date.parse(config.clock.start_utc);
  const midline=data.geometry.features.find(feature=>feature.geometry.type==='LineString');
  const rows=new Map(data.anchor_rows.rows.map(row=>[row.id,row]));
  // A radar point is no pin, so the marker never reads one.
  const pins=data.geometry.features.filter(feature=>feature.geometry.type==='Point'&&feature.properties.role!==RADAR_ROLE).map(point=>({
    row:point.properties.row,seconds:(Date.parse(point.properties.utc)-start)/1000,along_m:point.properties.along_m,
    basis:point.properties.basis,display_time:point.properties.display_time,coordinates:point.geometry.coordinates}));
  const duration=pins.at(-1).seconds;
  // The radar points stand beside the pins, in the order of their sweeps. Each
  // carries the second of the clock at which its sweep was made. A point whose
  // sweep lies outside the clock is kept for the list and is never drawn.
  const radar=data.geometry.features.filter(feature=>feature.properties.role===RADAR_ROLE).map(point=>{
    const seconds=(Date.parse(point.properties.utc)-start)/1000;
    return Object.freeze({volume:point.properties.volume,utc:point.properties.utc,seconds,in_clock:seconds>=0&&seconds<=duration,
      height_above_antenna_m:point.properties.height_above_antenna_m,beam_height_m:point.properties.beam_height_m,
      beam_width_m:point.properties.beam_width_m,range_m:point.properties.range_m,coordinates:point.geometry.coordinates});
  }).sort((one,other)=>one.seconds-other.seconds);
  // A chapter opens at the second of the pin that has its printed minute. The checks above refuse any other time.
  const chapters=(data.history?.chapters??[]).map(chapter=>{
    const mapSeconds=(Date.parse(chapter.utc)-start)/1000;
    return Object.freeze({...chapter,mapSeconds,row:pins.find(pin=>pin.seconds===mapSeconds).row});
  });
  return Object.freeze({start,duration,coordinates:midline.geometry.coordinates,cumulative:midline.properties.cumulative_m,
    pins,rows,legs:data.anchor_rows.legs,stretches:data.anchor_rows.rows.filter(row=>row.placement==='stretch'),radar:Object.freeze(radar),chapters:Object.freeze(chapters)});
}

// The radar points the scene draws at a clock offset: each point inside the
// clock whose sweep the clock has reached. A point stays once it is drawn.
export function radarPointsAt(track,seconds){
  if(!number(seconds))return [];
  return track.radar.filter(point=>point.in_clock&&point.seconds<=seconds);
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
