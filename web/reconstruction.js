import {mountChronology} from './chronology-view.mjs';
import {PlaybackClock, preparePositions, positionAt} from './playback-model.mjs';
import {frameAt} from './timeline-media-model.mjs';
import {loadEventPackage,displayClock} from './event-package-model.mjs';
import {mountSurveyReplay} from './survey-anchors-view.mjs';
import {localPoint, sceneProject, replaySeconds, replayURL, replayFunnel, observerGlyph, centerLabelX, sceneMarks, markAt, markStack, markLabelPlace, FATALITY_MARK_HALF} from './reconstruction-model.mjs';
import {fatalityLabel} from './impact-model.mjs';
import {reportedWidthAt, groundCircle, reportedWidthTag, reportedWidthCaption} from './reported-widths-model.mjs';
import {estimateSurface, estimateDetail, ringInk, estimateRings, funnelEstimateTag, funnelEstimateCaption, ESTIMATE_BASIS} from './funnel-estimate-model.mjs';
import {mountFootage} from './footage-view.mjs';
import {mountReplayCamera} from './replay-camera-view.mjs';
import {anchorAt,sourceLink} from './footage-model.mjs';
import {appearanceAt,photoDisplayForm} from './appearance-timeline-model.mjs';
import {createFormRenderer} from './form-renderer.mjs';
import {issuedAt} from './documentary-model.mjs';
import {replayChapters,chapterAt,adjacentChapter} from './replay-context-model.mjs';
import {mountSurvey} from './survey-view.mjs';
import {mountPhotoViewer,documentaryPhoto} from './photo-view.mjs';
import {mountReplayScaleImpact} from './replay-scale-impact-view.mjs';
import {mountDocumentaryAppearance} from './documentary-appearance.mjs';
import {mountReplayDocumentaryImage} from './replay-documentary-image.mjs';
import {mountGroundView,mountGroundStudyReturn} from './ground-view.mjs';
import {GROUND_MARKS} from './ground-view-model.mjs';

const el=id=>document.getElementById(id), canvas=el('replay-scene'), context=canvas.getContext('2d');
const funnelLabel=el('replay-funnel-label');
let funnelLabelSize=null,funnelLabelBox=null;
// The label is page text beside the drawn funnel, so it can be read and
// enlarged like any other text. It shows while any of the funnel body is in
// the scene and stays inside the scene at every width. The recorded base is
// empty only when no funnel is drawn. A reported width circle around the same
// point is left uncovered, so the label starts below it, or above it.
function placeFunnelLabel(base,body,rect,clear=null){
  const recorded=base?`${base.x.toFixed(2)},${base.y.toFixed(2)}`:'';
  if(canvas.dataset.funnelBase!==recorded)canvas.dataset.funnelBase=recorded;
  const shown=Boolean(body)&&body.right>=0&&body.left<=rect.width&&body.bottom>=0&&body.top<=rect.height;
  if(funnelLabel.hidden===shown){funnelLabel.hidden=!shown;funnelLabelSize=null;}
  funnelLabelBox=null;
  if(!shown)return;
  funnelLabelSize??={width:funnelLabel.offsetWidth,height:funnelLabel.offsetHeight};
  const {width,height}=funnelLabelSize;
  // Anchor on the base, or on the nearest point of the scene when the base has left it.
  const anchor=base??{x:(body.left+body.right)/2,y:body.bottom};
  const anchorX=Math.max(0,Math.min(rect.width,anchor.x)),anchorY=Math.max(0,Math.min(rect.height,anchor.y));
  const x=Math.max(8,Math.min(rect.width-width-8,anchorX+12));
  const below=Math.max(anchorY+10,clear?clear.bottom+6:0),above=Math.min(anchorY-14,clear?clear.top-6:Infinity)-height;
  const y=below+height+8<=rect.height?below:Math.max(8,above);
  const transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
  if(funnelLabel.style.transform!==transform)funnelLabel.style.transform=transform;
  funnelLabelBox={left:x,top:y,right:x+width,bottom:y+height};
}
const setText=(node,value)=>{if(node.textContent!==value)node.textContent=value;};
const widthLabel=el('replay-width-label'),widthStatus=el('replay-width-status');
let widthTagSize=null;
// A reported width has a short tag inside the scene and its full text in a
// caption under the scene, so the scene stays readable on a small screen.
// Both are page text. The tag shows while part of the circle is in the scene.
// The caption shows whenever a width applies to the clock and the timeline is
// paused or running in real time, and says so when the circle is outside the view.
function showReportedWidth(tag,caption){
  if(widthLabel.hidden===Boolean(tag))widthLabel.hidden=!tag;
  setText(widthLabel,tag);
  if(widthStatus.hidden===Boolean(caption))widthStatus.hidden=!caption;
  setText(widthStatus,caption);
}
const estimateLabel=el('replay-estimate-label'),estimateStatus=el('replay-estimate-status');
let estimateTagSize=null;
// The estimated surface has its own tag and caption, shown by the same rules.
// Both say that it is an estimate and name its source and its assumption.
function showEstimate(tag,caption){
  if(estimateLabel.hidden===Boolean(tag))estimateLabel.hidden=!tag;
  setText(estimateLabel,tag);
  if(estimateStatus.hidden===Boolean(caption))estimateStatus.hidden=!caption;
  setText(estimateStatus,caption);
}
const reduceMotion=matchMedia('(prefers-reduced-motion: reduce)');
const groundStudyReturn=mountGroundStudyReturn();
let drawPending=null, frame=null, clock=null, redraw=()=>{}, refresh=()=>{}, syncLocation=()=>{};
const failedRadar=new Set();
const requestDraw=()=>{if(drawPending===null) drawPending=requestAnimationFrame(()=>{drawPending=null;redraw();});};
// Measure the label again whenever its own box changes, for example when text is enlarged.
new ResizeObserver(()=>{funnelLabelSize=null;requestDraw();}).observe(funnelLabel);
new ResizeObserver(()=>{widthTagSize=null;requestDraw();}).observe(widthLabel);
new ResizeObserver(()=>{estimateTagSize=null;requestDraw();}).observe(estimateLabel);
function pause(){clock?.pause(performance.now());if(frame!==null) cancelAnimationFrame(frame);frame=null;el('replay-play').textContent='Play timeline';}
function resetView(){const distance=Math.min(60,Math.max(24,43.2*canvas.clientHeight/canvas.clientWidth));for(const [key,value] of Object.entries({azimuth:0,elevation:48,distance}))el(`replay-${key}`).value=value;el('replay-follow').checked=false;requestDraw();}

