import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {filterRecords, project, fitBounds, clampBounds, color, mapGroups, yearCoverage, readSearchLink, writeSearchLink, cataloguePreviewAsset} from '../web/atlas-model.mjs';

const records = [
  {id:'ncei:1',title:'A, Oklahoma',state:'OKLAHOMA',area:'CANADIAN',aliases:['El Reno'],rating:'EF3',year:2013,date:'2013-05-31',point:[-98,35],exhibit:'index.html'},
  {id:'ncei:2',title:'B, Oklahoma',state:'OKLAHOMA',area:'CANADIAN',aliases:[],rating:'F3',year:1950,date:'1950-05-31',point:[-98,35],exhibit:null},
  {id:'ncei:3',title:'C, Missouri',state:'MISSOURI',area:'JASPER',aliases:['Joplin'],rating:null,year:2011,date:'2011-05-22',point:null,exhibit:null},
];

test('shared search restores all combined filters and the selected record', () => {
  const filters = {query:'El Reno',year:'2013',rating:'EF3',state:'OKLAHOMA',exhibits:true};
  const url = new URL(writeSearchLink(filters, 'ncei:1'), 'https://example.com/atlas.html');
  const restored = readSearchLink(url.search, url.hash);
  assert.deepEqual(restored, {filters,recordId:'ncei:1'});
  assert.deepEqual(filterRecords(records, restored.filters).map(r => r.id), ['ncei:1']);
});

test('search links preserve literal symbols, accents and encoded fragments', () => {
  const query = "O'Brien + São & #50%?";
  const url = new URL(writeSearchLink({query}, 'source:a+b&c'), 'https://example.com/atlas.html');
  assert.equal(readSearchLink(url.search, url.hash).filters.query, query);
  assert.equal(readSearchLink(url.search, url.hash).recordId, 'source:a+b&c');
});

test('existing record bookmarks and a reset link remain compatible', () => {
  assert.equal(readSearchLink('', '#record=ncei%3A1').recordId, 'ncei:1');
  assert.equal(writeSearchLink(), '');
  assert.equal(writeSearchLink({exhibits:false}, 'ncei:1'), '#record=ncei%3A1');
  assert.equal(readSearchLink('', '#main').recordId, '');
  assert.deepEqual(filterRecords(records, readSearchLink().filters), filterRecords(records));
});

test('unknown filter values stay restrictive instead of silently showing everything', () => {
  for (const search of ['?year=2099','?rating=IF5','?state=UNKNOWN']) {
    const state = readSearchLink(search);
    assert.equal(filterRecords(records, state.filters).length, 0);
    assert.equal(writeSearchLink(state.filters), search);
  }
});

test('only the explicit exhibit flag filters to curated exhibits', () => {
  for (const search of ['?exhibits=0','?exhibits=false','?exhibits=','?unrelated=1']) {
    assert.equal(readSearchLink(search).filters.exhibits, false);
  }
  assert.equal(readSearchLink('?exhibits=1').filters.exhibits, true);
});

test('shared F and EF searches keep their distinct results', () => {
  for (const [rating,id] of [['F3','ncei:2'],['EF3','ncei:1']]) {
    const {filters} = readSearchLink(writeSearchLink({rating}));
    assert.deepEqual(filterRecords(records, filters).map(r => r.id), [id]);
  }
});
test('F3 and EF3 do not collapse into the same filter',() => {
  assert.deepEqual(filterRecords(records,{rating:'F3'}).map(r=>r.id),['ncei:2']);
  assert.deepEqual(filterRecords(records,{rating:'EF3'}).map(r=>r.id),['ncei:1']);
});
test('aliases and multiple literal terms search without replacing published titles',() => {
  assert.equal(filterRecords(records,{query:'EL RENO oklahoma'})[0].title,'A, Oklahoma');
  assert.equal(filterRecords(records,{query:'%'}).length,0);
});
test('combined filters, no matches, and exhibit availability remain separate',() => {
  assert.equal(filterRecords(records,{query:'Oklahoma',year:'2011'}).length,0);
  assert.deepEqual(filterRecords(records,{exhibits:true}).map(r=>r.id),['ncei:1']);
  assert.deepEqual(filterRecords(records,{rating:'unrated'}).map(r=>r.id),['ncei:3']);
});
test('missing coordinates remain searchable and cannot create a map marker',() => {
  assert.equal(filterRecords(records,{query:'Joplin'}).length,1);
  assert.equal(project(null),null);
  assert.equal(fitBounds([records[2]]),null);
});
test('projection preserves coordinate order and orientation',() => {
  assert.deepEqual(project([-180,90]),[0,0]);
  assert.deepEqual(project([180,-90]),[1080,540]);
  assert.equal(project([200,35]),null);
  assert.equal(project([NaN,35]),null);
  assert.equal(project([0,91]),null);
});
test('single and coincident positions retain a useful view extent',() => {
  const a = fitBounds([records[0]]),b = fitBounds([records[0],records[1]]);
  assert.deepEqual(a,b);
  assert.ok(a[2]>0 && a[3]>0);
  assert.equal(a[2]/a[3],2);
});
test('zoom and pan cannot move the entire map out of view',() => {
  assert.deepEqual(clampBounds([-999,-999,2000,1000]),[0,0,1080,540]);
  assert.deepEqual(clampBounds([2000,2000,12,6]),[1068,534,12,6]);
});
test('unrated is visually distinct from category zero',() => {
  assert.notEqual(color(null),color('EF0'));
  assert.notEqual(color('EFU'),color('F0'));
});

