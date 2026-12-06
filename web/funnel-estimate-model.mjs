// An estimated funnel surface for the periods that have a reported width. It
// is the condensation isobar of a fitted vortex under cyclostrophic balance,
// with the condensation level set so that the surface meets the ground at the
// reported width. It is an estimate. It is never an observed shape, it takes
// nothing from a rating and it is not a wind field. docs/el-reno-funnel-estimate.md
// gives the derivation, the assumptions and what each one costs.
const idPattern=/^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const addressPattern=/^https:\/\/[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:\/[A-Za-z0-9._~%+\/-]*)?$/;
const TOP_FIELDS=['assumption','event','kind','limits','placement','profile','reviewed_on','schema','sized_by','sources','statement','surface','tag','top_metres'];
const PROFILE_FIELDS=['form','locator','peak_radius_m','peak_speed_m_s','source_id'];
const SOURCE_FIELDS=['citation','id','url'];
const text=value=>typeof value==='string'&&value.length>=1&&value.length<=600&&/[A-Za-z]/.test(value)&&
  !/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202f\u2060\ud800-\udfff\ufeff]/.test(value);
const fields=(value,names)=>Boolean(value)&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).sort().join('|')===names.join('|');

export const GRAVITY=9.80665;
// The profile v(r) = V (a/r) (1 - exp(-b r^2/a^2)) / (1 - exp(-b)) has its
// greatest speed V at the radius a when exp(b) = 1 + 2b. This is that root.
export const PEAK_CONSTANT=(()=>{
  let low=1,high=2;
  for(let i=0;i<80;i++){const middle=(low+high)/2;if(Math.exp(middle)-1-2*middle>0)high=middle;else low=middle;}
  return (low+high)/2;
})();
const usable=profile=>Boolean(profile)&&Number.isFinite(profile.peak_speed_m_s)&&profile.peak_speed_m_s>0&&
  Number.isFinite(profile.peak_radius_m)&&profile.peak_radius_m>0;
const need=profile=>{if(!usable(profile))throw new RangeError('Invalid vortex profile');};

// Azimuthal speed in m per second at a radius in metres.
export function profileSpeed(profile,radius){
  need(profile);
  if(!Number.isFinite(radius)||radius<0)throw new RangeError('Invalid radius');
  if(radius===0)return 0;
  const a=profile.peak_radius_m;
  return profile.peak_speed_m_s*(a/radius)*-Math.expm1(-PEAK_CONSTANT*radius*radius/(a*a))/-Math.expm1(-PEAK_CONSTANT);
}

// F(u) = (1 - exp(-u))^2 / u + 2 * integral of exp(-u s) / s for s from 1 to 2.
// It falls steadily from 2 ln 2 at u = 0 to zero. Simpson's rule on 400 strips.
function pressureShape(u){
  if(u===0)return 2*Math.LN2;
  const strips=400,step=1/strips;
  let sum=0;
  for(let i=0;i<=strips;i++){const s=1+i*step;sum+=(i===0||i===strips?1:i%2?4:2)*Math.exp(-u*s)/s;}
  return Math.expm1(-u)**2/u+2*sum*step/3;
}
const pressureScale=profile=>profile.peak_speed_m_s**2*PEAK_CONSTANT/(2*Math.expm1(-PEAK_CONSTANT)**2);

// How far the pressure at a radius lies below the pressure far away, for each
// unit of air density, in m^2 per s^2. It is the integral of v^2 / r outward.
export function pressureDeficit(profile,radius){
  need(profile);
  if(!Number.isFinite(radius)||radius<0)throw new RangeError('Invalid radius');
  return pressureScale(profile)*pressureShape(PEAK_CONSTANT*radius*radius/profile.peak_radius_m**2);
}

// The condensation level, in metres above the ground, that makes the surface
// meet the ground at this width. It is fitted to the width. It is not measured.
export function condensationLevel(profile,widthMetres){
  if(!Number.isFinite(widthMetres)||widthMetres<=0)throw new RangeError('Invalid width');
  return pressureDeficit(profile,widthMetres/2)/GRAVITY;
}

