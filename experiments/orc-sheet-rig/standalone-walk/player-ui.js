
const seek=document.querySelector('#seek'),o=document.querySelector('#o'),mark=document.querySelector('#marks'),prop=document.querySelector('#prop'),sv=document.querySelector('svg');const ns='http://www.w3.org/2000/svg',g=document.createElementNS(ns,'g');g.style.pointerEvents='none';sv.appendChild(g);prop.onchange=()=>document.querySelector('#bone-prop-sword').style.display=prop.checked?'':'none';mark.onchange=()=>set(phase);
const {rig,defaultAction,actions}=ORC_EXPORT;
const book=new Map(actions.map(r=>[r.id,OrcMotion.prepare(r,rig)]));
const actionControl=document.querySelector('#action-selector');
const actionFile=document.querySelector('#action-file');
const actionMessage=document.querySelector('#action-info');
const playButton=document.querySelector('#play');
let action=book.get(defaultAction),labels=rig.pinNames,play=true,zero=performance.now(),phase=0;
function syncActionList(){
 const selected=action.id;
 actionControl.replaceChildren(...[...book.values()].map(a=>new Option(a.label,a.id)));
 actionControl.value=selected;actionControl.hidden=book.size<2;
 seek.max=String(action.loop?action.n-.01:action.n-1);
 actionMessage.textContent=action.label+' • '+action.n+' keys at '+action.rate+' fps • '+(action.duration/action.rate).toFixed(3)+' s'+(action.loop?' loop':'');
}
function motion(k){return OrcMotion.sample(action,k,rig);}
function set(k,prepared=null){const resolved=OrcMotion.phaseFor(action,k),[points,frames]=prepared??motion(resolved);phase=resolved;for(const s of Object.keys(frames))document.getElementById('bone-'+s).setAttribute('transform','matrix('+frames[s].join(',')+')');gearFollow(frames);seek.value=phase;o.textContent='Pose '+(Math.floor(phase)+1)+' / '+action.n;g.replaceChildren();if(mark.checked){let anchor=points;const [a,b,c,d,e,f]=frames.torso,all=anchor.concat(rig.guide.map(([x,y])=>[a*x+c*y+e,b*x+d*y+f]));all.forEach(([x,y],i)=>{const c=document.createElementNS(ns,'circle'),t=document.createElementNS(ns,'text');c.setAttribute('cx',x);c.setAttribute('cy',y);c.setAttribute('r',2.7);c.setAttribute('fill',i>=4&&i<8||i>=12&&i<16||i===18?'#ff78dc':'#00edff');c.setAttribute('stroke','#0c1e27');c.setAttribute('stroke-width',1);t.setAttribute('x',x+3);t.setAttribute('y',y-3);t.setAttribute('font-size','7');t.setAttribute('fill','#0c1e27');t.setAttribute('stroke','#e7edf4');t.setAttribute('stroke-width','2');t.setAttribute('paint-order','stroke');t.textContent=labels[i]||(i===17?'near shoulder blade':'far shoulder blade');g.append(c,t);});}}
function resetClock(){zero=performance.now()-phase*1000/action.rate;}
function pause(){play=false;playButton.textContent='Play';playButton.setAttribute('aria-pressed','false');}
seek.oninput=()=>{pause();set(+seek.value)};
playButton.onclick=()=>{if(play){pause();return;}if(!action.loop&&phase>=action.n-1)set(0);play=true;playButton.textContent='Pause';playButton.setAttribute('aria-pressed','true');resetClock();};
actionControl.onchange=()=>{action=book.get(actionControl.value);syncActionList();set(0);resetClock();};

function installAction(next){
 const k=next.id===action.id?phase*next.rate/action.rate:0;
 const prepared=OrcMotion.sample(next,k,rig);
 const before={
  action,phase,play,zero,labels,exists:book.has(next.id),entry:book.get(next.id),
  seekMax:seek.max,seekValue:seek.value,output:o.textContent,
  actionOptions:[...actionControl.children],actionValue:actionControl.value,actionHidden:actionControl.hidden,info:actionMessage.textContent,
  markers:[...g.children],parts:[...rig.partNames.map(s=>document.getElementById('bone-'+s)),...wardrobes]
 };
 before.transforms=before.parts.map(el=>el.getAttribute('transform'));
 try{
  book.set(next.id,next);action=next;syncActionList();set(k,prepared);
  if(next.id!==before.action.id||next.rate!==before.action.rate||phase!==before.phase)resetClock();
 }catch(error){
  if(before.exists)book.set(next.id,before.entry);else book.delete(next.id);
  action=before.action;phase=before.phase;play=before.play;zero=before.zero;labels=before.labels;
  seek.max=before.seekMax;seek.value=before.seekValue;o.textContent=before.output;
  actionControl.replaceChildren(...before.actionOptions);actionControl.value=before.actionValue;actionControl.hidden=before.actionHidden;actionMessage.textContent=before.info;
  before.parts.forEach((el,i)=>{const v=before.transforms[i];if(v===null)el.removeAttribute('transform');else el.setAttribute('transform',v);});
  g.replaceChildren(...before.markers);
  throw error;
 }
}

