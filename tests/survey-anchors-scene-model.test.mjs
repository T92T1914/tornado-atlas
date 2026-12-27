// What the scene of a version 3 replay says and where it puts things, on the authored fixture.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {prepareSurveyTrack,markerAt} from '../web/survey-anchors-model.mjs';
import {localPoint} from '../web/reconstruction-model.mjs';
import {BASIS_LABELS,basisLabel,placementWords,kilometres,rowDistance,statusText,shownNotes,midlineSlice,allInView,fitDistance,gridStep,labelPlaces,sceneLabel,closed} from '../web/survey-anchors-scene-model.mjs';
import {tenMetres,sweepTime,radarWords,radarLabel,radarLines,radarLegend,radarArchiveText,radarShownText} from '../web/survey-anchors-scene-model.mjs';

const fixture=JSON.parse(await readFile(new URL('fixtures/survey-anchors-synthetic.json',import.meta.url),'utf8'));
const track=prepareSurveyTrack(fixture.bundle,fixture.config);
const notes=fixture.bundle.clock_notes.notes;
const shown=seconds=>shownNotes(notes,track,markerAt(track,seconds),seconds);

test('a basis has one word each and any other basis stops the scene',()=>{
  assert.deepEqual({...BASIS_LABELS},{estimate:'Estimate',interpolation:'Interpolation'});
  assert.equal(basisLabel('estimate'),'Estimate');
  assert.equal(basisLabel('interpolation'),'Interpolation');
  for(const basis of ['observed','surveyed','measured','constructor','toString','',null,undefined])
    assert.throws(()=>basisLabel(basis),/Unsupported basis/,String(basis));
  assert.throws(()=>placementWords('hasOwnProperty'),/Unsupported anchor placement/);
  assert.equal(placementWords('stretch'),'Stretch of the midline, not pinned');
});

test('the status names the pin as an estimate during the first second of its minute',()=>{
  assert.equal(statusText(track,markerAt(track,120)),'Row 1, Synthetic place Row 1, printed 0002. Estimate: the position is placed on the computed midline, and no source gives it.');
  assert.equal(statusText(track,markerAt(track,120.9)),statusText(track,markerAt(track,120)));
  assert.equal(statusText(track,markerAt(track,0)).startsWith('Start, Synthetic place Start, printed 0000. Estimate: '),true);
  assert.equal(statusText(track,markerAt(track,600)).startsWith('End, Synthetic place End, printed 0010. Estimate: '),true);
});

test('at every other second the status says interpolation and names the two rows',()=>{
  for(const seconds of [1,60,119.99,121,300,419,421,599]){
    const words=statusText(track,markerAt(track,seconds));
    assert.match(words,/^Interpolation: the position is interpolated between /,String(seconds));
    assert.doesNotMatch(words,/Estimate|observed|surveyed|measured/i,String(seconds));
  }
  assert.equal(statusText(track,markerAt(track,60)),'Interpolation: the position is interpolated between Start (printed 0000) and Row 1 (printed 0002), along the computed midline at one speed. No source gives a position between printed times.');
});

test('a stretch that holds the marker is named with its printed time',()=>{
  const inside=statusText(track,markerAt(track,240));
  const stretch=track.rows.get('row-2');
  assert.equal(inside.endsWith(` The marker is inside the stretch of Row 2, Synthetic place Row 2, printed 0004. That row has no pinned position. The stretch is placed from this feature: ${stretch.reference}.`),true);
  assert.ok(stretch.reference.length>10);
  // A reference that ends on a period of its own gets no second one.
  const ended={...track,rows:new Map([...track.rows].map(([id,row])=>[id,id==='row-2'?{...row,reference:'Limit of the town, east of Main Rd.'}:row]))};
  assert.equal(statusText(ended,markerAt(track,240)).endsWith(' The stretch is placed from this feature: Limit of the town, east of Main Rd.'),true);
  assert.doesNotMatch(statusText(track,markerAt(track,121)),/stretch/);
  assert.doesNotMatch(statusText(track,markerAt(track,400)),/stretch/);
});

