'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
const root='src/angle/';
const script=read('src/rig.js')+['duel','follow','chain'].map(s=>read(root+s+'.js')).join('')+read('src/pivot/angle.js');
for(const f of ['duel.js','chain.js','follow.js','spark.js'])assert.equal(read(root+f),read('src/link/'+f));
const exec=new Function('assert','cuts','marks',script+`
const variants={face:[1,10],late:[2,10],wait:[0,0],left:[2,40],right:[2,40],stay:[1,10],wall:[1,10],evade:[2,0],bare:[0,0],hold:[0,0],defend:[0,0]};
const near=(n,m,tol=.0001)=>Math.abs(n-m)<tol;
function tactile(q){
 const attacks=hitsAt(q),audio=soundAngle(q);
 const impact=audio.filter(([k])=>k.startsWith('iron'));
 assert.deepEqual(impact.map(([k,t])=>t),attacks.filter(v=>v.hit).map(v=>v.at/20));
 assert.equal(audio.filter(([k])=>k.startsWith('flesh')).length,0);
 assert.equal(audio.filter(([k])=>k.startsWith('parry')).length,1);
 assert.equal(impact[0][0],'iron3');
 assert.equal(audio.filter(([k])=>/^wind[123]$/.test(k)).length,attacks.length);
 if(impact.length>1)assert.equal(impact[1][0],attacks[1].percent===10?'iron1':'iron2')
}
for(const h of [true,false]){
 for(const [name,[i,d]] of Object.entries(variants)){
   const q=angleDemo(name,h),att=hitsAt(q),second=q.acts[0];
   assert.ok(q.valid&&q.impact.hard&&q.impact.edge>=1.56&&q.impact.edge<=1.57);
   assert.equal(att[0].percent,10);
   assert.equal(att.length,i?2:1);assert.equal(second?.index||0,i);
   assert.equal(att[1]?.percent||0,d);
   if(q.move)assert.equal(q.move.side,!['wall','face','wait'].includes(name));
   if(second&&q.move)assert.ok(second.start>=q.move.end);
   tactile(q);
   const at=[...att.filter(a=>a.hit).map(a=>a.at)];
   let peak=-10;
   // Cover every 1 ms in addition to exact event times. Unseen returns cannot puncture twice.
   const ts=[...at];for(let t=q.first-1;t<q.end;t+=.02)ts.push(t);ts.sort((a,b)=>a-b);
   let inside=false,hits=[];
   for(let t of ts){
     const hero=studyHero(t,q),enemy=partner(t,q);
     assert.ok(hero.dat.every(Number.isFinite)&&enemy.dat.every(Number.isFinite));
     const touch=firstPart(hero,enemy);
     if(touch&&!inside)hits.push(t);
     inside=!!touch;
     if(q.wall){
       for (const [bone,radius] of [[0,.31],[1,.32],[2,.377],[6,.19],[7,.195],[8,.17],[16,.16]]){
         const x=hero.dat[bone*16+12]+radius;
         peak=Math.max(peak,x);
         assert.ok(x<SIDE_FENCE[0],name+' body through wall '+t+' / '+bone+' / '+x)
       }
       assert.equal(intersectsWall(hero.g,hero.tip,SIDE_FENCE,.035),false);
     }
   }
   assert.equal(hits.length,at.length,name+' repeat contact '+hits);
   assert.ok(hits.every((t,j)=>near(t,at[j],.022)));
   console.log(h?'heavy':'light',name,att.map(a=>a.name+'/'+a.percent+'%').join(' '),'contacts',hits.length,q.wall?'wall max '+peak.toFixed(3):'')
 }
 const front=angleDemo('face',h),late=angleDemo('late',h),flank=angleDemo('left',h);
 assert.deepEqual(tapMoments(front),tapMoments(late));
 assert.deepEqual(tapMoments(flank),tapMoments(late));
 assert.deepEqual(front.move.where,late.move.where);assert.deepEqual(front.move.where,flank.move.where);
 assert.deepEqual(late.move.pose,flank.move.pose);
 assert.ok(front.move.cos>.97 && late.move.cos<.25 && !front.move.block);
 assert.ok(pivotPlan(front)[1]<front.move.end && pivotPlan(late)[0]>late.acts[0].start);
 for (const q of [front,late,flank]){
    const a=q.acts[0],m=q.move,hit=a.hit;
    assert.ok(a.start>=m.end && a.start<hit.at);
    assert.ok(firstPart(studyHero(hit.at,q),partner(hit.at,q)).hard===hit.hard);
    assert.ok(!atPlate(hit.at-.002,q));
    assert.ok(!strikeAgain(q,hit.at+.08)&&!settleStep(q,hit.at+.2));
    assert.equal(q.acts.length,1);
    const after=guardAt(hit.at,q),dir=vecunit([m.where[0]-after.base[0],0,m.where[2]-after.base[2]]);
    assert.equal(dot(dir,after.forward)>.94,q!==flank);
 }
 // Identical sword path until the first real contact, even when the armor turns late.
 for(let t=late.move.start;t<flank.acts[0].hit.at;t+=.037){
   assert.deepEqual(studyHero(t,late).tip,studyHero(t,flank).tip);
 }
 for(let t=late.move.start;t<=late.move.end;t+=.147){
   assert.deepEqual(studyHero(t,late).root,studyHero(t,front).root)
 }
 const success=angleDemo('left',h),fail=angleDemo('wall',h);
 assert.deepEqual(tapMoments(success),tapMoments(fail));
 assert.equal(success.acts[0].index,2);assert.equal(fail.acts[0].index,1);
 assert.equal(makePlate('left',h,releaseTick(h)-.01).valid,false);
 for(const press of [releaseTick(h),demoPress(h),31.96]){
  for(const side of [1,-1])for(const scene of ['wall','open','face','late']){
    for (const age of [0,1.657,12.96]){
       const q=makePlate(scene,h,press,true),t=q.first+age;
       assert.ok(!tryMove(q,q.first-.02,side));
       assert.ok(tryMove(q,t,side));assert.ok(!tryMove(q,t+.01,side));
       const m=q.move;
       assert.ok(strikeAgain(q,t+.02));assert.equal(q.acts.length,0);
       assert.ok(!strikeAgain(q,t+.21));
       assert.ok(!settleStep(q,m.end-.001));assert.equal(q.acts.length,0);
       assert.ok(settleStep(q,m.end));assert.equal(q.pending,null);
       assert.ok(!settleStep(q,m.end+.02));assert.equal(q.acts.length,1);
       assert.ok(!strikeAgain(q,m.end+.2));
       const block=scene==='wall'&&side===1||scene==='face';
       assert.equal(m.side,!block);assert.equal(q.acts[0].index,block?1:2);
       assert.equal(q.acts[0].hit?.hard,block||scene==='late');
       tactile(q)
    }
  }
  for (const off of [0,.002,2.84,STUDY.post-.02]){
    const q=makePlate('open',h,press,true);tryMove(q,q.first,1);
    assert.ok(strikeAgain(q,q.move.end+off));
    assert.equal(q.acts[0].index,2);assert.equal(q.acts[0].hit?.hard,false)
  }
  const def=makePlate('open',h,press,true);
  assert.ok(guardAfter(def,def.first));assert.equal(strikeAgain(def,def.first+.28),false);
  const q=makePlate('open',h,press,true);tryMove(q,q.first,1);
  assert.ok(!strikeAgain(q,q.move.end+STUDY.post));
  assert.equal(q.acts.length,0)
 }
}
for(const [i,row] of cuts.entries()){
 const q=angleDemo(row[5],!!row[7]);
 assert.deepEqual({tag:q.tag,blue:q.blue,heavy:q.heavy,audio:soundAngle(q),strikes:hitsAt(q),inputs:tapMoments(q),landing:q.move?.end??null},marks[i]);
}
console.log('PASS R285 and R286, landing posture, locked attack, later armor, two speeds, both flanks, wall, timing and audio')
`);
exec(assert,JSON.parse(read("data/pivot-cuts.json")),JSON.parse(read("data/pivot-marks.json")));