const MAX_ACTION_JSON_BYTES=1024*1024;
let actionSelection=0;
actionFile.onchange=async(e)=>{
 const seq=++actionSelection,file=e.target.files[0];
 const feedback=document.querySelector('#action-feedback');
 try{
  if(!file)return;
  if(file.size>MAX_ACTION_JSON_BYTES)throw new Error('Action JSON must be at most 1 MiB (1,048,576 bytes).');
  const source=await file.text();
  if(seq!==actionSelection)return;
  const next=OrcMotion.prepare(JSON.parse(source),rig);
  installAction(next);
  feedback.textContent='Local action loaded for preview. No file changed.';
 }catch(err){
  if(seq===actionSelection)feedback.textContent=err instanceof SyntaxError?'This is not valid action JSON.':err.message;
 }finally{
  if(seq===actionSelection)actionFile.value='';
 }
};

const zoom=document.querySelector('#preview-zoom');
zoom.onchange=()=>{const factor=Number(zoom.value);sv.style.width=(280*factor)+'px';sv.style.height=(412*factor)+'px';};
function f(t){if(play){set((t-zero)*action.rate/1000);if(!action.loop&&phase>=action.n-1)pause();}requestAnimationFrame(f);}
// Import only the Orc's canonical, local vector grammar. Validate the entire
// selection before creating any rendered result; unknown artwork is not stripped.
const svgPart=(source,dst)=>{
 const fail=why=>{throw new Error(why);};
 if(typeof source!=='string'||source.length>300000||/<!\s*(?:DOCTYPE|ENTITY)\b/i.test(source))fail('Unsupported SVG document.');
 const body=source.replace(/^\uFEFF?<\?xml\s+version=(["'])1\.0\1(?:\s+encoding=(["'])UTF-8\2)?\s*\?>/i,'');
 if(body.includes('<?'))fail('SVG processing instructions are not supported.');
 // Reject network-bearing markup before calling the browser's XML parser.
 const lexicalTags=new Set(['svg','g','path','defs','clipPath','title','desc','metadata']);
 for(const m of body.matchAll(/<\/?([A-Za-z_][A-Za-z0-9_.:-]*)\b/g))
  if(!lexicalTags.has(m[1]))fail('Unsupported SVG element.');
 if(/\b(?:href|src|srcset|style|filter|mask|cursor|marker-(?:start|mid|end)|on[a-z]+)\s*=/i.test(body))
  fail('SVG sources, styles and event handlers are not supported.');
 for(const m of body.matchAll(/\b(fill|stroke|clip-path)\s*=\s*(["'])([^"']*)\2/g)){
  const v=m[3].trim(),ok=m[1]==='clip-path'?/^url\(#[A-Za-z][A-Za-z0-9_-]{0,63}\)$/.test(v):
    /^(?:#[0-9a-f]{3}|#[0-9a-f]{4}|#[0-9a-f]{6}|#[0-9a-f]{8}|none)$/i.test(v);
  if(!ok)fail('Unsupported SVG paint or clipping.');
 }
 const doc=new DOMParser().parseFromString(body,'image/svg+xml'),root=doc.documentElement;
 if(!root||root.namespaceURI!==ns||root.localName!=='svg'||doc.doctype||doc.querySelector('parsererror'))fail('Invalid SVG.');
 const names=/^[a-zA-Z][a-zA-Z0-9_-]{0,63}$/, slug=/^[a-zA-Z0-9][a-zA-Z0-9 -]{0,79}$/;
 const numPattern='[+-]?(?:\\d+(?:\\.\\d*)?|\\.\\d+)(?:[eE][+-]?\\d+)?';
 const number=new RegExp('^'+numPattern+'$');
 const finite=s=>number.test(s)&&Number.isFinite(+s)&&Math.abs(+s)<=1000000;
 const values=s=>{
  const trimmed=s.trim();
  if(!new RegExp('^'+numPattern+'(?:(?:\\s*,\\s*|\\s+)'+numPattern+')*$').test(trimmed))return null;
  const a=trimmed.split(/[\s,]+/);return a.every(finite)?a.map(Number):null;
 };
 const pathCount=Object.freeze({M:2,L:2,H:1,V:1,C:6,S:4,Q:4,T:2,A:7,Z:0});
 const vector=s=>{
  if(s.length>80000)return false;
  const lexer=new RegExp('[MmLlHhVvCcSsQqTtAaZz]|'+numPattern,'y'), tokens=[];
  let i=0,comma=false;
  while(i<s.length){
   if(/[\t\n\r ]/.test(s[i])){i++;continue;}
   if(s[i]===','){
    if(comma||!tokens.length||!finite(tokens.at(-1)))return false;
    comma=true;i++;continue;
   }
   lexer.lastIndex=i;const m=lexer.exec(s);
   if(!m||comma&&!finite(m[0]))return false;
   tokens.push(m[0]);if(tokens.length>36000)return false;
   i=lexer.lastIndex;comma=false;
  }
  if(comma||!tokens.length||!/^[Mm]$/.test(tokens[0]))return false;
  for(let k=0;k<tokens.length;){
   const cmd=tokens[k++].toUpperCase(),arity=pathCount[cmd];
   if(arity===undefined)return false;
   let end=k;
   while(end<tokens.length&&finite(tokens[end]))end++;
   const n=end-k;
   if(arity===0?n!==0:n===0||n%arity!==0)return false;
   if(cmd==='A')for(let j=k;j<end;j+=7){
    if(+tokens[j]<0||+tokens[j+1]<0||!/^[01]$/.test(tokens[j+3])||!/^[01]$/.test(tokens[j+4]))return false;
   }
   k=end;
  }
  return true;
 };
 const transform=s=>{
  const re=/\s*(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^()]*)\)\s*(,)?/gy;
  const arity={matrix:[6],translate:[1,2],scale:[1,2],rotate:[1,3],skewX:[1],skewY:[1]};
  let i=0,n=0;
  while(i<s.length){
   re.lastIndex=i;const m=re.exec(s),x=m&&values(m[2]);
   if(!m||!x||!arity[m[1]].includes(x.length)||++n>32||m[3]&&re.lastIndex===s.length)return false;
   i=re.lastIndex;
  }
  return n>0;
 };
 const paint=s=>/^(?:#[0-9a-f]{3}|#[0-9a-f]{4}|#[0-9a-f]{6}|#[0-9a-f]{8}|none)$/i.test(s);
 const cleanIds=new Map(), clips=new Set(), pending=[];
 const attrValidators=new Map([
  ['d',vector],['fill',paint],['stroke',paint],
  ['fill-rule',v=>/^(evenodd|nonzero)$/.test(v)],['clip-rule',v=>/^(evenodd|nonzero)$/.test(v)],
  ['stroke-width',v=>finite(v)&&+v>=0&&+v<=1000],
  ['stroke-linecap',v=>/^(butt|round|square)$/.test(v)],
  ['stroke-linejoin',v=>/^(miter|round|bevel)$/.test(v)],
  ['data-role',v=>slug.test(v)],['data-material',v=>slug.test(v)],['transform',transform]
 ]);
 const common=new Set(['id','transform','fill','stroke','fill-rule','clip-rule','stroke-width','stroke-linecap','stroke-linejoin','data-role','data-material','clip-path']);
 const rules={g:common,path:new Set([...common,'d']),defs:new Set(),clipPath:new Set(['id','transform','clipPathUnits']), title:new Set(),desc:new Set(),metadata:new Set()};
 const container={svg:new Set(['title','desc','metadata','defs','g','path']),defs:new Set(['clipPath']),clipPath:new Set(['path']),g:new Set(['g','path','defs']),path:new Set()};
 const viewBox=values(root.getAttribute('viewBox')||'');
 if(!viewBox||viewBox.join(' ')!=='-12 58 280 412')fail('Use the canonical Orc viewBox.');
 for(const a of root.attributes){
  const v=a.value.trim();
  if(a.namespaceURI==='http://www.w3.org/2000/xmlns/'&&(a.name==='xmlns'&&v===ns||a.name==='xmlns:xlink'&&v==='http://www.w3.org/1999/xlink'))continue;
  if(a.namespaceURI||!(a.name==='viewBox'||/^(width|height)$/.test(a.name)&&finite(v)&&+v>0||/^data-(pivot|socket)-[xy]$/.test(a.name)&&finite(v)))fail('Unsupported SVG viewport attribute.');
 }
 const base=dst.id,prefix='orc-part-'+base.length+'-'+base+'--';
 let nodes=0,artPaths=0,pathTotal=0;
 function insertId(el,id,tag){
  if(!names.test(id)||cleanIds.has(id))fail('Invalid or duplicate SVG id.');
  const fresh=prefix+id,existing=document.getElementById(fresh);
  if(existing&&!dst.contains(existing))fail('SVG id is already in use.');
  cleanIds.set(id,fresh);if(tag==='clipPath')clips.add(id);
  el.setAttribute('id',fresh);
 }
 function children(parent,kind,depth){
  if(depth>12)fail('SVG is nested too deeply.');
  const result=[];
  for(const a of parent.childNodes){
   if(a.nodeType===8||a.nodeType===3&&!a.textContent.trim())continue;
   if(a.nodeType!==1||a.namespaceURI!==ns||!container[kind].has(a.localName)||++nodes>320)fail('Unsupported SVG element.');
   const tag=a.localName,el=document.createElementNS(ns,tag);
   for(const attr of a.attributes){
    const k=attr.name,v=attr.value.trim();
    if(attr.namespaceURI||!rules[tag].has(k))fail('Unsupported SVG attribute.');
    if(k==='id'){insertId(el,v,tag);continue;}
    if(k==='clip-path'){
     const r=/^url\(#([a-zA-Z][a-zA-Z0-9_-]{0,63})\)$/.exec(v);
     if(!r||kind==='clipPath')fail('Only local clipping inside this part is supported.');
     pending.push([el,r[1]]);continue;
    }
    if(k==='clipPathUnits'){
     if(v!=='userSpaceOnUse')fail('Use clipping in Orc art coordinates.');
    }else if(!attrValidators.get(k)?.(v))fail('Invalid SVG vector attribute.');
    el.setAttribute(k,v);
   }
   if(tag==='title'||tag==='desc'||tag==='metadata'){
    if([...a.childNodes].some(x=>![3,4,8].includes(x.nodeType))||a.textContent.length>8192)fail('Unsupported SVG metadata.');
    el.textContent=a.textContent;
   }else{
    if(tag==='clipPath'&&!a.hasAttribute('id'))fail('A local clip needs an id.');
    if(tag==='path'){
     if(!el.hasAttribute('d')||++pathTotal>200)fail('SVG has no valid path or too many paths.');
     if(kind!=='clipPath')artPaths++;
    }
    const kids=children(a,tag,depth+1);
    if(tag!=='path'&&!kids.length)fail('Empty SVG container.');
    el.append(...kids);
   }
   result.push(el);
  }
  return result;
 }
 const result=children(root,'svg',0);
 if(!artPaths)fail('SVG contains no drawable paths.');
 for(const [el,id] of pending){
  if(!clips.has(id))fail('Clip must be defined inside this file.');
  el.setAttribute('clip-path','url(#'+cleanIds.get(id)+')');
 }
 return result;
};
const partsPicker=document.querySelector('#editParts'),partFeedback=document.querySelector('#feedback');
let partSelection=0;
partsPicker.onchange=async e=>{
 const seq=++partSelection,files=[...e.target.files],staged=[],seen=new Set();
 try{
  if(!files.length)return;
  if(files.length>8)throw new Error('Choose up to eight SVG parts.');
  for(const file of files){
   const name=/^([a-z][a-z0-9-]{0,63})\.svg$/i.exec(file.name);
   const dst=name&&document.getElementById('art-'+name[1]);
   if(!dst||dst.parentNode?.localName!=='defs'||!sv.contains(dst)||seen.has(dst)||file.size>300000)
    throw new Error('Choose distinct named Orc SVG parts under 300 KB each.');
   seen.add(dst);
   const text=await file.text();
   if(seq!==partSelection)return;
   staged.push({dst,next:svgPart(text,dst)});
  }
  if(seq!==partSelection)return;
  const prior=staged.map(({dst})=>[dst,[...dst.childNodes]]),attempted=[];
  try{
   for(const {dst,next} of staged){attempted.push(prior[attempted.length]);dst.replaceChildren(...next);}
  }catch{
   for(const [dst,old] of attempted.reverse())dst.replaceChildren(...old);
   throw new Error('The art could not be applied.');
  }
  partFeedback.textContent=staged.length+' local SVG part(s) loaded for preview. Original files unchanged.';
 }catch(error){
  if(seq===partSelection)partFeedback.textContent='No SVG parts changed. '+(error instanceof Error?error.message:'Unsupported SVG file.');
 }finally{
  if(seq===partSelection)e.target.value='';
 }
};

const wardrobes=[...sv.querySelectorAll('[data-category]')];
const choices={"hair":"mane","cloak":"trail","shirt":"bare","lower":"wrap"};
function gearVisibility(){
 for(const layer of wardrobes){
  const selected=choices[layer.getAttribute('data-category')];
  const keep=layer.id==='wardrobe-lower-neutral-waist'||selected===layer.getAttribute('data-variant');
  if(keep)layer.removeAttribute('display');else layer.setAttribute('display','none');
 }
}
function gearFollow(frames){
 for(const layer of wardrobes)layer.setAttribute('transform','matrix('+frames[layer.getAttribute('data-follow')].join(',')+')');
}
for(const name of Object.keys(choices)){
 const control=document.querySelector('#outfit-'+name);
 control.onchange=()=>{choices[name]=control.value;gearVisibility()};
}
const scene=document.querySelector('#outfit-scene');
scene.onchange=()=>document.body.setAttribute('data-scene',scene.value);
gearVisibility();syncActionList();set(0);requestAnimationFrame(f);
