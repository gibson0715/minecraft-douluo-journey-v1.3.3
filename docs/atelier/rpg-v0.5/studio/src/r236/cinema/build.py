from pathlib import Path
import sys,json,hashlib
e=Path(__file__).resolve().parent
r=lambda f:f.read_text('utf-8-sig')
s=r(e.parent/'index.html')
base=s[s.index('const DATA='):s.index(' return (t,S,camera)=>{')]
base=base.replace('function hero(dat,first,frame) {','function hero(dat,first,frame,hide=false){').replace('draw(o.v,m)','if(!hide||id!==15)draw(o.v,m)')
base=base.replace('const waist=modify(baseM,0,.737-.085*st.fold,0);','const waist=modify(baseM,0,.737-.085*st.fold-.313*(st.knee||0),0);')
base=base.replace('  const head=rot(rot(modify(core,0,.737,0),0,-st.pitch*.35),1,-st.yaw*.33);','  const head=rot(rot(modify(core,0,.737,0),0,-st.pitch*.268+.28*(st.tilt||0)),1,-st.yaw*.38+.223*(st.knee||0));')
base=base.replace('   const a=sign===1?st.hop:st.step2;','   if(st.knee>.0001){kneelLeg(baseM,waist,st,sign,ink,base,hem);continue}\n   const a=sign===1?st.hop:st.step2;')
base=base.replace('   const arm=rot(rot(modify(core','   if(st.knee>.0001){bracedArm(baseM,core,st,s,ink,base,edge,hem,skin);continue}\n   const arm=rot(rot(modify(core')
base=base.replace(' const F=\x60#version', ' const F=\x60#version')
base=base.replace('if(storm.w>0.0001', """if(storm.w<-.001 && kind!=3){
    vec3 ray=storm.xyz-vertex;
    float r=length(ray);
    vec3 l=ray/(r+.001);
    float dd=dot(l,n);
    float ww=-storm.w*(1.-smoothstep(.24,2.6,r))/(.7+1.2*r*r);
    col+=ww*vec3(.82,.269,.173)*(.152+.643*max(dd,.0)+.1*rim);
 }
 if(kind==1){
   float path=1.-smoothstep(1.31,1.334,abs(vertex.x));
   float inlay=1.-smoothstep(.006,.014,abs(abs(vertex.x)-1.285));
   col=mix(col,col*vec3(2.21,.61,.78),.44*path);
   col+=inlay*vec3(.51,.256,.116);
 }
 if(storm.w>0.0001""")
base=base.replace('col=mix(col,vec3(.089,.159,.219),smoothstep(4.,21.,range)*.72);',"""if(kind==0||kind==1){
   vec3 fill=normalize(vec3(.21,.92,-.26));
   col+=vec3(.081,.051,.024)*max(0.,dot(fill,n))*(1.-smoothstep(.83,7.,abs(vertex.z-5.)));
   col+=vec3(.151,.071,.077)*rim*max(0.,dot(n,normalize(vec3(.8,.21,.24))));
   col*=.784+.216*smoothstep(.02,.271,vertex.y);
 }
 col=mix(col,vec3(.057,.099,.161),smoothstep(4.9,22.,range)*.64);""")
raw=base+'\n'+r(e/'court.js')+'\n'+r(e/'mantle.js')+'\n'+r(e/'take.js')+'\n'+r(e/'beats.js')+'\n'+r(e/'controls.js')
text=r(e/'sheet.html').replace('/*BUNDLE*/',raw)
(e/'index.html').write_text(text,'utf8',newline='\n')
print(len(text),hashlib.sha256(text.encode()).hexdigest())