test('map groups conserve visible records and retain unlocated results',()=>{
  const summary=mapGroups(records,[0,0,1080,540]);
  assert.equal(summary.located,2);
  assert.equal(summary.visible,2);
  assert.equal(summary.unlocated,1);
  assert.equal(summary.groups.length,1);
  assert.deepEqual(summary.groups[0].records.map(r=>r.id),['ncei:1','ncei:2']);
  assert.equal(mapGroups(records,[0,0,12,6]).visible,0);
});

test('a large catalogue has a bounded number of rendered groups',()=>{
  const large=Array.from({length:150000},(_,i)=>({...records[0],id:String(i),point:[-180+(i%3600)/10,-90+Math.floor(i/3600)]}));
  const summary=mapGroups(large,[0,0,1080,540]);
  assert.ok(summary.groups.length<=48*24);
  assert.equal(summary.groups.reduce((n,g)=>n+g.records.length,0),large.length);
  assert.equal(summary.visible,large.length);
  assert.ok(fitBounds(large).every(Number.isFinite));
});

test('right and bottom boundary points remain inside the bounded grid',()=>{
  const summary=mapGroups([{...records[0],point:[180,-90]}],[0,0,1080,540]);
  assert.equal(summary.groups[0].key,'47:23');
  assert.throws(()=>mapGroups(records,[0,0,0,1]),RangeError);
});

test('coverage never joins missing years into an apparent continuous range',()=>{
  assert.equal(yearCoverage(['1950','2011','2013']),'1950, 2011, 2013');
  assert.equal(yearCoverage([1950,1952,1951,1955]),'1950 to 1952, 1955');
});

// Exercise the published fourteen-record contract in the existing CI entry.
import './catalogue-dossier-discovery.test.mjs';


test('catalogue previews use only accepted full-frame reading versions of exact originals',async()=>{
  const photos=JSON.parse(await readFile(new URL('../exhibits/el-reno-2013/storm-photos.json',import.meta.url),'utf8'));
  const expected=[
    ['storm-1','assets/el-reno-2013/storm01.jpg','assets/el-reno-2013/storm01-640.jpg',32967,'6f5c7b7cef4923cdce231c13aa7e18544a2adc20716f656e5b1d46fbc658315f'],
    ['storm-2','assets/el-reno-2013/storm02.jpg','assets/el-reno-2013/storm02-640.jpg',33340,'df83a1047f0db6a0b3c78fb7e8fdbce8540f9556afabdecfd64ec87dd446ae57'],
  ];
  for(const [id,asset,preview,bytes,sha256] of expected){
    const original=photos.find(photo=>photo.id===id),version=original.reading_versions.find(item=>item.width===640);
    assert.equal(original.file,asset);assert.equal(version.file,preview);
    assert.equal(version.original_sha256,original.sha256);assert.equal(version.sha256,sha256);assert.equal(version.bytes,bytes);
    assert.match(version.changes,/Full frame.*No crop or generated image content/);
    const full=await readFile(new URL('../web/'+asset,import.meta.url));
    const reading=await readFile(new URL('../web/'+preview,import.meta.url));
    assert.equal(createHash('sha256').update(full).digest('hex'),original.sha256);
    assert.equal(reading.length,bytes);assert.equal(createHash('sha256').update(reading).digest('hex'),sha256);
    const photo=Object.freeze({asset,sha256:original.sha256,source:original.source,credit:original.credit});
    assert.equal(cataloguePreviewAsset(photo),preview);
    assert.equal(cataloguePreviewAsset({...photo,sha256:'0'.repeat(64)}),asset);
    assert.equal(cataloguePreviewAsset({...photo,asset:preview}),preview);
  }
});

test('unrecognized media and every source/rights object retain their original identity',async()=>{
  const raw=await readFile(new URL('../web/catalogue/media.json',import.meta.url));
  assert.equal(createHash('sha256').update(raw).digest('hex'),'76f8974be354138d0d515dccb17071be43c754492f68eaa5e59acfba60f75088');
  const media=JSON.parse(raw),before=structuredClone(media);
  for(const collection of Object.values(media.records))for(const photo of collection.photos){
    const preview=cataloguePreviewAsset(photo);
    if(!['storm-1','storm-2'].includes(photo.id))assert.equal(preview,photo.asset);
  }
  for(const asset of ['assets/el-reno-2013/nolte-231037-full.jpg','assets/el-reno-2013/nolte-231059-full.jpg',
    'assets/el-reno-2013/nolte-231202-full.jpg','assets/el-reno-2013/231255.jpg','assets/example/unknown.jpg'])
    assert.equal(cataloguePreviewAsset({asset,sha256:'0'.repeat(64)}),asset);
  assert.deepEqual(media,before);
});
