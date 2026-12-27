"""Deterministic 64 px block materials. No source art, texture extraction or network.
Coordinates are texel centres. Heights are in texels, not world units.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import math, zlib, io, json
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path
import numpy as np
from PIL import Image

N=64
Y,X=np.mgrid[0:N,0:N].astype('f')+.5
U,V=X/N,Y/N
PI=np.pi
TAU=2*PI
x,y=np.abs(X-N/2),np.abs(Y-N/2)
r=np.hypot(x,y)
a=np.arctan2(y,x)
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
def cut(t,w=.86):
    return 1-smooth(t/w+.5)
def line(d,t=1.0):
    return cut(np.abs(d)-t*.5)
def band(x,a,b):
    return cut(a-x)*cut(x-b)
def paint(c):
    if isinstance(c,str):
        return np.array(list(bytes.fromhex(c)),dtype=float)
    return np.asarray(c,dtype=float)
def blend(src,dst,f):
    return src+(paint(dst)-src)*np.asarray(f)[...,None]
def edge(t,s):
    return np.minimum(t%s,(-t)%s)
def dist(d,e):
    return np.hypot(d,e)
def gradient(t):
    return (np.roll(t,-1,axis=1)-np.roll(t,1,axis=1))*.5,(np.roll(t,-1,axis=0)-np.roll(t,1,axis=0))*.5
def pattern(seed):
    return np.random.default_rng(zlib.crc32(seed.encode()))
def noise(seed,w,h=None):
    """Periodic smoothly interpolated value noise, no discontinuity at UV seams."""
    if h is None:h=w
    u,v=U*w,V*h
    gen=pattern(seed)
    src=gen.normal(size=(h,w))
    i,j=u.astype(int),v.astype(int)
    f,g=smooth(u-i),smooth(v-j)
    def at(a,b):return src[(j+b)%h,(i+a)%w]
    return ((1-f)*at(0,0)+f*at(1,0))*(1-g)+((1-f)*at(0,1)+f*at(1,1))*g

def cloud(name,w=3,h=None):
    h=h or w
    return sum(k*noise(name+str(i),w*(2**i),h*(2**i)) for i,k in enumerate((.70,.40,.25,.11)))
def segment(px,py,p,q):
    dx=q[0]-p[0];dy=q[1]-p[1]
    t=np.clip(((px-p[0])*dx+(py-p[1])*dy)/(dx*dx+dy*dy),0.,1.)
    return np.hypot(px-p[0]-t*dx,py-p[1]-t*dy)
def trace(px,py,path,th=1.25):
    return cut(np.minimum.reduce([segment(px,py,p,q)for p,q in zip(path,path[1:])])-th/2)
def gild(s,m,amount=.36):
    s.tint('986130',m*.98)
    s.tint('e5b870',m*np.clip(.69+.27*np.sin((U+.71*V)*TAU*1.7),0,1))
    s.f0=np.where(m>.6,231,s.f0)
    s.shine+=m*41
    s.z+=m*amount
def bytes_png(rgb):
    b=io.BytesIO()
    Image.fromarray(np.rint(rgb).clip(0,255).astype('uint8')).save(b,'PNG',compress_level=9)
    return b.getvalue()

class Surface:
    def __init__(self,name,c,shine=71,f0=10,porous=45):
        self.name=name
        self.rgb=paint(c)+np.zeros((N,N,1))
        self.z=np.zeros_like(X)
        self.ao=np.full_like(X,253.)
        self.f0=np.full_like(X,f0)
        self.shine=np.full_like(X,shine)
        self.porous=np.full_like(X,porous)
        self.light=np.zeros_like(X)
    def tone(self,t):
        self.rgb+=np.asarray(t)[...,None]
    def tint(self,c,m):self.rgb=blend(self.rgb,c,m)
    def rim(self,d,width=1.25,depth=.49,dark=12):
        f=1-smooth((d-.03)/width)
        self.z-=depth*f
        self.ao-=f*25
        self.tone(-dark*f)
        self.shine-=28*f
    def frames(self,moment=0):
        dx,dy=gradient(self.z)
        n=np.sqrt(dx*dx+dy*dy+1)
        # Gentle baked bevels keep readability on ordinary rendering paths.
        col=self.rgb+((dx+dy)*25./n)[...,None]
        norm=np.stack([127.5-127.5*dx/n,127.5-127.5*dy/n,self.ao.clip(80,255),
                       (254+37*(self.z-self.z.max())).clip(1,255)],axis=2)
        spec=np.stack([self.shine.clip(4,243),self.f0,self.porous.clip(0,64),self.light.clip(0,254)],axis=2)
        return {'':col,'_n':norm,'_s':spec}

class Library:
    def __init__(self):
        self.payload={}
        self.names=[]
    def write(self,f,s):
        assert f not in self.payload,f
        self.payload[f]=s if isinstance(s,bytes) else json.dumps(s,ensure_ascii=False,separators=(',',':')).encode('utf8')
    def material(self,path,s,delay=None):
        namespace,_,name=path.partition(':')
        if not _:namespace,name='minecraft',namespace
        start=f'assets/{namespace}/textures/block/{name}'
        frames=s if isinstance(s,list)else [s]
        layers=[t.frames() for t in frames]
        for part in ('','_n','_s'):
            f=start+part+'.png'
            self.write(f,bytes_png(np.concatenate([a[part] for a in layers],axis=0)))
            if len(layers)>1:
                self.write(f+'.mcmeta',{'animation':{'frametime':delay,'interpolate':True,'frames':list(range(len(layers)))}})
        self.names.append(start+'.png')
    def save(self,out):
        self.write('pack.mcmeta',{'pack':{'pack_format':15,'description':'斗罗之旅   ·   琉金石刻   64×\n山海宫阙与民居   /   LabPBR 1.3'}})
        out=Path(out)
        out.parent.mkdir(exist_ok=True,parents=True)
        with ZipFile(out,'w')as z:
            for k,v in sorted(self.payload.items()):
                info=ZipInfo(k,date_time=(2026,1,1,0,0,0))
                info.external_attr=0o100644<<16
                z.writestr(info,v,compress_type=ZIP_DEFLATED,compresslevel=9)
        print(f'{len(self.names)} materials | {len(self.payload)} files | {out.stat().st_size:,} bytes | {out}')
