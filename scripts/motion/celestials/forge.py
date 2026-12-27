"""Small, deterministic sculpting tools for the client spell apparitions.
Coordinates are metres, +Y is up and +Z is the attack direction. No image planes.
Bake with 'python scripts/motion/celestials/bake.py' using the Python stdlib.
"""
import math, gzip, struct, io
from pathlib import Path
from math import sin,cos,pi,sqrt,atan2,tau
ASSETS=Path(__file__).resolve().parents[3]/"mod/src/main/resources/assets/douluoui/celestials"
X,Y,Z=(1.,0.,0.),(0.,1.,0.),(0.,0.,1.)
SIDES=(-1,1)
# Material numbers shared with celestial.fsh. Rig weights occupy the other light UV.
METAL,EDGE,SCALE,FLAME,PLUME,FUR,GLASS,PETAL,JADE,GHOST,ARC,STONE,SILK,EYE,ICE,WATER,HIDE,BRASS,MAGMA,MIST=range(20)
def add(a,b):return a[0]+b[0],a[1]+b[1],a[2]+b[2]
def sub(a,b):return a[0]-b[0],a[1]-b[1],a[2]-b[2]
def mul(a,x):return a[0]*x,a[1]*x,a[2]*x
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def unit(a):return mul(a,1/sqrt(max(1e-16,dot(a,a))))
def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def rotate(v,axis,a):
    c=cos(a)
    return add(add(mul(v,c),mul(cross(axis,v),sin(a))),mul(axis,dot(v,axis)*(1-c)))
def radial(a,y=0,r=1):return (r*cos(a),y,r*sin(a))
def clamp(x):return max(0,min(1,x))
def blend(a,b,t):
    k=clamp(t)
    return sum(round(((a>>i)&255)*(1-k)+((b>>i)&255)*k)<<i for i in (0,8,16))
def spline(seq,t):
    if isinstance(seq,(float,int)):return seq
    if callable(seq):return seq(t)
    n=len(seq)-1
    f=clamp(t)*n
    i=min(int(f),n-1)
    t=f-i
    if not n:return seq[0]
    a,b,c,d=seq[max(i-1,0)],seq[i],seq[i+1],seq[min(i+2,n)]
    def f(a,b,c,d):
        return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
    if isinstance(a,(tuple,list)):return tuple(f(*args) for args in zip(a,b,c,d))
    return f(a,b,c,d)
