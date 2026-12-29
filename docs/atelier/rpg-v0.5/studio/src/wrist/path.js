const cap=(n,a=0,b=1)=>Math.max(a,Math.min(n,b)),mix=(a,b,t)=>a+(b-a)*t;
const wave=(a,b,t)=>{let h=cap((t-a)/(b-a));return h*h*(3-2*h)};
const add=(a,b)=>a.map((x,i)=>x+b[i]),mul=(a,k)=>a.map(x=>x*k),blend=(a,b,w)=>a.map((v,i)=>mix(v,b[i],w)),dot=(a,b)=>a.reduce((s,v,k)=>s+v*b[k],0);
const circle=Math.PI*2,rad=a=>a*Math.PI/180;
const offset=(m,j)=>[m[j*4],m[j*4+1],m[j*4+2]],xyz=m=>offset(m,3);
function cubic(a,b,c,d,h){const u=1-h;
 return a.map((v,k)=>u*u*u*v+3*u*u*h*b[k]+3*u*h*h*c[k]+h*h*h*d[k])}
