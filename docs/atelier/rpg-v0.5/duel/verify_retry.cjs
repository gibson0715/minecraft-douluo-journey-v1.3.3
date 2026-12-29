const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const src=read('src/rig.js')+['duel','follow','chain'].map(n=>read('src/angle/'+n+'.js')).join('')+read('src/retry/angle.js');
const test=new Function('assert','out',src+'\n('+function test(assert,out){
const expected={
 crack:['返撩',130,'截月',40],coat:['返撩',40,'平刺',40],again:['返撩',10],wrong:['返撩',40,'平刺',40],rest:['平刺',10],stop:['返撩',130],hold:[],guard:[]
};
function check(q,answer,scan){
 const list=hitsAt(q),sfx=soundAngle(q);
 assert.deepEqual(list.flatMap(a=>[a.name,a.percent]),['回刺',10,'返撩',10,...answer]);
 const impacts=sfx.filter(a=>/^(iron|flesh)/.test(a[0]));
 assert.deepEqual(impacts.map(a=>a[1]),list.filter(a=>a.hit).map(a=>a.at/20));
 assert.equal(impacts.filter(e=>e[0].startsWith("flesh")).length,list.filter(a=>a.kind==='外露裂痕').length);
 assert.equal(sfx.filter(e=>e[0].startsWith('parry')).length,1);
 if(!scan)return;
 let times=list.filter(a=>a.hit).map(a=>a.at),arr=[...times];
 for(let t=q.first-1;t<=q.end;t+=.02)arr.push(t);
 arr.sort((x,y)=>x-y);
 let prev=false,encounters=[],last,lastR,peak=0,maxRoot=0;
 for(const t of arr){
   const v=studyHero(t,q),z=partner(t,q);
   assert.ok(v.dat.every(Number.isFinite)&&z.dat.every(Number.isFinite));
   if(last){peak=Math.max(peak,len(sub(last,v.tip)));maxRoot=Math.max(maxRoot,len(sub(lastR,v.root)))}
   last=v.tip;lastR=v.root;
   const h=firstPart(v,z);if(h&&!prev)encounters.push(t);prev=!!h;
 }
 out(q.mode,answer.join(' '),encounters.length+' contacts','peak step '+peak.toFixed(5),'max root '+maxRoot.toFixed(5));
 assert.equal(encounters.length,times.length,q.mode+' extra touch at '+encounters);
 for(let i=0;i<times.length;i++)assert.ok(Math.abs(times[i]-encounters[i])<.021);
 assert.ok(peak<.13&&maxRoot<.05);
}
for(const h of [true,false]){
 for(const [mode,answer] of Object.entries(expected))check(retryDemo(mode,h),answer,true);
 const a=retryDemo('crack',h),b=retryDemo('coat',h),c=retryDemo('again',h);
 assert.deepEqual(tapMoments(a),tapMoments(b));
 assert.deepEqual(tapMoments(a).slice(0,5),tapMoments(c));
 assert.deepEqual(a.extra.where,b.extra.where);assert.deepEqual(a.extra.where,c.extra.where);
 for(const dir of [1,-1])for(const mode of ['crack','coat','again']){
  for(const age of [.08,2.84,12.75]){
   const q=newRetry(mode,h),t=q.since+age;
   assert.ok(!retryStep(q,q.since-.1,dir)&&!retryTap(q,q.since-.1));
   assert.ok(retryStep(q,t,dir)&&!retryStep(q,t+.041,-dir));
   assert.ok(retryTap(q,t+.5));assert.ok(!retryTap(q,t+1.18));
   assert.ok(!settleRetry(q,q.extra.end-.02)&&q.acts.length===1);
   assert.ok(settleRetry(q,q.extra.end)&&!settleRetry(q,q.extra.end+.12));
   assert.ok(q.acts.length===2);
   const k=q.acts[1];
   assert.ok(!retryTap(q,k.hit.at-.1));
   assert.ok(!retryStep(q,k.hit.at+.02,dir));
   assert.equal(retryTap(q,k.hit.at+1.5),mode!=='again');
   assert.ok(!retryTap(q,k.hit.at+2));
   check(q,expected[dir===1&&mode==='crack'?'wrong':mode],false);
  }
 }
 const no=newRetry('crack',h);
 assert.ok(retryStep(no,no.since+2,-1));
 assert.equal(settleRetry(no,no.extra.end),false);
 assert.equal(no.acts.length,1);
 assert.ok(retryTap(no,no.extra.end+.2));
 assert.equal(no.acts[1].hit.crack,true);
 assert.ok(!retryTap(no,no.acts[1].hit.at+SPAN_NEXT));
 const g=newRetry('crack',h);breakToGuard(g,g.since+.5);assert.ok(!retryStep(g,g.since+1,-1)&&!retryTap(g,g.since+1));
}
out("PASS R287 R288 both dodge directions, rebound limit, actual seam, ordinary restart, no auto attack");
}.toString()+')(assert,out)');
test(assert,console.log);
