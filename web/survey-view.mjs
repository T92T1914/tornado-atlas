import {mountGeography} from './geography-view.mjs';
import {damageExplanation} from './damage-explanation.mjs';
import {mountMapNavigation} from './map-navigation.mjs';
import {mountSurveyImpacts} from './impact-view.mjs';
import {fillFatalityRecord} from './fatality-view.mjs';
import {surveyPhotos} from './survey-photos.mjs';
import {fatalityLabel, nearbyFatalities, fatalityLink} from './impact-model.mjs';
import {filterSurvey, ratingColors, surveyProjection, surveyState, surveyLink, surveyPageLink} from './survey-model.mjs';
import {surveyRoute, orderSurvey} from './survey-route.mjs';

const byId = id => document.getElementById(id);
const el = (tag, text, className) => {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  return element;
};
const svgNode = (tag, attrs, text) => {
  const element = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  if (text) element.textContent = text;
  return element;
};

export function mountSurvey(survey, geometry, media, openPhoto, places = [], pageOptions = {}) {
  const host = byId('survey-explorer');
  const initial = surveyState(location.href);
  const route = surveyRoute(survey.points, geometry);
  host.append(el('p', 'PLACES AND PHOTOGRAPHS', 'eyebrow'), el('h3', 'Explore the damage, one place at a time'),
    el('p',`${media.photo_count} photographs are linked to ${media.records_with_photos} survey locations. Choose a photograph or a map point to see its recorded assessment and original image.`));
  const alternate = el('a', pageOptions.alternateLabel || 'Open the focused map and photo viewer', 'survey-alternate');
  alternate.id = 'survey-alternate';
  host.append(alternate);
  const reportLink = hash => (pageOptions.reportPage || '') + hash;
  const updateAlternate = url => { alternate.href = surveyPageLink(url, pageOptions.alternatePage || 'survey.html'); };
  const filters = el('div', null, 'damage-filters');
  const rating = el('select'); rating.id = 'survey-rating';
  rating.setAttribute('aria-label', 'Recorded rating');
  const ratingLabel = el('label', 'Recorded rating '); ratingLabel.htmlFor = rating.id;
  ratingLabel.append(rating);
  const all = el('option', 'All recorded ratings'); all.value = ''; rating.append(all);
  for (const value of [...new Set(survey.points.map(p => p.rating))].sort()) {
    const option = el('option', value); option.value = value; rating.append(option);
  }
  if (initial.rating && ![...rating.options].some(option=>option.value===initial.rating)) {
    const option=el('option',initial.rating);option.value=initial.rating;rating.append(option);
  }
  rating.value=initial.rating;
  const search = el('input'); search.id = 'survey-search'; search.type = 'search';
  search.placeholder = 'House, tree, rigid frames, record ID…';
  search.value=initial.query;
  const searchLabel = el('label', 'Search observations '); searchLabel.htmlFor = search.id;
  searchLabel.append(search);
  const count = el('output'); count.id='survey-count'; count.setAttribute('aria-live','polite');
  filters.append(ratingLabel, searchLabel, count); host.append(filters);
  const photoLabel=el('label',null,'survey-photo-filter'), photosOnly=el('input');
  photosOnly.type='checkbox';photosOnly.id='survey-photos-only';photosOnly.checked=initial.photosOnly;
  photoLabel.append(photosOnly,document.createTextNode('Only locations with linked photographs'));
  const reset=el('button','Reset filters');reset.type='button';reset.id='survey-reset';
  const options=el('div',null,'survey-options');options.append(photoLabel,reset);host.append(options);
  const orderLabel=el('label','Browse order '), order=el('select');order.id='survey-order';orderLabel.htmlFor=order.id;
  for(const [value,text] of [['records','Preserved survey order'],['path','Along the mapped center line']]) {
    const option=el('option',text);option.value=value;order.append(option);
  }
  order.value=route?initial.order:'records';order.disabled=!route;
  orderLabel.append(order);
  options.append(orderLabel);
  if(route) host.append(el('p',`The stored NWS center line is approximately ${route.lengthKm.toFixed(1)} km long. Path order places each survey feature beside its nearest line segment. It follows the stored vertices, including loops. It does not establish when damage occurred.`,'fineprint'));
  const workspace=el('div',null,'survey-workspace'), mapPanel=el('div',null,'survey-map-panel'), inspector=el('div',null,'survey-inspector');
  workspace.append(mapPanel,inspector);host.append(workspace);

  const svg = svgNode('svg', {viewBox:'0 0 960 430',id:'survey-map',role:'group','aria-labelledby':'survey-map-title survey-map-desc'});
  svg.append(svgNode('title',{id:'survey-map-title'},'Damage survey locations within the published El Reno outline'),
    svgNode('desc',{id:'survey-map-desc'},'Static surveyed outcomes, north up. Select a dot or use the observation list below. Color represents the source rating, not an inferred wind field.'));
  const outline = geometry.features.find(f => f.geometry.type === 'Polygon').geometry.coordinates;
  const {project, scale} = surveyProjection(outline);
  const path = points => points.map((p,i)=>(i?'L':'M')+project(p).join(',')).join(' ');
  const flat = outline.flat();
  for (let lon=Math.ceil(Math.min(...flat.map(p=>p[0]))*20)/20;lon<Math.max(...flat.map(p=>p[0]));lon+=.05) {
    const x=project([lon,flat[0][1]])[0];
    svg.append(svgNode('line',{x1:x,y1:30,x2:x,y2:375,class:'grid-line'}),
      svgNode('text',{x:x+4,y:410,class:'axis-label'},`${Math.abs(lon).toFixed(2)}°W`));
  }
  svg.append(svgNode('path',{d:outline.map(r=>path(r)+' Z').join(' '),class:'map-outline','fill-rule':'evenodd'}));
  for (const f of geometry.features.filter(f=>f.geometry.type==='LineString'))
    svg.append(svgNode('path',{d:path(f.geometry.coordinates),class:'map-path'}));
  const dots=svgNode('g',{}), halo=svgNode('circle',{r:10,class:'survey-selected',visibility:'hidden'});
  const lineSelection=svgNode('g',{id:'survey-line-selection',visibility:'hidden','aria-hidden':'true','pointer-events':'none'});
  const lineSegment=svgNode('path',{id:'survey-line-segment',fill:'none',stroke:'var(--text)','stroke-width':5,'vector-effect':'non-scaling-stroke'});
  const lineCasing=svgNode('path',{fill:'none',stroke:'var(--bg)','stroke-width':8,'vector-effect':'non-scaling-stroke'});
  const connector=svgNode('path',{id:'survey-line-connector',fill:'none',stroke:'var(--text)','stroke-width':2,'stroke-dasharray':'6 5','vector-effect':'non-scaling-stroke'});
  const connectorCasing=svgNode('path',{fill:'none',stroke:'var(--bg)','stroke-width':4,'vector-effect':'non-scaling-stroke'});
  const linePoint=svgNode('rect',{id:'survey-line-point',fill:'var(--bg)',stroke:'var(--text)','stroke-width':2,'vector-effect':'non-scaling-stroke'});
  lineSelection.append(lineCasing,lineSegment,connectorCasing,connector,linePoint);
  svg.append(lineSelection,dots,halo,svgNode('text',{x:900,y:35,class:'axis-label'},'N ↑'),
    svgNode('path',{d:`M 50 355 v 5 h ${2*scale} v -5`,fill:'none',stroke:'#b3bbae','stroke-width':1.5}),
    svgNode('text',{x:50,y:383,class:'axis-label'},'≈ 2 km'));
  mapPanel.append(svg);
  const zoomControls=el('div',null,'survey-zoom'), zoomOut=el('button','Zoom out'), zoomIn=el('button','Zoom in'), fit=el('button','Whole path');
  for (const button of [zoomOut,zoomIn,fit]) button.type='button';
  zoomOut.id='survey-zoom-out';zoomIn.id='survey-zoom-in';fit.id='survey-fit';
  zoomControls.append(zoomOut,zoomIn,fit);mapPanel.append(zoomControls);
  const legend=el('div',null,'survey-legend');
  for (const [label,color] of Object.entries(ratingColors).filter(([label])=>label!=='UNKNOWN')) {
    const item=el('span',label==='N/A'?'N/A or unknown':label);
    item.style.setProperty('--swatch',color); legend.append(item);
  }
  const fatalityKey=el('span','◆ Fatalities','fatality-legend');legend.append(fatalityKey);
  mapPanel.append(legend,el('p','Scroll to zoom around the pointer. Drag to explore, or pinch on a touchscreen. Keyboard: arrows to pan, + and - to zoom, Home for the whole path. The map shows surveyed features, not camera positions.','fineprint'));
  const lineContext=el('p',null,'fineprint');lineContext.id='survey-line-context';lineContext.setAttribute('role','status');mapPanel.append(lineContext);
  const controls=el('div',null,'survey-controls'), label=el('label','Observation ');
  const select=el('select');select.id='survey-observation';label.htmlFor=select.id;label.append(select);
  select.setAttribute('aria-label','Observation');
  const previous=el('button','Previous'), next=el('button','Next');
  previous.type=next.type='button';previous.id='survey-previous';next.id='survey-next';
  controls.append(label,previous,next);inspector.append(controls);
  const detail=el('article',null,'survey-detail');detail.id='survey-detail';detail.setAttribute('aria-live','polite');inspector.append(detail);
  const strip=el('div',null,'survey-photo-strip');strip.id='survey-photo-strip';strip.setAttribute('aria-label','Photographs at matching survey locations');host.append(strip);
  let visible=[], selectedId=initial.id, restoring=true, filtering=false, searchBurst=false, lastRouteKey=null;
  const navigation=mountMapNavigation(svg,{extent:[0,0,960,430]});
  let nearestLinePoint=null;
  function sizeLinePoint() {
    if(!nearestLinePoint)return;
    const transform=svg.getScreenCTM();
    const renderedScale=transform?Math.hypot(transform.a,transform.b):(svg.clientWidth||960)/navigation.read()[2];
    const size=10/renderedScale;
    linePoint.setAttribute('x',nearestLinePoint[0]-size/2);linePoint.setAttribute('y',nearestLinePoint[1]-size/2);
    linePoint.setAttribute('width',size);linePoint.setAttribute('height',size);
  }
  svg.addEventListener('mapviewchange',sizeLinePoint);
  function compareLine(point) {
    const position=point&&route?.positions.get(point.id);
    lineSelection.setAttribute('visibility',position?'visible':'hidden');
    nearestLinePoint=position?project(position.coordinates):null;
    lineContext.textContent='';lineContext.hidden=!position;delete lineSelection.dataset.record;
    if(!position)return;
    lineSelection.dataset.record=point.id;
    const segmentPath=path(position.segment),connectionPath=path([point.coordinates,position.coordinates]);
    lineSegment.setAttribute('d',segmentPath);lineCasing.setAttribute('d',segmentPath);
    connector.setAttribute('d',connectionPath);connectorCasing.setAttribute('d',connectionPath);sizeLinePoint();
    lineContext.textContent=`Record ${point.id}: approximately ${position.alongKm.toFixed(1)} km along the stored ${route.lengthKm.toFixed(1)} km line and ${position.offsetKm.toFixed(1)} km from it. The square marks the nearest mapped point, beside the emphasized segment. Dashes connect the surveyed feature to that point. This spatial comparison does not establish when damage occurred.`;
  }
  mountGeography(svg,project,mapPanel);
  function zoomState(){const width=navigation.read()[2];zoomOut.disabled=width>=960;zoomIn.disabled=width<=navigation.minWidth;}
  svg.addEventListener('mapviewchange',zoomState);
  zoomOut.addEventListener('click',()=>navigation.zoom(1.6));
  zoomIn.addEventListener('click',()=>navigation.zoom(1/1.6));
  fit.addEventListener('click',navigation.reset);zoomState();
  const impactUI=mountSurveyImpacts(places,svg,project,mapPanel,navigation,showFatality);
  const surveyKeys=['survey','surveyRating','surveySearch','surveyPhotos','surveyOrder','fatality'];
  function routeKey() {
    const params=new URL(location.href).searchParams;
    return JSON.stringify(surveyKeys.map(key=>params.get(key)));
  }
  function selectionURL() {
    const url=new URL(surveyLink(location.href,{id:typeof selectedId==='number'?selectedId:null,
      rating:rating.value,query:search.value,photosOnly:photosOnly.checked,order:order.value}));
    if(typeof selectedId==='string'&&selectedId.startsWith('fatality:'))
      url.searchParams.set('fatality',selectedId.slice('fatality:'.length));
    return url;
  }
  function syncHistory(mode='push') {
    if(restoring||filtering)return;
    if(selectionURL().href===location.href)return;
    pageOptions.beforeHistoryChange?.();
    const url=selectionURL();
    if(url.href!==location.href) {
      history[mode==='replace'?'replaceState':'pushState'](null,'',url);
      lastRouteKey=routeKey();
      pageOptions.afterHistoryChange?.();
    }
  }
  function refreshLinks() {
    const url=selectionURL();
    if(typeof selectedId==='string'&&selectedId.startsWith('fatality:')) {
      const share=detail.querySelector('#fatality-share');
      if(share)share.href=fatalityLink(url.href,selectedId.slice('fatality:'.length));
    } else {
      const share=detail.querySelector('#survey-share');
      if(share)share.href=url.href;
    }
    updateAlternate(url.href);
  }
  function showFatality(place) {
    targetMissing.textContent='';
    pageOptions.onObservationSelect?.(null);
    pageOptions.onFatalitySelect?.(place);
    selectedId='fatality:'+place.id;select.value=selectedId;previous.disabled=next.disabled=true;
    halo.setAttribute('visibility','hidden');compareLine(null);
    for(const button of strip.querySelectorAll('button')) button.setAttribute('aria-pressed','false');
    fillFatalityRecord(detail,place,{points:survey.points,media,openPhoto,remembranceUrl:reportLink('#remembrance')});
    const share=el('a','Link to this fatality record');share.id='fatality-share';
    detail.append(share);
    syncHistory();refreshLinks();
  }
  const targetMissing=el('p',null,'fineprint');targetMissing.id='survey-link-status';host.append(targetMissing);
  function show(id) {
    targetMissing.textContent='';
    const index=visible.findIndex(p=>p.id===id), point=visible[index];
    selectedId=point?.id ?? null;select.value=point?String(point.id):'';
    pageOptions.onObservationSelect?.(point??null);
    previous.disabled=index<=0;next.disabled=index<0 || index===visible.length-1;
    detail.replaceChildren();detail.classList.remove('fatality-record');halo.setAttribute('visibility',point?'visible':'hidden');
    compareLine(point);
    if (!point) {
      detail.append(el('p','No survey observations match these filters.'));
      syncHistory();refreshLinks();return;
    }
    const [x,y]=project(point.coordinates);halo.setAttribute('cx',x);halo.setAttribute('cy',y);
    navigation.centerOn([x,y]);
    for (const button of strip.querySelectorAll('button')) button.setAttribute('aria-pressed',String(Number(button.dataset.id)===id));
    const source=el('a','Open this NWS record ↗');source.href=point.source_url;source.target='_blank';source.rel='noopener';
    detail.append(el('p',`NWS DAT RECORD ${point.id} · ${point.rating}`,'eyebrow'),el('h4',point.indicator));
    const nearby=nearbyFatalities(point,places);
    if(nearby.length) {
      const note=el('aside',null,'nearby-fatality');note.append(el('p','Fatality documentation nearby','fatality-badge'));
      for(const place of nearby) {const button=el('button',`${place.title} · ${fatalityLabel(place)}`);button.type='button';button.addEventListener('click',()=>impactUI.show(place));note.append(button);}
      note.append(el('p','A separately sourced location is within 250 meters. Proximity does not identify this photograph, vehicle or its occupants.','fineprint'));detail.append(note);
    }
    const photos=media.photos[String(point.id)] || [];
    if (photos.length) {
      detail.append(surveyPhotos(point,media,openPhoto));
    } else detail.append(el('p','No original photograph is linked in the preserved attachment response for this record.','survey-photo-empty'));
    detail.append(el('p','Recorded assessment','eyebrow'),el('p',point.degree),
      el('p',`${point.coordinates[1].toFixed(5)}°N, ${Math.abs(point.coordinates[0]).toFixed(5)}°W. Surveyed feature location. Camera position and positional accuracy are not established here.`,'fineprint'));
    if(route) {
      const position=route.positions.get(point.id);
      const comparison=el('p',`Nearest mapped segment: its calculated nearest point is approximately ${position.coordinates[1].toFixed(3)}°N, ${Math.abs(position.coordinates[0]).toFixed(3)}°W, ${position.alongKm.toFixed(1)} km along the stored line and ${position.offsetKm.toFixed(1)} km from this surveyed feature. This local planar calculation is a browsing aid, not an impact time, instantaneous width or wind measurement.`,'fineprint');
      comparison.id='survey-line-detail';detail.append(comparison);
    }
    if(photos.length) detail.append(el('p','Source: NOAA/NWS Damage Assessment Toolkit. Photographer: not identified in the attachment metadata. Capture time: not provided.','fineprint'));
    detail.append(damageExplanation(point.indicator,point.degree,point.rating));
    const share=el('a','Link to this observation');share.id='survey-share';
    const links=el('div',null,'survey-record-links');links.append(source,share);detail.append(links);
    syncHistory();refreshLinks();
  }
  function filter(mode=null) {
    filtering=true;
    try {
      visible=orderSurvey(filterSurvey(survey.points,rating.value,search.value,photosOnly.checked?media.photos:null),route,order.value);
      count.textContent=`${visible.length} of ${survey.included_count} survey locations`;
      select.replaceChildren();dots.replaceChildren();strip.replaceChildren();select.disabled=!visible.length&&!places.length;
      if(places.length) {
        const group=el('optgroup');group.label='Fatality records';
        for(const place of places) {const option=el('option',`${place.title} · ${fatalityLabel(place)}`);option.value='fatality:'+place.id;group.append(option);}
        select.append(group);
      }
      const observations=el('optgroup');observations.label='Original damage survey records';select.append(observations);
      for (const point of visible) {
        const option=el('option',`${point.id} · ${point.rating} · ${point.indicator}`);option.value=point.id;observations.append(option);
        const [x,y]=project(point.coordinates);
        const dot=svgNode('circle',{cx:x,cy:y,r:4.2*navigation.read()[2]/960,'data-map-radius':4.2,fill:ratingColors[point.rating]||'#87949d',class:'survey-dot'});
        dot.append(svgNode('title',{},`${point.id} · ${point.rating} · ${point.indicator}`));
        dot.addEventListener('click',()=>show(point.id));dots.append(dot);
        const photo=media.photos[String(point.id)]?.[0];
        if (photo) {
          const button=el('button');button.type='button';button.dataset.id=point.id;
          button.setAttribute('aria-label',`View ${point.rating} photograph at survey record ${point.id}`);
          const img=el('img');img.loading='lazy';img.decoding='async';img.referrerPolicy='no-referrer';img.src=photo.thumbnail_url;img.alt='';
          img.addEventListener('error',()=>img.remove(),{once:true});
          button.append(img,el('span',`${point.rating} · ${point.id}`));button.addEventListener('click',()=>show(point.id));strip.append(button);
        }
      }
      const selectedPlace=places.find(place=>'fatality:'+place.id===selectedId);
      if(selectedPlace) impactUI.show(selectedPlace);else show(visible.some(p=>p.id===selectedId)?selectedId:visible[0]?.id);
    } finally {filtering=false;}
    if(mode)syncHistory(mode);
    refreshLinks();
  }
  const committedFilter=()=>{searchBurst=false;filter('push');};
  rating.addEventListener('change',committedFilter);
  search.addEventListener('input',()=>{filter(searchBurst?'replace':'push');searchBurst=true;});
  search.addEventListener('blur',()=>{searchBurst=false;});
  photosOnly.addEventListener('change',committedFilter);order.addEventListener('change',committedFilter);
  reset.addEventListener('click',()=>{rating.value='';search.value='';photosOnly.checked=true;order.value='records';targetMissing.textContent='';committedFilter();});
  select.addEventListener('change',()=>{const place=places.find(p=>'fatality:'+p.id===select.value);if(place)impactUI.show(place);else show(Number(select.value));});
  previous.addEventListener('click',()=>show(visible[visible.findIndex(p=>p.id===selectedId)-1]?.id));
  next.addEventListener('click',()=>show(visible[visible.findIndex(p=>p.id===selectedId)+1]?.id));
  const methodology=el('details'), summary=el('summary','Source, coverage and interpretation');
  const queryLink=el('a','Inspect the bounded NWS query ↗');queryLink.href=survey.source.query_url;queryLink.target='_blank';queryLink.rel='noopener';
  methodology.append(summary,el('p',survey.time_note),el('p',survey.note),el('p',survey.status_note),
    el('p',`${survey.queried_count} regional records retrieved. ${survey.included_count} fall inside or on the outline and ${survey.outside_count} are outside. Counts are survey records, not unique buildings or casualties.`),
    el('p','EF labels are individual assessments. TSTM/Wind is the source’s thunderstorm-wind classification. N/A and UNKNOWN have no EF rating. None is converted into a tornado wind speed.'),
    el('p',`Snapshot: ${survey.source.retrieved_at.slice(0,10)}. Coordinates preserved. The local map projection is approximate. The recorded storm-date field is used to retrieve the regional survey, not to animate failures.`),queryLink,
    el('p',media.source.association),el('p',media.source.rights));
  if(route) {
    const pathSource=el('a','Inspect the original NWS center line and outline');pathSource.href=route.source.source_url;pathSource.target='_blank';pathSource.rel='noopener';
    methodology.append(el('p','Distance uses an approximate local plane at the center line’s mean latitude. Nearest-segment assignment can be ambiguous near loops. Survey order remains available and source coordinates are unchanged.'),pathSource);
  }
  host.append(methodology);
  const context=el('nav',null,'survey-context');context.setAttribute('aria-label','Read around these observations');
  for (const [text,href] of [['Read the storm history','#history'],['Explore the EF3 / EF5 discussion','#el-reno-ef5-debate'],['Remember those who died','#remembrance']]) {
    const anchor=el('a',text);anchor.href=reportLink(href);context.append(anchor);
  }
  host.append(context);
  function restore() {
    restoring=true;searchBurst=false;
    const state=surveyState(location.href);
    if(state.rating&&![...rating.options].some(option=>option.value===state.rating)) {
      const option=el('option',state.rating);option.value=state.rating;rating.append(option);
    }
    rating.value=state.rating;search.value=state.query;photosOnly.checked=state.photosOnly;
    order.value=route?state.order:'records';selectedId=state.id;
    targetMissing.textContent='';filter();
    const requestedPlace=new URL(location.href).searchParams.get('fatality');
    if(requestedPlace) {
      const place=places.find(item=>item.id===requestedPlace);
      if(place)impactUI.show(place);else targetMissing.textContent='This fatality record is not available in the exhibit.';
    } else if(state.id!==null&&selectedId!==state.id)
      targetMissing.textContent=`The shared record ${state.id} is unavailable under these filters. The first matching observation is shown instead.`;
    lastRouteKey=routeKey();
    restoring=false;
  }
  window.addEventListener('popstate',()=>{
    if(routeKey()===lastRouteKey){refreshLinks();return;}
    const dialog=byId('photo-dialog');
    if(dialog?.open) {
      dialog.addEventListener('close',()=>{
        if(!dialog.open)(select.disabled?reset:select).focus({preventScroll:true});
      },{once:true});
      dialog.close();
    }
    restore();
  });
  window.addEventListener('atlas:replay-url-change',()=>{
    if(!restoring&&!filtering)refreshLinks();
  });
  restore();
  // Select one record from elsewhere on the page, such as the NWS gallery.
  // Filters that would hide it are cleared, and the selection enters history.
  // A caller that keeps the visitor where they are passes reveal as false.
  function showRecord(id, {reveal = true} = {}) {
    const point=survey.points.find(p=>p.id===id);
    if(!point)return false;
    targetMissing.textContent='';searchBurst=false;
    if(visible.some(p=>p.id===id))show(id);
    else {
      rating.value='';search.value='';
      if(!media.photos[String(id)]?.length)photosOnly.checked=false;
      selectedId=id;filter('push');
    }
    if(reveal){workspace.scrollIntoView({block:'start'});select.focus({preventScroll:true});}
    return true;
  }
  // Select one fatality record from elsewhere on the page.
  function showFatalityRecord(id, {reveal = true} = {}) {
    const place=places.find(item=>item.id===id);
    if(!place)return false;
    targetMissing.textContent='';searchBurst=false;
    impactUI.show(place);
    if(reveal){workspace.scrollIntoView({block:'start'});select.focus({preventScroll:true});}
    return true;
  }
  return {showRecord,showFatality:showFatalityRecord};
}
