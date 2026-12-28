// The scene of a version 3 or version 4 replay. It draws the published damage
// outline, the midline the package computed from it, each estimated pin, each
// stretch and one marker. For a version 4 package it also draws each radar
// point from the second of its sweep on, as an open diamond that is joined to
// nothing, and lists the points under the scene. The chapters of a package
// that holds them are a list with two buttons, and the scene draws nothing for
// a chapter. It draws no funnel, no width, no wind, no velocity and no
// radar frame. Every word about a basis, a chapter or a radar point comes from
// survey-anchors-scene-model.mjs.
import {PlaybackClock} from './playback-model.mjs';
import {displayClock} from './event-package-model.mjs';
import {localPoint,sceneProject,initialSeconds} from './reconstruction-model.mjs';
import {prepareSurveyTrack,markerAt,radarPointsAt} from './survey-anchors-model.mjs';
import {chapterAt,adjacentChapter} from './replay-context-model.mjs';
import {basisLabel,placementWords,rowDistance,statusText,shownNotes,midlineSlice,allInView,fitDistance,gridStep,labelPlaces,sceneLabel,closed,
  radarWords,radarLabel,radarLines,radarLegend,radarArchiveText,radarShownText,
  chapterIntroduction,chapterLines,chapterShownText,injuredText} from './survey-anchors-scene-model.mjs';

const el=id=>document.getElementById(id);
const setText=(node,value)=>{if(node.textContent!==value)node.textContent=value;};
const make=(tag,text='',className='')=>{const node=document.createElement(tag);if(text)node.textContent=text;if(className)node.className=className;return node;};
const NOTE_KINDS={source_conflict:'Sources differ',source_statement:'Source statement'};