// Radius of the surface in metres at a height in metres, from
// deficit(R) = g (level - height). Zero below the lowest point of the surface.
export function surfaceRadius(profile,level,height){
  need(profile);
  if(!Number.isFinite(level)||!Number.isFinite(height)||height<0||height>=level)throw new RangeError('Invalid surface height');
  const target=GRAVITY*(level-height)/pressureScale(profile);
  if(target>=2*Math.LN2)return 0;
  let low=0,high=1;
  while(pressureShape(high)>target)high*=2;
  for(let i=0;i<80;i++){const middle=(low+high)/2;if(pressureShape(middle)>target)low=middle;else high=middle;}
  return profile.peak_radius_m*Math.sqrt((low+high)/2/PEAK_CONSTANT);
}

const surfaces=new Map();
// The surface for one reported width as rings from the ground to the top of
// the drawing, each a height and a radius in metres.
export function estimateSurface(estimate,widthMetres,rings){
  if(!Number.isInteger(rings)||rings<2||rings>60)throw new RangeError('Invalid ring count');
  const {profile,top_metres:top}=estimate,key=[profile.peak_speed_m_s,profile.peak_radius_m,top,widthMetres,rings].join(':');
  if(surfaces.has(key))return surfaces.get(key);
  const level=condensationLevel(profile,widthMetres);
  if(!(top<level))throw new RangeError('The drawing would pass the condensation level');
  const surface=Object.freeze({level,rings:Object.freeze(Array.from({length:rings},(_,i)=>{
    const height=top*i/(rings-1);
    return Object.freeze({height,radius:surfaceRadius(profile,level,height)});
  }))});
  surfaces.set(key,surface);
  return surface;
}

// The lighter drawing is for a scene narrower than 600 px, which is a phone.
// Both stand on the same ground ring and end at the same top.
export function estimateDetail(sceneWidth){
  if(!Number.isFinite(sceneWidth)||sceneWidth<=0)throw new RangeError('Invalid scene width');
  return sceneWidth<600?{rings:13,segments:24}:{rings:25,segments:48};
}

// Ink of one ring, so that every ring count covers the axis to the same degree.
export const ESTIMATE_INK=.6;
export function ringInk(rings){
  if(!Number.isInteger(rings)||rings<2||rings>60)throw new RangeError('Invalid ring count');
  return 1-(1-ESTIMATE_INK)**(1/rings);
}

// The rings as points in the km of the local stage around a center.
export function estimateRings(center,surface,segments){
  if(!Array.isArray(center)||center.length!==3||!center.every(Number.isFinite)||!Number.isInteger(segments)||segments<12||segments>96||segments%2)
    throw new RangeError('Invalid estimate rings');
  return surface.rings.map(({height,radius})=>Array.from({length:segments},(_,i)=>{
    const angle=i/segments*Math.PI*2;
    return [center[0]+radius/1000*Math.cos(angle),center[1]+radius/1000*Math.sin(angle),center[2]+height/1000];
  }));
}

