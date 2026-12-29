'use strict';
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8');
const root='src/link/';
for (const file of ['spark','follow','duel','pierce','blood','cloth'])assert.equal(read('src/settle/'+file+'.js'),read(root+file+'.js'));
const script=read('src/rig.js')+read(root+'duel.js')+read(root+'follow.js')+read(root+'chain.js');
const ui=read(root+'ui.js'),timeline=ui.slice(ui.indexOf('function eventsOf'),ui.indexOf('function mark('));
const exec=new Function('assert','cuts','marks',script+timeline+`
const spec={through:['回刺','返撩','截月'],missed:['回刺×','平刺','返撩','截月'],stop:['回刺'],two:['回刺','返撩'],escape:['回刺','返撩×'],still:[],before:[]};
for(const h of [true,false]){
 for(const [tag,names] of Object.entries(spec)){
   const q=demoRoute(tag,h),acts=eventsOf(q);
   const expected=names.filter(n=>!n.endsWith('×')).length;
   assert.deepEqual(acts.map(v=>v.name+(v.hit?'':'×')),names);
   const mix=scoreRoute(q),sfx=mix.filter(v=>v[0].startsWith('flesh'));
   assert.deepEqual(sfx.map(v=>v[1]),acts.filter(v=>v.hit).map(v=>v.at/20));
   assert.equal(sfx.length,expected);
   assert.equal(mix.filter(v=>/^wind[1-3]$/.test(v[0])).length,acts.length);
   if(!q.valid)continue;
   // Re-sample the actual two bodies at 1 ms, including the withdrawal, not just the active frames.
   let inside=false, count=0,start=[],ends=[];
   for(let n=-10;n<=Math.ceil((q.end-q.first)*50);n++){
      const t=q.first+n/50,flag=!!stepCheck(t,q);
      if(!inside&&flag){count++;start.push(t)}
      if(inside&&!flag)ends.push(t);
      inside=flag
   }
   assert.equal(count,expected,tag+' extra overlap '+start);
   assert.equal(ends.length,expected);
   const good=acts.filter(v=>v.hit);
   for(let j=0;j<good.length;j++){
     assert.ok(Math.abs(start[j]-good[j].at)<.021);
     assert.ok(ends[j]>start[j]);
   }
   const pure=demoRoute(q.connects?'stop':'missed',h);
   if(q.connects)for(const x of [0,1,1.75,2,3.83]){
     const t=q.first+x;
     assert.deepEqual(linkedHero(t,q).dat,linkedHero(t,pure).dat);
     assert.deepEqual(linkedEnemy(t,q).dat,linkedEnemy(t,pure).dat)
   }
   if(tag==='through'){
     assert.ok(q.acts[0].hit.wound.tangent[1]>.1);
     assert.ok(q.acts[1].hit.wound.tangent[1]<-.3);
     assert.ok(q.acts[0].hit.pt[1]<q.acts[1].hit.pt[1]);
     // At the end of the rising cut the guard stays on the sword side, off the centre.
     const k=q.acts[0];for(const z of [2.7,3.1,3.4,3.82,4.17,4.81]){
       const t=k.peak+z,hero=linkedHero(t,q);
       assert.ok(hero.g[0]<-.14,'grip crossed target centre at '+z)
     }
   }
   console.log(h?'heavy':'light',tag,'hits',count,'audio',sfx.length,'entries',start.map(v=>v.toFixed(2)).join('/'));
 }
 for(const success of [false,true]){
   const route=success?'through':'missed';
   for(const press of [releaseTick(h),14.67,31.96]){
     const q=newRoute(route,h,press,true),slot=nextSlot(q);
     assert.equal(slot.index,success?2:1);
     assert.equal(addTap(q,slot.open-.02),false);
     assert.equal(addTap(q,slot.open+.01),true);
     assert.equal(addTap(q,slot.open+.01),false);
     assert.equal(addTap(q,slot.launch+.6),false);
     assert.equal(q.acts[0].label,success?'返撩':'平刺');
     const late=newRoute(route,h,press,true);
     assert.equal(addTap(late,nextSlot(late).close),false);
     assert.equal(late.acts.length,0);
     const r=newRoute(route,h,press,true);
     const t=nextSlot(r).close-.01;
     assert.ok(addTap(r,t)&&r.acts[0].start>t);
     assert.ok(r.acts[0].hit)
   }
 }
}
for(const [i,row] of cuts.entries()){
 const q=demoRoute(row[5],!!row[7]);
 const calc={tag:q.tag,blue:q.blue,heavy:q.heavy,audio:scoreRoute(q),strikes:eventsOf(q),inputs:[CONTACT+q.down,...q.acts.map(a=>a.tap)]};
 assert.deepEqual(calc,marks[i]);
}
console.log("PASS R281/R282 contact paths, click boundaries and audio");
`);
exec(assert,JSON.parse(read("data/link-cuts.json")),JSON.parse(read("data/link-marks.json")));
