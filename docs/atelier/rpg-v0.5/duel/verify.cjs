'use strict';
const fs=require("node:fs");
const path=require("node:path");
const assert=require("node:assert/strict");
const home=__dirname;
const read=name=>fs.readFileSync(path.join(home,name),'utf8');
const duel=read("src/contact/duel.js");
assert.equal(duel,read('src/settle/duel.js'));
assert.equal(read('src/riposte/spark.js'),read('src/settle/spark.js'));
const calc=read("src/rig.js")+duel+read("src/settle/follow.js");
const commands=read("src/settle/ui.js");
const audio=commands.slice(commands.indexOf('function scoreClips'),commands.indexOf('async function loadMix'));
const fn=new Function('assert','catalog',calc+audio+String.raw`
function gap(A,B){
 const u=A.axis, v=B.axis, w=sub(A.g,B.g), d=dot(u,v), a=dot(u,w), b=dot(v,w), k=1-d*d;
 let x=clamp((d*b-a)/Math.max(.000001,k),.235,1.57),y=clamp(x*d+b,.235,1.57);
 x=clamp(y*d-a,.235,1.57);y=clamp(x*d+b,.235,1.57);
 return len(sub(add(A.g,scale(u,x)),add(B.g,scale(v,y))));
}
for(const mat of ['parry','catch'])for(const style of [0,1,2]){
 let intervals=[],last=-8;
 for(let i=0;i<=2550;i++){
   const t=i/50,d=gap(guardRig(t,mat,style,true),guardRig(t,mat,style,false));
   if(d>=.09)continue;
   if(t-last>.041)intervals.push([t,t]);
   intervals.at(-1)[1]=t;last=t
 }
 assert.equal(intervals.length,3);
 for(let j=0;j<3;j++)assert.ok(intervals[j][0]<=QT[j]&&intervals[j][1]>=QT[j]);
 console.log(mat,style,JSON.stringify(intervals))
}
for (const h of [false,true]){
 const q=makeOrder('rest',h),open=h?3:2;let last=-1;
 for (let i=0;i<=500;i++) {
   const t=11+i/100;
   if(gap(followRig(t,q),enemyRig(t,q))<.09)last=i/100;
 }
 assert.ok(last>open-1&&last<open);
 console.log(h?'vertical':'diagonal','last touch',last,'accept from',open);
 for(const t of [-.01,0,open-.001,open,17.999,18,31.99,32]){
  const sample=makeOrder('right',h,t);
  assert.equal(sample.valid,t>=open&&t<32);
  assert.equal(!!sample.dir,t>=open&&t<18);
 }
 for(const mode of ['early','rest','block','front','left','right','wall','miss']){
   const q=makeOrder(mode,h);
   assert.equal(q.connects,['front','left','right','wall'].includes(mode));
   assert.equal(q.valid,!['early','rest','block'].includes(mode));
   if(mode==='wall')assert.ok(q.blocked&&q.dir===0&&!wallSweep(q));
   if(mode==='left')assert.ok(wallSweep(q));
   if(mode==='right')assert.ok(!wallSweep(q));
   if(q.connects)assert.ok(q.contact-q.start>=8/3&&q.contact-q.start<=16/3);
   let sounds=scoreClips(q);
   assert.equal(sounds.follow.filter(x=>x[0].startsWith('flesh')).length,Number(q.connects));
   assert.equal(sounds.prep.filter(x=>x[0].startsWith('parry')).length,Number(mode!=='block'));
   if(!q.valid)assert.equal(sounds.follow.length,0);
   assert.equal(!!q.extraction,mode==='front'||mode==='wall');
   if(q.extraction){
    const start=CONTACT+q.contact;let nIn=0,nOut=0,inside=false;
    for(let j=-3;j<=900;j++){
      const b=!!boxCheck(start+j/100,q);
      if(!inside&&b)nIn++;if(inside&&!b)nOut++;
      inside=b;
    }
    assert.equal(nIn,1);assert.equal(nOut,1);
    const d=q.extraction.release;
    assert.ok(boxCheck(start+d-.001,q)&&!boxCheck(start+d+.001,q));
    console.log(mode,'exit ms',(50*d).toFixed(3),'in/out',nIn,nOut)
   }
 }
}
// R280 must not add a second attack or let a pulling shoulder drag planted feet.
for (const h of [false,true]){
 const old=fixedOrder('front',h,undefined,'old'),q=fixedOrder('front',h);
 assert.notEqual(q,old);
 assert.equal(q.contact,old.contact);assert.equal(q.open,old.open);
 assert.deepEqual(scoreClips(q),scoreClips(old));
 assert.equal(q.response,'follow');assert.equal(old.response,'old');
 const a=CONTACT+q.contact;
 const pose=(x,k=q)=>enemyRig(a+x,k);
 const nearShoulder=x=>anchor(pose(x).dat.subarray(16,32),.25,.63,0);
 const feet=pose(0).spec.feet;let prev=[...feet.map(p=>p[2])];
 let frontMax=-100,afterMin=100,firstZ=pose(0).root[2],peakTuck=0;
 for(let n=0;n<=1100;n++){
   const x=n/100,r=pose(x),p=r.spec,step=p.feet;
   assert.ok(Array.from(r.dat).every(Number.isFinite));
   assert.ok(r.root[2]>=firstZ-1e-7);firstZ=r.root[2];
   for(let j=0;j<2;j++){
     assert.ok(Math.abs(step[j][1]-feet[j][1])<1e-8&&step[j][2]>=prev[j]-1e-8);
     if(n>=340)assert.ok(Math.abs(step[j][2]-prev[j])<1e-8);
     prev[j]=step[j][2]
   }
   if(x<=2)peakTuck=Math.max(peakTuck,pose(0).root[1]-r.root[1]);
   if(x>=q.extraction.release&&x<3)frontMax=Math.max(frontMax,nearShoulder(x)[2]);
   if(x>=3.4&&x<5)afterMin=Math.min(afterMin,nearShoulder(x)[2]);
 }
 assert.ok(peakTuck>.075&&peakTuck<.13);
 assert.ok(frontMax-afterMin>.09&&frontMax-afterMin<.23);
 for(const i of [0,1])assert.ok(Math.abs(prev[i]-feet[i][2]-(h?.55902:.462))<.00001);
 assert.ok(Math.abs(pose(11).root[2]-pose(11,old).root[2])<.0001);
 // A standing idle uses the shared rest rig. The pre-impact braced pose is slightly taller.
 assert.deepEqual(pose(11).root,pose(11,old).root);
 assert.ok(Math.abs(pose(11).root[1]-pose(9.9).root[1])<.0001);
 assert.ok(Math.abs(pose(11).root[2]-pose(9.9).root[2])<.0001);
 assert.ok(nearShoulder(10)[2]>afterMin+.08);
 for(const label of ['miss','left','right','block','early','rest']){
  let base=fixedOrder(label,h),alt=fixedOrder(label,h,undefined,'old');
  for(const t of [10.25,11.5,14.64,18.22,21.77,23.44,26,30])assert.deepEqual(enemyRig(t,base).dat,enemyRig(t,alt).dat);
 }
 for(const down of [q.open,q.open+.05,6,17.999,18.21,24,31.995]){
   const k=makeOrder('front',h,down,'manual');
   assert.ok(k.connects&&k.extraction);
   let entries=0,exits=0,last=false;
   for(let n=-5;n<450;n++){
     let p=!!boxCheck(CONTACT+k.contact+n/50,k);
     if(p&&!last)entries++;if(!p&&last)exits++;last=p
   }
   assert.equal(entries,1);assert.equal(exits,1);
 }
 console.log('R280',h?'vertical':'diagonal','root drop',peakTuck.toFixed(4),'heel slide',(prev[0]-feet[0][2]).toFixed(4),'shoulder recovery',(frontMax-afterMin).toFixed(4),'single contact; guards and misses unchanged');
}
for (const [i,row] of catalog.cuts.entries()){
 const q=fixedOrder(row[5],!!row[7]),s={...q,...scoreClips(q)};
 assert.deepEqual(JSON.parse(JSON.stringify(s)),catalog.marks[i]);
}
console.log('PASS geometry, input edges, contact, exit, wall and recorded cues');
`);
fn(assert,{cuts:JSON.parse(read('data/settle-cuts.json')),marks:JSON.parse(read('data/settle-marks.json'))});
