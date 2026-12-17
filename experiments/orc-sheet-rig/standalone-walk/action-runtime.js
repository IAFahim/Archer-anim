
const OrcMotion=(()=>{
 const list=(xs,n)=>Array.isArray(xs)&&xs.length===n;
 const same=(a,b)=>list(a,b.length)&&a.every((x,i)=>x===b[i]);
 const mixSign=(a,b)=>a*b<=0?0:2*a*b/(a+b);
 function cubic(a,b,c,d,u){
  if(u===0)return b;
  const m=mixSign(b-a,c-b),n=mixSign(c-b,d-c),u2=u*u,u3=u*u*u;
  return (2*u3-3*u2+1)*b+(u3-2*u2+u)*m+(-2*u3+3*u2)*c+(u3-u2)*n;
 }
 function poseFromPins(points,bind){
  const frames={};
  for(const [id,[l,r,[x,y],end]] of Object.entries(bind)){
   const [u,v]=points[l];
   if(r===null){frames[id]=[1,0,0,1,u-x,v-y];continue;}
   const X=end[0]-x,Y=end[1]-y,L=Math.hypot(X,Y),p=X/L,q=Y/L,[xt,yt]=points[r],A=xt-u,B=yt-v,R=Math.hypot(A,B);
   if(R===0)throw new Error('Coincident joint pins: '+id);
   const z=A/R,s=B/R,g=R/L;
   const a=z*g*p+s*q,b=s*g*p-z*q,c=z*g*q-s*p,d=s*g*q+z*p;
   frames[id]=[a,b,c,d,u-a*x-c*y,v-b*x-d*y];
  }
  return frames;
 }

 const MIN_SPAN=.005, PROOF_GUARD=2e-8, AFFINE_VIEW_TOL=.003, MAX_SUBDIVISIONS=60000;
 const lerpHalf=(a,b)=>[(a[0]+b[0])*.5,(a[1]+b[1])*.5];
 const canvas=[[-12,58],[268,58],[-12,470],[268,470]];
 const diff=(a,b)=>[a[0]-b[0],a[1]-b[1]];
 const slopeAt=(p,i,j,k,l)=>[mixSign(p[j][l][0]-p[i][l][0],p[k][l][0]-p[j][l][0]),
                            mixSign(p[j][l][1]-p[i][l][1],p[k][l][1]-p[j][l][1])];
 function recoveredControls(p,i,j,k,l,r,s){
  const beg=diff(p[j][s],p[j][r]),end=diff(p[k][s],p[k][r]);
  const dm=diff(slopeAt(p,i,j,k,s),slopeAt(p,i,j,k,r)),dn=diff(slopeAt(p,j,k,l,s),slopeAt(p,j,k,l,r));
  return [beg,[beg[0]+dm[0]/3,beg[1]+dm[1]/3],[end[0]-dn[0]/3,end[1]-dn[1]/3],end];
 }
 function provenSeparation(points,work){
  const todo=[[points,0]],f=MIN_SPAN+PROOF_GUARD;
  while(todo.length){
   if(++work.count>MAX_SUBDIVISIONS)return false;
   const [p,depth]=todo.pop(),box=[0,1].map(axis=>{
    const v=p.map(a=>a[axis]),lo=Math.min(...v),hi=Math.max(...v);
    return Math.max(lo,-hi,0);
   });
   if(Math.hypot(...box)>=f)continue;
   if(depth>=25)return false;
   const a=lerpHalf(p[0],p[1]),b=lerpHalf(p[1],p[2]),c=lerpHalf(p[2],p[3]);
   const d=lerpHalf(a,b),e=lerpHalf(b,c),m=lerpHalf(d,e);
   if(Math.hypot(...m)<f)return false;
   todo.push([[p[0],a,d,m],depth+1],[[m,e,c,p[3]],depth+1]);
  }
  return true;
 }
 function verifyPaths(raw,rig){
  const p=raw.keys.map(x=>x.pins),n=p.length;
  const at=i=>raw.loop?(i+n)%n:Math.min(Math.max(i,0),n-1);
  const work={count:0};
  for(let i=0;i<(raw.loop?n:n-1);i++){
   for(const [id,[l,r]] of Object.entries(rig.bind)){
    if(r!==null&&!provenSeparation(recoveredControls(p,at(i-1),i,at(i+1),at(i+2),l,r),work))
     throw Error('Cannot certify distinct joint pins for '+id+' from key '+i+' to '+at(i+1)+'.');
   }
  }
 }
 function checkAffine(cache,recovered){
  return canvas.every(([x,y])=>{
   const D=cache.map((v,i)=>v-recovered[i]);
   return Math.hypot(D[0]*x+D[2]*y+D[4],D[1]*x+D[3]*y+D[5])<=AFFINE_VIEW_TOL;
  });
 }


 function checkSchema(value,spec,path='$'){
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const t=spec.type;
  const ok= !t || (t==='object' ? value!==null&&typeof value==='object'&&!Array.isArray(value)
   : t==='array' ? Array.isArray(value)
   : t==='integer' ? Number.isInteger(value)
   : t==='number' ? Number.isFinite(value)
   : (t==='boolean'||t==='string')&&typeof value===t);
  const invalid=hint=>{throw Error('Invalid action '+path+': '+hint+'.');};
  if(!ok)invalid('expected '+t);
  if(own(spec,'const')&&value!==spec.const)invalid('unexpected value');
  if(typeof value==='number'&&((own(spec,'minimum')&&value<spec.minimum)||(own(spec,'maximum')&&value>spec.maximum)))invalid('number out of range');
  if(t==='string'){
   const n=Array.from(value).length;
   if(n<(spec.minLength??0)||n>(spec.maxLength??Infinity)||(spec.pattern&&!new RegExp(spec.pattern,'u').test(value)))invalid('string does not match contract');
  }
  if(t==='array'){
   if(value.length<(spec.minItems??0)||value.length>(spec.maxItems??Infinity))invalid('wrong array length');
   if(spec.items)for(let i=0;i<value.length;i++)checkSchema(value[i],spec.items,path+'['+i+']');
  }
  if(t==='object'){
   for(const k of spec.required??[])if(!own(value,k))invalid('missing '+k);
   for(const [k,v] of Object.entries(spec.properties??{}))if(own(value,k))checkSchema(value[k],v,path+'.'+k);
  }
 }

 function prepare(raw,rig){
  checkSchema(raw,rig.actionSchema);
  const bad=()=>{throw Error('Action does not match this Orc rig.');};
  if(raw.rig!==rig.id||!same(raw.pinNames,rig.pinNames)||!same(raw.partNames,rig.partNames))bad();
  const rate=raw.clock.ticksPerSecond,n=raw.keys.length;
  if(raw.clock.durationTicks!==(raw.loop?n:n-1))bad();
  for(let i=0;i<n;i++){
   const f=raw.keys[i];
   if(f.tick!==i)bad();
   const recovered=poseFromPins(f.pins,rig.bind);
   for(const [j,id] of rig.partNames.entries()){
    if(!checkAffine(f.affines[j],recovered[id]))throw Error('Cached affine disagrees with pins for '+id+' at key '+i+'. Rebake that key.');
    const [l,r,[x,y],end]=rig.bind[id],[a,b,c,d,e,g]=f.affines[j];
    const err=(u,v,target)=>Math.hypot(a*u+c*v+e-target[0],b*u+d*v+g-target[1]);
    if(err(x,y,f.pins[l])>.013||(r!==null&&(err(end[0],end[1],f.pins[r])>.013||
       Math.hypot(f.pins[l][0]-f.pins[r][0],f.pins[l][1]-f.pins[r][1])<.005)))bad();
   }
  }
  verifyPaths(raw,rig);
  return {id:raw.id,label:raw.label,loop:raw.loop,rate,n,duration:raw.clock.durationTicks,pins:raw.keys.map(k=>k.pins),
          matrices:raw.keys.map(k=>Object.fromEntries(rig.partNames.map((n,j)=>[n,k.affines[j]])))};
 }
 function phaseFor(action,k){
  if(!Number.isFinite(k))throw Error('Invalid phase');
  return action.loop?((k%action.n)+action.n)%action.n:Math.min(Math.max(k,0),action.n-1);
 }
 function sample(action,k,rig){
  const t=phaseFor(action,k),i=Math.floor(t),u=t-i,P=action.pins;
  if(u===0)return [P[i],action.matrices[i]];
  const ix=j=>action.loop?(j+action.n)%action.n:Math.min(Math.max(j,0),action.n-1);
  const points=P[i].map((q,p)=>q.map((v,j)=>cubic(P[ix(i-1)][p][j],v,P[ix(i+1)][p][j],P[ix(i+2)][p][j],u)));
  return [points,poseFromPins(points,rig.bind)];
 }
 return {prepare,sample,phaseFor,poseFromPins};
})();