def mat(x,t,s):return x(t,s) if callable(x) else x
def bend(a,b,c,d,t):return mix(mix(mix(a,b,t),mix(b,c,t),t),mix(mix(b,c,t),mix(c,d,t),t),t)
def hue(a,b):return lambda t,u:blend(a,b,t)
def sq(x,n):return math.copysign(abs(x)**n,x)
class Form:
    def __init__(self):
        self.data=bytearray()
        self.faces=[]
        self.count=0
        self.steps=[]
        self.rig=0
        self.weight=1.
    def bind(self,rig=0,weight=1.):
        self.rig=rig
        self.weight=weight
    def transform(self,origin=(0,0,0),axis=Y,angle=0,scale=1.):
        self.steps.append((origin,unit(axis),angle,scale))
    def pop(self):self.steps.pop()
    def project(self,p):
        for origin,axis,angle,k in reversed(self.steps):
            p=add(origin,rotate(mul(p,k) if isinstance(k,(int,float)) else tuple(i*j for i,j in zip(p,k)),axis,angle))
        return p
    def put(self,p,n,u,v,rgb,style,weight):
        assert dot(p,p)<220
        self.data.extend(struct.pack('>hhhIhhBBBbbb',*(round(i*2048) for i in p),rgb,
            round(2048*u),round(2048*v),style,self.rig,round(clamp(weight)*255),*(round(min(1,max(-1,i))*127) for i in n)))
        self.count+=1
    def grid(self,rows,sides,color,style,func,wrap=True,flat=False):
        pts=[[self.project(func(i/rows,j/sides)) for j in range(sides+1)]for i in range(rows+1)]
        if flat:
            for i in range(rows):
                for j in range(sides):
                    a,b,c,d=pts[i][j],pts[i+1][j],pts[i+1][j+1],pts[i][j+1]
                    n=unit(cross(sub(c,a),sub(d,b)))
                    k=self.count
                    for p,x,y in ((a,i,j),(b,i+1,j),(c,i+1,j+1),(d,i,j+1)):
                        t=x/rows;v=y/sides
                        self.put(p,n,t,v,mat(color,t,v),mat(style,t,v),spline(self.weight,t))
                    self.faces.extend((k,k+1,k+2,k,k+2,k+3))
            return
        start=self.count
        for i,row in enumerate(pts):
            for j,p in enumerate(row):
                t=i/rows;v=j/sides
                a=sub(pts[min(i+1,rows)][j],pts[max(i-1,0)][j])
                b=sub(row[(j+1)%sides] if wrap else row[min(j+1,sides)],row[(j-1)%sides] if wrap else row[max(j-1,0)])
                n=unit(cross(a,b))
                self.put(p,n,t,v,mat(color,t,v),mat(style,t,v),spline(self.weight,t))
                if i<rows and j<sides:
                    k=start+i*(sides+1)+j
                    self.faces.extend((k,k+sides+1,k+1,k+1,k+sides+1,k+sides+2))
    def gem(self,p,r,color,style=METAL,n=10,m=6,power=1,flat=False):
        if isinstance(r,(float,int)):r=r,r,r
        def sample(t,v):
            a=v*tau;b=(t-.5)*3.109
            return add(p,(r[0]*sq(cos(a)*cos(b),power),r[1]*sq(sin(b),power),r[2]*sq(sin(a)*cos(b),power)))
        self.grid(m,n,color,style,sample,flat=flat)
    def tube(self,points,width,color,style,depth=None,axis=X,n=7,m=10,twist=0.,flat=False,power=1.,lobes=0):
        # Parallel transport keeps the seam continuous through the throat of a curl.
        frame=[];right=unit(axis)
        for i in range(m+1):
            t=i/m
            p=spline(points,t)
            d=unit(sub(spline(points,clamp(t+.001)),spline(points,clamp(t-.001))))
            if abs(dot(right,d))>.994:right=Y if abs(d[1])<.83 else X
            up=unit(cross(d,right));right=unit(cross(up,d))
            w=max(.0006,spline(width,t));h=max(.0006,spline(depth,t)) if depth is not None else w
            frame.append((p,mul(right,w),mul(up,h),spline(twist,t) if not isinstance(twist,(int,float)) else t*twist))
        def sample(t,s):
            p,a,b,r=frame[round(t*m)]
            k=tau*s+r
            d=1+(.105*sin(k*lobes+2*t) if lobes else 0)
            return add(p,mul(add(mul(a,sq(cos(k),power)),mul(b,sq(sin(k),power))),d))
        self.grid(m,n,color,style,sample,flat=flat)
    def band(self,p,axis,r,w,color,style=BRASS,n=22,k=5,span=tau,start=0):
        norm=unit(axis)
        across=unit(cross(norm,X if abs(norm[0])<.9 else Z))
        into=cross(norm,across)
        def sample(t,v):
            a=t*span+start
            center=add(mul(across,cos(a)),mul(into,sin(a)))
            thickness=spline(w,t)
            return add(p,add(mul(center,r+cos(tau*v)*thickness),mul(norm,sin(tau*v)*thickness)))
        self.grid(n,k,color,style,sample)
    def stroke(self,points,width,rgb,style=EDGE,m=7):
        self.tube(points,width,rgb,style,n=4,m=m)
    def leaf(self,guide,axis,width,color,style=PLUME,vein=None,twist=0.,m=8,n=6,tip=.045,wave=.0):
        axis=unit(axis)
        def sample(t,s):
            p=spline(guide,t);k=2*s-1.
            g=unit(sub(spline(guide,clamp(t+.001)),spline(guide,clamp(t-.001))))
            h=unit(cross(g,axis));a=rotate(unit(cross(h,g)),g,t*twist)
            w=(tip+max(0,sin(pi*(t**.85)))**.71)*width if isinstance(width,(float,int)) else spline(width,t)
            h=cross(g,a)
            return add(p,add(mul(a,w*k*(1+wave*sin(15.*t+3*k))),mul(h,w*(.17*k*k-.1*abs(k)))))
        self.grid(m,n,color,style,sample,False)
        if vein is not None:self.stroke(guide,[.015,.009,.001],vein,EDGE,m)
    def dump(self):
        assert not self.steps and 0<self.count<65536 and len(self.faces)%3==0,(self.count,len(self.faces)//3)
        assert len(self.data)==self.count*20
        return struct.pack('>II',self.count,len(self.faces))+self.data+struct.pack('>'+str(len(self.faces))+'H',*self.faces)
