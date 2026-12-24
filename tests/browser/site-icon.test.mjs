import test from 'node:test';
import assert from 'node:assert/strict';
import {fixture,base} from './harness.mjs';

const ROUTES=['atlas','index','joplin','blackwell','tuscaloosa','moore','udall','greensburg','bridge-creek-moore','dossier','coverage',
  'reconstruction','survey','radar-source','study','wind','japan','china','curator'];

// Without an icon link a browser asks for /favicon.ico at the root of the host, which the
// published site does not have. A browser makes that request outside the page's own network
// events, so the link on every page is the guard here. The failed request check covers what
// the page itself loads. A request a navigation cancels, such as a poster image still loading
// at the next page.goto, is not a failure of the page and is left out.
test('Every museum page names an icon the site serves and loads with no failed request',async t=>{
  const page=await fixture(t,{viewport:{width:390,height:844},javaScriptEnabled:false});
  const failures=[];
  page.on('response',response=>{const url=new URL(response.url());
    if(url.origin===base&&response.status()>=400)failures.push(url.pathname+' '+response.status());});
  page.on('requestfailed',request=>{const url=new URL(request.url()),reason=request.failure()?.errorText??'';
    if(url.origin===base&&!/abort|cancel/i.test(reason))failures.push(url.pathname+' '+reason);});
  for(const route of ROUTES){
    await page.goto(base+'/'+route+'.html',{waitUntil:'load'});
    const icons=await page.locator('head link[rel="icon"]').evaluateAll(links=>links.map(link=>[link.href,link.type]));
    assert.deepEqual(icons,[[base+'/favicon.svg','image/svg+xml']],route);
  }
  const icon=await page.request.get(base+'/favicon.svg');
  assert.equal(icon.status(),200);
  assert.equal(icon.headers()['content-type'],'image/svg+xml');
  assert.deepEqual(failures,[]);
});

// The icon is a black field with a white mark and a gray edge, so it reads on light and
// dark browser chrome alike. Draw it at tab size on both and read the pixels back.
test('The Atlas icon keeps its black field and white mark on light and dark backgrounds',async t=>{
  const page=await fixture(t,{viewport:{width:200,height:100}});
  await page.goto(base+'/favicon.svg');
  const samples=await page.evaluate(async src=>{
    const image=new Image();image.src=src;await image.decode();
    const read=background=>{
      const canvas=document.createElementNS('http://www.w3.org/1999/xhtml','canvas');canvas.width=canvas.height=32;
      const context=canvas.getContext('2d');context.fillStyle=background;context.fillRect(0,0,32,32);
      context.drawImage(image,0,0,32,32);
      const at=(x,y)=>[...context.getImageData(x,y,1,1).data.slice(0,3)];
      // The 64 unit viewBox drawn at 32 px: the top bar covers y 6.25 to 8.75 from x 5 to 27,
      // the pixel at x 6, y 26 is open field clear of every bar, and the corner lies outside the rounded field.
      return {mark:at(16,7),field:at(6,26),corner:at(0,0)};
    };
    return {light:read('#ffffff'),dark:read('#000000'),width:image.naturalWidth};
  },base+'/favicon.svg');
  assert.ok(samples.width>0,JSON.stringify(samples));
  for(const side of ['light','dark']){
    const {mark,field,corner}=samples[side],message=side+' '+JSON.stringify(samples[side]);
    assert.ok(mark.every(value=>value>=230),'The mark stays white: '+message);
    assert.ok(field.every(value=>value<=25),'The field stays black: '+message);
    // The rounded corner shows the background, so the icon keeps its own shape on either side.
    assert.deepEqual(corner,side==='light'?[255,255,255]:[0,0,0],'The corner shows the background: '+message);
  }
});
