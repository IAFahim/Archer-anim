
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

actionFile.onchange=async(e)=>{
 const file=e.target.files[0];
 try{
  if(!file||file.size>300000)return;
  const next=OrcMotion.prepare(JSON.parse(await file.text()),rig);
  installAction(next);
  document.querySelector('#action-feedback').textContent='Local action loaded for preview. No file changed.';
 }catch(err){document.querySelector('#action-feedback').textContent=err instanceof SyntaxError?'This is not valid action JSON.':err.message;}
 finally{actionFile.value='';}
};
const zoom=document.querySelector('#preview-zoom');
zoom.onchange=()=>{const factor=Number(zoom.value);sv.style.width=(280*factor)+'px';sv.style.height=(412*factor)+'px';};
function f(t){if(play){set((t-zero)*action.rate/1000);if(!action.loop&&phase>=action.n-1)pause();}requestAnimationFrame(f);}
const flags=new Set(['d','fill','fill-rule','stroke','stroke-width','stroke-linejoin','stroke-linecap']);document.querySelector('#editParts').onchange=async(e)=>{let n=0;for(const file of e.target.files){try{const id='art-'+file.name.replace(/\.svg$/i,'');const dst=[...sv.querySelectorAll('defs>g')].find(x=>x.id===id);if(!dst||file.size>300000)continue;const doc=new DOMParser().parseFromString(await file.text(),'image/svg+xml');if(doc.documentElement.localName!=='svg'||doc.querySelector('parsererror'))continue;const paths=[...doc.documentElement.children].filter(p=>p.localName==='path');if(!paths.length||paths.length>100)continue;const group=[];for(const p of paths){const copy=document.createElementNS(ns,'path');for(const att of p.attributes){if(!flags.has(att.name))continue;const val=att.value.trim();const valid=att.name==='d'?/^[MmZzLlHhVvCcSsQqTtAaEe0-9.,\s+-]+$/.test(val):att.name==='stroke'||att.name==='fill'?/^(#[0-9a-f]{3,8}|none)$/i.test(val):att.name==='stroke-width'?/^[0-9.]+$/.test(val):/^(evenodd|nonzero|round|miter|bevel|butt|square)$/.test(val);if(valid) copy.setAttribute(att.name,val);}if(!copy.hasAttribute('d'))continue;group.push(copy);}if(group.length){dst.replaceChildren(...group);n++}}catch{}}document.querySelector('#feedback').textContent=n+' local SVG part(s) loaded for preview. Original files unchanged.';};const wardrobes=[...sv.querySelectorAll('[data-category]')];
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
