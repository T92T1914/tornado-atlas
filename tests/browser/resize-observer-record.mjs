// A ResizeObserver loop error names no element. The browser reports it when an
// observed box changed size between a delivery and the next layout of the same
// rendering update, and by the time a test fails that box and its callback are
// gone. recordResizeObservers runs in every document a fixture opens with
// scripts enabled, before any page script. It keeps what each delivery already
// holds and reads no layout until the page reports such a loop. Then it writes
// two console lines, which the fixture turns into the failure text. The first
// measures the recently delivered targets once, at the error. The second lists
// the deliveries of the next two frames, because the observations a loop skips
// are delivered in the next rendering update.

// The first words of both console lines.
export const RESIZE_LOOP_MARK='[atlas-resize-observer-loop] ';

// Serialized into the page by context.addInitScript, so it uses nothing from this module.
export function recordResizeObservers(mark){
  const Native=window.ResizeObserver;
  if(typeof Native!=='function')return;
  // The last deliveries, oldest first, and the newest delivery of each recent target. These hold
  // their targets until the document goes away, at most 24 and the targets of 16 deliveries.
  const ROWS=16,ENTRIES=8,TARGETS=24,LOOPS=3,ring=[],latest=new Map();
  let callbacks=0,observers=0,faults=0,evicted=0,notHeld=0,loops=0;
  // The node and its ancestors, the document included. This walks the tree and reads no layout.
  const depthOf=node=>{let depth=0;for(let next=node;next;next=next.parentNode||(next.nodeType===11&&next.host))depth++;return depth;};
  const pair=list=>list&&list.length?[list[0].inlineSize,list[0].blockSize]:null;
  const note=(observer,entries)=>{
    callbacks++;
    const row={callback:callbacks,observer,at_ms:performance.now(),entries:entries.length,held:[]};
    notHeld+=Math.max(0,entries.length-ENTRIES);
    for(const entry of Array.prototype.slice.call(entries,0,ENTRIES)){
      const held={target:entry.target,depth:depthOf(entry.target),content:[entry.contentRect.width,entry.contentRect.height],
        border:pair(entry.borderBoxSize)};
      row.held.push(held);
      latest.delete(entry.target);latest.set(entry.target,{callback:callbacks,...held});
      if(latest.size>TARGETS){latest.delete(latest.keys().next().value);evicted++;}
    }
    ring.push(row);if(ring.length>ROWS)ring.shift();
  };
  // The constructor a page sees. It hands the native one a callback that notes the entries
  // and then calls the page's callback with the same receiver and the same arguments.
  // A proxy keeps the name, the length, the prototype and instanceof of the native constructor,
  // and a subclass of it still constructs. Its source text no longer shows the native name.
  const Recorded=new Proxy(Native,{construct(target,args,newTarget){
    const callback=args[0];
    // The native constructor refuses anything that is not a function, in its own words.
    if(typeof callback!=='function')return Reflect.construct(target,args,newTarget);
    const observer=++observers;
    const noted=function(entries){
      try{note(observer,entries);}catch{faults++;}
      return Reflect.apply(callback,this,arguments);
    };
    return Reflect.construct(target,[noted,...Array.prototype.slice.call(args,1)],newTarget);
  }});
  // An observer still names the constructor the page sees as its own.
  Object.defineProperty(Native.prototype,'constructor',{value:Recorded,writable:true,enumerable:false,configurable:true});
  window.ResizeObserver=Recorded;
  const name=node=>{
    if(!node||node.nodeType!==1)return String(node&&node.nodeName).slice(0,96);
    const classes=typeof node.className==='string'?node.className.trim().split(/\s+/).filter(Boolean).slice(0,3):[];
    return (node.localName+(node.id?'#'+node.id:'')+classes.map(item=>'.'+item).join('')).slice(0,96);
  };
  const differs=(before,after)=>!before||!after?null:Math.abs(before[0]-after[0])>0.01||Math.abs(before[1]-after[1])>0.01;
  const rows=list=>list.map(row=>({callback:row.callback,observer:row.observer,at_ms:row.at_ms,entries:row.entries,
    held:row.held.map(held=>({target:name(held.target),depth:held.depth,content:held.content,border:held.border}))}));
  // Only now is layout read: each recent target beside what its newest delivery held. The content
  // size comes from the computed style, which is what an observer of the content box compares and is
  // null where the style gives no length, as for an inline box or an SVG shape. The rectangle is the
  // border box as drawn, so a transform or vertical text can make it differ without a change. Both
  // readings stay in the record. A box that was never delivered is not in this table, such as one
  // first observed inside a callback, so an empty list of differing targets clears nothing. The
  // deliveries that follow the error name such a box.
  const measure=node=>{
    const box=node.getBoundingClientRect(),style=getComputedStyle(node),length=value=>{const size=parseFloat(value);return Number.isFinite(size)?size:null;};
    let width=length(style.width),height=length(style.height);
    if(width!==null&&height!==null&&style.boxSizing==='border-box'){
      width-=(length(style.paddingLeft)||0)+(length(style.paddingRight)||0)+(length(style.borderLeftWidth)||0)+(length(style.borderRightWidth)||0);
      height-=(length(style.paddingTop)||0)+(length(style.paddingBottom)||0)+(length(style.borderTopWidth)||0)+(length(style.borderBottomWidth)||0);
    }
    return {connected:node.isConnected,depth:depthOf(node),content:width===null||height===null?null:[width,height],rect:[box.width,box.height]};
  };
  const record=event=>{
    const targets=[];
    for(const [node,held] of latest){
      const row={target:name(node),delivered:{callback:held.callback,depth:held.depth,content:held.content,border:held.border}};
      try{
        row.now=measure(node);
        row.content_differs=differs(held.content,row.now.content);row.border_rect_differs=differs(held.border,row.now.rect);
      }catch(error){row.now={unavailable:String(error&&error.message).slice(0,96)};row.content_differs=null;row.border_rect_differs=null;}
      targets.push(row);
    }
    return {kind:'loop',loop:loops,message:String(event.message).slice(0,160),document:(location.pathname+location.search).slice(0,256),
      at_ms:performance.now(),callbacks,observers,faults,evicted,entries_not_held:notHeld,
      differing:targets.filter(row=>row.content_differs||row.border_rect_differs).map(row=>row.target),targets,ring:rows(ring)};
  };
  // The first deliveries after the error are the ones the loop skipped, with anything else that changed since.
  const follow=(loop,since)=>{
    let written=false;
    const write=()=>{
      if(written)return;written=true;
      try{console.error(mark+JSON.stringify({kind:'after',loop,document:(location.pathname+location.search).slice(0,256),at_ms:performance.now(),
        since_callback:since,deliveries:rows(ring.filter(row=>row.callback>since))}));}catch{faults++;}
    };
    requestAnimationFrame(()=>requestAnimationFrame(write));setTimeout(write,500);
  };
  // Added before any page script and in the capture phase, so it hears the error first. It leaves the
  // event as it is. A document that keeps looping is recorded three times and then left alone.
  window.addEventListener('error',event=>{
    if(!/ResizeObserver loop/i.test(String(event&&event.message))||loops>=LOOPS)return;
    loops++;
    try{console.error(mark+JSON.stringify(record(event)));follow(loops,callbacks);}catch{faults++;}
  },true);
}
