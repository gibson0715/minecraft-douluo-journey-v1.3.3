// Inputs below are contact receipts, not hit tests. Each resolved edge is
// local to a casting instance, target life and blade pass, not a render frame.
const bladeSamples=[
 [[.604,.706,.369],.0], [[-.623,.747,-.205],.146], [[.53,.846,.168],-.327],
 [[-.434,.873,-.185],-.265], [[.19,.973,.16],.447], [[.235,.951,-.12],-.571]
];
function realCuts(events,castId,lifeId){
 const used=new Set(),result=[];
 for(const r of events.slice().sort((a,b)=>a.time-b.time||a.pass-b.pass)){
  if(r.castId!==castId||r.lifeId!==lifeId||!r.valid||r.method!=='cut'||used.has(r.pass))continue;
  used.add(r.pass);result.push(r);
  if(r.lethal)break
 }
 return result
}
function makePasses(q,volley){
 const n=volley?Number(q.c.edges):1;
 const times=volley?[0,.548,1.051,1.449,1.875,2.344]:[0];
 const all=times.map((dt,i)=>{
   const [N,dist]=bladeSamples[i],plane=norm(!volley&&q.side?[.09,1,.051]:N);
   const tangent=norm(cross(plane,[0,0,1]));
   return {pass:i,castId:1,lifeId:'A/1',method:'cut',valid:q.hit3&&i<n,lethal:i+1===n,time:q.third+dt,plane,dist,tangent};
 });
 return {all,hits:realCuts(all,1,'A/1')}
}
function cutPoint(q,tm){
 const st=body(Math.min(q.v.floorStart,tm),q);
 return add(st.p,[0,1.016,0])
}
function pressTint(t,q){
 if(!q.hit3||!q.v.fatal||q.v.source!=='shock')return 0;
 let dt=t-q.v.burst;
 return .46*bell(dt,-3.6,-.82,.27)+.86*bell(dt,-.21,.31,1.94)+.15*bell(dt,1.55,1.922,3.09)
}