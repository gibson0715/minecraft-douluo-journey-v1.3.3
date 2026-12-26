"""Voxel construction tools. All operations work in a local, integer, right-handed grid."""
from __future__ import annotations
from math import sin,cos,pi,hypot,atan2,sqrt,ceil,floor,tau
from collections import defaultdict
from pathlib import Path
from struct import pack
from gzip import compress
import random

class Grid:
    def __init__(self,seed=1):
        self.palette=['air']
        self.ids={'air':0}
        self.columns={}
        self.rand=random.Random(seed)
        self.floor=0
    def idx(self,material):
        if isinstance(material,int):return material
        n=self.ids.get(material)
        if n is None:
            n=len(self.palette)
            assert 0<n<=255
            self.palette.append(material)
            self.ids[material]=n
        return n
    def lookup(self,x,y,z):
        col=self.columns.get((round(x),round(z)))
        return self.palette[col[self.floor+round(y)]] if col is not None else 'air'
    def column(self,x,z):
        pos=(round(x),round(z))
        col=self.columns.get(pos)
        if col is None:
            col=self.columns[pos]=bytearray(224)
        return col
    def set(self,x,y,z,m):
        yi=self.floor+round(y)
        if 0<=yi<224:self.column(x,z)[yi]=self.idx(m)
    def pillar(self,x,z,a,b,m):
        a,b=sorted((self.floor+round(a),self.floor+round(b)))
        a=max(0,a);b=min(223,b)
        if b>=a:self.column(x,z)[a:b+1]=bytes([self.idx(m)])*(b-a+1)
    def box(self,x0,y0,z0,x1,y1,z1,m):
        x0,x1=sorted((round(x0),round(x1)))
        z0,z1=sorted((round(z0),round(z1)))
        a,b=sorted((self.floor+round(y0),self.floor+round(y1)))
        a=max(0,a);b=min(223,b)
        if b<a:return
        fill=bytes([self.idx(m)])*(b-a+1)
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                self.column(x,z)[a:b+1]=fill
    def bulb(self,x,y,z,rx,ry,rz,m,*,hollow=False):
        if min(rx,ry,rz)<=0:return
        mat=self.idx(m)
        for i in range(ceil(x-rx),floor(x+rx)+1):
            for k in range(ceil(z-rz),floor(z+rz)+1):
                s=((i-x)/rx)**2+((k-z)/rz)**2
                if s>1:continue
                h=sqrt(1-s)*ry
                a=ceil(y-h);b=floor(y+h)
                if a>b:continue
                if hollow and b-a>2:
                    self.set(i,a,k,mat);self.set(i,b,k,mat)
                else:self.pillar(i,k,a,b,mat)
    def line(self,p,q,m,r=0,tip=None):
        x,y,z=p;dx,dy,dz=[b-a for a,b in zip(p,q)]
        steps=max(1,ceil(max(abs(dx),abs(dy),abs(dz))*1.6))
        m=self.idx(m)
        if tip is None:tip=r
        for n in range(steps+1):
            u=n/steps
            a,b,c=x+dx*u,y+dy*u,z+dz*u
            radius=r+u*(tip-r)
            if radius>.76:self.bulb(a,b,c,radius,radius,radius,m)
            else:self.set(a,b,c,m)
    def path(self,pts,m,r=0,tip=None):
        if tip is None:tip=r
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            v=(tip-r)/(len(pts)-1)
            self.line(a,b,m,r+v*i,r+v*(i+1))
    def curve(self,pts,m,r=0,tip=None):
        def bez(t):
            p=pts
            while len(p)>1:p=[tuple(u+(v-u)*t for u,v in zip(a,b))for a,b in zip(p,p[1:])]
            return p[0]
        self.path([bez(i/18)for i in range(19)],m,r,tip)
    def disk(self,x,z,y,r,m,inner=0,segments=0,ratio=1):
        at=self.idx(m)
        for i in range(ceil(x-r),floor(x+r)+1):
            for k in range(ceil(z-r),floor(z+r)+1):
                d=hypot(i-x,k-z)
                if d<inner or d>r:continue
                if segments and (atan2(k-z,i-x)*segments/tau)%1>ratio:continue
                self.set(i,y,k,at)
    def torus(self,x,z,y,r,m,thick=0,segs=120,start=0,end=tau):
        self.path([(x+cos(a)*r,y,z+sin(a)*r) for a in (start+(end-start)*i/segs for i in range(segs+1))],m,thick)
    def arch(self,x,y,z,rx,ry,a,m,r=1,start=0,end=pi):
        self.path([(x+rx*cos(t)*cos(a),y+ry*sin(t),z+rx*cos(t)*sin(a))for t in [start+(end-start)*i/54 for i in range(55)]],m,r)
    def rot(self,x,z,dir):
        return Plane(self,x,z,dir)
    def save(self,file):
        # Consecutive vertical runs, grouped by chunk. Origin is 8 blocks inside a chunk.
        buf=bytearray(b'DLB1')
        out=defaultdict(bytearray)
        total=0
        buf+=pack('>B',len(self.palette)-1)
        for material in self.palette[1:]:
            name=material.encode('ascii')
            buf+=pack('>B',len(name))+name
        for (x,z),col in sorted(self.columns.items()):
            assert abs(x)<88 and abs(z)<88,(x,z)
            cx,u=divmod(x+8,16)
            cz,v=divmod(z+8,16)
            data=out[cx,cz]
            y=0
            while y<224:
                if not col[y]:
                    y+=1;continue
                end=y+1
                while end<224 and col[end]==col[y]:end+=1
                data+=bytes([(u<<4)|v,y,end-1,col[y]])
                total+=end-y
                y=end
        out={k:v for k,v in out.items()if v}
        buf+=pack('>H',len(out))
        for (x,z),data in sorted(out.items()):buf+=pack('>bbH',x,z,len(data)//4)+data
        data=compress(buf,compresslevel=6,mtime=0)
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(data)
        return total,len(out),len(data)
class Plane:
    """Rotate local depth around a façade. Positive v is behind the façade."""
    def __init__(self,g,x,z,angle):self.g,self.x,self.z,self.c,self.s=g,x,z,cos(angle),sin(angle)
    def pos(self,u,y,v=0):return self.x+u*self.c-v*self.s,y,self.z+u*self.s+v*self.c
    def pt(self,u,y,v,m):self.g.set(*self.pos(u,y,v),m)
    def pole(self,u,y,v,top,m):
        x,_,z=self.pos(u,y,v)
        self.g.pillar(x,z,y,top,m)
    def stroke(self,pts,m,w=0,tip=None):
        self.g.path([self.pos(*p) for p in pts],m,w,tip)
    def bow(self,pts,m,w=0,tip=None):
        self.g.curve([self.pos(*p) for p in pts],m,w,tip)
    def oval(self,u,y,v,rx,ry,m,r=0,start=0,end=tau):
        self.g.arch(*self.pos(u,y,v),rx,ry,atan2(self.s,self.c),m,r,start,end)
    def block(self,u,y,v,w,h,d,m):
        self.g.bulb(*self.pos(u,y,v),w,h,d,m)
    def wall(self,u0,v0,u1,v1,y0,y1,m):
        for u in range(u0,u1+1):
            for v in range(v0,v1+1):self.pole(u,y0,v,y1,m)
