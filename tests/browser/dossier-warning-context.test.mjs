import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {fixture, base} from './harness.mjs';
import {readDossierDownload} from './dossier-download-helper.mjs';
import {movedNotesOnly, rewordedOnly} from './recast-support.mjs';
import {spacedOnly} from './spacing-support.mjs';

const id = 'intake-nws-local-siren-warning-distinction-2011';
const oldFile = 'archive/joplin-2011-8d3c839b9f9dafb8ff79.json';
const oldHash = '61d5e67f3392e69ed4a19d3b76df4144219aee9e03c783ce1e540918315c6b4a';
const report = 'https://www.weather.gov/media/publications/assessments/Joplin_tornado.pdf';
const reviewedBytes = await readFile(new URL('../../web/archive/joplin-2011-47a506c259e731b4c8e8.json', import.meta.url));
assert.equal(createHash('sha256').update(reviewedBytes).digest('hex'), '4515786871b2e983092685ffcf9bc327fa15874fd8dc455af0f3f62f2b3188f9');
const reviewed = JSON.parse(reviewedBytes.toString('utf8'));
// A later spacing edge put back extraction spaces in a few established rows.
// It differs from the reviewed one by inserted spaces only.
const spacedBytes = await readFile(new URL('../../web/archive/joplin-2011-bbea762ba1a842484b4f.json', import.meta.url));
assert.equal(createHash('sha256').update(spacedBytes).digest('hex'), 'b9eabfcd3d794e438f7c43d5bc8618ce04685aa24bf0bf4c0dff2b2ec604f5a0');
const spaced = JSON.parse(spacedBytes.toString('utf8'));
// The version after it is a wording recast. Beside the museum's own prose the spaced version and the recast hold the same values,
// and each reworded sentence keeps its numbers.
const recastBytes = await readFile(new URL('../../web/archive/joplin-2011-c580b983243cd30eee54.json', import.meta.url));
assert.equal(createHash('sha256').update(recastBytes).digest('hex'), 'a8cabeec87bd10cb2e5bfb1106827c040b0faf5b7c3a3e505aa0bd1ef1055a88');
const recast = JSON.parse(recastBytes.toString('utf8'));
// Exact reviewed three-segment continuation; earlier two-record publications stay pinned above.
const currentPublicationBytes = await readFile(new URL('../../web/archive/joplin-2011-287b0f5e3036c9f76549.json', import.meta.url));
assert.equal(createHash('sha256').update(currentPublicationBytes).digest('hex'), '9133b8b962c879c395a9125e78567d47dae2cd8c5f4b221b8da06ebbf0c52dc0');
const currentRecords = JSON.parse(currentPublicationBytes.toString('utf8')).records;
assert.deepEqual(currentRecords.map(row => row.id), ['ncei:296616', 'ncei:296617', 'ncei:296620']);
assert.deepEqual(currentRecords.slice(1), reviewed.records);
assert.deepEqual(currentRecords[0], {
  "id": "ncei:296616",
  "basis": "NCEI event narrative explicitly identifies this northern Newton County segment as the beginning of the EF5 tornado that impacted Joplin. Its endpoint and reported end time match the beginning of Jasper County record ncei:296617 in the same episode. The association preserves this segment\u2019s EF2 rating and does not merge source records.",
  "status": "reviewed_association",
  "alternatives": []
});
// A later version rewords the note that ties one of the three records to the storm. The record
// rows are held to its exact bytes, and nothing else in them differs from the continuation above.
// The versions after it leave the record rows as they are, so the download still equals them.
const notesBytes = await readFile(new URL('../../web/archive/joplin-2011-14ed0ee9ce58cc2cd7be.json', import.meta.url));
assert.equal(createHash('sha256').update(notesBytes).digest('hex'), '226e6ce86cf67f0c3eeb6b4d656cb660fbf062ced9323fb7329259dd49031b47');
const notedRecords = JSON.parse(notesBytes.toString('utf8')).records;
assert.ok(rewordedOnly(currentRecords, notedRecords), 'Only a reworded note separates the association records');
assert.deepEqual(currentRecords.filter((row, index) => row.basis !== notedRecords[index].basis).map(row => row.id), ['ncei:296617']);
// The version after those moves the museum's own notes out of the reported times and places into the
// basis notes beside them. The rows are held to its exact bytes. The version after it leaves the four
// lists read below as they are, so the download still equals them.
const movedBytes = await readFile(new URL('../../web/archive/joplin-2011-09d52d18a513473b5853.json', import.meta.url));
assert.equal(createHash('sha256').update(movedBytes).digest('hex'), 'c42f606973f689d777e297342ba1866e3a4f67a5a920359b455d0ce963fa3c22');
const moved = JSON.parse(movedBytes.toString('utf8'));

