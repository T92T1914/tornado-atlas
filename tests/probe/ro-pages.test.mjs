// A probe for one WebKit failure, kept on its own branch and never merged.
// Opens each page the catalogue dossier test reaches and lets it settle, so the
// ResizeObserver trace sees every observer the page mounts once loading ends.
import {test} from 'node:test';
import {fixture,base} from '../browser/harness.mjs';

const pages=['atlas.html?layer=local&exhibits=1&panel=list','index.html','tuscaloosa.html','joplin.html','blackwell.html','moore.html','udall.html'];
for(const width of [1280,320])for(const name of pages)test(`settle ${name} at ${width}`,{timeout:30000},async t=>{
  const page=await fixture(t,{viewport:{width,height:1000},reducedMotion:'reduce'});
  await page.goto(base+'/'+name,{waitUntil:'load'});
  await page.waitForTimeout(3000);
  for(const theme of ['light','dark']){
    const select=page.locator('#reading-appearance');
    if(await select.count()){await select.selectOption(theme);await page.waitForTimeout(600);}
  }
});
