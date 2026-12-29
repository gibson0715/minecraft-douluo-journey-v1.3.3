const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const src=read('src/rig.js')+['duel','follow','chain'].map(n=>read('src/angle/'+n+'.js')).join('')+read('src/reserve/angle.js');
const test=new Function('assert','out',src+'\n('+function test(assert,out){
const expected={
 crack:['返撩',130,'截月',40],coat:['返撩',40,'平刺',40],again:['返撩',10],wrong:['返撩',40,'平刺',40],rest:['平刺',10],stop:['返撩',130],hold:[],guard:[],miss:['返撩',0],fresh:['返撩',0,'平刺',0]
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
 const taps=tapMoments(retryDemo("crack",h));
 for (const tag of ['crack','coat','again','miss','fresh','stop','wrong']) {
   const order=retryDemo(tag,h);
   check(order,expected[tag],true);
   if(['crack','coat','again','miss'].includes(tag))assert.deepEqual(tapMoments(order),taps);
   if(tag==='fresh')assert.deepEqual(tapMoments(order).slice(0,-1),taps);
 }
 for (const tag of ['crack','coat','again','miss']) {
   for (const d of [0,.4,1]) {
    const q=newRetry(tag,h);
    assert.ok(retryStep(q,q.since+2.84,-1));
    assert.ok(retryTap(q,q.extra.start+3.07));
    assert.ok(!retryTap(q,q.extra.start+3.77));
    assert.equal(q.reserve,null);
    settleRetry(q,q.extra.end);
    const k=q.acts[1],end=outcomeTime(k);
    const x=k.start+d*(end-k.start-.008);
    assert.ok(retryTap(q,x));
    assert.ok(!retryTap(q,x)&&!retryTap(q,x+.002));
    assert.equal(q.reserve,x);
    assert.equal(q.acts.length,2);
    assert.ok(!settleIntent(q,end-.001));
    assert.equal(q.reserve,x);
    assert.equal(q.acts.length,2);
    assert.equal(q.resolved,false);
    const landed=tag==='crack'||tag==='coat';
    assert.equal(settleIntent(q,end),landed);
    assert.ok(q.resolved&&q.reserve===null&&q.acts.length===(landed?3:2));
    assert.ok(!settleIntent(q,end+.15));
    if(landed){
      assert.equal(q.acts[2].tap,x);
      assert.ok(q.acts[2].start>=end);
      assert.ok(!retryTap(q,end+.6));
    }
    check(q,expected[tag],false);
    if(tag==='miss'){
     assert.ok(retryTap(q,end+1.1)&&!retryTap(q,end+1.2));
     check(q,expected.fresh,false);
    }
   }
 }
}
out("PASS R289 R290 measured blade contacts, distinct inputs, identical timings, precontact and end boundary, no stale stab on whiff, no impact sound on misses");
}.toString()+')(assert,out)');
test(assert,console.log);