async function ready(page) {
  await page.waitForFunction(() => document.body?.dataset.ready === 'true');
}

for (const width of [308, 390, 768, 1280]) {
  test(`first-siren warning context source journey ${width}`, async t => {
    const page = await fixture(t, {viewport: {width, height: 900}, acceptDownloads: true});
    const requests = [];
    page.on('request', request => requests.push({url: request.url(),
      type: request.resourceType(), referrer: request.headers()['referer'] || ''}));
    await page.goto(base + '/joplin.html#warning-context');
    const note = page.locator('#warning-context');
    await note.waitFor();
    assert.match(await note.textContent(), /5:11 p.m. CDT/);
    assert.match(await note.textContent(), /different storm/);
    assert.match(await note.textContent(), /selected historical interviews/);
    assert.equal(await note.getByRole('link', {name: 'Original report, printed page 13'}).getAttribute('href'), report + '#page=19');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);

    const beforeDossier = requests.length;
    await note.getByRole('link', {name: 'Inspect the distinction about the first siren and its limits'}).click();
    await ready(page);
    assert.equal(new URL(page.url()).searchParams.get('observation'), id);
    const card = page.locator('#observation-' + id);
    assert.equal(await page.locator('[id^="observation-"]').count(), 1);
    assert.match(await card.textContent(), /funnel cloud reports west of Joplin/);
    assert.match(await card.textContent(), /warning 30/);
    assert.match(await card.textContent(), /not an independently reconstructed alert chain/);
    assert.match(await card.textContent(), /no individual reception time or video alignment/);
    assert.match(await card.textContent(), /Current siren policy was not investigated/);
    assert.match(await card.textContent(), /source reported/);
    assert.equal(await card.locator(':scope > dl > dt:has-text("Time") + dd').textContent(),'not established');
    assert.equal(await card.locator(':scope > dl > dt:has-text("Place") + dd').textContent(),'tie to the map not established');
    const actionRequests = requests.slice(beforeDossier);
    const dossierRequests = actionRequests.map(request => request.url).filter(url => url.endsWith('.json'));
    assert.equal(dossierRequests.length, 3);
    assert.ok(dossierRequests.some(url => url.endsWith('/archive/index.json')));
    assert.ok(dossierRequests.some(url => /\/archive\/joplin-2011-[a-f0-9]{20}\.json$/.test(url)));
    assert.ok(dossierRequests.some(url => /\/archive\/joplin-2011-history-[a-f0-9]{20}\.json$/.test(url)));
    // Scrolling to click the chapter link can trigger its retained lazy images.
    // Their initiating document is separate from the selected dossier's loading.
    const unexpected = actionRequests.filter(request => {
      const chapterImage = request.type === 'image' && request.referrer === base + '/joplin.html';
      return !chapterImage && /catalogue\/|data\.json|\.pdf|\.png|\.jpg/.test(new URL(request.url).pathname);
    });
    assert.deepEqual(unexpected, [], 'Unexpected dossier media or catalogue requests');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);

    const {dossier:current} = await readDossierDownload(page);
    const item = current.observations.find(row => row.id === id);
    assert.equal(reviewed.observations.length, 11);
    assert.equal(current.sources.filter(source => source.id === 'nws-assessment').length, 1);
    assert.equal(item.source_id, 'nws-assessment');
    assert.equal(item.time.alignment, null);
    assert.equal(item.time.event, null);
    assert.equal(item.place.coordinates, null);
    assert.equal(item.status.rights, 'links_only');
    assert.equal(current.provenance.publication_review.reviewer_kind, 'agent');
    const oldResponse = await page.request.get(base + '/' + oldFile);
    assert.equal(oldResponse.ok(), true);
    const oldBytes = await oldResponse.body();
    assert.equal(createHash('sha256').update(oldBytes).digest('hex'), oldHash);
    const old = JSON.parse(oldBytes.toString('utf8'));
    assert.deepEqual(reviewed.observations.slice(0, 10), old.observations);
    assert.equal(reviewed.observations[10].id, id);
    assert.ok(movedNotesOnly(old.observations, current.observations.slice(0, 10)), 'Only reworded prose and moved notes separate the first ten');
    assert.deepEqual(current.records, notedRecords, 'The download includes the exact reviewed initial Newton segment');
    assert.ok(rewordedOnly(old.records, current.records.slice(1)), 'Only a reworded note separates both earlier associations');
    assert.deepEqual(current.reconstruction, moved.reconstruction);
    assert.deepEqual({...current.reconstruction, limits: null}, {...old.reconstruction, limits: null}, 'Only the limit of the reconstruction reads another way');
    assert.deepEqual(reviewed.routes, [...old.routes, {
      href: 'joplin.html#hospital-envelope', label: 'Hospital frame, windows and loss of function'}, {
      href: 'joplin.html#roof-bracing', label: 'How roof loss removed wall support'}, {
      href: 'joplin.html#radar-reading', label: 'What radar measured above the damage layer'}]);
    assert.deepEqual(reviewed.creators.filter(row=>row.id!=='noaa-radar'), [...old.creators, {id: 'nist', name: 'National Institute of Standards and Technology',
      basis: 'The original NIST investigation overview credits the survivor-interview photograph to NIST. Individual photographer and subjects are not identified in that caption.'}]);
    assert.equal(current.creators.filter(row=>row.id==='noaa-radar').length,1);
    const addedMedia = ['nist-joplin-survivor-interview', 'nist-west-tower', 'nist-west-tower-south-windows', 'nist-home-depot-roof', 'nist-joplin-radar-sequence'];
    assert.deepEqual(reviewed.media.filter(row => !addedMedia.includes(row.id)), old.media);
    assert.deepEqual(reviewed.media.map(row => row.id), [...old.media.map(row => row.id), ...addedMedia]);
    for (const field of ['observations', 'sources', 'media', 'creators']) {
      const retainedIds = new Set(reviewed[field].map(row => row.id));
      const established = spaced[field].filter(row => retainedIds.has(row.id));
      assert.ok(spacedOnly(reviewed[field], established), `Only inserted spaces separate the established ${field} records`);
      const reworded = recast[field].filter(row => retainedIds.has(row.id));
      assert.ok(rewordedOnly(established, reworded), `Only reworded prose separates the current ${field} records`);
      const noted = moved[field].filter(row => retainedIds.has(row.id));
      assert.ok(movedNotesOnly(reworded, noted), `Only reworded prose and moved notes separate the later ${field} records`);
      assert.deepEqual(current[field].filter(row => retainedIds.has(row.id)), noted,
        `The current download preserves every complete established ${field} record`);
    }
    assert.deepEqual(current.routes.slice(0, reviewed.routes.length), reviewed.routes);
    const interview = current.media.find(row => row.id === 'nist-joplin-survivor-interview');
    assert.equal(interview.source_id, 'nist-investigation-photo');
    assert.equal(interview.url, 'https://www.nist.gov/sites/default/files/images/2018/10/12/joplin.jpg');
    assert.equal(interview.kind, 'photograph');
    assert.deepEqual(interview.status, {intake: 'published', assertion: 'source_reported', temporal: 'unregistered',
      spatial: 'unregistered', availability: 'reviewed_available', rights: 'permitted_hosting'});
    for (const key of ['event', 'capture', 'publication', 'video', 'alignment']) assert.equal(interview.time[key], null);
    assert.equal(interview.place.coordinates, null);

    const observationLocation=page.url();
    const sourceLink=card.getByRole('link',{name:'Inspect the source card',exact:true});
    const sourceLocation=new URL(await sourceLink.getAttribute('href'));
    assert.equal(sourceLocation.origin,new URL(base).origin);
    assert.equal(sourceLocation.searchParams.get('event'),'joplin-2011');
    assert.equal(sourceLocation.searchParams.get('source'),'nws-assessment');
    assert.equal(sourceLocation.searchParams.has('observation'),false);
    const expectedSourceIds=current.observations.filter(row=>row.source_id==='nws-assessment').map(row=>'observation-'+row.id).sort();
    assert.equal(expectedSourceIds.length,9);
    const sourceReady=page.waitForFunction(({expected})=>{
      const q=new URLSearchParams(location.search);
      const actual=[...document.querySelectorAll('[id^="observation-"]')].map(node=>node.id).sort();
      return q.get('event')==='joplin-2011'&&q.get('source')==='nws-assessment'&&!q.has('observation')&&document.body?.dataset.ready==='true'&&JSON.stringify(actual)===JSON.stringify(expected);
    },{expected:expectedSourceIds});
    // Keep the readiness rejection handled while native navigation is in flight.
    // The original promise is awaited below and still fails this test.
    let sourceSettled=false;sourceReady.then(()=>{sourceSettled=true;},()=>{});
    if(width===390){
      let release;const held=new Promise(resolve=>{release=resolve;});
      const documentURL=new URL(sourceLocation);documentURL.hash='';
      await page.route(documentURL.href,async route=>{await held;await route.continue();},{times:1});
      // Inspect the preceding document before starting held navigation. Browser
      // evaluation during pending document navigation can itself await commit.
      const preceding=await page.evaluate(()=>({ready:document.body?.dataset.ready,observation:new URLSearchParams(location.search).get('observation'),source:new URLSearchParams(location.search).get('source'),observations:document.querySelectorAll('[id^="observation-"]').length}));
      assert.deepEqual(preceding,{ready:'true',observation:id,source:null,observations:1});
      const request=page.waitForRequest(row=>row.isNavigationRequest()&&row.url()===documentURL.href,{timeout:10000});
      const navigation=sourceLink.click();navigation.catch(()=>{});
      try{
        await request;
        assert.equal(sourceSettled,false,'The old ready observation document cannot satisfy source-route readiness');
        t.diagnostic('DELAYED_SOURCE_ROUTE_BARRIER '+JSON.stringify({preceding,source_ready_settled:false,expected_source_observations:expectedSourceIds.length}));
      }finally{release();}
      await navigation;
    }else await sourceLink.click();
    await sourceReady;
    await ready(page);
    const source = page.locator('#source-nws-assessment');
    assert.match(await source.textContent(), /PDF pages 17, 18 and 19/);
    assert.match(await source.textContent(), /not a visual review of the full report/);
    assert.match(await source.textContent(), /Metadata and credited links only/);
    assert.equal(await source.getByRole('link', {name: 'Read original source', exact: true}).getAttribute('href'), report);
    assert.equal(await page.locator('#observation-' + id).count(), 1);
    assert.ok(await page.locator('#observation-first-siren').count());
    assert.ok(await page.locator('#observation-intake-nws-siren-cessation-2011').count());
    await Promise.all([page.waitForURL(observationLocation,{waitUntil:'load'}),page.goBack()]);
    await ready(page);
    assert.equal(new URL(page.url()).searchParams.get('observation'), id);
    assert.equal(await page.locator('[id^="observation-"]').count(), 1);
    await page.reload();
    await ready(page);
    assert.equal(await page.locator('#observation-' + id).count(), 1);
    await page.addStyleTag({content: 'body { font-size: 200%; }'});
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  });
}
