// What the scene of a version 3 or version 4 replay says and where it puts things. The
// package has already been checked by survey-anchors-model.mjs. Nothing here
// draws. The words for a basis come from this table alone, so a pin can only
// be called an estimate and movement between pins can only be called
// interpolation. A basis the table does not hold stops the scene.
import {sceneProject} from './reconstruction-model.mjs';
import {positionAtDistance} from './survey-anchors-model.mjs';

export const BASIS_LABELS=Object.freeze({estimate:'Estimate',interpolation:'Interpolation'});
const PLACEMENT_WORDS=Object.freeze({
  outline_tip:'End of the published outline',
  line_crossing:'Line crossing',
  edge_contact:'Edge contact',
  junction_point:'Road junction',
  stretch:'Stretch of the midline, not pinned',
});
export const GRID_STEPS_KM=Object.freeze([0.1,0.2,0.5,1,2,5,10,20,50,100]);

export function basisLabel(basis){
  if(!Object.hasOwn(BASIS_LABELS,basis))throw new Error('Unsupported basis for a survey anchor replay.');
  return BASIS_LABELS[basis];
}

export function placementWords(placement){
  if(!Object.hasOwn(PLACEMENT_WORDS,placement))throw new Error('Unsupported anchor placement.');
  return PLACEMENT_WORDS[placement];
}

// A distance of the package in kilometres, to the 10 m the page prints.
export const kilometres=metres=>(metres/1000).toFixed(2);

// Where a row sits on the midline, in the package's own distances.
export function rowDistance(row){
  if(row.placement==='stretch')return `From ${kilometres(row.range_m[0])} to ${kilometres(row.range_m[1])} km along the midline.`;
  return `${kilometres(row.along_m)} km along the midline.`;
}

