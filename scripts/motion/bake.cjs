// Run with Node 20+: node scripts/motion/bake.cjs. No npm packages required.
// Each DLM3 file contains local-space 3D emitter paths at 20 Hz. No rendered frames or textures.
const fs = require('node:fs'), path = require('node:path');
const render = require('./choreography.cjs');
const root = path.resolve(__dirname, '../..');
const assets = path.join(root, 'mod/src/main/resources/assets');
const {weapons} = require(path.join(assets, 'douluo/data/moves.json'));
const dir = path.join(assets, 'douluoui/motion');
const {weapons:rules} = require(path.join(assets,'../data/douluoui/combat.json'));
fs.mkdirSync(dir, {recursive:true});
function simplify(points, limit) {
  if(points.length <= 2) return points;
  const result=[points[0]];
  function visit(a,b) {
    const [x,y,z] = points[a], u=points[b][0]-x, v=points[b][1]-y, w=points[b][2]-z;
    const len=u*u+v*v+w*w;
    let best=limit*limit, ix=-1;
    for(let i=a+1;i<b;i++) {
      let [dx,dy,dz]=points[i];dx-=x;dy-=y;dz-=z;
      const q=len>1e-10? Math.min(1, Math.max(0,(dx*u+dy*v+dz*w)/len)):0;
      dx-=q*u;dy-=q*v;dz-=q*w;
      const d=dx*dx+dy*dy+dz*dz;
      if(d>best){best=d;ix=i;}
    }
    if (ix>=0){visit(a,ix);result.push(points[ix]);visit(ix,b);}
  }
  visit(0,points.length-1);
  result.push(points[points.length-1]);
  return result;
}
const byte=v=>Math.max(1,Math.min(255,Math.round(v)));
let total=0, nodes=0, strokes=0, clips=0, peak=0;
for(const w of weapons) for (const s of w.skills) {
  const skill=rules[w.wid-1].skills[s.slot-1];
  if(skill.id!==s.id||s.ticks.active!==skill.startupTicks)throw Error('Timeline mismatch '+s.id);
  const g = skill.geometry;
  const reach = g.length || g.reach || 0;
  const radius = g.radius || g.halfWidth || 0;
  const dash = g.shape==='突'?g.length:0;
  const out=Buffer.alloc(8<<20);
  let p=0;
  function u8(v){out.writeUInt8(v,p++);}
  function u16(v){out.writeUInt16BE(v,p);p+=2;}
  function u32(v){out.writeUInt32BE(v,p);p+=4;}
  function f32(v){out.writeFloatBE(v,p);p+=4;}
  const color=s=>parseInt(s.slice(1),16);
  u32(0x444c4d33);u8(w.wid);u8(s.slot);u8(s.ticks.active);u8(s.clipEnd+1);
  f32(reach);f32(radius);f32(dash);f32(0);
  u32(color(w.colors[0]));u32(color(w.colors[1]));
  let first=0;
  for(let tick=0;tick<=s.clipEnd;tick++) {
    let n=0,begin=p;u16(0);
    const anchor=render(w,s,tick,(ps,c,width,e,type)=>{
      if(e<.029||width<=.00001||ps.length<1)return;
      if(!Number.isFinite(e+width)||!/^#[\da-f]{6}$/i.test(c))throw Error('Invalid stroke '+s.id);
      let v=simplify(ps,type===3?.045:.019);
      if (v.length>255)throw Error('Oversized stroke '+s.id);
      u8(v.length);u8(type);u8(byte(width*(type===2?120:850)));u8(byte(e*200));
      const rgb=color(c);u8(rgb>>>16);u8((rgb>>8)&255);u8(rgb&255);
      for (const xyz of v) for (const k of xyz) {
        if(!Number.isFinite(k)||Math.abs(k)>=31.999) throw Error('Invalid point '+s.id);
        out.writeInt16BE(Math.round(1024*k),p);p+=2;
      }
      nodes+=v.length;strokes++;n++;
    });
    if(tick===s.ticks.active)out.writeFloatBE(anchor,20);
    if(n>0)first++;
    peak=Math.max(peak,n);
    out.writeUInt16BE(n,begin);
  }
  if(first<3)throw Error('Empty animation '+s.id);
  fs.writeFileSync(path.join(dir,s.id+'.dlm'),out.subarray(0,p));
  total+=p;clips++;
}
if(clips!==160) throw Error('Expected 160 clips');
console.log({clips,bytes:total,strokes,nodes,peak});
