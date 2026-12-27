"""Original bevelled reliefs used on the supplied Douluo map.
Local origin is the centre of the survey block horizontally, feet vertically.
The native loader uploads these compact triangles once, with no block ticks or entities.
"""
from pathlib import Path
import math,gzip,struct
from math import sqrt,sin,cos,pi,hypot,tau,atan2
from dataclasses import dataclass

# Last byte is surface reflectance. The two brightest ranges are reserved for lit inlays.
def swatch(rgb,metal=8):return int(rgb,16)*256+metal
BONE=swatch('f7ebd7',31)
PEARL=swatch('cee0d9',42)
STONE=swatch('9caeb0',22)
GILT=swatch('e0af52',211)
LIME=swatch('f6d999',184)
OCHRE=swatch('966833',171)
BRONZE=swatch('6b4a29',152)
SLATE=swatch('344553',78)
PATINA=swatch('287575',102)
LAPIS=swatch('1b4352',97)
JADE=swatch('54bdb2',136)
AZURE=swatch('62bdde',126)
WHITE=swatch('e5feff',250)
GLOW=swatch('ffeeae',249)
DEPTH=swatch('091b28',58)
INK=swatch('111922',122)
BLACK=swatch('202834',131)
DEEP=swatch('24324c',164)
MIST=swatch('a5d5d2',87)

def spline(knots,n):
    a=[knots[0],*knots,knots[-1]]
    for i in range(1,len(a)-2):
        for j in range(n):
            t=j/n
            yield tuple(p+.5*t*((q-o)+t*((2*o-5*p+4*q-r)+t*(3*(p-q)+r-o)))
                        for o,p,q,r in zip(a[i-1],a[i],a[i+1],a[i+2]))
    yield knots[-1]

class Mesh:
    def __init__(self):
        self.data=[]
    def tri(self,a,b,c,color):
        p,q,r=(tuple(round(t*256) for t in v)for v in (a,b,c))
        if p==q or q==r or r==p:return
        u=[q[i]-p[i]for i in range(3)]
        v=[r[i]-p[i]for i in range(3)]
        if all(u[(i+1)%3]*v[(i+2)%3]==u[(i+2)%3]*v[(i+1)%3]for i in range(3)):return
        self.data.extend((*t,color) for t in (p,q,r))
    def quad(self,a,b,c,d,color):
        self.tri(a,b,c,color);self.tri(c,d,a,color)
    def lathe(self,knots,color,sides=12,origin=(0,0,0),fold=0):
        x,y,z=origin
        prev=None
        for i,(h,r)in enumerate(knots):
            line=[]
            for j in range(sides):
                phi=tau*j/sides
                rad=r*(1-(j%2)*fold)
                line.append((x+rad*cos(phi),y+h,z+rad*sin(phi)))
            if prev:
                tint=color if isinstance(color,int)else color[(i-1)%len(color)]
                for j in range(sides):
                    self.quad(prev[j-1],prev[j],line[j],line[j-1],tint)
            prev=line
    def export(self,dest):
        n=len(self.data)
        assert 0<n<=300000 and n%3==0,n
        dest.parent.mkdir(exist_ok=True,parents=True)
        fmt=struct.Struct('>hhhI')
        buf=struct.pack('>ii',0x444c4231,n)+b''.join(fmt.pack(*v)for v in self.data)
        payload=gzip.compress(buf,compresslevel=8,mtime=0)
        dest.write_bytes(payload)
        print(dest.name,n//3,'triangles,',len(payload),'bytes',flush=True)

@dataclass
class Panel:
    mesh: Mesh
    x:float
    y:float
    z:float
    sx:float=1
    sy:float=1
    sz:float=1
    def transform(self,x=0,y=0,z=0,sx=1,sy=1,sz=1):
        return Panel(self.mesh,self.x+self.sx*x,self.y+self.sy*y,self.z+self.sz*z,self.sx*sx,self.sy*sy,self.sz*sz)
    def mirror(self):return self.transform(sx=-1)
    def xyz(self,x,y,z):
        return self.x+self.sx*x,self.y+self.sy*y,self.z+self.sz*z
    def stroke(self,col,points,w=.05,d=.02,h=.026,n=3,ridge=True):
        # Each path carries a half-width. A three-face profile catches the light
        # on its shoulders and gives the stone a real silhouette when seen from the side.
        pts=list(spline([(p[0],p[1],w if len(p)<3 else p[2])for p in points],n))
        previous=None
        for i,(x,y,r) in enumerate(pts):
            u,v,_=pts[max(0,i-1)]
            a,b,_=pts[min(len(pts)-1,i+1)]
            l=max(.00001,hypot(a-u,b-v))
            dx,dy=(b-v)/l,(u-a)/l
            r=max(.001,r)
            profile=((-1,0),(-.51,.82),(.23,1),(1,0))if ridge else ((-1,0),(0,1),(1,0))
            row=[self.xyz(x+dx*r*k,y+dy*r*k,d+h*t)for k,t in profile]
            if previous:
                for j in range(len(row)-1):
                    self.mesh.quad(previous[j],previous[j+1],row[j+1],row[j],col)
            previous=row
    def jewel(self,x,y,rx,ry,col,d=.02,h=.065,count=12,rot=0):
        edge=lambda i,k,zz:self.xyz(x+k*rx*cos(rot+i*tau/count),y+k*ry*sin(rot+i*tau/count),zz)
        top=self.xyz(x,y,d+h)
        for i in range(count):
            a,b=edge(i,1,d),edge(i+1,1,d)
            u,v=edge(i,.71,d+h*.67),edge(i+1,.71,d+h*.67)
            self.mesh.quad(a,b,v,u,col)
            self.mesh.tri(u,v,top,col)
    def ellipse(self,x,y,rx,ry,col,w=.06,d=.02,h=.07,count=24,lo=0,hi=tau,rot=0):
        pts=[]
        for i in range(count+1):
            a=lo+(hi-lo)*i/count
            v,t=rx*cos(a),ry*sin(a)
            pts.append((x+v*cos(rot)-t*sin(rot),y+t*cos(rot)+v*sin(rot)))
        self.stroke(col,pts,w,d,h,1,False)
    def spiral(self,x,y,r,phi,col,w,d,h,twist=1,count=18):
        pts=[]
        for i in range(count+1):
            t=i/count;theta=phi+twist*1.91*pi*t
            pts.append((x+r*(1-.81*t)*cos(theta),y+r*(1-.81*t)*sin(theta),w*(1-.85*t)))
        self.stroke(col,pts,d=d,h=h,n=1,ridge=False)
    def bar(self,x1,y1,x2,y2,w,col,d=.02,h=.04):
        self.stroke(col,[(x1,y1),(x2,y2)],w,d,h,1)
    def ray(self,x,y,theta,length,w,col,d,h,sweep=0):
        pts=[]
        for i in range(5):
            t=i/4
            k=theta+t*sweep
            pts.append((x+length*t*cos(k),y+length*t*sin(k),w*max(.01,sin(t*pi)**.85)))
        self.stroke(col,pts,d=d,h=h,n=2,ridge=False)
    def tile(self,x0,y0,x1,y1,col,d):
        self.mesh.quad(self.xyz(x0,y0,d),self.xyz(x1,y0,d),self.xyz(x1,y1,d),self.xyz(x0,y1,d),col)
