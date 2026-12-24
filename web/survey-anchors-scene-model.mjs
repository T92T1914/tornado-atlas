// What the scene of a version 3 replay says and where it puts things. The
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
