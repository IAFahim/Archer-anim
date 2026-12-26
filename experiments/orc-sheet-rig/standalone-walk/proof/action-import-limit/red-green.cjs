const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const p=process.argv[2],src=fs.readFileSync(p+'/player-ui.js','utf8'),runtime=fs.readFileSync(p+'/action-runtime.js','utf8');
const {raw,rig}=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
assert.deepEqual(raw,JSON.parse(fs.readFileSync(p+'/actions/walk.action.json','utf8')));
const wards=JSON.parse(fs.readFileSync(p+'/wardrobe-map.json','utf8')).wardrobe_masters;
class E {
 constructor(id=''){this.id=id;this.attrs={};this.style={};this.children=[];this.value='';this.textContent='';this.checked=false;this.hidden=false;this.max='';}
 setAttribute(k,v){this.attrs[k]=String(v)} getAttribute(k){return this.attrs[k]??null}
 removeAttribute(k){delete this.attrs[k]} replaceChildren(...a){this.children=a} append(...a){this.children.push(...a)}
 appendChild(a){this.children.push(a);return a} querySelectorAll(s){return s==='[data-category]'?this.wards:[]}
}
function setup(){
 const nodes=new Map(),get=s=>nodes.get(s)||(nodes.set(s,new E(s)),nodes.get(s));
 const svg=get('svg');svg.wards=wards.map(w=>{let e=new E('wardrobe-'+w.id);e.setAttribute('data-category',w.category);e.setAttribute('data-variant',w.option);e.setAttribute('data-follow',w.anatomical_socket);return e});
 const doc={querySelector:get,getElementById:get,createElementNS:(_,tag)=>new E(tag),body:new E('body')};
 const ctx={document:doc,ORC_EXPORT:{rig,defaultAction:raw.id,actions:[raw]},Option:class{constructor(text,value){this.text=text;this.value=value}},performance:{now:()=>1250},requestAnimationFrame:()=>{}};
 vm.createContext(ctx);vm.runInContext(runtime+'\n'+src,ctx);vm.runInContext('pause();set(3.25);resetClock()',ctx);
 const snapshot=()=>vm.runInContext('JSON.stringify({book:[...book],id:action.id,n:action.n,phase,play,zero,labels,seek:seek.value,seekMax:seek.max,selection:actionControl.value,list:actionControl.children,hidden:actionControl.hidden,info:actionMessage.textContent,pose:o.textContent,playButton:playButton.textContent,pressed:playButton.getAttribute("aria-pressed"),markers:g.children,matrices:[...rig.partNames.map(s=>document.getElementById("bone-"+s)),...wardrobes].map(el=>el.getAttribute("transform"))})',ctx);
 const input=get('#action-file'),feed=get('#action-feedback');
 const fire=async(file)=>{input.files=file?[file]:[];input.value=file?'picked':'';await input.onchange({target:input})};
 return {snapshot,fire,feed,input,ctx};
}
function long(n=128,id='long-action'){
 const a=JSON.parse(JSON.stringify(raw)),old=a.keys;
 a.keys=Array.from({length:n},(_,i)=>({...old[i%old.length],tick:i}));a.clock.durationTicks=n;a.id=id;return a;
}
function file(text,gate=null){
 let reads=0;return {size:Buffer.byteLength(text,'utf8'),reads:()=>reads,text:()=>{reads++;return gate?gate.then(()=>text):Promise.resolve(text)}};
}
(async()=>{
 const compact=JSON.stringify(long()),cases=[
 ['compact',compact,true],['pretty2',JSON.stringify(long(),null,2),true],
 ['pretty4',JSON.stringify(long(),null,4),true],['cap',compact.padEnd(1048576,' '),true],
 ['oversize',compact.padEnd(1048577,' '),false],['bad-json','{',false],
 ['schema129',JSON.stringify(long(129)),false],['no-file',null,false]];
 // Key-count-specific negative; clock itself within limit, validator must reject keys.
 const keyOver=long(129);keyOver.clock.durationTicks=128;cases.push(['key-count129',JSON.stringify(keyOver),false]);
 const results=[];
 for(const [name,body,accept] of cases){
  const x=setup(),before=x.snapshot(),f=body===null?null:file(body);x.feed.textContent='prior-message';await x.fire(f);
  const state=JSON.parse(x.snapshot());results.push({name,bytes:f?.size??0,reads:f?.reads()??0,stateChanged:x.snapshot()!==before,id:state.id,keys:state.n,feedback:x.feed.textContent,pickerCleared:x.input.value==='',accept});
 }
 const x=setup();let finish;const pending=new Promise(r=>finish=r);
 const first=file(JSON.stringify(long(128,'older-action')),pending),late=file(JSON.stringify(long(128,'late-action')).padEnd(1048577,' '));
 const before=x.snapshot(),oldCall=x.fire(first);await x.fire(late);const afterLate=x.snapshot(),lateFeedback=x.feed.textContent;finish();await oldCall;
 const stale={name:'stale-older-after-oversize',firstReads:first.reads(),lateReads:late.reads(),sameBeforeAfterLate:afterLate===before,unchangedAfterOlder:x.snapshot()===before,feedbackPreserved:x.feed.textContent===lateFeedback,feedback:x.feed.textContent};console.log(JSON.stringify({results,stale},null,2));
 for(const r of results){
  assert.equal(r.pickerCleared,true,r.name);
  if(r.accept){assert.equal(r.reads,1,r.name);assert.equal(r.id,'long-action',r.name);assert.equal(r.keys,128,r.name);assert.match(r.feedback,/Local action loaded/,r.name)}
  else{assert.equal(r.stateChanged,false,r.name);if(r.name==='oversize'){assert.equal(r.reads,0);assert.match(r.feedback,/1 MiB|1,048,576/)}else if(r.name==='no-file'){assert.equal(r.reads,0);assert.equal(r.feedback,'prior-message')}else{assert.equal(r.reads,1,r.name);assert.notEqual(r.feedback,'prior-message',r.name);assert.doesNotMatch(r.feedback,/Local action loaded/,r.name)}}
 }
 assert.equal(stale.lateReads,0);assert(stale.sameBeforeAfterLate);assert(stale.unchangedAfterOlder);assert(stale.feedbackPreserved);assert.match(stale.feedback,/1 MiB|1,048,576/);
})().catch(e=>{console.error(e);process.exitCode=1})