test('a marker whose words and row disagree is refused',()=>{
  const pin=markerAt(track,120),leg=markerAt(track,60);
  assert.throws(()=>statusText(track,{...pin,basis:'interpolation'}),/must be an estimate/);
  assert.throws(()=>statusText(track,{...leg,basis:'estimate'}),/must be interpolation/);
  assert.throws(()=>statusText(track,{...pin,basis:'observed'}),/Unsupported basis/);
});

test('each note shows only while its own rule holds',()=>{
  assert.deepEqual(shown(0),['start-time','how-timed']);
  assert.deepEqual(shown(120),['start-time','how-timed']);
  assert.deepEqual(shown(121),['how-timed']);
  // The status names Row 1 as an estimate through the whole second, and the note that ends at Row 1 stays as long.
  for(const seconds of [120.01,120.5,120.99]){
    assert.equal(markerAt(track,seconds).row,'row-1');
    assert.deepEqual(shown(seconds),['start-time','how-timed']);
  }
  assert.deepEqual(shown(119.5),['start-time','how-timed']);
  assert.deepEqual(shown(121.5),['how-timed']);
  // The stretch runs from 2,000 m to 2,600 m. The leg from Row 1 to Row 3 covers 1,700 m in 300 s,
  // so the marker enters the stretch between 208 s and 209 s and leaves it between 314 s and 315 s.
  assert.deepEqual(shown(208),['how-timed']);
  assert.deepEqual(shown(209),['row-2-time','how-timed']);
  assert.deepEqual(shown(314),['row-2-time','how-timed']);
  assert.deepEqual(shown(315),['how-timed']);
  assert.deepEqual(shown(600),['how-timed']);
});

test('a sentence is closed with one period and a quotation keeps its own',()=>{
  assert.equal(closed('page 457'),'page 457.');
  assert.equal(closed('page 457.'),'page 457.');
  assert.equal(closed('which adds that "the margin is 1 min."'),'which adds that "the margin is 1 min."');
  assert.equal(closed('named "Table 2"'),'named "Table 2".');
});

test('distances print to 10 m and a stretch prints its range',()=>{
  assert.equal(kilometres(1500),'1.50');
  assert.equal(kilometres(59649.6),'59.65');
  assert.equal(rowDistance(track.rows.get('row-1')),'1.50 km along the midline.');
  assert.equal(rowDistance(track.rows.get('row-2')),'From 2.00 to 2.60 km along the midline.');
  assert.equal(sceneLabel(track.rows.get('row-3')),'0007 Row 3');
});

test('a slice of the midline keeps its own vertices between two distances',()=>{
  const rounded=points=>points.map(point=>point.map(value=>Number(value.toFixed(6))));
  assert.deepEqual(rounded(midlineSlice(track.coordinates,track.cumulative,2000,2600)),[[0.02,0.005],[0.026,0.005]]);
  assert.deepEqual(rounded(midlineSlice(track.coordinates,track.cumulative,500,2500)),[[0.005,0.005],[0.01,0.005],[0.02,0.005],[0.025,0.005]]);
  assert.throws(()=>midlineSlice(track.coordinates,track.cumulative,3,2),RangeError);
});

test('the fitted view holds every point and a nearer view does not',()=>{
  const ring=fixture.bundle.geometry.features[0].geometry.coordinates[0];
  const origin=[0.02,0.005],points=ring.map(point=>localPoint(point,origin));
  for(const [width,height] of [[350,390],[870,520],[1200,300]]){
    const view={azimuth:0,elevation:48,focus:[0,0,0]};
    const distance=fitDistance(points,view,width,height);
    assert.equal(allInView(points,{...view,distance},width,height,24),true,`${width}`);
    assert.equal(allInView(points,{...view,distance:distance*.97},width,height,24),false,`${width}`);
  }
  assert.throws(()=>fitDistance([[1e9,0,0]],{azimuth:0,elevation:48,focus:[0,0,0]},300,300),RangeError);
});

test('the grid draws at most 16 lines across the longer side',()=>{
  assert.equal(gridStep(4.4),0.5);
  assert.equal(gridStep(57.4),5);
  assert.equal(gridStep(16),1);
  assert.equal(gridStep(1e6),100);
});

