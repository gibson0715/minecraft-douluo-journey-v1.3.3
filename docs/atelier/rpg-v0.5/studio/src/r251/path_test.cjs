'use strict';
const {left,over,study,measure,sample,clearAt,gap}=require('./path.js');
const eq=require('node:assert/strict');
for(let [dist,b] of [[23.99,false],[24,false],[24.01,true],[26,true]]){
 const q=study(1,dist);eq.equal(q.straight,12);eq.equal(q.far,b);
}
const trail=measure([[0,0],[0,0],[0,7],[12,7],[12,0]]);
eq.equal(over(trail,1.999),true);eq.equal(over(trail,2),false);
eq.equal(over(trail,3),false);eq.equal(left(trail,3),23);eq.equal(left(trail,29),0);
eq.deepEqual(trail.at(8),[1,7]);eq.throws(()=>measure([]));eq.throws(()=>measure([[NaN,1]]));
let count=0,min=999,ups=0;
for(const q of [study(0),study(1),study(2),study(3),study(3,undefined,true),study(4),study(0,18),study(0,23.99),study(1,24.01),study(2,30)]){
 let last=null;
 for(let frame=0;frame<=q.end*16;frame++){
  let X=sample(q,frame/16),old=sample(q,frame/16,true);count++;
  eq.equal(X.s,old.s);eq.equal(X.turn,old.turn);eq.equal(X.remaining,old.remaining);eq.equal(X.hero[0],old.hero[0]);
  // Radius includes all 72 shader quads, not just the centre of the glyph.
  const margin=clearAt(q,X.point)-X.r*(1+.106*(2.82+3.58+.125*.88));
  eq.ok(margin>0);min=Math.min(min,margin);
  if(q.far){
    eq.equal(X.lineStart,X.lineEnd);
    eq.ok(X.point[0]===-6||X.point[0]===6);
    if(last&&X.point[0]!==last.point[0]){eq.ok(!last.visible&&!X.visible&&X.dash===0);ups++}
  }else{
    eq.ok(X.visible);
    if(last)eq.ok(gap(last.point,X.point)<.053);
    if(q.id<3)eq.equal(X.r,.78);
  }
  if(last)eq.ok(X.turn<last.turn);
  if(X.lineEnd>X.lineStart)for(let s=X.lineStart;s<=X.lineEnd;s+=.25)eq.ok(clearAt(q,q.silk(s))>.36);
  last=X
 }
 eq.equal(last.r,.78);eq.equal(last.visible,true);eq.ok(gap(last.hero,last.point)>=1.4);
}
const both=study(3),other=study(3,undefined,true);
for(let t=0;t<=both.end;t++){
 const a=sample(both,t),b=sample(other,t);
 eq.ok(Math.abs(a.point[0]+b.point[0])<1e-9);eq.equal(a.point[1],b.point[1])
}
const mid=study(1);
for(const p of mid.route.sums.slice(1,-1)){
 const a=mid.silk(p-.01),b=mid.silk(p),c=mid.silk(p+.01);
 eq.ok(gap(b,mid.route.at(p))>.1);
 for(let j of [0,1])eq.ok(Math.abs(a[j]+c[j]-2*b[j])<.0001)
}
for(const p of [27,28,29])eq.ok(sample(study(2),p).swirl===0);
const shaft=study(4),back=sample(shaft,46),outside=sample(shaft,117);
eq.ok(back.r<.25&&back.y<.28&&back.r>0&&back.point[0]<back.hero[0]);
eq.ok(outside.y>.67&&outside.r>.77);
eq.equal(ups,3);
console.log(JSON.stringify({samples:count,margin:min,checks:['12 vs 23.99 24 24.01 26','remaining 26 - 3','no active streak through wall','clear ring, full shader margin','stable turn','mirrored side','low narrow passage','recover full size']},null,2));