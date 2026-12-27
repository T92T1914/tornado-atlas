import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdir, readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {fixture, base} from './harness.mjs';
import {readDossierDownload} from './dossier-download-helper.mjs';
import {movedNotesOnly, rewordedOnly} from './recast-support.mjs';
import {spacedOnly} from './spacing-support.mjs';

const oldFile = 'archive/joplin-2011-c080b55cf2dfa5efc278.json';
const eastId = 'intake-nist-east-middle-refuge-2014';
const highId = 'intake-nist-high-school-refuge-2014';
const beforeContextBytes = await readFile(new URL('../../web/archive/joplin-2011-30b168fee88e544e1ecd.json', import.meta.url));
assert.equal(createHash('sha256').update(beforeContextBytes).digest('hex'), 'c46521edf5006a26d2b41bae294a0096b36169330d5183ddc427df1cb0964be9');
const beforeContext = JSON.parse(beforeContextBytes.toString('utf8'));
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
async function open(page, suffix = '') {
  await page.goto(base + '/dossier.html' + suffix);
  await ready(page);
}
async function navigate(page, action) {
  const pending = page.waitForEvent('framenavigated', frame => frame === page.mainFrame());
  await action();
  await pending;
  await ready(page);
}

for (const width of [308, 390, 1280]) for (const appearance of ['dark', 'light']) {
  test(`school refuge discovery and source journey ${width} ${appearance}`, async t => {
    const page = await fixture(t, {viewport: {width, height: 900}, acceptDownloads: true});
    const requests = [];
    page.on('request', request => requests.push(request.url()));
    await open(page);
    await page.locator('#reading-appearance').selectOption(appearance);
    await page.getByRole('searchbox', {name: 'Search dossiers'}).fill('school refuge');
    await navigate(page, () => page.getByRole('button', {name: 'Search', exact: true}).click());
    assert.equal(await page.locator('.archive-grid .archive-card').count(), 1);
    await navigate(page, () => page.getByRole('link', {name: 'Open evidence dossier', exact: true}).click());
    const east = page.locator('#observation-' + eastId);
    const high = page.locator('#observation-' + highId);
    assert.match(await east.textContent(), /school was unoccupied/);
    assert.match(await east.textContent(), /likely explanation/);
    assert.match(await high.textContent(), /whether anyone sheltered there/);
    assert.equal(await page.locator('h1').textContent(), 'Joplin, Missouri · May 22, 2011');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    assert.equal(requests.some(url => /ncei-|catalogue\/|data\.json|govinfo|\.png|\.jpg/.test(url)), false);
    const {dossier:exported} = await readDossierDownload(page);
    assert.equal(exported.provenance.publication_review.reviewer_kind, 'agent');
    const observed = exported.observations.find(row => row.id === eastId);
    assert.equal(observed.status.rights, 'links_only');
    assert.equal(observed.time.alignment, null);
    assert.equal(observed.place.coordinates, null);
    for (const field of ['records', 'observations', 'reconstruction']) {
      assert.deepEqual(reviewed[field], beforeContext[field], `The interview does not replace prior ${field}`);
    }
    assert.deepEqual(reviewed.sources.filter(row => !['nist-investigation-photo', 'nist-hospital-envelope', 'nist-home-depot-roof', 'nist-joplin-radar-sequence'].includes(row.id)), beforeContext.sources);
    assert.deepEqual(reviewed.sources.map(row => row.id), [...beforeContext.sources.map(row => row.id), 'nist-investigation-photo', 'nist-hospital-envelope', 'nist-home-depot-roof', 'nist-joplin-radar-sequence']);
    assert.deepEqual(reviewed.media.map(row => row.id), ['nist-joplin-survivor-interview', 'nist-west-tower', 'nist-west-tower-south-windows', 'nist-home-depot-roof', 'nist-joplin-radar-sequence']);
    for (const field of ['observations', 'sources', 'media', 'creators']) {
      const retainedIds = new Set(reviewed[field].map(row => row.id));
      const established = spaced[field].filter(row => retainedIds.has(row.id));
      assert.ok(spacedOnly(reviewed[field], established), `Only inserted spaces separate the established ${field} records`);
      const reworded = recast[field].filter(row => retainedIds.has(row.id));
      assert.ok(rewordedOnly(established, reworded), `Only reworded prose separates the current ${field} records`);
      const noted = moved[field].filter(row => retainedIds.has(row.id));
      assert.ok(movedNotesOnly(reworded, noted), `Only reworded prose and moved notes separate the later ${field} records`);
      assert.deepEqual(exported[field].filter(row => retainedIds.has(row.id)), noted,
        `The current download preserves every complete established ${field} record`);
    }
    assert.deepEqual(exported.records, notedRecords, 'The download includes the exact reviewed initial Newton segment');
    assert.ok(rewordedOnly(reviewed.records, exported.records.slice(1)), 'Only a reworded note separates both earlier associations');
    assert.deepEqual(exported.reconstruction, moved.reconstruction);
    assert.deepEqual({...exported.reconstruction, limits: null}, {...reviewed.reconstruction, limits: null}, 'Only the limit of the reconstruction reads another way');
    assert.deepEqual(exported.routes.slice(0, reviewed.routes.length), reviewed.routes);
    const interview = exported.media[0];
    assert.equal(interview.source_id, 'nist-investigation-photo');
    assert.equal(interview.kind, 'photograph');
    assert.equal(interview.url, 'https://www.nist.gov/sites/default/files/images/2018/10/12/joplin.jpg');
    assert.equal(interview.transformation.asset, 'assets/joplin-2011/nist-interview.jpg');
    assert.equal(interview.transformation.sha256, '64fc398f1a1de2b359fca67b9ace89dc639e98397130472b779a80bd7305cd1c');
    assert.deepEqual([interview.transformation.width, interview.transformation.height], [288, 216]);
    assert.deepEqual(interview.status, {intake: 'published', assertion: 'source_reported', temporal: 'unregistered',
      spatial: 'unregistered', availability: 'reviewed_available', rights: 'permitted_hosting'});
    for (const key of ['event', 'capture', 'publication', 'video', 'alignment']) assert.equal(interview.time[key], null);
    assert.equal(interview.place.coordinates, null);
    assert.deepEqual(reviewed.creators.filter(row=>row.id!=='noaa-radar'), [{id: 'nist', name: 'National Institute of Standards and Technology',
      basis: 'The original NIST investigation overview credits the survivor-interview photograph to NIST. Individual photographer and subjects are not identified in that caption.'}]);

    await navigate(page, () => east.getByRole('link', {name: 'Inspect the source card'}).click());
    const source = page.locator('#source-nist-school-refuge');
    assert.match(await source.textContent(), /PDF pages 274 to 277/);
    assert.match(await source.textContent(), /copyrighted 2007 school plan/);
    assert.match(await source.textContent(), /No human review/);
    assert.match(await source.textContent(), /Evidence drawn from this source Link to source card/);
    assert.match(await source.getByRole('link', {name: 'Read original source', exact: true}).getAttribute('href'), /govinfo\.gov\/content\/pkg\/.*#page=274$/);
    await source.getByRole('link', {name: 'Evidence drawn from this source'}).focus();
    assert.equal(await source.getByRole('link', {name: 'Evidence drawn from this source'}).evaluate(el => el === document.activeElement), true);
    await page.reload();
    await ready(page);
    assert.equal(await page.locator('[id^="observation-intake-nist-"]').count(), 2);
    await page.goBack();
    await ready(page);
    assert.ok(await page.locator('#observation-watch').count());
    // The chapter is static HTML, so use its content rather than the dossier's
    // asynchronous readiness marker to establish that navigation completed.
    await page.getByRole('link', {name: 'School refuge case comparison', exact: true}).click();
    await page.locator('#school-refuge').waitFor();
    assert.match(await page.locator('#school-refuge').textContent(), /historical building performance evidence/);
    await page.getByRole('link', {name: 'Inspect the High School finding and the missing occupancy evidence', exact: true}).click();
    await ready(page);
    await page.locator('#observation-' + highId).waitFor();
    await page.addStyleTag({content: 'body { font-size: 200%; }'});
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    if (process.env.ATLAS_SCREENSHOT_DIR) {
      await mkdir(process.env.ATLAS_SCREENSHOT_DIR, {recursive: true});
      await page.screenshot({path: path.join(process.env.ATLAS_SCREENSHOT_DIR, `school-refuge-${width}-${appearance}.png`), fullPage: true});
    }
    const oldResponse = await page.request.get(base + '/' + oldFile);
    assert.equal(oldResponse.ok(), true);
    const old = await oldResponse.json();
    assert.equal(old.id, 'joplin-2011');
    assert.equal(old.observations.some(row => row.id === eastId), false);
    assert.equal(old.observations.find(row => row.id === 'touchdown').time.event.precision, 'approximate_minute');
  });
}

test('new dossier failure preserves retry and original source history', async t => {
  const page = await fixture(t);
  let fail = true;
  await page.route('**/archive/joplin-2011-*.json', route => fail && !route.request().url().endsWith(oldFile)
    ? route.fulfill({status: 503, body: 'Unavailable'}) : route.continue());
  await page.goto(base + '/dossier.html?event=joplin-2011');
  await page.waitForFunction(() => document.body?.dataset.ready === 'error');
  assert.equal(await page.locator('h1').textContent(), 'Evidence unavailable');
  assert.equal(await page.locator('[id^="observation-intake-nist-"]').count(), 0);
  assert.equal((await page.request.get(base + '/' + oldFile)).ok(), true);
  fail = false;
  await navigate(page, () => page.getByRole('link', {name: 'Retry this view'}).click());
  assert.equal(await page.locator('[id^="observation-intake-nist-"]').count(), 2);
});
