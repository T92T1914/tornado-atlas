// The member history of replay manifest versions 3 and 4: the browser's checks beside the build's, and the words
// of the chapters. The two fixtures are authored. The last tests read the published Bridge Creek and Moore package.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {validateSurveyAnchors,prepareSurveyTrack,markerAt} from '../web/survey-anchors-model.mjs';
import {chapterIntroduction,chapterLines,chapterShownText,injuredText} from '../web/survey-anchors-scene-model.mjs';
import {chapterAt,adjacentChapter} from '../web/replay-context-model.mjs';

const read=async name=>JSON.parse(await readFile(new URL(name,import.meta.url),'utf8'));
const survey=await read('fixtures/survey-anchors-synthetic.json'),radar=await read('fixtures/radar-track-synthetic.json');
const authored=await read('fixtures/survey-history-synthetic.json');
const config=await read('../web/events/bridge-creek-moore-1999.json'),bundle=await read('../web/events/bridge-creek-moore-1999-bundle.json');
const copy=value=>JSON.parse(JSON.stringify(value));
function changed(steps,source=survey){
  const document={config:copy(source.config),bundle:{...copy(source.bundle),history:copy(authored.history)}};
  for(const step of steps){
    const path=step.set??step.delete,last=path.at(-1);
    let target=document;
    for(const key of path.slice(0,-1))target=target[key];
    if(step.delete)delete target[last];else target[last]=step.value;
  }
  return document;
}
const admit=document=>validateSurveyAnchors(document.bundle,document.config);