export function validateFunnelEstimate(manifest,eventId,reportedWidths){
  const fail=message=>{throw new Error(message);};
  if(!fields(manifest,TOP_FIELDS)||manifest.schema!==1||manifest.event!==eventId)fail('The funnel estimate belongs to a different event or schema.');
  if(manifest.kind!=='estimate'||manifest.surface!=='condensation_isobar'||manifest.sized_by!=='reported_widths_at_ground'||
    manifest.placement!=='replay_center_position')fail('A funnel estimate needs its kind, its surface, its sizing and its placement.');
  if(!reportedWidths||!Array.isArray(reportedWidths.widths)||!reportedWidths.widths.length)fail('A funnel estimate needs the reported widths it is sized by.');
  if(!Array.isArray(manifest.sources)||!manifest.sources.length||manifest.sources.length>8)fail('A funnel estimate needs a bounded source list.');
  const sources=new Map();
  for(const source of manifest.sources){
    if(!fields(source,SOURCE_FIELDS))fail('Unsupported funnel estimate source fields.');
    if(typeof source.id!=='string'||!idPattern.test(source.id)||sources.has(source.id))fail('Funnel estimate sources need distinct identities.');
    if(!text(source.citation)||typeof source.url!=='string'||!addressPattern.test(source.url))fail('A funnel estimate source needs a citation and a plain HTTPS address.');
    sources.set(source.id,source);
  }
  const profile=manifest.profile;
  if(!fields(profile,PROFILE_FIELDS)||profile.form!=='burgers_rott')fail('Unsupported funnel estimate profile.');
  const speed=profile.peak_speed_m_s;
  if(typeof speed!=='number'||!(speed>=10&&speed<=150)||Math.round(speed*10)/10!==speed)fail('The profile needs its greatest speed in tenths of a metre per second.');
  if(!Number.isInteger(profile.peak_radius_m)||profile.peak_radius_m<50||profile.peak_radius_m>5000)fail('The profile needs the radius of its greatest speed in whole metres.');
  const source=typeof profile.source_id==='string'?sources.get(profile.source_id):null;
  if(!source||!text(profile.locator))fail('The profile names a source its record does not declare, or no place in it.');
  if(!Number.isInteger(manifest.top_metres)||manifest.top_metres<50||manifest.top_metres>2000)fail('A funnel estimate needs the height of its top in whole metres.');
  const words=['tag','statement','assumption','limits'];
  for(const key of words)if(!text(manifest[key]))fail('A funnel estimate needs its tag, statement, assumption and limits.');
  // These are what the visitor reads, so they have to say estimate, name the
  // source and the assumption and carry the numbers the drawing uses.
  for(const key of ['tag','statement'])if(!/\bestimate\b/i.test(manifest[key])||!manifest[key].includes(source.citation))
    fail('The tag and the statement must say estimate and name the source of the profile.');
  if(![manifest.tag,manifest.assumption].every(value=>/\bassumed\b/i.test(value)))fail('The tag and the assumption must say what is assumed.');
  if(!manifest.statement.includes(`${speed} m per second at about ${profile.peak_radius_m} m `))fail('The statement must give the speed and the radius of the profile.');
  if(!manifest.limits.includes(`drawn to ${manifest.top_metres} m above the ground`))fail('The limits must give the height the drawing stops at.');
  for(const value of [...words.map(key=>manifest[key]),source.citation,profile.locator])
    if(/reconstruct/i.test(value))fail('An estimate is never called a reconstruction.');
  // The build's calendar starts at year 1, so year 0 is refused here too.
  const reviewed=typeof manifest.reviewed_on==='string'&&/^(?!0000)\d{4}-\d{2}-\d{2}$/.test(manifest.reviewed_on)?Date.parse(manifest.reviewed_on+'T00:00:00Z'):NaN;
  if(!Number.isFinite(reviewed)||new Date(reviewed).toISOString().slice(0,10)!==manifest.reviewed_on)fail('A funnel estimate needs its review date.');
  // The drawing stops below the fitted condensation level of every width.
  for(const width of reportedWidths.widths)if(!(manifest.top_metres<condensationLevel(profile,width.metres)))
    fail('The top of the drawing must lie below the fitted condensation level of every reported width.');
  return manifest;
}

// The short tag that sits inside the scene while the estimate is drawn.
export function funnelEstimateTag(estimate){return estimate.tag;}

// The full text under the scene, which a screen reader hears for the scene.
export function funnelEstimateCaption(estimate,width,{inView=true}={}){
  return `Shaded surface: ${estimate.statement} ${estimate.assumption} For this period that width is about ${width.metres} m. ${estimate.limits}${inView?'':' The surface is outside this view.'}`;
}

// What the caption of the path says about the drawing while the estimate is shown.
export const ESTIMATE_BASIS='The shaded surface is an estimate, not an observed funnel.';
