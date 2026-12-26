const fs=require('fs'),vm=require('vm');
const base=process.argv[2],data=JSON.parse(fs.readFileSync(process.argv[3]));
const source=fs.readFileSync(base+'/action-runtime.js','utf8');
const phases=[...Array.from({length:64},(_,i)=>i/2),-.125,.125,31.875,32,32.125];
const ctx={data,phases};
vm.runInNewContext(source+'\nconst a=OrcMotion.prepare(data.raw,data.rig); output=phases.map(p=>[p,...OrcMotion.sample(a,p,data.rig)]);',ctx);
console.log(JSON.stringify(ctx.output));