test('a version 3 and a version 4 package may hold chapters or none',()=>{
  for(const source of [survey,radar]){
    assert.doesNotThrow(()=>admit(source));
    assert.doesNotThrow(()=>admit(changed([],source)));
    assert.deepEqual(prepareSurveyTrack(source.bundle,source.config).chapters,[]);
  }
});
test('each listed change is refused, as the build refuses it',()=>{
  assert.equal(authored.refusals.length,42);
  for(const source of [survey,radar])for(const refusal of authored.refusals)
    assert.throws(()=>admit(changed(refusal.steps,source)),error=>error.message.includes(refusal.browser),refusal.name);
});
test('each change inside a limit is still admitted',()=>{
  assert.equal(authored.admitted.length,5);
  for(const change of authored.admitted)assert.doesNotThrow(()=>admit(changed(change.steps)),change.name);
});
test('the list of chapters is bounded',()=>{
  const many=length=>changed([{set:['bundle','history','chapters'],value:Array.from({length},(_,position)=>({...authored.history.chapters[0],id:`segment-${position}`}))}]);
  assert.throws(()=>admit(many(33)),/bounded list of chapters/);
  // At 32 the list is short enough, and the next rule refuses chapters that share a minute.
  assert.throws(()=>admit(many(32)),/begin at different times/);
});
test('both validators give one verdict on a value of another kind at every place of the member',()=>{
  const script=String.raw`
import copy, json
from atlas.event_package import validate_replay
survey = json.load(open('tests/fixtures/survey-anchors-synthetic.json', encoding='utf-8'))
history = json.load(open('tests/fixtures/survey-history-synthetic.json', encoding='utf-8'))['history']
values = [None, True, False, 0, -1, 1.5, 2, 583, '', ' ', 'Words', 'observed', '2000-01-01T00:10:00Z', [], ['Words'], {}, {'count': 1}]
def places(value, path):
    yield path
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
    for key, item in items:
        yield from places(item, path + [key])
verdicts = []
for path in places(history, []):
    for value in values:
        member = {'history': copy.deepcopy(history)}
        target = member
        for key in ['history', *path][:-1]:
            target = target[key]
        target[['history', *path][-1]] = value
        try:
            validate_replay(survey['config'], {**survey['bundle'], **member})
            verdicts.append([path, value, True])
        except ValueError:
            verdicts.append([path, value, False])
print(json.dumps(verdicts))
`;
  const completed=spawnSync(process.env.PYTHON||'python',['-c',script],{cwd:fileURLToPath(new URL('../',import.meta.url)),encoding:'utf8',timeout:60000,maxBuffer:16*1024*1024});
  assert.equal(completed.status,0,completed.stderr||String(completed.error));
  const verdicts=JSON.parse(completed.stdout);
  // 17 values at 47 places: the member, its 5 parts, 3 fields of the source, 3 chapters with 9 fields and 2 counts with 3.
  assert.equal(verdicts.length,17*47);
  for(const [path,value,admitted] of verdicts){
    let mine=true;
    try{admit(changed([{set:['bundle','history',...path],value}]));}catch{mine=false;}
    assert.equal(mine,admitted,JSON.stringify([path,value]));
  }
  assert.ok(verdicts.some(([,,admitted])=>admitted)&&verdicts.some(([,,admitted])=>!admitted));
});
test('the words of a chapter name its segment, its counts and the row it opens on',()=>{
  const document=changed([]),track=prepareSurveyTrack(document.bundle,document.config);
  assert.deepEqual(track.chapters.map(chapter=>[chapter.id,chapter.mapSeconds,chapter.row]),[['first-segment',0,'start'],['second-segment',120,'row-1'],['third-segment',420,'row-3']]);
  const row=survey.bundle.anchor_rows.rows.find(candidate=>candidate.id==='row-1');
  assert.deepEqual(chapterLines(track,track.chapters[1]),{
    printed:'Second synthetic mark to third synthetic mark. Printed times 0002 and 0007. Clock label at the start 12:02 AM UTC.',
    counts:'1 killed and 1,200 injured in this segment.',
    opens:`Opens at 00:02 UTC on ${row.label}. Position: estimate.`,
    locator:'Printed in: Synthetic list, line 2.'});
  assert.equal(chapterIntroduction(authored.history),'Each chapter is one segment of the path, taken from Synthetic segment list. A chapter opens at the printed start of its segment, on a row that is pinned on the midline. The position there is an estimate.');
  assert.equal(chapterShownText(track.chapters[2]),'At this time: Third segment, printed times 0007 and 0010.');
  assert.equal(chapterShownText(null),'No chapter has opened at this time.');
  assert.match(injuredText(authored.history),/^The sources print different counts\. .*None is preferred\.$/);
  assert.equal(injuredText({injured:authored.history.injured.slice(0,1)}),'The count is shown with the place that prints it.');
});
test('a chapter stays until the next one opens and the two buttons step between openings',()=>{
  const document=changed([]),{chapters}=prepareSurveyTrack(document.bundle,document.config);
  const at=seconds=>chapterAt(chapters,seconds)?.id??null,step=(seconds,direction)=>adjacentChapter(chapters,seconds,direction)?.id??null;
  assert.deepEqual([0,119,120,419,420,600].map(at),['first-segment','first-segment','second-segment','second-segment','third-segment','third-segment']);
  assert.deepEqual([[0,-1],[0,1],[1,-1],[120,-1],[120,1],[420,1],[600,-1]].map(([seconds,direction])=>step(seconds,direction)),
    [null,'second-segment','first-segment','first-segment','third-segment',null,'third-segment']);
  const late=changed([{delete:['bundle','history','chapters',0]}]);
  late.bundle.history.chapters=late.bundle.history.chapters.filter(Boolean);
  assert.equal(chapterAt(prepareSurveyTrack(late.bundle,late.config).chapters,119),null);
});
test('each published chapter opens with the marker on a pinned row, as an estimate',()=>{
  const track=prepareSurveyTrack(bundle,config);
  assert.deepEqual(track.chapters.map(chapter=>[chapter.title,chapter.row]),[['Grady County','start'],['McClain County','row-3'],['Cleveland County','row-6'],['Oklahoma County','row-10']]);
  for(const chapter of track.chapters){
    const marker=markerAt(track,chapter.mapSeconds);
    assert.deepEqual([marker.row,marker.basis,marker.utc],[chapter.row,'estimate',chapter.utc.replace('Z','.000Z')],chapter.id);
    assert.doesNotMatch(Object.values(chapterLines(track,chapter)).join(' '),/observed|surveyed|measured|wind|width|F[0-5]\b/i,chapter.id);
  }
});