test('a label takes the first free place around its mark, or none',()=>{
  const one=labelPlaces([{id:'a',x:100,y:100,width:50}],400,300);
  assert.deepEqual(one,[{id:'a',left:108,top:104,right:158,bottom:118}]);
  // A second label at the same mark moves to the other side, and a third and fourth take the two places left.
  const four=labelPlaces([1,2,3,4,5].map(id=>({id,x:100,y:100,width:50})),400,300);
  assert.deepEqual(four.map(box=>[box.id,box.left,box.top]),[[1,108,104],[2,42,82],[3,108,82],[4,42,104]]);
  // No place inside a narrow scene: the label is left out.
  assert.deepEqual(labelPlaces([{id:'a',x:30,y:10,width:200}],120,60),[]);
  // A reserved box is never covered.
  assert.deepEqual(labelPlaces([{id:'a',x:100,y:100,width:50}],400,300,14,8,[{left:100,top:100,right:200,bottom:120}]).map(box=>[box.left,box.top]),[[42,82]]);
});

// The words of the radar points of a version 4 replay, on the authored radar fixture and on the published package.
// Nothing in the fixture is a historical record or a radar reading.
const radarFixture=JSON.parse(await readFile(new URL('fixtures/radar-track-synthetic.json',import.meta.url),'utf8'));
const radarTrack=prepareSurveyTrack(radarFixture.bundle,radarFixture.config);
const publishedConfig=JSON.parse(await readFile(new URL('../web/events/bridge-creek-moore-1999.json',import.meta.url),'utf8'));
const publishedBundle=JSON.parse(await readFile(new URL(`../web/${publishedConfig.bundle}`,import.meta.url),'utf8'));
const publishedTrack=prepareSurveyTrack(publishedBundle,publishedConfig);
const volumeNames=config=>config.radar_sources.volumes.map(volume=>volume.name);
// The legend as the design note quotes it.
const LEGEND='Radar track of the parent circulation. KTLX, lowest sweep. A rule of the museum places each point halfway between the two radar gates, less than 1.85 km apart, whose velocities differ most near the damage path, at the height given. It is not a position of the tornado.';
const sentencesOf=words=>words.match(/[^.]+(?:\.\d+[^.]*)*\./g).map(sentence=>sentence.trim());

