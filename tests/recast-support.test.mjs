import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {rewordedOnly} from './browser/recast-support.mjs';

const row={id:'storm-photo',title:'A three-minute alert at 5:11 p.m.',url:'https://example.org/a-1',
 status:{rights:'links_only'},time:{capture:{reported:'May 22, 2011; hour unknown'},alignment:null,video:null},
 place:{basis:'Source text only; no point.',coordinates:null,role:'reported'},transformation:{alt:'A north-facing wall.',width:800}};

test('a recast may reword prose and nothing beside it',()=>{
 const change=(edit)=>{const copy=structuredClone(row);edit(copy);return copy;};
 assert.ok(rewordedOnly(row,structuredClone(row)));
 assert.ok(rewordedOnly(row,change(copy=>{
  copy.title='An alert of three minutes at 5:11 p.m.';copy.place.basis='Source text only, with no point.';copy.transformation.alt='A wall that faces north.';
 })));
 const refused={
  'another number':copy=>{copy.title='A three-minute alert at 5:12 p.m.';},
  'an emptied sentence':copy=>{copy.place.basis='';},
  'another identifier':copy=>{copy.id='storm-photograph';},
  'another link':copy=>{copy.url='https://example.org/a-2';},
  'another status':copy=>{copy.status.rights='permitted_hosting';},
  'a reworded reported value':copy=>{copy.time.capture.reported='May 22, 2011, hour unknown';},
  'another place role':copy=>{copy.place.role='registered';},
  'an added point':copy=>{copy.place.coordinates=[1,2];},
  'another width':copy=>{copy.transformation.width=801;},
  'a number as text':copy=>{copy.transformation.width='800';},
  'a new field':copy=>{copy.limits='None.';},
  'a lost field':copy=>{delete copy.title;}
 };
 for(const[label,edit]of Object.entries(refused))assert.equal(rewordedOnly(row,change(edit)),false,label);
 assert.equal(rewordedOnly([row],[row,row]),false,'another row');
 assert.equal(rewordedOnly([row],{0:row}),false,'an object in place of a list');
});
