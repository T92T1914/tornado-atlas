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
 return separates(before,after,key,false);
}
// True when a version may also have moved a note of the museum's own out of a
// reported value. The value then keeps its start and loses its end, and the
// basis note in the same record begins or grows. A basis note that gains a
// sentence may gain a number with it. Everything else stands as above. It
// cannot tell the note from the words of a source, so a caller holds the newer
// version to its exact bytes here too.
export function movedNotesOnly(before,after){
 return separates(before,after,'',true);
}
const losesItsEnd=(before,after)=>typeof before.reported==='string'&&typeof after.reported==='string'
 &&after.reported.length>0&&after.reported.length<before.reported.length&&before.reported.startsWith(after.reported)
 &&typeof after.basis==='string'&&after.basis.length>(before.basis??'').length;
function separates(before,after,key,moves){
 if(typeof before==='string'&&typeof after==='string')
  return before===after||PROSE.has(key)&&/\S\s+\S/.test(before)&&/\S\s+\S/.test(after)&&numbers(before)===numbers(after);
 if(Array.isArray(before))return Array.isArray(after)&&after.length===before.length&&before.every((value,index)=>separates(value,after[index],'',moves));
 if(before&&typeof before==='object'){
  if(!after||typeof after!=='object'||Array.isArray(after))return false;
  if(moves&&losesItsEnd(before,after)){
   const {reported:lost,basis:shorter,...rest}=before,{reported:kept,basis:longer,...others}=after;
   return separates(rest,others,key,moves);
  }
  const keys=Object.keys(before);
  return Object.keys(after).length===keys.length&&keys.every(name=>Object.hasOwn(after,name)&&separates(before[name],after[name],name,moves));
 }
 return Object.is(before,after);
}