test('a length of a radar point prints to 10 m and its time to the second',()=>{
  assert.deepEqual([531,829,1091,676,1314,146,280,4,5,0].map(tenMetres),['530 m','830 m','1,090 m','680 m','1,310 m','150 m','280 m','0 m','10 m','0 m']);
  // A length that ends on 5 goes up, as the page rounds every half.
  assert.deepEqual([205,385,12345,999995].map(tenMetres),['210 m','390 m','12,350 m','1,000,000 m']);
  assert.equal(sweepTime('1999-05-03T23:37:08Z'),'23:37:08 UTC');
});
test('the label of a radar point is written from its three numbers alone',()=>{
  const point={utc:'1999-05-03T23:37:08Z',seconds:668,in_clock:true,height_above_antenna_m:531,beam_height_m:829,beam_width_m:1091,range_m:49994};
  assert.deepEqual(radarWords(point),{time:'23:37:08 UTC',height:'530 m',width:'1,090 m'});
  assert.equal(radarLabel(point),'23:37:08 UTC, beam center 530 m, width 1,090 m');
  assert.deepEqual(radarLines(point),['Beam center 530 m above the antenna.','Beam 1,090 m from side to side.']);
  // A point whose sweep lies outside the clock says on which side, and that it is not drawn.
  assert.equal(radarLines({...point,seconds:-233,in_clock:false}).at(-1),'The sweep lies before the clock of this replay. The point is listed and not drawn.');
  assert.equal(radarLines({...point,seconds:5000,in_clock:false}).at(-1),'The sweep lies after the clock of this replay. The point is listed and not drawn.');
  // Every point of the published package: its own time, height and beam width, and no other number of its entry.
  assert.equal(publishedTrack.radar.length,12);
  for(const point of publishedTrack.radar){
    const entry=publishedBundle.radar_track.entries.find(candidate=>candidate.volume===point.volume);
    const height=`${(Math.round(entry.center.height_above_antenna_m/10)*10).toLocaleString('en-US')} m`,width=`${(Math.round(entry.center.beam_width_m/10)*10).toLocaleString('en-US')} m`;
    const words=[radarLabel(point),...radarLines(point)].join(' ');
    assert.equal(radarLabel(point),`${entry.center.utc.slice(11,19)} UTC, beam center ${height}, width ${width}`);
    assert.ok(words.includes(`Beam center ${height} above the antenna.`)&&words.includes(`Beam ${width} from side to side.`),point.volume);
    // The label names no storm, gives no velocity and calls nothing observed.
    assert.doesNotMatch(words,/tornado|funnel|wind|velocit|per second|m\/s|observed|measured|surveyed/i,point.volume);
    assert.ok(!words.includes(String(entry.pair.difference_ms)),point.volume);
  }
  assert.equal(radarLines(publishedTrack.radar[0]).length,3);
  assert.ok(publishedTrack.radar.slice(1).every(point=>radarLines(point).length===2));
});
test('the legend is the legend of the design note, and only its last sentence names what a radar point is not',async()=>{
  const note=(await readFile(new URL('../docs/bridge-creek-moore-radar-track.md',import.meta.url),'utf8')).replace(/\s+/g,' ');
  assert.ok(note.includes(`in these words: "${LEGEND}"`));
  assert.equal(radarLegend(publishedBundle.radar_track),LEGEND);
  const sentences=sentencesOf(LEGEND);
  assert.equal(sentences.length,4);
  assert.equal(sentences.join(' '),LEGEND);
  assert.equal(sentences.at(-1),'It is not a position of the tornado.');
  for(const sentence of sentences.slice(0,-1))assert.doesNotMatch(sentence,/tornado/i);
  // The radar and the pair limit are read from the package, so another package gets its own.
  const other=radarLegend(radarFixture.bundle.radar_track);
  assert.equal(other,LEGEND.replace('KTLX','KSYN'));
  const changed=JSON.parse(JSON.stringify(radarFixture.bundle.radar_track));
  changed.method.pair_limit_m=1400;
  assert.ok(radarLegend(changed).includes('less than 1.4 km apart'));
});
test('the text on the archive names the gap beside the volumes read, the short files and what a sweep in doubt gives',()=>{
  const member=publishedBundle.radar_track;
  assert.equal(radarArchiveText(member,volumeNames(publishedConfig)),
    'The archive holds no KTLX volume between 23:00:52 and 23:16:33 UTC. The files of 22:44:04 and 23:00:52 UTC are cut short. A sweep the method leaves in doubt has no point.');
  // The archive has an earlier gap as well. It touches no volume read, and the text leaves it out.
  assert.equal(member.archive.gaps.length,2);
  assert.ok(!volumeNames(publishedConfig).includes(member.archive.gaps[0].before));
  assert.equal(radarArchiveText(radarFixture.bundle.radar_track,volumeNames(radarFixture.config)),
    'The archive holds no KSYN volume between 23:58:00 and 00:03:00 UTC. The file of 23:53:00 UTC is cut short. A sweep the method leaves in doubt has no point.');
  const archive=(gaps,short)=>({...radarFixture.bundle.radar_track,archive:{...radarFixture.bundle.radar_track.archive,gaps,short_files:short}});
  const names=volumeNames(radarFixture.config);
  assert.equal(radarArchiveText(archive([],[]),names),'A sweep the method leaves in doubt has no point.');
  assert.equal(radarArchiveText(archive([{after:names[0],before:names[1]},{after:names[3],before:names[4]}],[]),names),
    'The archive holds no KSYN volume between 23:58:00 and 00:03:00 UTC and between 00:07:00 and 00:09:00 UTC. A sweep the method leaves in doubt has no point.');
  assert.equal(radarArchiveText(archive([],['KSYN19991231_230000','KSYN19991231_231000','KSYN19991231_232000'].map(name=>({name,radials:5}))),names),
    'The files of 23:00:00, 23:10:00 and 23:20:00 UTC are cut short. A sweep the method leaves in doubt has no point.');
  assert.doesNotMatch(radarArchiveText(member,volumeNames(publishedConfig)),/tornado/i);
});
test('the count beside the list gives the points the clock has reached',()=>{
  assert.equal(radarShownText(publishedTrack,0),'Reached by the clock: 0 of 11 radar points.');
  assert.equal(radarShownText(publishedTrack,11),'Reached by the clock: 11 of 11 radar points.');
  assert.equal(radarShownText(radarTrack,1),'Reached by the clock: 1 of 1 radar point.');
});