// words as a sentence with one period at its end. A quotation that ends on a period keeps it.
export const closed=words=>words.replace(/"+$/,'').endsWith('.')?words:words+'.';

const named=row=>`${row.label}, ${row.place_as_printed}, printed ${row.time_as_printed}`;

// The sentence beside the clock. During the first second of a pin's printed
// minute it names that row and its basis. At every other second it names the
// two rows on either side and the basis of the leg between them. A stretch
// that holds the marker is named as well, with its printed time.
export function statusText(track,marker){
  const row=id=>track.rows.get(id);
  let words;
  if(marker.row!==null){
    if(basisLabel(marker.basis)!==BASIS_LABELS.estimate)throw new Error('A pinned position must be an estimate.');
    words=`${named(row(marker.row))}. ${BASIS_LABELS.estimate}: the position is placed on the computed midline, and no source gives it.`;
  }else{
    if(basisLabel(marker.basis)!==BASIS_LABELS.interpolation)throw new Error('Movement between pins must be interpolation.');
    const from=row(marker.from),to=row(marker.to);
    words=`${BASIS_LABELS.interpolation}: the position is interpolated between ${from.label} (printed ${from.time_as_printed}) and ${to.label} (printed ${to.time_as_printed}), along the computed midline at one speed. No source gives a position between printed times.`;
  }
  for(const id of marker.stretches){
    const stretch=row(id);
    words+=` The marker is inside the stretch of ${named(stretch)}. That row has no pinned position. The stretch is placed from this feature: ${closed(stretch.reference)}`;
  }
  return words;
}

// The notes that show at a clock offset. A note is shown always, between two
// pinned rows, or while the marker is inside a named stretch. The status names
// a pinned row for the whole first second of its printed minute, so a note
// that ends at that row stays through that second too.
export function shownNotes(notes,track,marker,offset){
  const seconds=Math.floor(offset);
  const pin=id=>track.pins.find(candidate=>candidate.row===id);
  return notes.filter(note=>{
    const shown=note.shown;
    if(shown.when==='always')return true;
    if(shown.when==='between_rows')return pin(shown.from).seconds<=seconds&&seconds<=pin(shown.to).seconds;
    return marker.stretches.includes(shown.row);
  }).map(note=>note.id);
}

// What the chapters of a package say. A chapter is one segment of the path as
// its source lists it. It opens on a pinned row, so these words name that row
// and call its position an estimate.
export function chapterIntroduction(member){
  return `Each chapter is one segment of the path, taken from ${closed(member.source.name)} A chapter opens at the printed start of its segment, on a row that is pinned on the midline. The position there is an estimate.`;
}
export function chapterLines(track,chapter){
  const row=track.rows.get(chapter.row),pin=track.pins.find(candidate=>candidate.row===chapter.row);
  return {
    printed:`${closed(chapter.place_as_printed)} Printed times ${chapter.begins_as_printed} and ${chapter.ends_as_printed}. Clock label at the start ${pin.display_time}.`,
    counts:`${chapter.killed.toLocaleString('en-US')} killed and ${chapter.injured.toLocaleString('en-US')} injured in this segment.`,
    opens:`Opens at ${chapter.utc.slice(11,16)} UTC on ${row.label}. Position: ${basisLabel(row.basis).toLowerCase()}.`,
    locator:`Printed in: ${closed(chapter.locator)}`,
  };
}
export function chapterShownText(chapter){
  return chapter?`At this time: ${chapter.title}, printed times ${chapter.begins_as_printed} and ${chapter.ends_as_printed}.`:'No chapter has opened at this time.';
}
// The counts for the whole path. When the sources print more than one, the words say so and prefer none.
export function injuredText(member){
  return member.injured.length>1?'The sources print different counts. Each is shown with the place that prints it. None is preferred.':'The count is shown with the place that prints it.';
}

// The part of the midline between two of its own distances, as coordinates.
export function midlineSlice(coordinates,cumulative,from,to){
  if(!(from<=to))throw new RangeError('A slice needs ordered distances.');
  const points=[positionAtDistance(coordinates,cumulative,from)];
  for(let index=0;index<cumulative.length;index+=1)if(cumulative[index]>from&&cumulative[index]<to)points.push(coordinates[index]);
  points.push(positionAtDistance(coordinates,cumulative,to));
  return points;
}

// True when every point lies inside the scene, a margin from its edge.
export function allInView(points,camera,width,height,margin=0){
  return points.every(point=>{
    const projected=sceneProject(point,camera,width,height);
    return Boolean(projected)&&projected.x>=margin&&projected.x<=width-margin&&projected.y>=margin&&projected.y<=height-margin;
  });
}

// The least view distance at which every point lies inside the scene. A
// farther view always holds more of the ground, so the answer is found by
// halving. The result is a display choice and says nothing about the storm.
export function fitDistance(points,view,width,height,margin=24){
  const camera=distance=>({...view,distance});
  let near=0.05,far=1;
  while(!allInView(points,camera(far),width,height,margin)){
    near=far;far*=2;
    if(far>100000)throw new RangeError('The outline does not fit any view.');
  }
  for(let step=0;step<40;step+=1){
    const middle=(near+far)/2;
    if(allInView(points,camera(middle),width,height,margin))far=middle;else near=middle;
  }
  return far;
}

// The grid step that draws at most 16 lines across the longer side.
export function gridStep(extentKm){
  return GRID_STEPS_KM.find(step=>extentKm/step<=16)??GRID_STEPS_KM.at(-1);
}

// Places for labels beside their marks, in the order given. Each label tries
// four places around its mark and takes the first that stays inside the scene
// and clear of the labels already placed. A label with no such place is left
// out, and its mark stays. Each item is {id,x,y,width}. The result lists the
// kept ones as boxes. A reserved box is ground no label may cover.
export function labelPlaces(items,width,height,lineHeight=14,gap=8,reserved=[]){
  const kept=[];
  for(const item of items){
    const places=[[item.x+gap,item.y+4],[item.x-gap-item.width,item.y-lineHeight-4],[item.x+gap,item.y-lineHeight-4],[item.x-gap-item.width,item.y+4]];
    for(const [left,top] of places){
      const box={id:item.id,left,top,right:left+item.width,bottom:top+lineHeight};
      if(box.left<4||box.right>width-4||box.top<4||box.bottom>height-4)continue;
      if([...reserved,...kept].some(other=>box.left<other.right+4&&other.left<box.right+4&&box.top<other.bottom+2&&other.top<box.bottom+2))continue;
      kept.push(box);break;
    }
  }
  return kept;
}

// The words written beside a pin or a stretch in the scene: the time as
// printed and the short label of the row.
export const sceneLabel=row=>`${row.time_as_printed} ${row.label}`;

// The words of the radar points of a version 4 replay. A radar point is the
// middle of a velocity signature in one sweep, at the height of the beam
// there. Its label is written from its numbers alone, and only the last
// sentence of the legend names what a radar point is not.
const grouped=value=>String(value).replace(/\B(?=(\d{3})+$)/g,',');
// A length of a radar point in whole meters, to the 10 m its label prints.
export const tenMetres=metres=>`${grouped(Math.round(metres/10)*10)} m`;
// The time of a sweep or of a volume, to the second.
export const sweepTime=utc=>`${utc.slice(11,19)} UTC`;
const volumeTime=name=>`${name.slice(-6,-4)}:${name.slice(-4,-2)}:${name.slice(-2)}`;
const listed=items=>items.length<3?items.join(' and '):`${items.slice(0,-1).join(', ')} and ${items.at(-1)}`;

// The three numbers of a radar point, as the list under the scene gives them.
export function radarWords(point){
  return {time:sweepTime(point.utc),height:tenMetres(point.height_above_antenna_m),width:tenMetres(point.beam_width_m)};
}
// The label beside a radar point in a wide scene.
export function radarLabel(point){
  const words=radarWords(point);
  return `${words.time}, beam center ${words.height}, width ${words.width}`;
}
// The lines of a radar point in the list. A point whose sweep lies outside the clock says so.
export function radarLines(point){
  const words=radarWords(point);
  const lines=[`Beam center ${words.height} above the antenna.`,`Beam ${words.width} from side to side.`];
  if(!point.in_clock)lines.push(`The sweep lies ${point.seconds<0?'before':'after'} the clock of this replay. The point is listed and not drawn.`);
  return lines;
}
// The legend of the radar points. The radar and the pair limit come from the package.
export function radarLegend(member){
  return `Radar track of the parent circulation. ${member.radar.id}, lowest sweep. A rule of the museum places each point halfway between the two radar gates, less than ${member.method.pair_limit_m/1000} km apart, whose velocities differ most near the damage path, at the height given. It is not a position of the tornado.`;
}
// The text that always shows with the notes. It names each gap of the archive
// that touches the volumes read, the files that are cut short and what a
// sweep in doubt gives. volumes is the list of volume names the package read.
export function radarArchiveText(member,volumes){
  const read=new Set(volumes);
  const gaps=member.archive.gaps.filter(gap=>read.has(gap.after)||read.has(gap.before)).map(gap=>`between ${volumeTime(gap.after)} and ${volumeTime(gap.before)} UTC`);
  const short=member.archive.short_files.map(file=>volumeTime(file.name));
  const sentences=[];
  if(gaps.length)sentences.push(`The archive holds no ${member.radar.id} volume ${listed(gaps)}.`);
  if(short.length)sentences.push(`The ${short.length===1?'file':'files'} of ${listed(short)} UTC ${short.length===1?'is':'are'} cut short.`);
  sentences.push('A sweep the method leaves in doubt has no point.');
  return sentences.join(' ');
}
// How many radar points the clock has reached, of those inside it. A visitor who has zoomed in may see fewer.
export function radarShownText(track,shown){
  const inside=track.radar.filter(point=>point.in_clock).length;
  return `Reached by the clock: ${shown} of ${inside} radar ${inside===1?'point':'points'}.`;
}