async function start(){
  const {index,event,config,data,chronology,radarContext,readingContext}=await loadEventPackage(new URLSearchParams(location.search).get('event'));
  const picker=el('replay-event');picker.replaceChildren();
  for(const row of index.events){const option=document.createElement('option');option.value=row.id;option.textContent=`${row.title}${row.replay?' · Geographic replay':row.chronology?' · Source chronology':' · No replay yet'}`;picker.append(option);}
  const reportedPanel=el('replay-reported-appearance');
  if(event.id==='el-reno-2013'&&data?.documentary?.reported_appearance){
    reportedPanel.hidden=false;
    let reportedStudy=null;
    const toggleStudy=()=>{
      if(reportedPanel.open){
        if(reportedStudy)reportedStudy.resume();
        else reportedStudy=mountDocumentaryAppearance();
      }else reportedStudy?.suspend();
    };
    reportedPanel.addEventListener('toggle',toggleStudy);
    el('replay-appearance-early').addEventListener('click',()=>{reportedPanel.open=true;});
    if(location.hash==='#replay-reported-appearance'){reportedPanel.open=true;toggleStudy();}
  }
  picker.value=event.id;picker.disabled=false;
  picker.addEventListener('change',()=>{location.href=`reconstruction.html?event=${encodeURIComponent(picker.value)}`;});
  document.title=`${event.title} in space and time | Tornado Atlas`;
  el('replay-title').textContent=`${event.title}, in space and time.`;
  el('replay-event-name').textContent=event.title;
  for(const link of document.querySelectorAll('[data-event-documentary]'))link.href=event.documentary+(link.dataset.eventDocumentary||'');
  el('replay-documentary').textContent=`Read the ${event.title} documentary`;
  if(chronology){
    document.title=`${event.title} source chronology | Tornado Atlas`;
    el('replay-title').textContent=`${event.title}: the documented sequence`;
    el('replay-eyebrow').textContent='SOURCE CHRONOLOGY / NO GEOGRAPHIC REPLAY';
    el('replay-introduction').textContent='Move through reviewed warning and event records. Read what each clock label establishes and open its original source page.';
    mountChronology(el('replay-chronology'),chronology,event,{radarContext,readingContext,openPhoto:mountPhotoViewer()});
    if(!config)return;
  }
  if(!config){
    document.title=`${event.title} without a replay | Tornado Atlas`;
    el('replay-title').textContent=`${event.title}: no replay yet`;
    el('replay-eyebrow').textContent='DOCUMENTARY AVAILABLE / NO REPLAY YET';
    el('replay-introduction').textContent='The documentary is available. A reviewed geographic replay package has not been published for this event.';
    el('replay-readiness').hidden=false;
    return;
  }
  // A version 3 or version 4 package moves its marker along a computed midline between
  // estimated pins. The scene below draws published minute positions only, so such a package
  // opens in a scene of its own and nothing below this line runs for it. That scene draws
  // no radar point of a version 4 package yet.
  if(config.schema_version===3||config.schema_version===4){mountSurveyReplay({event,config,data});return;}
  if(!context) throw new Error('The scene cannot start in this browser. The source map and historical account remain available.');
  // The page itself holds words that fit any event, because they stay when a package or its scene
  // cannot open. The words for published minute positions replace them only here.
  el('replay-eyebrow').textContent='A DOCUMENTED PATH IN THREE DIMENSIONS';
  el('replay-introduction').textContent='Follow the published center positions across the landscape. Turn the scene, move through the historical clock and compare the available radar. This is the spatial foundation of a reconstruction.';
  el('replay-footer-note').textContent='Geographic evidence and reconstruction readiness. No wind or damage prediction.';
  const localStamp=displayClock(config.clock.time_zone),features=data.geometry.features;
  let sharedPhotoViewer=null;
  const openReplayPhoto=photo=>(sharedPhotoViewer??=mountPhotoViewer())(photo);
  mountReplayScaleImpact(data,openReplayPhoto,seek);
  el('replay-content').hidden=false;
  canvas.setAttribute('aria-label',`Three dimensional view of the documented ${event.title} path. Drag or use arrow keys to turn the scene. The following controls provide the same options.`);
  const positions=preparePositions(features.filter(f=>f.geometry.type==='Point'));
  const path=features.find(f=>f.geometry.type==='LineString').geometry.coordinates;
  const boundary=features.find(f=>f.geometry.type==='Polygon').geometry.coordinates[0];
  const bounds=[0,1].map(axis=>[Math.min(...path.map(p=>p[axis])),Math.max(...path.map(p=>p[axis]))]);
  const origin=bounds.map(([lo,hi])=>(lo+hi)/2), stagePath=path.map(p=>localPoint(p,origin)), stageBoundary=boundary.map(p=>localPoint(p,origin));
  clock=new PlaybackClock((positions.at(-1).stamp-positions[0].stamp)/1000);
  const start=positions[0].stamp,anchors=data.footage.anchors;
  const photoView=(href=location.href)=>new URL(href).searchParams.get('appearance_view')==='photo';
  const simulationView=(href=location.href)=>event.id==='el-reno-2013'&&['simulation','formation'].includes(new URL(href).searchParams.get('appearance_view'));
  const cameraMode=value=>['ground','simulation','formation'].includes(value);
  const appearanceStyle=(href=location.href)=>{const values=new URL(href).searchParams.getAll('appearance_style');return values.length===0?'legacy':values.length===1&&['world-v1','reference-v1','storm-v1','storm-v2','storm-v3'].includes(values[0])?values[0]:'unavailable';};
  const groundView=(href=location.href)=>event.id==='el-reno-2013'&&cameraMode(new URL(href).searchParams.get('appearance_view'));
  const separateAppearance=href=>photoView(href)||groundView(href);
  function selectedSeconds(search){
    const params=new URLSearchParams(search);
    if(params.get('appearance_view')==='photo'||cameraMode(params.get('appearance_view')))params.delete('footage');
    return replaySeconds(params.toString(),clock.duration,anchors,start);
  }
  function momentURL(href,seconds){
    const original=new URL(href);
    if(!separateAppearance(original.href))return replayURL(original.href,event.id,seconds,anchors,start);
    original.searchParams.delete('footage');
    const url=replayURL(original.href,event.id,seconds,anchors,start);
    url.searchParams.delete('footage');
    url.hash=original.hash;
    return url;
  }
  clock.seek(selectedSeconds(location.search));
  if(groundView()){clock.setRate(1,performance.now());el('replay-rate').value='1';}
  syncLocation=(mode='replace',fragment=null)=>{
    const url=momentURL(location.href,clock.seconds);
    if(fragment)url.hash=fragment;
    if(url.href!==location.href){
      history[mode==='push'?'pushState':'replaceState'](null,'',url);
      window.dispatchEvent(new Event('atlas:replay-url-change'));
    }
  };
  if(separateAppearance())syncLocation();
  function seek(seconds,{mode='push',fragment=null}={}){
    pause();clock.seek(seconds);refresh();if(mode)syncLocation(mode,fragment);
  }
  function restore(){lastText=null;restoreAppearanceMode();seek(selectedSeconds(location.search),{mode:null});syncLocation();}
  el('replay-time').max=clock.duration;el('replay-time').disabled=false;el('replay-play').disabled=false;
  let current=positionAt(positions,clock.seconds), observer=null, lastText=null, radarFile=null, selectedSurvey=null, reportedNow=null;
  const footageCreators=[...new Set(data.footage.sources.map(source=>source.creator))].join(' and ');
  const updateObserver=mountReplayCamera(data.cameras,positions[0].stamp,positions.at(-1).stamp,seek,localStamp,footageCreators);
  if(data.cameras&&!data.footage.sources.length)el('replay-camera-separation').textContent='This recorded observer track is separate from any photographic declarations. A matching clock does not connect their sources. No video source is declared in this package.';
  el('replay-camera-enabled').addEventListener('change',()=>{observer=updateObserver(current.utc);requestDraw();});
  el('replay-source-note').textContent=`The source supplies ${positions.length} minute positions and the center path. The moving marker uses linear interpolation between those positions. ${config.clock.basis}`;
  el('replay-geography-source').href=config.geography_source.url;
  const updateFootage=mountFootage({...data.footage,introduction:'Choose a checked clock reading from the original footage. Each button pauses the spatial scene and radar viewer at that historical time and selects the corresponding video position. The original footage stays separate from the illustrative funnel.'},start,seconds=>seek(seconds,{mode:'replace'}),pause,{headingLevel:2,formatTime:localStamp,clockLabel:`Historical clock (${config.clock.time_zone})`,restoreInitialMoment:false,onMomentSelect:anchor=>seek((Date.parse(anchor.utc)-start)/1000,{fragment:'registered-footage'})});
  el('footage-source')?.addEventListener('change',()=>{
    if(groundView()){
      if(clock.playing)clock.tick(performance.now());pause();
      const url=momentURL(location.href,clock.seconds);url.searchParams.delete('appearance_view');url.searchParams.delete('ground_view');
      history.replaceState(null,'',url);mode.value='source';
      window.dispatchEvent(new Event('atlas:replay-url-change'));
    }
    lastText=null;refresh();syncLocation();
  });
  const chapters=replayChapters(data.history?.event===event.id?data.history:null,positions,start);
  const warnings=data.documentary?.event===event.id&&Array.isArray(data.documentary.warnings)?data.documentary.warnings:[];
  const mappedChapters=chapters.filter(chapter=>chapter.mapSeconds!==null);
  const contextReady=Boolean(mappedChapters.length);
  let shownChapter=undefined,shownWarning=undefined;
  if(contextReady){
    el('replay-context').hidden=false;
    const list=el('replay-chapter-list');
    for(const chapter of chapters){
      const button=document.createElement('button'),time=document.createElement('span'),title=document.createElement('strong');
      button.type='button';time.textContent=`Source: ${chapter.time} · Map: ${chapter.mapTime??'unavailable'}`;
      title.textContent=chapter.title;button.append(time,title);
      button.disabled=chapter.mapSeconds===null;
      if(!button.disabled)button.addEventListener('click',()=>seek(chapter.mapSeconds));
      list.append(button);chapter.button=button;
    }
    el('replay-chapter-previous').addEventListener('click',()=>{
      const previous=adjacentChapter(mappedChapters,clock.seconds,-1);
      if(previous)seek(previous.mapSeconds);
    });
    el('replay-chapter-next').addEventListener('click',()=>{
      const next=adjacentChapter(mappedChapters,clock.seconds,1);
      if(next)seek(next.mapSeconds);
    });
  }
  function updateContext(){
    if(!contextReady)return;
    const chapter=chapterAt(mappedChapters,clock.seconds);
    if(chapter!==shownChapter){
      shownChapter=chapter;
      setText(el('replay-chapter-title'),chapter?`${chapter.time} · ${chapter.title}`:'No chapter assigned at this map time.');
      setText(el('replay-chapter-account'),chapter?.text??'');
      el('replay-chapter-source').hidden=!chapter;
      if(chapter)el('replay-chapter-source').href=chapter.source;
      for(const item of chapters)item.button.setAttribute('aria-current',item===chapter?'step':'false');
    }
    const warning=issuedAt(warnings,current.utc).at(-1)??null;
    if(warning!==shownWarning){
      shownWarning=warning;
      setText(el('replay-warning-issued'),warning?`Issued ${localStamp(warning.issued)}. This is the bulletin issue time.`:'');
      setText(el('replay-warning-title'),warning?.title??'No reviewed bulletin issued by this time.');
      setText(el('replay-warning-summary'),warning?.summary??'');
      el('replay-warning-source').hidden=!warning;
      if(warning)el('replay-warning-source').href=warning.source;
    }
    el('replay-chapter-previous').disabled=!adjacentChapter(mappedChapters,clock.seconds,-1);
    el('replay-chapter-next').disabled=!adjacentChapter(mappedChapters,clock.seconds,1);
  }
  const appearanceTimeline=data.appearance_timeline??null;
  const reportedWidths=data.reported_widths??null;
  // An estimated funnel surface, for the clocks that have a reported width
  // and for no other clock. Its control shows only where a package has one.
  const funnelEstimate=reportedWidths?data.funnel_estimate??null:null;
  el('replay-estimate-control').hidden=el('replay-estimate-help').hidden=!funnelEstimate;
  const estimateShown=()=>Boolean(funnelEstimate&&reportedNow&&el('replay-estimate').checked&&!separateAppearance());
  el('replay-estimate').addEventListener('input',()=>{lastText=null;refresh();});
  // Survey records and fatality records are marked in the scene only where
  // the inspector below can open them.
  const inspectable=event.id==='el-reno-2013'&&Boolean(data.survey&&data.survey_media);
  const surveyPoints=inspectable?data.survey.points:[];
  // A record without a whole count of deaths is left to the inspector, which reports it.
  const fatalityPlaces=inspectable?(data.history?.remembrance?.places??[]).filter(place=>place.category==='fatalities'&&Number.isSafeInteger(place.deaths)&&place.deaths>=1):[];
  // A fatality record is never a mark alone. Its written label is page text
  // beside its diamond, in the words of the record.
  const fatalitySizes=new Map(),fatalityLabels=new Map(fatalityPlaces.map(place=>{
    const label=document.createElement('p');label.className='replay-fatality-label';label.hidden=true;
    label.dataset.fatality=place.id;
    label.textContent=`\u25c6 ${place.map_label??place.title}: ${fatalityLabel(place)}. ${place.label}.`;
    el('replay-fatality-labels').append(label);
    new ResizeObserver(()=>{fatalitySizes.delete(place.id);requestDraw();}).observe(label);
    return [place.id,label];
  }));
  const marksCount=el('replay-marks-count'),markStatus=el('replay-mark-status'),fatalityStatus=el('replay-fatality-status');
  const markKey=mark=>mark.kind+':'+mark.id,labelBoxes=new Map(),labelOffsets=new Map();
  let marks=[],markCursor=null,selectedFatality=null,openMark=()=>{};
  // Marks are drawn and selectable in the path view. Photograph and study
  // modes keep only the center marker and whatever the inspector has selected.
  let marksActive=false,markSelectable=true,ringLeft=false,marksCovered=0,lastView='';
  // The ring's text is a live region, so it stays in the page and is empty
  // while there is nothing to say.
  if(inspectable)markStatus.hidden=false;
  // Each label goes beside its diamond, inside the scene and off the other
  // labels of the scene, and off the reported width circle where it can. Of
  // the places left it takes the one that covers the fewest marks, and the
  // caption says how many it covers. While the view is changing the label
  // keeps its place beside its mark as long as that place is free, and the
  // frame after the view comes to rest chooses again.
  function placeFatalityLabels(rect,taken,soft,moving){
    labelBoxes.clear();marksCovered=0;
    for(const [id,label] of fatalityLabels){
      const mark=marks.find(item=>item.kind==='fatality'&&item.id===id);
      if(label.hidden===Boolean(mark)){label.hidden=!mark;fatalitySizes.delete(id);}
      if(!mark){labelOffsets.delete(id);continue;}
      if(!fatalitySizes.has(id))fatalitySizes.set(id,{width:label.offsetWidth,height:label.offsetHeight});
      const size=fatalitySizes.get(id);
      if(!(size.width>0&&size.height>0))continue;
      const place=markLabelPlace(mark,size,rect,taken,soft,marks,8,moving?labelOffsets.get(id)??null:null);
      labelOffsets.set(id,{dx:place.x-mark.x,dy:place.y-mark.y});
      const transform=`translate(${place.x.toFixed(1)}px,${place.y.toFixed(1)}px)`;
      if(label.style.transform!==transform)label.style.transform=transform;
      labelBoxes.set(id,{left:place.x,top:place.y,right:place.x+size.width,bottom:place.y+size.height});
      marksCovered+=place.covers;
    }
    if(canvas.dataset.marksCovered!==String(marksCovered))canvas.dataset.marksCovered=String(marksCovered);
    if(moving&&labelBoxes.size)requestDraw();
  }
  function describeMarks(cursor){
    if(!inspectable)return;
    if(marksCount.hidden===marksActive)marksCount.hidden=!marksActive;
    // The scene is described by this caption, so it is emptied as well as hidden.
    if(!marksActive){setText(marksCount,'');setText(markStatus,'');return;}
    const survey=marks.filter(mark=>mark.kind==='survey').length,fatal=marks.length-survey;
    const counted=[survey?`${survey} NWS survey ${survey===1?'record':'records'}`:'',fatal?`${fatal} fatality ${fatal===1?'record':'records'}`:''].filter(Boolean).join(' and ');
    const covered=marksCovered?` The fatality label covers ${marksCovered} of them here. Turning or zooming the scene uncovers them.`:'';
    const how=markSelectable?' Press one to select its record in the inspector below, and press again to step through records that share a place. From the keyboard, period and comma step through the marks and Enter selects the ringed one.':
      ' The survey inspector could not start, so a mark cannot be selected here.';
    setText(marksCount,marks.length?`${counted} ${marks.length===1?'is':'are'} marked in this view. A mark is a recorded location. It shows no rating and no time.${covered}${how}`:
      'No survey record is in this view. Whole path restores the overview.');
    // The text names the ringed record and nothing that changes while the
    // timeline plays, so it is announced once for each step.
    let words=ringLeft?'The ringed mark has left this view.':'';
    if(cursor?.kind==='survey'){
      const point=surveyPoints.find(item=>item.id===cursor.id);
      words=`Ring: NWS survey record ${point.id}, ${point.rating}, ${point.indicator}. Enter selects it.`;
    }else if(cursor){
      const place=fatalityPlaces.find(item=>item.id===cursor.id);
      words=`Ring: ${place.title}, ${fatalityLabel(place)}. ${place.label}. Enter selects its record.`;
    }
    setText(markStatus,words);
  }
  // The words are the record's own. They say so when its diamond is not in the scene.
  function describeFatality(){
    if(fatalityStatus.hidden===Boolean(selectedFatality))fatalityStatus.hidden=!selectedFatality;
    if(!selectedFatality){setText(fatalityStatus,'');return;}
    const place=selectedFatality,shown=marks.some(mark=>mark.kind==='fatality'&&mark.id===place.id);
    setText(fatalityStatus,`${shown?'Outlined filled diamond':'Selected fatality record'}: ${place.title}, ${fatalityLabel(place)}. ${place.label}. ${place.time_note} ${shown?'':'Its diamond is outside this view. Whole path restores the overview. '}Inspect its record below.`);
  }
  const photoSequences=appearanceTimeline?.photo_sequences??[];
  const drawing=el('replay-appearance-drawing'),formCanvas=el('replay-appearance-canvas'),mode=el('replay-appearance-mode');
  let appearanceRenderer=null,appearanceState={state:'unknown'},rendererQuality=3200;
  const groundOptions={host:el('replay-ground-controls'),referenceHost:el('replay-ground-reference'),
    onStudy:(seconds,event)=>{
      // Freeze the displayed snapshot before the ordinary pause can tick time.
      clock.pause();pause();clock.seek(seconds);refresh();syncLocation();groundStudyReturn.arm(event);
    },
    onSeek:seconds=>seek(seconds),onQuality:()=>{refresh();},onCamera:id=>{
      if(clock.playing)clock.tick(performance.now());pause();
      const url=momentURL(location.href,clock.seconds);url.searchParams.set('ground_view',id);
      if(url.href!==location.href)history.pushState(null,'',url);
      window.dispatchEvent(new Event('atlas:replay-url-change'));lastText=null;refresh();
    }};
  let mountedGround=null;
  const ground={quality:()=>mountedGround?.quality()??3200,update(enabled,...args){
    if(enabled&&!mountedGround)mountedGround=mountGroundView(groundOptions);
    return mountedGround?.update(enabled,...args)??null;
  }};
  if(event.id==='el-reno-2013'){
    const option=document.createElement('option');option.value='ground';option.textContent='Synthetic ground view comparison';mode.append(option);
    const simulation=document.createElement('option');simulation.value='simulation';simulation.textContent='Procedural funnel simulation';mode.append(simulation);
    const formation=document.createElement('option');formation.value='formation';formation.textContent='Formation and decay study';mode.append(formation);
    el('replay-ground-link').hidden=false;
    const simulationLink=el('replay-simulation-link');if(simulationLink){const target=new URL(simulationLink.href);target.searchParams.set('appearance_style','storm-v3');simulationLink.href=target.href;simulationLink.hidden=false;}
  }
  let unavailablePhotoId=null,shownPhotoSequence=null,shownPhotoSample=null;
  const photoImageHost=document.createElement('div');photoImageHost.id='replay-documentary-image';
  el('replay-photo-samples').after(photoImageHost);
  const documentaryImage=mountReplayDocumentaryImage(photoImageHost,photo=>{pause();openReplayPhoto(photo);});
  for(const sequence of photoSequences){
    const option=document.createElement('option');option.value=`photo:${sequence.id}`;
    const creators=[...new Set(sequence.samples.map(sample=>sample.source_id))]
      .map(id=>appearanceTimeline.photo_sources.find(source=>source.id===id).creator);
    option.textContent=`${creators.join(', ')}: ${sequence.samples.length} reported still${sequence.samples.length===1?'':'s'}`;
    mode.append(option);
  }
  if(!appearanceTimeline?.windows.some(window=>window.kind==='illustrative'))mode.querySelector('[value="illustrative"]')?.remove();
  const earlySequence=photoSequences.find(sequence=>sequence.id==='wakimoto-early-extension');
  if(event.id==='el-reno-2013'&&earlySequence?.samples.length===1){
    const sample=earlySequence.samples[0],href=new URL('reconstruction.html',location.href);
    href.searchParams.set('event',event.id);href.searchParams.set('t',String((Date.parse(sample.reported_utc)-start)/1000));
    href.searchParams.set('appearance_view','photo');href.searchParams.set('appearance_photo',earlySequence.id);
    el('replay-appearance-extension').href=href.href;el('replay-appearance-extension').hidden=false;
  }
  const condensationSequence=photoSequences.find(sequence=>sequence.id==='wakimoto-visible-condensation');
  if(event.id==='el-reno-2013'&&condensationSequence?.samples.length===1){
    const first=condensationSequence.samples[0],href=new URL('reconstruction.html',location.href);
    href.searchParams.set('event',event.id);href.searchParams.set('t',String((Date.parse(first.reported_utc)-start)/1000));
    href.searchParams.set('appearance_view','photo');href.searchParams.set('appearance_photo',condensationSequence.id);
    el('replay-appearance-start').href=href.href;el('replay-appearance-start').hidden=false;
  }
  const laterSequence=photoSequences.find(sequence=>sequence.id==='wakimoto-visible-margin');
  const laterSample=laterSequence?.samples.find(sample=>sample.id==='wakimoto-232501'&&sample.partial_form?.kind==='visible_condensation_region');
  if(event.id==='el-reno-2013'&&laterSample){
    const href=new URL('reconstruction.html',location.href);
    href.searchParams.set('event',event.id);href.searchParams.set('t',String((Date.parse(laterSample.reported_utc)-start)/1000));
    href.searchParams.set('appearance_view','photo');href.searchParams.set('appearance_photo',laterSequence.id);
    el('replay-appearance-later').href=href.href;el('replay-appearance-later').hidden=false;
    el('replay-appearance-comparison-note').hidden=el('replay-appearance-start').hidden;
  }
  restoreAppearanceMode();
  if(appearanceTimeline?.windows.length||photoSequences.length){
    drawing.hidden=false;
    try{appearanceRenderer=createFormRenderer(formCanvas,3200);}
    catch(error){formCanvas.hidden=true;el('replay-appearance-renderer-status').textContent='The form renderer could not start here. Source and coverage text remain available.';console.error('Appearance renderer failed:',error);}
    formCanvas.addEventListener('webglcontextlost',event=>{event.preventDefault();appearanceRenderer?.dispose();appearanceRenderer=null;formCanvas.hidden=true;el('replay-appearance-renderer-status').textContent='The form renderer lost its graphics context. Source and coverage text remain available.';});
    formCanvas.addEventListener('webglcontextrestored',()=>{
      try{appearanceRenderer=createFormRenderer(formCanvas,3200);rendererQuality=3200;formCanvas.hidden=false;el('replay-appearance-renderer-status').textContent='';updateAppearance();requestDraw();}
      catch(error){console.error('Appearance renderer recovery failed:',error);}
    });
    new ResizeObserver(requestDraw).observe(formCanvas);
    mode.addEventListener('change',()=>{
      if(cameraMode(mode.value)||groundView()){if(clock.playing)clock.tick(performance.now());pause();}
      if(cameraMode(mode.value)){clock.setRate(1,performance.now());el('replay-rate').value='1';}
      if(['simulation','formation'].includes(mode.value)&&(clock.seconds<120||clock.seconds>140))clock.seek(120);
      const requested=new URL(location.href);
      if(mode.value==='formation')requested.searchParams.set('appearance_style','storm-v3');else requested.searchParams.delete('appearance_style');
      if(cameraMode(mode.value)){
        requested.searchParams.set('appearance_view',mode.value);requested.searchParams.set('ground_view','synthetic-front');requested.searchParams.delete('appearance_photo');
      }else if(mode.value.startsWith('photo:')){
        requested.searchParams.set('appearance_view','photo');
        requested.searchParams.set('appearance_photo',mode.value.slice(6));
      }else if(mode.value==='unavailable-photo'){
        requested.searchParams.set('appearance_view','photo');
        if(unavailablePhotoId)requested.searchParams.set('appearance_photo',unavailablePhotoId);
        else requested.searchParams.delete('appearance_photo');
      }else{
        requested.searchParams.delete('appearance_photo');
        if(mode.value==='illustrative')requested.searchParams.set('appearance_view','illustrative');
        else requested.searchParams.delete('appearance_view');
      }
      if(!cameraMode(mode.value))requested.searchParams.delete('ground_view');
      const url=momentURL(requested.href,clock.seconds);
      if(url.href!==location.href){
        history.pushState(null,'',url);
        window.dispatchEvent(new Event('atlas:replay-url-change'));
      }
      lastText=null;refresh();
    });
  }
  function restoreAppearanceMode(){
    mode.querySelector('[data-unavailable-photo]')?.remove();
    unavailablePhotoId=null;
    const params=new URL(location.href).searchParams;
    if(groundView()){mode.value=params.get('appearance_view');return;}
    if(params.get('appearance_view')==='photo'){
      const id=params.get('appearance_photo')??'';
      if(photoSequences.some(sequence=>sequence.id===id))mode.value=`photo:${id}`;
      else{
        unavailablePhotoId=id;
        const option=document.createElement('option');option.value='unavailable-photo';
        option.dataset.unavailablePhoto='';option.textContent='Unavailable photograph selection';
        mode.append(option);mode.value=option.value;
      }
      return;
    }
    mode.value=params.get('appearance_view')==='illustrative'&&
      appearanceTimeline?.windows.some(window=>window.kind==='illustrative')?'illustrative':'source';
  }
  function renderPhotoRecord(sample,source,sequence){
    const host=el('replay-photo-record'),record=document.createElement('dl');
    const details=document.createElement('details'),summary=document.createElement('summary');
    details.id='replay-photo-details';summary.textContent='Source and interpretation details';
    details.append(summary);
    function field(label,text){
      const term=document.createElement('dt'),value=document.createElement('dd');
      term.textContent=label;value.textContent=text;record.append(term,value);
    }
    field('Sequence identity',sequence.id);
    field('Sequence basis',sequence.basis);
    field('Source title',source.title);
    field('Creator',source.creator);
    field('Publisher',source.publisher);
    field('Publication identity',source.publication_identity);
    field('Resource version',source.version_identity);
    field('Original resource locator',source.original_locator);
    field('Resource identity basis',source.identity_basis);
    field('Resource digest',source.sha256??'Not established.');
    field('Image or panel locator',sample.image.panel_locator);
    field('Image identity basis',sample.image.identity_basis);
    field('Image digest',sample.image.sha256??'Not established.');
    field('Reported UTC label',sample.reported_utc);
    field(`Reported local label (${config.clock.time_zone})`,localStamp(sample.reported_utc));
    field('Timing basis reported by the source',sample.timing.basis);
    field('Timing uncertainty',sample.timing.uncertainty_seconds===null?'Unquantified.':`±${sample.timing.uncertainty_seconds} seconds.`);
    field('Timing uncertainty basis',sample.timing.uncertainty_basis);
    field('Viewpoint description',sample.viewpoint.description);
    field('Viewpoint basis',sample.viewpoint.basis);
    field('Numeric camera pose and calibration','Unknown: coordinates, bearing, pitch, roll, position uncertainty, orientation uncertainty and lens calibration. Orbit controls are authored display choices.');
    field('Inspection declaration',`${sample.inspection.status}. ${sample.inspection.pixels} Reviewed on ${sample.inspection.reviewed_on}. ${sample.inspection.basis}`);
    field('Use and rights basis',`Earlier inspected version: external original links only. Rights holder: ${source.rights.rights_holder}. ${source.rights.basis}`);
    field('Photographic geometry','Physical shape and extent are unassigned. No particle funnel is drawn.');
    if(sample.partial_form){
      field('Interpreted component',sample.partial_form.component);
      field('Independent authorship and comparison',sample.partial_form.basis);
      field('Schematic use basis',sample.partial_form.use_basis);
      const condensation=sample.partial_form.kind==='visible_condensation_region';
      field('Display coordinates',condensation?
        'An authored landscape plane. Support points, colors, opacity and soft transitions are presentation choices, not measured dimensions, lighting, optical density or uncertainty.':
        'An authored isotropic plane. Its points, line width and softness are presentation choices, not measured dimensions or uncertainty.');
      if(condensation)field('Support closure and completeness',photoDisplayForm({state:'photo_observed',partialForm:sample.partial_form,sourceId:source.id,sample})?.display_preset==='dark_downward_region'?'Closed for display filling only. The opposite outline and both continuations remain unassigned. Dark context at the left of the image and top/bottom fades are omission conventions, not recovered optical boundaries.':'Closed for display filling only. The optical outline remains partial. Top and right drawing edges are view cutoffs, not recovered tornado boundaries.');
    }
    details.append(record);
    for(const [label,values] of [['Declared visible characteristics',sample.characteristics],['Boundary limits',sample.boundary_limits],
      ...(sample.partial_form?[['Partial interpretation limits',sample.partial_form.limits]]:[])]){
      const heading=document.createElement('h4'),list=document.createElement('ul');heading.textContent=label;
      for(const text of values){const item=document.createElement('li');item.textContent=text;list.append(item);}
      details.append(heading,list);
    }
    const original=document.createElement('a');original.id='replay-photo-original';
    original.href=sample.image.original_url;original.target='_blank';original.rel='noopener';
    original.textContent=`Open the original image or panel: ${sample.image.panel_locator}`;
    host.append(original);
    if(sample.hosted_image){
      const image=sample.hosted_image,report=image.creator_report;
      const section=document.createElement('section'),heading=document.createElement('h4');
      section.id='replay-photo-documentary';heading.textContent='Discrete documentary observation attributed to its creator';
      section.append(heading);
      const view=document.createElement('a');view.id='replay-photo-full';view.href=image.asset;
      view.textContent='View the complete photograph';view.className='source-record-link';
      view.addEventListener('click',event=>{
        if(event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
        event.preventDefault();pause();openReplayPhoto(documentaryPhoto(sample));
      });
      section.append(view);
      for(const text of [image.caption,image.rights_basis,report.lineage,report.viewpoint,report.limits,report.clock_disposition]){
        const p=document.createElement('p');p.textContent=text;section.append(p);
      }
      const movie=document.createElement('a'),url=new URL(report.movie_url);
      url.searchParams.set('t',report.movie_seconds+'s');movie.href=url.href;movie.target='_blank';movie.rel='noopener';
      movie.id='replay-photo-creator-guide';movie.textContent='Movie guide reported by the creator: '+report.movie_locator+' (not a frame identifier)';
      const sourceLink=document.createElement('a');sourceLink.href='dossier.html?event=el-reno-2013&media='+image.record_id+'#media-'+image.record_id;
      sourceLink.textContent='Inspect this full image, source and item permission';sourceLink.className='source-record-link';
      const story=document.createElement('a');story.href='index.html#documentary-'+sample.id;story.textContent='Return to this image in the El Reno story';
      section.append(movie,document.createTextNode(' · '),sourceLink,document.createTextNode(' · '),story);host.append(section);
      field('Full documentary JPEG identity',image.original_url+', '+image.width+' × '+image.height+', '+image.bytes+' bytes, SHA256 '+image.sha256);
      field('Full copy permission',image.rights_basis);
    }
    if(sample.source_comparison){
      const comparison=sample.source_comparison,section=document.createElement('section');
      section.id='replay-photo-movie-context';
      const heading=document.createElement('h4'),message=document.createElement('p'),labels=document.createElement('p'),movieLabel=document.createElement('p');
      heading.textContent='Earlier checked movie context ('+comparison.reviewed_on+')';
      message.textContent='An inspected paused presentation shows a compatible scene near this photograph’s reported time. The exact photographic exposure has not been identified in the movie.';
      const photoDate=new Date(sample.reported_utc).toLocaleDateString('en-US',{timeZone:'UTC',month:'long',day:'numeric',year:'numeric'});
      labels.textContent=`Photo reported time: ${sample.reported_utc.slice(11,19)} UTC on ${photoDate}.`;
      movieLabel.textContent=`Movie clock read: ${comparison.printed_clock} UTC. ${comparison.visibility_limits}`;
      const movie=document.createElement('a'),movieURL=new URL(comparison.url);
      movieURL.searchParams.set('t',`${Math.floor(comparison.requested_seconds)}s`);
      movie.id='replay-photo-movie-original';movie.href=movieURL.href;movie.target='_blank';movie.rel='noopener';
      movie.textContent='Open the creator’s original movie near this checked view';
      section.append(heading,message,labels,movieLabel,movie);host.append(section);
      field('Movie publication version',comparison.version_identity);
      field('Requested movie locator',`${comparison.requested_seconds} seconds.`);
      field('Callback composition time',`${comparison.callback_seconds} seconds.`);
      field('Paused playback time',`${comparison.paused_seconds} seconds. Neither playback value identifies the original photographic exposure.`);
      field('Movie comparison inspection',comparison.inspection_basis);
      field('Movie use basis',comparison.rights_basis);
      field('Movie comparison limits',comparison.limits.join(' '));
    }
    const boundary=document.createElement('p');
    boundary.textContent='This panel retains separately declared still inspection and independently worded characteristics. Schema validation does not repeat inspection or authenticate the source. '+(sample.hosted_image?'The permitted documentary copy is displayed above only after its bytes are checked, and it can be enlarged on request. It supplies no calibrated registration.':'No photograph is loaded or copied by this player.');
    details.append(boundary);host.append(details);
  }
  function updatePhotoPanel(sequence){
    const panel=el('replay-appearance-photo'),list=el('replay-photo-samples'),record=el('replay-photo-record');
    panel.hidden=!sequence;
    if(sequence!==shownPhotoSequence){
      if(shownPhotoSample&&sharedPhotoViewer?.dismiss('appearance:'+shownPhotoSample.id))
        el('replay-appearance-mode').focus({preventScroll:true});
      shownPhotoSequence=sequence;shownPhotoSample=null;list.replaceChildren();record.replaceChildren();
      if(sequence){
        const count=sequence.samples.length,first=sequence.samples[0],last=sequence.samples.at(-1);
        setText(el('replay-photo-sequence'),count===1?
          `One reported instant at ${localStamp(first.reported_utc)}, with no duration.`:
          `${count} separate photographs, from ${localStamp(first.reported_utc)} to ${localStamp(last.reported_utc)}. Appearance between samples is unknown.`);
        for(const sample of sequence.samples){
          const button=document.createElement('button');button.type='button';button.dataset.photoSample=sample.id;
          button.textContent=`${localStamp(sample.reported_utc)} · ${sample.image.panel_locator}`;
          button.title=`Reported UTC label: ${sample.reported_utc}. Timing uncertainty is separate from this label.`;
          button.setAttribute('aria-pressed','false');
          button.addEventListener('click',()=>seek((Date.parse(sample.reported_utc)-Date.parse(config.clock.start_utc))/1000));
          list.append(button);
        }
      }
    }
    const sample=sequence&&appearanceState.state==='photo_observed'?appearanceState.sample:null;
    documentaryImage.show(sample?.hosted_image?sample:null);
    for(const button of list.children){
      const pressed=String(button.dataset.photoSample===sample?.id);
      if(button.getAttribute('aria-pressed')!==pressed)button.setAttribute('aria-pressed',pressed);
    }
    if(sample!==shownPhotoSample){
      if(shownPhotoSample&&sharedPhotoViewer?.dismiss('appearance:'+shownPhotoSample.id))
        el('replay-appearance-mode').focus({preventScroll:true});
      shownPhotoSample=sample;record.replaceChildren();
      if(sample&&appearanceState.source)renderPhotoRecord(sample,appearanceState.source,sequence);
    }
  }
  function updateAppearance(){
    const sourceId=el('footage-source')?.value??'';
    const photoSelected=mode.value.startsWith('photo:')||mode.value==='unavailable-photo';
    const sequence=photoSequences.find(item=>mode.value===`photo:${item.id}`)??null;
    const selected=mode.value==='illustrative'?null:sourceId;
    const formationSelected=mode.value==='formation',simulationSelected=['simulation','formation'].includes(mode.value),groundSelected=cameraMode(mode.value);
    // Keep the same controls beside the moving body. Reparent once per mode
    // change so ordinary refreshes cannot disturb keyboard focus or scrolling.
    const clockControls=el('replay-clock-controls');
    if(clockControls){
      const following=simulationSelected?el('replay-ground-comparison'):drawing;
      if(clockControls.nextElementSibling!==following)following.before(clockControls);
    }
    const groundState=ground.update(groundSelected,clock.seconds,new URL(location.href).searchParams.get('ground_view'),formationSelected?'genesis-v1':simulationSelected?'kinematic-v1':'legacy',formationSelected?appearanceStyle():'legacy');
    groundStudyReturn.restore();
    appearanceState=groundSelected?{...groundState,sourceCamera:groundState.shape?groundState.camera:null}:
      photoSelected?
      sequence?appearanceAt(appearanceTimeline,clock.seconds,config.clock.start_utc,{kind:'photo',id:sequence.id}):
        {state:'unknown',shape:null,extent:null}:
      appearanceAt(appearanceTimeline,clock.seconds,config.clock.start_utc,selected);
    const source=data.footage.sources.find(item=>item.id===sourceId);
    const anchor=source?anchorAt(anchors,current.utc,sourceId):null;
    const status=el('replay-appearance-state'),detail=el('replay-appearance-detail'),link=el('replay-appearance-source');
    let statusText,detailText,linkTarget='',linkText='';
    if(groundSelected){
      statusText=groundState.state==='synthetic'?(simulationSelected?'Procedural funnel simulation. No El Reno appearance is registered.':'Synthetic ground view rendering. No El Reno appearance is registered.'):groundState.state==='gap'?'Outside the synthetic demonstration interval.':'Synthetic camera unavailable.';
      detailText=groundState.reason;
    }else if(photoSelected){
      if(!sequence){
        statusText='Photograph selection unavailable.';
        detailText=`The requested sequence "${unavailablePhotoId||'(missing identity)'}" is not declared in this event package. Choose an available appearance view. No source has been substituted.`;
      }else if(appearanceState.state==='photo_observed'){
        const condensation=appearanceState.partialForm?.kind==='visible_condensation_region';
        statusText=condensation?'Independently authored partial condensation at this reported instant.':
          appearanceState.partialForm?'Independently authored partial margin at this reported instant.':
          'Declared photographic observation at this reported instant.';
        detailText=(photoDisplayForm(appearanceState)?.display_preset==='dark_downward_region'?'An independently authored partial downward extension. The outline at the left of the image and both continuations remain unassigned. Dark left context and top/bottom fades are display conventions.':condensation?'An independently authored interpretation of one photograph. Lower appearance is omitted where foreground obscures it. Top and right edges are display cutoffs. The dark northern area is context.':
          appearanceState.partialForm?'An independently authored interpretation of the visible margin in one photograph. Unseen edges remain unresolved.':'No particle form is drawn.')+
          ' Physical shape, dimensions and camera geometry are unassigned. Ground contact, depth and motion between photographs remain unknown. This still has no duration. Clock accuracy is unverified.';
        linkTarget=appearanceState.source.url;
        linkText=`Open the original publication: ${appearanceState.source.title}`;
      }else{
        statusText='Photographic appearance unknown at this exact clock instant.';
        const relation={before:'Before the first reported sample',between:'Between the reported samples',after:'After the last reported sample'}[appearanceState.relation];
        detailText=`${relation}. ${sequence.samples.length===1?'One separately declared inspected instant has no duration.':'Only the separately declared sample instants have photographic observations.'} Samples are neither held nor interpolated. Timing uncertainty does not widen their appearance coverage.`;
      }
    }else if(appearanceState.state==='unknown'){
      if(mode.value==='illustrative'){
        statusText='No illustrative form assigned at this time.';
        detailText='The authored study leaves this interval blank. It does not fill an evidence gap.';
      }else if(!source){
        statusText='No video source is declared in this package.';
        detailText='Choose a photographic sequence if one is available. Geographic timing and documentary reading remain available.';
      }else{
        statusText=anchor?'Checked original frame at this source clock. Appearance between frames remains unknown.':'Appearance unknown at this source and time.';
        detailText=anchor?anchor.note:'No continuous source view or form has been registered for this interval.';
        if(anchor&&source){linkTarget=sourceLink(source,anchor);linkText='Open the checked original frame';}
      }
    }else{
      statusText={observed:'Appearance anchor linked to a source',interpolated:'Interpolated appearance between source anchors',illustrative:'Illustrative authored form'}[appearanceState.state];
      const registration=appearanceState.registration;
      detailText=`${appearanceState.label}. ${appearanceState.basis} ${registration?`Timing uncertainty: ±${registration.timing.uncertainty_seconds} seconds. ${registration.uncertainty} `:''}The normalized form is not a measured funnel dimension or wind field.`;
      if(registration&&source){
        linkTarget=sourceLink(source,{video_seconds:appearanceState.videoSeconds});
        linkText='Open the original source near this registered moment';
      }
    }
    updatePhotoPanel(photoSelected?sequence:null);
    setText(status,statusText);setText(detail,detailText);
    if(link.hidden===Boolean(linkTarget))link.hidden=!linkTarget;
    if(linkTarget&&link.href!==linkTarget)link.href=linkTarget;
    if(!linkTarget&&link.hasAttribute('href'))link.removeAttribute('href');
    if(linkText)setText(link,linkText);
    if(drawing.dataset.evidenceState!==appearanceState.state)drawing.dataset.evidenceState=appearanceState.state;
    if(formCanvas.dataset.evidenceState!==appearanceState.state)formCanvas.dataset.evidenceState=appearanceState.state;
    formCanvas.dataset.partialForm=String(Boolean(appearanceState.partialForm));
    formCanvas.dataset.partialKind=appearanceState.partialForm?.kind??'';
    formCanvas.dataset.displayPreset=photoDisplayForm(appearanceState)?.display_preset??'';
    formCanvas.dataset.sourceCamera=appearanceState.sourceCamera?.id??'';
    el('replay-ground-comparison').className=groundSelected?`ground-active${simulationSelected?' simulation-active':''}`:'';
    el('replay-appearance-canvas').dataset.sceneFrame=['storm-v2','storm-v3'].includes(appearanceState.lightingStyle)?'complete-synthetic':'';
    el('ground-render-caption').textContent=formationSelected?(appearanceState.lightingStyle==='storm-v3'?'Storm scene with the funnel joined to its cloud base':appearanceState.lightingStyle==='storm-v2'?'Storm scene and illustrative ground detail':appearanceState.lightingStyle==='storm-v1'?'Storm scene and shared transport':appearanceState.lightingStyle==='reference-v1'?'Broad form informed by sources':'Illustrative formation and decay'):simulationSelected?'Procedural funnel simulation':'Synthetic camera render';
    el('ground-render-caption').hidden=!groundSelected;
    formCanvas.setAttribute('aria-label',groundSelected?'Synthetic ground view scene through the explicitly selected camera. Not an El Reno reconstruction.':'Normalized appearance form for the selected evidence state');
    // Unknown or documentary-only states retain their controls and source text
    // without reserving an empty drawing area. Supported partial forms remain.
    formCanvas.hidden=!appearanceRenderer||!Boolean(appearanceState.partialForm||appearanceState.shape);
  }
  function readCamera(center){
    const camera={focus:el('replay-follow').checked?center:[0,0,0]};
    for(const key of ['azimuth','elevation','distance']){
      camera[key]=Number(el(`replay-${key}`).value);
      el(`replay-${key}-value`).textContent=`${camera[key]}${key==='distance'?' km':'°'}`;
    }
    return camera;
  }
  redraw=()=>{
    const rect=canvas.getBoundingClientRect(), ratio=Math.min(devicePixelRatio||1,2);
    canvas.width=Math.max(1,Math.round(rect.width*ratio));canvas.height=Math.max(1,Math.round(rect.height*ratio));
    context.setTransform(ratio,0,0,ratio,0,0);
    const style=getComputedStyle(document.documentElement), text=style.getPropertyValue('--text').trim(), muted=style.getPropertyValue('--muted').trim();
    context.fillStyle=style.getPropertyValue('--bg');context.fillRect(0,0,rect.width,rect.height);
    const center=localPoint(current.coordinates,origin), camera=readCamera(center), project=p=>sceneProject(p,camera,rect.width,rect.height);
    function line(points,color,width=1,close=false,alpha=1){
      const projected=points.map(project);context.beginPath();let started=false;
      for(const p of projected){if(!p){started=false;continue;}if(!started){context.moveTo(p.x,p.y);started=true;}else context.lineTo(p.x,p.y);}
      if(close)context.closePath();context.globalAlpha=alpha;context.strokeStyle=color;context.lineWidth=width;context.stroke();context.globalAlpha=1;
    }
    for(let x=-16;x<=16;x+=2)line([[x,-12,0],[x,12,0]],muted,1,false,.17);
    for(let y=-12;y<=12;y+=2)line([[-16,y,0],[16,y,0]],muted,1,false,.17);
    line(stageBoundary,muted,1.4,true,.8);line(stagePath,text,2.1);
    // Every survey record in view is a small open diamond. A fatality record
    // is a filled diamond with its written label beside it. A mark is the
    // recorded point only. It carries no rating, no time and no extent.
    // Photograph and study modes keep the center marker and a selected record.
    marksActive=inspectable&&!separateAppearance();
    if(!marksActive){markCursor=null;ringLeft=false;}
    marks=marksActive?sceneMarks(surveyPoints,fatalityPlaces,origin,camera,rect.width,rect.height):
      selectedFatality?sceneMarks([],[selectedFatality],origin,camera,rect.width,rect.height):[];
    const diamond=(x,y,half)=>{context.beginPath();context.moveTo(x,y-half);context.lineTo(x+half,y);context.lineTo(x,y+half);context.lineTo(x-half,y);context.closePath();};
    context.strokeStyle=text;context.lineWidth=1;context.globalAlpha=.6;
    for(const mark of marks)if(mark.kind==='survey'){diamond(mark.x,mark.y,3);context.stroke();}
    context.globalAlpha=1;
    const surveyMarks=String(marks.filter(mark=>mark.kind==='survey').length),fatalityMarks=String(marks.length-Number(surveyMarks));
    if(canvas.dataset.surveyMarks!==surveyMarks)canvas.dataset.surveyMarks=surveyMarks;
    if(canvas.dataset.fatalityMarks!==fatalityMarks)canvas.dataset.fatalityMarks=fatalityMarks;
    const projectedSurvey=selectedSurvey?project(localPoint(selectedSurvey.coordinates,origin)):null;
    const surveyed=projectedSurvey&&projectedSurvey.x>=0&&projectedSurvey.x<=rect.width&&projectedSurvey.y>=0&&projectedSurvey.y<=rect.height?projectedSurvey:null;
    canvas.dataset.surveyRecord=selectedSurvey?String(selectedSurvey.id):'';
    canvas.dataset.surveyVisible=String(Boolean(surveyed));
    if(surveyed){
      context.fillStyle=style.getPropertyValue('--bg');context.strokeStyle=text;context.lineWidth=2;
      context.beginPath();context.moveTo(surveyed.x,surveyed.y-8);context.lineTo(surveyed.x+8,surveyed.y);
      context.lineTo(surveyed.x,surveyed.y+8);context.lineTo(surveyed.x-8,surveyed.y);context.closePath();context.fill();context.stroke();
      if(rect.width>=600){context.fillStyle=text;context.font='12px '+getComputedStyle(canvas).fontFamily;context.fillText(`Survey ${selectedSurvey.id}`,surveyed.x+12,surveyed.y+4);}
    }
    el('replay-damage-offscreen').hidden=!selectedSurvey||Boolean(surveyed);
    // A fatality record's diamond goes over the survey marks and over the
    // outline of a selected survey record, so its symbol is never painted out.
    // The one selected in the inspector has a second outline.
    context.fillStyle=text;context.strokeStyle=text;
    for(const mark of marks)if(mark.kind==='fatality'){
      diamond(mark.x,mark.y,FATALITY_MARK_HALF);context.fill();
      if(selectedFatality?.id===mark.id){context.lineWidth=2;diamond(mark.x,mark.y,11);context.stroke();}
    }
    describeFatality();
    // The ring a keyboard moves across the marks. It leaves with its mark.
    const cursor=markCursor&&marksActive?marks.find(mark=>markKey(mark)===markCursor)??null:null;
    if(markCursor&&!cursor){markCursor=null;ringLeft=marksActive;}
    if(cursor){context.strokeStyle=text;context.lineWidth=2;context.beginPath();context.arc(cursor.x,cursor.y,10,0,Math.PI*2);context.stroke();}
    if(canvas.dataset.markCursor!==(markCursor??''))canvas.dataset.markCursor=markCursor??'';
    for(const point of positions){const p=project(localPoint(point.geometry.coordinates,origin));if(!p)continue;context.beginPath();context.arc(p.x,p.y,2.5,0,Math.PI*2);context.fillStyle=text;context.fill();}
    const marker=project(center);
    let funnelBase=null,funnelBody=null;
    // Where a width is reported the estimate stands in the illustration's
    // place. Two funnels on one point would read as one drawing.
    const estimateWidth=estimateShown()?reportedNow:null;
    if(el('replay-funnel').checked&&!separateAppearance()&&!estimateWidth){
      // An outline of the form study's joined funnel as fixed artwork. Its size
      // and shape never follow a rating, a width record or the path envelope.
      // One ink color at low opacity, so the order of the rings does not change
      // the picture.
      const funnel=replayFunnel();
      context.fillStyle=text;
      for(const ring of funnel.rings){
        const outline=ring.points.map(p=>project(p.map((v,i)=>v+center[i])));
        if(outline.some(p=>!p))continue;
        context.globalAlpha=(ring.part==='body'?.045:.26)*ring.weight;
        context.beginPath();outline.forEach((p,i)=>{if(i)context.lineTo(p.x,p.y);else context.moveTo(p.x,p.y);});
        context.closePath();context.fill();
        if(ring.part!=='body')continue;
        funnelBody??={left:Infinity,right:-Infinity,top:Infinity,bottom:-Infinity};
        for(const p of outline){
          funnelBody.left=Math.min(funnelBody.left,p.x);funnelBody.right=Math.max(funnelBody.right,p.x);
          funnelBody.top=Math.min(funnelBody.top,p.y);funnelBody.bottom=Math.max(funnelBody.bottom,p.y);
        }
      }
      context.globalAlpha=1;
      funnelBase=project(funnel.base.map((v,i)=>v+center[i]));
    }
    // The estimated surface for the width of this clock, as level rings from
    // the ground ring, which has the reported width, to the top of the
    // drawing. One ink at low opacity. A narrow scene draws fewer rings. It is
    // an estimate from a fitted vortex and never an observed shape.
    let estimateBox=null;
    if(estimateWidth){
      const detail=estimateDetail(rect.width),surface=estimateSurface(funnelEstimate,estimateWidth.metres,detail.rings);
      const outlines=estimateRings(center,surface,detail.segments).map(ring=>ring.map(project));
      if(outlines.every(outline=>outline.every(Boolean))){
        context.fillStyle=text;context.globalAlpha=ringInk(detail.rings);
        estimateBox={left:Infinity,right:-Infinity,top:Infinity,bottom:-Infinity};
        for(const outline of outlines){
          context.beginPath();outline.forEach((p,i)=>{if(i)context.lineTo(p.x,p.y);else context.moveTo(p.x,p.y);});
          context.closePath();context.fill();
          for(const p of outline){
            estimateBox.left=Math.min(estimateBox.left,p.x);estimateBox.right=Math.max(estimateBox.right,p.x);
            estimateBox.top=Math.min(estimateBox.top,p.y);estimateBox.bottom=Math.max(estimateBox.bottom,p.y);
          }
        }
        // The last ring is the top. Its outline shows that the drawing is cut there.
        context.globalAlpha=.55;context.strokeStyle=text;context.lineWidth=1;context.stroke();context.globalAlpha=1;
      }
    }
    const estimateId=estimateWidth?estimateWidth.id:'';
    if(canvas.dataset.funnelEstimate!==estimateId)canvas.dataset.funnelEstimate=estimateId;
    // A width that a source reports is drawn only inside its own period, as a
    // dashed circle of that diameter on the ground. Its center is the replay's
    // center position for this clock, which is not taken from the width's source.
    // Photograph and study modes keep only the center marker.
    const reported=separateAppearance()?null:reportedNow;
    const widthRing=reported?groundCircle(center,reported.metres).map(project):[];
    const widthDrawn=Boolean(reported)&&widthRing.every(Boolean);
    // The funnel label and the center text start clear of the circle.
    const widthBox=widthDrawn?{top:Math.min(...widthRing.map(p=>p.y)),left:Math.min(...widthRing.map(p=>p.x)),right:Math.max(...widthRing.map(p=>p.x)),bottom:Math.max(...widthRing.map(p=>p.y))}:null;
    placeFunnelLabel(funnelBase,funnelBody,rect,widthBox);
    if(widthDrawn){
      context.setLineDash([6,4]);context.strokeStyle=text;context.lineWidth=1.5;
      context.beginPath();widthRing.forEach((p,i)=>{if(i)context.lineTo(p.x,p.y);else context.moveTo(p.x,p.y);});
      context.closePath();context.stroke();context.setLineDash([]);
    }
    const widthId=reported?reported.id:'';
    if(canvas.dataset.reportedWidth!==widthId)canvas.dataset.reportedWidth=widthId;
    const widthInView=widthDrawn&&widthRing.some(p=>p.x>=0&&p.x<=rect.width&&p.y>=0&&p.y<=rect.height);
    // The caption is several lines long. While the timeline runs faster than
    // real time a period passes in a fraction of a second, so only the tag
    // shows then and the page under the scene keeps still.
    const widthRead=Boolean(reported)&&(!clock.playing||clock.rate===1);
    showReportedWidth(widthInView?reportedWidthTag(reported):'',
      widthRead?reportedWidthCaption(reportedWidths,reported,{published:current.published,inView:widthInView}):'');
    const estimateInView=Boolean(estimateBox)&&estimateBox.right>=0&&estimateBox.left<=rect.width&&estimateBox.bottom>=0&&estimateBox.top<=rect.height;
    showEstimate(estimateInView?funnelEstimateTag(funnelEstimate):'',
      estimateWidth&&widthRead?funnelEstimateCaption(funnelEstimate,estimateWidth,{inView:estimateInView}):'');
    let centerText=null;
    if(marker){context.strokeStyle=text;context.lineWidth=2;context.beginPath();context.arc(marker.x,marker.y,7,0,Math.PI*2);context.stroke();context.fillStyle=text;context.font='12px '+getComputedStyle(canvas).fontFamily;
      const centerWidth=context.measureText('Center position').width,centerX=centerLabelX(marker.x,centerWidth,rect.width,widthBox);
      context.fillText('Center position',centerX,marker.y+4);
      centerText={left:centerX,right:centerX+centerWidth,top:marker.y-10,bottom:marker.y+8};}
    // The width tag is measured when its box changes, not in every frame.
    if(!widthLabel.hidden)widthTagSize??={width:widthLabel.offsetWidth,height:widthLabel.offsetHeight};
    const widthTag=widthLabel.hidden?null:{left:8,top:8,right:8+widthTagSize.width,bottom:8+widthTagSize.height};
    // The estimate's tag goes under the width tag, or in its place.
    let estimateTag=null;
    if(!estimateLabel.hidden){
      estimateTagSize??={width:estimateLabel.offsetWidth,height:estimateLabel.offsetHeight};
      const top=widthTag?widthTag.bottom+4:8,transform=`translateY(${(top-8).toFixed(1)}px)`;
      if(estimateLabel.style.transform!==transform)estimateLabel.style.transform=transform;
      estimateTag={left:8,top,right:8+estimateTagSize.width,bottom:top+estimateTagSize.height};
    }
    // A place off the other labels is taken while one is within reach. The
    // width circle is left clear while a place allows it.
    const view=[camera.azimuth,camera.elevation,camera.distance,...camera.focus,rect.width,rect.height].join(','),moving=view!==lastView;
    lastView=view;
    placeFatalityLabels(rect,[funnelLabelBox,widthTag,estimateTag,centerText],[widthBox],moving);
    describeMarks(cursor);
    const glyph=observer?.visible?observerGlyph(observer.sample,origin,camera,rect.width,rect.height):null;
    canvas.dataset.observerVisible=String(Boolean(glyph));
    if(glyph){
      const {x,y,dx,dy}=glyph,headX=x+dx,headY=y+dy;
      context.strokeStyle=text;context.fillStyle=style.getPropertyValue('--bg');context.lineWidth=2;
      context.fillRect(x-5,y-5,10,10);context.strokeRect(x-5,y-5,10,10);
      context.beginPath();context.moveTo(x,y);context.lineTo(headX,headY);
      context.moveTo(headX-dx*.25-dy*.18,headY-dy*.25+dx*.18);context.lineTo(headX,headY);context.lineTo(headX-dx*.25+dy*.18,headY-dy*.25-dx*.18);context.stroke();
      if(rect.width>=600){
        context.fillStyle=text;context.font='12px '+getComputedStyle(canvas).fontFamily;
        context.fillText('Recorded observer',Math.max(8,Math.min(rect.width-125,x+12)),Math.max(16,y-10));
      }
    }
    el('replay-camera-key').hidden=!glyph||rect.width>=600;
    el('replay-camera-offscreen').hidden=!observer?.visible||Boolean(glyph);
    const north=project([0,9,0]);if(north){context.fillStyle=muted;context.font='12px '+getComputedStyle(canvas).fontFamily;context.fillText('N',north.x,north.y);}
    context.fillStyle=muted;context.font='11px '+getComputedStyle(canvas).fontFamily;context.fillText('Grid spacing: 2 km · flat reference plane',16,rect.height-16);
    const quality=cameraMode(mode.value)?ground.quality():3200;
    if(appearanceRenderer&&quality!==rendererQuality){appearanceRenderer.setQuality(quality);rendererQuality=quality;}
    if(appearanceRenderer)try{appearanceRenderer.render({shape:appearanceState.shape??null,extent:appearanceState.extent??0,
      partialForm:photoDisplayForm(appearanceState),
      sourceCamera:appearanceState.sourceCamera??null,referencePoints:appearanceState.sourceCamera&&mode.value==='ground'?GROUND_MARKS:null,
      readingAppearance:cameraMode(mode.value)?getComputedStyle(formCanvas).colorScheme:null,
      motionModel:mode.value==='formation'?'genesis-v1':mode.value==='simulation'?'kinematic-v1':'legacy',
      lightingStyle:appearanceState.lightingStyle??'legacy',
      formationTime:appearanceState.formationTime??null,flow:mode.value==='formation',
      time:clock.seconds,dust:['simulation','formation'].includes(mode.value)});
    }catch(error){
      const owned=appearanceRenderer;appearanceRenderer=null;formCanvas.hidden=true;
      try{owned.dispose();}catch(cleanupError){console.error('Appearance renderer cleanup failed:',cleanupError);}
      el('replay-appearance-renderer-status').textContent='The form renderer could not draw this state. Camera, source and coverage text remain available. Reload to retry.';
      console.error('Appearance rendering failed:',error);pause();
    }
  };
  refresh=()=>{
    current=positionAt(positions,clock.seconds);observer=updateObserver(current.utc);requestDraw();
    // The whole second of the clock decides, the second its label shows.
    reportedNow=reportedWidthAt(reportedWidths,config.clock.start_utc,clock.seconds);
    const key=`${Math.floor(clock.seconds)}:${current.published}:${new URL(location.href).searchParams.get('footage_source')}:${new URL(location.href).searchParams.get('footage')}`;
    if(key!==lastText)updateFootage(current.utc);
    updateAppearance();
    el('replay-funnel').disabled=el('replay-estimate').disabled=separateAppearance();
    setText(el('replay-stage-kind'),groundView()?'SYNTHETIC APPEARANCE / HISTORICAL PATH':photoView()?'SOURCE APPEARANCE / CENTER POSITION':estimateShown()?'DOCUMENTED PATH / FUNNEL ESTIMATE':'DOCUMENTED PATH / ILLUSTRATIVE FUNNEL');
    setText(el('replay-funnel-help'),groundView()?'The synthetic camera exercise above has no geographic or historical registration. This path view keeps only the separately recorded center marker.':photoView()?'Photograph mode keeps only the center marker in the geographic scene, including unknown appearance times. The source form above is a separate authored display plane. Neither marks a wind field or a recorded orbit viewpoint.':estimateShown()?'While the funnel estimate is drawn the illustration is not. Neither the estimate nor the marker measures the wind field. Orbit views are not recorded chaser viewpoints.':'Turning this off leaves a position marker. Neither the funnel nor the marker measures the wind field. Orbit views are not recorded chaser viewpoints.');
    el('replay-link').href=momentURL(location.href,separateAppearance()?clock.seconds:Math.floor(clock.seconds)).href;
    el('replay-time').step=separateAppearance()?'any':'1';
    el('replay-time').value=separateAppearance()?clock.seconds:Math.round(clock.seconds);
    if(key===lastText)return;lastText=key;
    updateContext();
    const time=localStamp(current.utc);el('replay-clock').textContent=time;
    el('replay-time').setAttribute('aria-valuetext',time);
    el('replay-basis').textContent=current.published?
      (separateAppearance()?'Published source minute position. The geographic scene shows only the center marker.':estimateShown()?`Published source minute position. ${ESTIMATE_BASIS}`:'Published source minute position. The funnel is an illustration, not a reconstruction.'):
      `Position interpolated between ${positions[current.before].properties.display_time} and ${positions[current.after].properties.display_time}. ${separateAppearance()?'Only the center marker is shown. No photographic appearance is assigned by the path.':estimateShown()?`Funnel appearance is not registered. ${ESTIMATE_BASIS}`:'Funnel appearance is not registered.'}`;
    const media=data.timeline_media;
    const reader=el('replay-radar-reader');
    reader.hidden=media.event!=='el-reno-2013';
    const match=frameAt(media.frames,current.utc,media.max_age_seconds);
    const image=el('replay-radar-image');image.hidden=!match||failedRadar.has(match?.frame.file);
    reader.href='radar-source.html'+(match?'?frame='+encodeURIComponent(match.frame.frame_index):'');
    if(match){if(radarFile!==match.frame.file){radarFile=match.frame.file;image.src=radarFile;image.alt=match.frame.alt;}el('replay-radar-note').textContent=`${media.credit}. Frame: ${localStamp(match.frame.utc)}. ${Math.floor(match.ageSeconds)} seconds before the selected time. Times use the source filename interpreted as UTC. This regional frame is not a geographic overlay.`;}
    else el('replay-radar-note').textContent='No reviewed radar frame within the permitted age of this time.';
    if(match&&failedRadar.has(match.frame.file))el('replay-radar-note').textContent='This radar image could not load. The historical clock and source map remain available.';
  };
  function animate(){frame=null;clock.tick(performance.now());if(simulationView()&&clock.seconds>=140)clock.seek(140);refresh();if(clock.playing)frame=requestAnimationFrame(animate);else{pause();syncLocation();}}
  el('replay-play').addEventListener('click',()=>{if(clock.playing){pause();refresh();syncLocation();return;}if(simulationView()&&(clock.seconds<120||clock.seconds>=140)){clock.seek(120);refresh();}clock.play(performance.now());el('replay-play').textContent='Pause timeline';frame=requestAnimationFrame(animate);});
  el('replay-time').addEventListener('input',()=>seek(Number(el('replay-time').value),{mode:'replace'}));
  el('replay-rate').addEventListener('change',()=>{clock.setRate(Number(el('replay-rate').value),performance.now());refresh();});
  window.addEventListener('popstate',restore);
  // A press that does not drag selects the mark the pointer went down on, as
  // the scene showed it at that moment. A finger or a pen may move farther
  // than a mouse before the press counts as a drag. A press on the written
  // label of a fatality record selects that record. Records that share a
  // place take turns: a press on the selected one moves to the next.
  let press=null;
  const pointed=(x,y)=>{
    for(const [id,box] of labelBoxes)if(x>=box.left&&x<=box.right&&y>=box.top&&y<=box.bottom)return marks.find(mark=>mark.kind==='fatality'&&mark.id===id)??null;
    return markAt(marks,x,y);
  };
  canvas.addEventListener('pointerdown',e=>{
    if(ringLeft){ringLeft=false;requestDraw();}
    if(e.button!==0||!marksActive){press=null;return;}
    const box=canvas.getBoundingClientRect(),mark=pointed(e.clientX-box.left,e.clientY-box.top);
    press={id:e.pointerId,x:e.clientX,y:e.clientY,moved:false,slack:e.pointerType==='mouse'?4:10,mark,stack:mark?markStack(marks,mark):[]};
  });
  canvas.addEventListener('pointermove',e=>{if(press&&e.pointerId===press.id&&Math.hypot(e.clientX-press.x,e.clientY-press.y)>press.slack)press.moved=true;});
  canvas.addEventListener('pointercancel',()=>{press=null;});
  canvas.addEventListener('pointerup',e=>{
    const held=press;press=null;
    if(!held||e.pointerId!==held.id||held.moved||!held.mark)return;
    const at=held.mark.kind==='survey'?held.stack.findIndex(mark=>mark.id===selectedSurvey?.id):-1;
    openMark(at>=0?held.stack[(at+1)%held.stack.length]:held.mark);
  });
  // Period and comma move a ring across the marks in view, Enter selects the
  // ringed one and Escape puts the ring away. The arrow keys stay with the
  // camera, and the keys that scroll the page stay with the page.
  // The note that a ringed mark left the view goes with the next key or press.
  canvas.addEventListener('keydown',e=>{
    if(!marksActive||!markSelectable||e.ctrlKey||e.metaKey||e.altKey)return;
    if(ringLeft){ringLeft=false;requestDraw();}
    if(e.key==='Escape'&&markCursor){markCursor=null;requestDraw();return;}
    if(!marks.length)return;
    if(e.key==='.'||e.key===','){
      e.preventDefault();
      const at=marks.findIndex(mark=>markKey(mark)===markCursor),step=e.key==='.'?1:-1;
      markCursor=markKey(marks[at<0?(step>0?0:marks.length-1):(at+step+marks.length)%marks.length]);
      requestDraw();
    }else if(e.key==='Enter'&&markCursor){
      const mark=marks.find(item=>markKey(item)===markCursor);
      if(mark){e.preventDefault();openMark(mark);}
    }
  });
  refresh();syncLocation();
  if(event.id==='el-reno-2013'&&data.survey&&data.survey_media){
    const panel=el('replay-damage');panel.hidden=false;
    let mounted=false,inspector=null;
    function mountDamage(){
      if(mounted)return;mounted=true;
      try{
        inspector=mountSurvey(data.survey,data.geometry,data.survey_media,openReplayPhoto,data.history?.remembrance?.places??[],{
          reportPage:event.documentary,alternatePage:'survey.html',alternateLabel:'Open this selection in the focused survey map',
          beforeHistoryChange:()=>{if(clock.playing)clock.tick(performance.now());pause();refresh();syncLocation();},
          afterHistoryChange:refresh,
          onObservationSelect:point=>{
            selectedSurvey=point;selectedFatality=null;
            el('replay-damage-status').hidden=!point;
            el('replay-damage-status').textContent=point?`Outlined diamond: NWS survey record ${point.id}, ${point.rating}. A surveyed feature location with no assigned impact time. Inspect its assessment below.`:'';
            requestDraw();
          },
          onFatalitySelect:place=>{selectedFatality=place;requestDraw();},
        });
      }catch(error){el('survey-explorer').textContent=`The survey inspector could not start. Read the documented damage in the ${event.title} report using the documentary link above.`;}
    }
    panel.addEventListener('toggle',()=>{if(panel.open)mountDamage();});
    // A mark selects its own record and leaves the visitor in the scene. The
    // inspector clears a filter that would hide the record.
    openMark=mark=>{
      panel.open=true;mountDamage();
      // Without an inspector the caption stops offering a press and the ring is put away.
      if(!inspector){if(markSelectable){markSelectable=false;markCursor=null;ringLeft=false;requestDraw();}return;}
      if(mark.kind==='survey')inspector.showRecord(mark.id,{reveal:false});else inspector.showFatality(mark.id,{reveal:false});
    };
    const hasSurveyTarget=()=>['survey','surveyRating','surveySearch','surveyPhotos','surveyOrder','fatality'].some(key=>new URL(location.href).searchParams.has(key));
    if(hasSurveyTarget()){panel.open=true;mountDamage();}
    window.addEventListener('popstate',()=>{if(hasSurveyTarget()){panel.open=true;mountDamage();}});
  }
}
for(const key of ['azimuth','elevation','distance','follow','funnel'])el(`replay-${key}`).addEventListener('input',requestDraw);
el('replay-reset').addEventListener('click',resetView);
function orbit(dx,dy){const angle=Number(el('replay-azimuth').value)+dx;el('replay-azimuth').value=((angle+180)%360+360)%360-180;el('replay-elevation').value=Math.min(80,Math.max(10,Number(el('replay-elevation').value)+dy));requestDraw();}
function zoom(delta){el('replay-distance').value=Math.min(60,Math.max(3,Number(el('replay-distance').value)*delta));requestDraw();}
let drag=null;
canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;orbit((e.clientX-drag.x)*.4,(e.clientY-drag.y)*.3);drag.x=e.clientX;drag.y=e.clientY;});
for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,()=>{drag=null;});
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(Math.max(-200,Math.min(200,e.deltaY))*.002));},{passive:false});
canvas.addEventListener('keydown',e=>{const keys={ArrowLeft:[-5,0],ArrowRight:[5,0],ArrowUp:[0,5],ArrowDown:[0,-5]};if(keys[e.key]){e.preventDefault();orbit(...keys[e.key]);}else if(['+','=','-','Home'].includes(e.key)){e.preventDefault();if(e.key==='Home')resetView();else zoom(e.key==='-'?1.15:1/1.15);}});
new ResizeObserver(requestDraw).observe(canvas);
document.fonts.ready.then(requestDraw);
new MutationObserver(requestDraw).observe(document.documentElement,{attributes:true,attributeFilter:['data-appearance']});
matchMedia('(prefers-color-scheme: light)').addEventListener('change',requestDraw);
document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();refresh();syncLocation();}else requestDraw();});
reduceMotion.addEventListener('change',event=>{if(event.matches){pause();refresh();syncLocation();}});
el('replay-radar-image').addEventListener('error',()=>{const image=el('replay-radar-image');failedRadar.add(image.getAttribute('src'));image.hidden=true;el('replay-radar-note').textContent='This radar image could not load. The historical clock and source map remain available.';});
start().catch(error=>{pause();el('replay-error').textContent=error.message;el('replay-error').hidden=false;});