export function mountSurveyReplay({event,config,data}){
  // The words of the shell come first, so a package that fails below leaves no sentence written for another kind of replay.
  document.title=`${event.title} survey time replay | Tornado Atlas`;
  el('replay-title').textContent=`${event.title}: survey time replay`;
  el('replay-eyebrow').textContent='PUBLISHED DAMAGE OUTLINE / ESTIMATED TIME ANCHORS';
  el('replay-footer-note').textContent='A published damage outline with estimated time anchors. No funnel, no width and no wind.';
  el('replay-introduction').textContent='The outline is the damage path a source published. Each timed position places a time that a survey printed on a midline computed from that outline, and is an estimate. Between two timed positions the marker is interpolated.';
  el('replay-documentary').textContent=`Read the page of printed times for ${event.title}`;
  const skip=document.querySelector('a.skip');
  if(skip)skip.textContent='Skip to the replay';
  const track=prepareSurveyTrack(data,config);
  const canvas=el('anchor-scene'),context=canvas.getContext('2d');
  if(!context)throw new Error('The scene cannot start in this browser. The page of printed times remains available.');
  const localStamp=displayClock(config.clock.time_zone);
  const minuteLabel=new Intl.DateTimeFormat('en-US',{timeZone:config.clock.time_zone,hour:'numeric',minute:'2-digit',timeZoneName:'short'});
  const outline=data.geometry.features.find(feature=>feature.geometry.type==='Polygon');
  const midline=data.geometry.features.find(feature=>feature.geometry.type==='LineString');
  const ring=outline.geometry.coordinates[0];
  const bounds=[0,1].map(axis=>[Math.min(...ring.map(point=>point[axis])),Math.max(...ring.map(point=>point[axis]))]);
  const origin=bounds.map(([low,high])=>(low+high)/2);
  const stageOutline=ring.map(point=>localPoint(point,origin));
  const stageMidline=track.coordinates.map(point=>localPoint(point,origin));
  const stagePins=track.pins.map(pin=>({row:pin.row,point:localPoint(pin.coordinates,origin)}));
  const stageStretches=track.stretches.map(row=>({row:row.id,points:midlineSlice(track.coordinates,track.cumulative,row.range_m[0],row.range_m[1]).map(point=>localPoint(point,origin))}));
  const reach=[0,1].map(axis=>Math.max(...stageOutline.map(point=>Math.abs(point[axis]))));
  const step=gridStep(2*Math.max(...reach));
  const gridReach=reach.map(value=>Math.ceil(value/step+1)*step);
  const clock=new PlaybackClock(track.duration);
  const rowSeconds=row=>(Date.parse(row.utc)-track.start)/1000;
  // The view is fitted until a visitor turns or zooms it. A fitted view is fitted again when the scene changes size.
  let frame=null,drawPending=null,marker=markerAt(track,0),shownSecond=null,fitted=false,fittedSize='';

  canvas.setAttribute('aria-label',`Three dimensional view of the published ${event.title} damage outline with estimated time anchors${data.radar_track?' and radar points':''}. Drag or use arrow keys to turn the scene. The controls beside it provide the same options.`);

  const pinned=track.pins.length,stretches=track.stretches.length;
  el('anchor-source-note').textContent=`The geography source of this package publishes a damage outline and no timed position. The package pins ${pinned} of ${track.rows.size} printed rows on a midline computed from the outline${stretches?` and carries ${stretches} as ${stretches===1?'a stretch':'stretches'} with no point`:''}. ${config.clock.basis}`;
  el('anchor-geography-source').href=config.geography_source.url;
  el('anchor-midline-method').textContent=midline.properties.derivation;
  const sources=el('anchor-placement-sources');sources.replaceChildren();
  for(const source of config.placement_sources){
    const item=make('li'),link=make('a',source.url);
    link.href=source.url;link.target='_blank';link.rel='noopener';
    item.append(link,document.createTextNode(` SHA-256 ${source.sha256}`));sources.append(item);
  }

  // Every printed row, pinned or not, with its own words and its basis.
  const list=el('anchor-rows');list.replaceChildren();
  const rowItems=new Map();
  for(const row of track.rows.values()){
    const pin=track.pins.find(candidate=>candidate.row===row.id)??null;
    const item=make('li');item.dataset.row=row.id;item.dataset.placement=row.placement;
    const head=make('p','','anchor-row-head');
    head.append(make('strong',row.label),document.createTextNode(' '),make('span',basisLabel(row.basis),'anchor-basis'));
    // A pinned row carries its clock label in the package. A stretch has no pin, so its label is the same minute of its printed time.
    const label=pin?pin.display_time:minuteLabel.format(new Date(row.utc));
    const printed=make('p',`${row.place_as_printed}. Printed time ${row.time_as_printed}. Clock label ${label}.`,'anchor-row-printed');
    const placed=make('p',`${placementWords(row.placement)}. ${closed(row.reference)} ${rowDistance(row)}`,'replay-help anchor-row-placed');
    const locator=make('p',`Printed in: ${closed(row.locator)}`,'replay-help anchor-row-locator');
    const button=make('button',`Go to ${row.label}`);button.type='button';
    button.addEventListener('click',()=>seek(rowSeconds(row)));
    item.append(head,printed,placed,locator,button);list.append(item);rowItems.set(row.id,item);
  }

  // The chapters of a package that holds a history member, and its counts of injured for the whole path.
  const story=data.history??null,chapterItems=new Map();
  el('anchor-chapters-section').hidden=!story;
  const chapterList=el('anchor-chapters'),injuredList=el('anchor-injured');
  chapterList.replaceChildren();injuredList.replaceChildren();
  if(story){
    el('anchor-chapters-introduction').textContent=chapterIntroduction(story);
    for(const chapter of track.chapters){
      const item=make('li'),words=chapterLines(track,chapter);
      item.dataset.chapter=chapter.id;
      const button=make('button',`Go to ${chapter.title}`);button.type='button';
      button.addEventListener('click',()=>seek(chapter.mapSeconds));
      item.append(make('h3',chapter.title),make('p',words.printed),make('p',words.counts),make('p',words.opens,'replay-help'),make('p',words.locator,'replay-help'),button);
      chapterList.append(item);chapterItems.set(chapter,item);
    }
    el('anchor-injured-help').textContent=injuredText(story);
    for(const count of story.injured){
      const item=make('li'),link=make('a',count.locator);
      link.href=count.url;link.target='_blank';link.rel='noopener';
      item.append(make('span',count.count.toLocaleString('en-US'),'anchor-note-value'),document.createTextNode(' '),link);injuredList.append(item);
    }
    const source=el('anchor-chapters-source');
    source.textContent=story.source.name;source.href=story.source.url;
    el('anchor-chapters-digest').textContent=`SHA-256 ${story.source.sha256}`;
    for(const [id,direction] of [['anchor-chapter-previous',-1],['anchor-chapter-next',1]])el(id).addEventListener('click',()=>{
      const chapter=adjacentChapter(track.chapters,clock.seconds,direction);
      if(!chapter)return;
      seek(chapter.mapSeconds);
      // A button that has no chapter left goes out of use. The focus moves to the other one, or to the button of the
      // chapter when there is only one, so a keyboard keeps its place.
      if(!el(id).disabled)return;
      const other=el(direction<0?'anchor-chapter-next':'anchor-chapter-previous');
      (other.disabled?chapterItems.get(chapter).querySelector('button'):other).focus();
    });
  }

  // Every note, built once. Each shows only while its own rule holds.
  const notesHost=el('anchor-notes');notesHost.replaceChildren();
  const noteItems=new Map();
  for(const note of data.clock_notes.notes){
    const article=make('article','','anchor-note');article.dataset.note=note.id;article.dataset.kind=note.kind;
    article.append(make('h3',note.quantity),make('p',NOTE_KINDS[note.kind],'anchor-note-kind'));
    if(note.statement!==null)article.append(make('p',note.statement,'anchor-note-statement'));
    const values=make('ul');
    for(const value of note.values){
      const item=make('li');
      // A statement is a sentence of its source, so it stands in quotation marks. A value of a conflict is a printed figure.
      item.append(make(note.kind==='source_statement'?'q':'span',value.value,'anchor-note-value'),document.createTextNode(' '),make('span',value.locator,'replay-help anchor-note-locator'));
      values.append(item);
    }
    article.append(values);notesHost.append(article);noteItems.set(note.id,article);
  }
  // The radar points of a version 4 package: the legend, the text on the archive
  // that always shows with the notes, and the list under the scene. A point
  // outside the clock is listed and never drawn. No item is marked as current.
  const member=data.radar_track??null;
  const stageRadar=track.radar.map(point=>({point,stage:localPoint(point.coordinates,origin)}));
  for(const id of ['anchor-radar-legend','anchor-radar-archive','anchor-radar-section'])el(id).hidden=!member;
  canvas.setAttribute('aria-describedby',member?'anchor-status anchor-legend anchor-radar-legend':'anchor-status anchor-legend');
  const radarList=el('anchor-radar');radarList.replaceChildren();
  if(member){
    el('anchor-radar-legend-text').textContent=radarLegend(member);
    el('anchor-radar-source').textContent=member.archive.statement;
    el('anchor-radar-archive-text').textContent=radarArchiveText(member,config.radar_sources.volumes.map(volume=>volume.name));
    for(const point of track.radar){
      const item=make('li'),words=radarWords(point);
      item.dataset.volume=point.volume;item.dataset.inClock=String(point.in_clock);
      const head=make('p','','anchor-radar-head');head.append(make('strong',words.time));
      item.append(head,make('p',`Clock label ${localStamp(point.utc)}.`,'anchor-radar-clock'),...radarLines(point).map(line=>make('p',line,'replay-help anchor-radar-line')));
      if(point.in_clock){
        const button=make('button',`Go to ${words.time}`);button.type='button';
        button.addEventListener('click',()=>seek(point.seconds));item.append(button);
      }
      radarList.append(item);
    }
  }
  el('anchor-notes-section').hidden=!noteItems.size&&!member;

  const requestDraw=()=>{if(drawPending===null)drawPending=requestAnimationFrame(()=>{drawPending=null;draw();});};
  const view=()=>({azimuth:Number(el('anchor-azimuth').value),elevation:Number(el('anchor-elevation').value),focus:[0,0,0]});
  function resetView(){
    const rect=canvas.getBoundingClientRect();
    el('anchor-azimuth').value=0;el('anchor-elevation').value=48;el('anchor-follow').checked=false;
    const distance=fitDistance(stageOutline,view(),Math.max(1,rect.width),Math.max(1,rect.height));
    const slider=el('anchor-distance');
    slider.min=String(distance/40);slider.max=String(distance*1.5);slider.step='any';slider.value=String(distance);
    fitted=true;fittedSize=`${Math.round(rect.width)}x${Math.round(rect.height)}`;
    requestDraw();
  }
  const moved=()=>{fitted=false;requestDraw();};
  function resized(){
    const rect=canvas.getBoundingClientRect();
    if(fitted&&rect.width>0&&fittedSize!==`${Math.round(rect.width)}x${Math.round(rect.height)}`)resetView();else requestDraw();
  }
  function readCamera(center){
    const camera={...view(),distance:Number(el('anchor-distance').value),focus:el('anchor-follow').checked?center:[0,0,0]};
    setText(el('anchor-azimuth-value'),`${Math.round(camera.azimuth)}°`);
    setText(el('anchor-elevation-value'),`${Math.round(camera.elevation)}°`);
    setText(el('anchor-distance-value'),`${camera.distance.toFixed(1)} km`);
    return camera;
  }
  function draw(){
    const rect=canvas.getBoundingClientRect(),ratio=Math.min(devicePixelRatio||1,2);
    if(!(rect.width>0&&rect.height>0))return;
    canvas.width=Math.max(1,Math.round(rect.width*ratio));canvas.height=Math.max(1,Math.round(rect.height*ratio));
    context.setTransform(ratio,0,0,ratio,0,0);
    const style=getComputedStyle(document.documentElement),text=style.getPropertyValue('--text').trim(),muted=style.getPropertyValue('--muted').trim(),ground=style.getPropertyValue('--bg');
    const radarColor=style.getPropertyValue('--control-line').trim()||muted;
    context.fillStyle=ground;context.fillRect(0,0,rect.width,rect.height);
    const center=localPoint(marker.coordinates,origin),camera=readCamera(center),project=point=>sceneProject(point,camera,rect.width,rect.height);
    function line(points,color,width,{close=false,alpha=1,dash=[]}={}){
      context.beginPath();let started=false;
      for(const point of points){
        const p=project(point);
        if(!p){started=false;continue;}
        if(started)context.lineTo(p.x,p.y);else{context.moveTo(p.x,p.y);started=true;}
      }
      if(close)context.closePath();
      context.setLineDash(dash);context.globalAlpha=alpha;context.strokeStyle=color;context.lineWidth=width;context.stroke();
      context.setLineDash([]);context.globalAlpha=1;
    }
    for(let x=-gridReach[0];x<=gridReach[0]+step/2;x+=step)line([[x,-gridReach[1],0],[x,gridReach[1],0]],muted,1,{alpha:.17});
    for(let y=-gridReach[1];y<=gridReach[1]+step/2;y+=step)line([[-gridReach[0],y,0],[gridReach[0],y,0]],muted,1,{alpha:.17});
    line(stageOutline,muted,1.4,{close:true,alpha:.85});
    line(stageMidline,text,1.2,{alpha:.75});
    for(const stretch of stageStretches)line(stretch.points,text,4,{dash:[8,5],alpha:.9});
    // A pin is an open circle. The pins on either side of the marker are filled.
    const beside=new Set(marker.row!==null?[marker.row]:[marker.from,marker.to]);
    const family=getComputedStyle(canvas).fontFamily,font='12px '+family;
    context.font=font;
    const marks=[];
    for(const pin of stagePins){
      const p=project(pin.point);
      if(!p||p.x<0||p.x>rect.width||p.y<0||p.y>rect.height)continue;
      context.beginPath();context.arc(p.x,p.y,4,0,Math.PI*2);
      context.fillStyle=beside.has(pin.row)?text:ground;context.fill();
      context.strokeStyle=text;context.lineWidth=1.5;context.stroke();
      marks.push({id:pin.row,x:p.x,y:p.y,width:context.measureText(sceneLabel(track.rows.get(pin.row))).width});
    }
    // A stretch is labeled at the middle of its drawn length.
    const spans=[];
    for(const stretch of stageStretches){
      const p=project(stretch.points[Math.floor(stretch.points.length/2)]);
      if(p&&p.x>=0&&p.x<=rect.width&&p.y>=0&&p.y<=rect.height)spans.push({id:stretch.row,x:p.x,y:p.y,width:context.measureText(sceneLabel(track.rows.get(stretch.row))).width});
    }
    // A wide scene writes the printed time and the label of each row beside
    // its mark where there is room, the pins beside the marker first. A narrow
    // scene leaves every label to the list under it.
    const caption=`Grid spacing: ${step} km · flat reference plane`;
    context.font='11px '+family;
    const captionBox={left:12,top:8,right:20+context.measureText(caption).width,bottom:28};
    context.font=font;
    const labels=rect.width>=600?labelPlaces([...marks.filter(mark=>beside.has(mark.id)),...marks.filter(mark=>!beside.has(mark.id)),...spans],rect.width,rect.height,14,8,[captionBox]):[];
    for(const label of labels){
      context.globalAlpha=.82;context.fillStyle=ground;context.fillRect(label.left-3,label.top-1,label.right-label.left+6,label.bottom-label.top+2);
      context.globalAlpha=1;context.fillStyle=text;context.fillText(sceneLabel(track.rows.get(label.id)),label.left,label.bottom-3);
    }
    // A radar point is an open gray diamond on the flat plane. Each stands alone
    // from the second of its sweep on. No path joins two of them, and every
    // one is drawn alike, so none reads as the current one. It is drawn over
    // the labels of the rows, and a pin under it stays in sight.
    const radarMarks=[];
    for(const point of radarPointsAt(track,clock.seconds)){
      const p=project(stageRadar.find(item=>item.point===point).stage);
      if(!p||p.x<0||p.x>rect.width||p.y<0||p.y>rect.height)continue;
      context.beginPath();context.moveTo(p.x,p.y-7);context.lineTo(p.x+7,p.y);context.lineTo(p.x,p.y+7);context.lineTo(p.x-7,p.y);context.closePath();
      context.strokeStyle=radarColor;context.lineWidth=2;context.stroke();
      radarMarks.push({id:point.volume,x:p.x,y:p.y,width:context.measureText(radarLabel(point)).width});
    }
    // A wide scene writes the three numbers of a radar point beside it where
    // the labels of the rows, the pins and the other points leave room.
    const around=(mark,reach)=>({left:mark.x-reach,top:mark.y-reach,right:mark.x+reach,bottom:mark.y+reach});
    const radarLabels=rect.width>=600?labelPlaces(radarMarks,rect.width,rect.height,14,13,[captionBox,...labels,...marks.map(mark=>around(mark,5)),...radarMarks.map(mark=>around(mark,7))]):[];
    const radarText=new Map(radarPointsAt(track,clock.seconds).map(point=>[point.volume,radarLabel(point)]));
    for(const label of radarLabels){
      context.globalAlpha=.82;context.fillStyle=ground;context.fillRect(label.left-3,label.top-1,label.right-label.left+6,label.bottom-label.top+2);
      context.globalAlpha=1;context.fillStyle=muted;context.fillText(radarText.get(label.id),label.left,label.bottom-3);
    }
    const spot=project(center);
    if(spot){
      context.strokeStyle=text;context.lineWidth=2;context.beginPath();context.arc(spot.x,spot.y,8,0,Math.PI*2);context.stroke();
      context.fillStyle=text;context.beginPath();context.arc(spot.x,spot.y,2,0,Math.PI*2);context.fill();
    }
    const north=project([0,gridReach[1],0]);
    if(north){context.fillStyle=muted;context.fillText('N',north.x,north.y-4);}
    context.fillStyle=muted;context.font='11px '+family;
    context.fillText(caption,16,22);
    const record={pinsInView:String(marks.length),pinLabels:String(labels.length),stretches:String(stageStretches.length),
      radarInView:radarMarks.map(mark=>mark.id).join(' '),radarLabels:radarLabels.map(label=>label.id).join(' '),
      outlineInView:String(allInView(stageOutline,camera,rect.width,rect.height)),
      markerInView:String(Boolean(spot)&&spot.x>=0&&spot.x<=rect.width&&spot.y>=0&&spot.y<=rect.height)};
    for(const [key,value] of Object.entries(record))if(canvas.dataset[key]!==value)canvas.dataset[key]=value;
  }
  function refresh(){
    marker=markerAt(track,clock.seconds);
    const second=Math.floor(clock.seconds);
    const slider=el('anchor-time');
    slider.value=String(Math.round(clock.seconds));
    const record={basis:marker.basis,row:marker.row??'',from:marker.from,to:marker.to,alongM:marker.along_m.toFixed(3),
      marker:marker.coordinates.map(value=>value.toFixed(7)).join(','),second:String(second)};
    for(const [key,value] of Object.entries(record))if(canvas.dataset[key]!==value)canvas.dataset[key]=value;
    requestDraw();
    if(second===shownSecond)return;
    shownSecond=second;
    // The display clock and the UTC clock the sources print their times in.
    const stamp=`${localStamp(marker.utc)} · ${marker.utc.slice(11,19)} UTC`;
    const status=statusText(track,marker);
    setText(el('anchor-clock'),stamp);slider.setAttribute('aria-valuetext',`${stamp}. ${status}`);
    setText(el('anchor-status'),status);
    const shown=new Set(shownNotes(data.clock_notes.notes,track,marker,clock.seconds));
    for(const [id,article] of noteItems)if(article.hidden===shown.has(id))article.hidden=!shown.has(id);
    for(const [id,item] of rowItems){
      const current=String(id===marker.row||marker.stretches.includes(id));
      if(item.getAttribute('aria-current')!==current)item.setAttribute('aria-current',current);
    }
    if(story){
      const chapter=chapterAt(track.chapters,clock.seconds);
      setText(el('anchor-chapter-now'),chapterShownText(chapter));
      for(const [candidate,item] of chapterItems){
        const current=String(candidate===chapter);
        if(item.getAttribute('aria-current')!==current)item.setAttribute('aria-current',current);
      }
      for(const [id,direction] of [['anchor-chapter-previous',-1],['anchor-chapter-next',1]])el(id).disabled=!adjacentChapter(track.chapters,clock.seconds,direction);
    }
    if(member)setText(el('anchor-radar-shown'),radarShownText(track,radarPointsAt(track,second).length));
    el('anchor-link').href=momentURL(second).href;
  }
  function momentURL(seconds){
    const url=new URL(location.href);
    url.searchParams.set('event',event.id);url.searchParams.set('t',String(seconds));
    return url;
  }
  function syncLocation(mode='replace'){
    const url=momentURL(Math.floor(clock.seconds));
    if(url.href!==location.href)history[mode==='push'?'pushState':'replaceState'](null,'',url);
  }
  function pause(){
    clock.pause(performance.now());
    if(frame!==null)cancelAnimationFrame(frame);
    frame=null;el('anchor-play').textContent='Play timeline';
  }
  function seek(seconds,mode='push'){pause();clock.seek(seconds);shownSecond=null;refresh();if(mode)syncLocation(mode);}
  function animate(){
    frame=null;clock.tick(performance.now());refresh();
    if(clock.playing)frame=requestAnimationFrame(animate);else{pause();syncLocation();}
  }
  el('anchor-play').addEventListener('click',()=>{
    if(clock.playing){pause();refresh();syncLocation();return;}
    clock.play(performance.now());el('anchor-play').textContent='Pause timeline';frame=requestAnimationFrame(animate);
  });
  el('anchor-time').addEventListener('input',()=>seek(Number(el('anchor-time').value),'replace'));
  el('anchor-rate').addEventListener('change',()=>{clock.setRate(Number(el('anchor-rate').value),performance.now());refresh();});
  el('anchor-reset').addEventListener('click',resetView);
  for(const key of ['azimuth','elevation','distance','follow'])el(`anchor-${key}`).addEventListener('input',moved);
  function orbit(dx,dy){
    const angle=Number(el('anchor-azimuth').value)+dx;
    el('anchor-azimuth').value=((angle+180)%360+360)%360-180;
    el('anchor-elevation').value=Math.min(80,Math.max(10,Number(el('anchor-elevation').value)+dy));
    moved();
  }
  function zoom(factor){
    const slider=el('anchor-distance');
    slider.value=String(Math.min(Number(slider.max),Math.max(Number(slider.min),Number(slider.value)*factor)));
    moved();
  }
  let drag=null;
  canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);});
  canvas.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;orbit((e.clientX-drag.x)*.4,(e.clientY-drag.y)*.3);drag.x=e.clientX;drag.y=e.clientY;});
  for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,()=>{drag=null;});
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(Math.max(-200,Math.min(200,e.deltaY))*.002));},{passive:false});
  canvas.addEventListener('keydown',e=>{
    // A key held with a modifier belongs to the browser, such as its own zoom.
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    const keys={ArrowLeft:[-5,0],ArrowRight:[5,0],ArrowUp:[0,5],ArrowDown:[0,-5]};
    if(keys[e.key]){e.preventDefault();orbit(...keys[e.key]);}
    else if(['+','=','-','Home'].includes(e.key)){e.preventDefault();if(e.key==='Home')resetView();else zoom(e.key==='-'?1.15:1/1.15);}
  });
  new ResizeObserver(resized).observe(canvas);
  document.fonts.ready.then(requestDraw);
  new MutationObserver(requestDraw).observe(document.documentElement,{attributes:true,attributeFilter:['data-appearance']});
  matchMedia('(prefers-color-scheme: light)').addEventListener('change',requestDraw);
  document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();refresh();syncLocation();}else requestDraw();});
  matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',change=>{if(change.matches){pause();refresh();syncLocation();}});
  window.addEventListener('popstate',()=>seek(initialSeconds(location.search,clock.duration),null));

  el('anchor-replay').hidden=false;
  const slider=el('anchor-time');slider.max=String(clock.duration);slider.disabled=false;el('anchor-play').disabled=false;
  // A browser may restore the speed a visitor chose before a reload, so the control is set to the rate the clock starts with.
  el('anchor-rate').value=String(clock.rate);
  clock.seek(initialSeconds(location.search,clock.duration));
  resetView();refresh();
}
