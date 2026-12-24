// A wording recast replaces phrases of the museum's own prose in a dossier.
// True when after equals before at every depth, except that a sentence under
// one of these reader prose keys may read another way with the same numbers in
// the same order. An identifier, a link, a status, a role, a clock value and
// a reported value have to stay as they are. It cannot judge words. A month,
// a name or a number written out can change and still pass, so a caller also
// holds the newer version to its exact bytes.
const PROSE=new Set(['access','account','alt','basis','coverage','limits','locator','publication','review','revision','rights','title','unreviewed']);
const numbers=text=>JSON.stringify(text.match(/\d+/g)??[]);
export function rewordedOnly(before,after,key=''){
 if(typeof before==='string'&&typeof after==='string')
  return before===after||PROSE.has(key)&&/\S\s+\S/.test(before)&&/\S\s+\S/.test(after)&&numbers(before)===numbers(after);
 if(Array.isArray(before))return Array.isArray(after)&&after.length===before.length&&before.every((value,index)=>rewordedOnly(value,after[index]));
 if(before&&typeof before==='object'){
  if(!after||typeof after!=='object'||Array.isArray(after))return false;
  const keys=Object.keys(before);
  return Object.keys(after).length===keys.length&&keys.every(name=>Object.hasOwn(after,name)&&rewordedOnly(before[name],after[name],name));
 }
 return Object.is(before,after);
}
