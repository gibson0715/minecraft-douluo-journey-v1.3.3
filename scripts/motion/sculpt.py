"""Build the untextured, articulated combat models. Axes are +Y up and +Z forward."""
from math import sin,cos,pi,sqrt
from pathlib import Path
import json,struct
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'mod/src/main/resources/assets/douluoui/rigs'
BOOK=json.loads((ROOT/'mod/src/main/resources/data/douluoui/combat.json').read_text(encoding='utf8'))
BOSS={e['id']:e for e in BOOK['bosses']}
def add(a,b):return tuple(i+j for i,j in zip(a,b))
def sub(a,b):return tuple(i-j for i,j in zip(a,b))
def mul(a,s):return tuple(i*s for i in a)
def unit(a):return mul(a,1/max(1.e-8,sqrt(sum(v*v for v in a))))
def cross(a,b):
    x,y,z=a;i,j,k=b
    return y*k-z*j,z*i-x*k,x*j-y*i
def blend(a,b,f):
    return sum(round(((a>>i)&255)*(1-f)+((b>>i)&255)*f)<<i for i in (0,8,16))
def tint(a,v):
    return sum(min(255,max(0,round((a>>i&255)*v)))<<i for i in (0,8,16))
def offset(p,x=0,y=0,z=0):return add(p,(x,y,z))
def mirror(p,s):return (p[0]*s,p[1],p[2])
GOLD=0xEDB956
PALE=0xFFE7A5
STEEL=0xCBE0EB
NIGHT=0x111329
INK=0x171223
WHITE=0xEBF5FF
SKIN=0xE7AE88
class Rig:
    def __init__(self,key,scale=1):
        self.key=key;self.scale=scale;self.parts=[]
        self.root=self.bone('base',None,(0,0,0))
    def bone(self,name,parent,origin):
        assert not any(x.name==name for x in self.parts),name
        p=Bone(name,parent,origin)
        self.parts.append(p)
        return p
    def encode(self):
        # DLR2. Names and pivots precede flat triangles. To render, traverse parent before child.
        b=bytearray(struct.pack('>IfH',0x444c5232,self.scale,len(self.parts)))
        for p in self.parts:
            b.extend(struct.pack('>H',len(p.name)))
            b.extend(p.name.encode('ascii'))
            b.extend(struct.pack('>h3fI',self.parts.index(p.parent)if p.parent else -1,*p.origin,len(p.faces)))
            for color,*ps in p.faces:
                coords=[round(n*2048) for pt in ps for n in pt]
                assert all(-32768<=k<=32767 for k in coords),self.key
                b.extend(struct.pack('>I9h',color,*coords))
        OUT.mkdir(parents=True,exist_ok=True)
        (OUT/(self.key+'.dlrig')).write_bytes(b)
        return len(b)
class Bone:
    def __init__(self,name,parent,origin):
        self.name=name;self.parent=parent;self.origin=origin;self.faces=[]
    def tri(self,c,a,b,d):
        cross0=cross(sub(b,a),sub(d,a))
        if sum(t*t for t in cross0)<1.e-16:return
        self.faces.append((c,tuple(a),tuple(b),tuple(d)))
    def quad(self,c,a,b,d,e):
        self.tri(c,a,b,d);self.tri(c,a,d,e)
    def fan(self,c,ps,peak=None,shade=.98):
        if peak is None:peak=tuple(sum(x)/len(ps) for x in zip(*ps))
        for i,a in enumerate(ps):
            self.tri(tint(c,shade if i%2 else 1.04),peak,a,ps[(i+1)%len(ps)])
    def box(self,c,pos,sz):
        x,y,z=pos;w,h,d=mul(sz,.5)
        v=[(x+(w if i&1 else -w),y+(h if i&2 else -h),z+(d if i&4 else -d))for i in range(8)]
        for indices in ((4,5,7,6),(1,0,2,3),(0,4,6,2),(5,1,3,7),(2,6,7,3),(0,1,5,4)):
            self.quad(c,*(v[i] for i in indices))
    def rod(self,c,a,b,r,end=None,n=7):
        if end is None:end=r
        w=unit(sub(b,a))
        if sum(t*t for t in w)<.1:return
        u=unit(cross(w,(0,1,0)if abs(w[1])<.9 else (1,0,0)));v=cross(w,u)
        around=[add(mul(u,cos(i*2*pi/n)),mul(v,sin(i*2*pi/n)))for i in range(n)]
        rings=[[add(p,mul(q,m))for q in around] for p,m in ((a,r),(b,end))]
        for i in range(n):
            k=(i+1)%n
            self.quad(c,rings[0][i],rings[0][k],rings[1][k],rings[1][i])
        if r:self.fan(c,list(reversed(rings[0])),a)
        if end:self.fan(c,rings[1],b)
    def curve(self,colors,pts,radii,n=6):
        for i in range(len(pts)-1):self.rod(colors if isinstance(colors,int)else colors[i%len(colors)],pts[i],pts[i+1],radii[i],radii[i+1],n)
    def layers(self,colors,levels,n=10,axis='y',off=.5):
        # level entries: distance along axis, horizontal & depth radius, side offset, depth offset
        rings=[]
        for t,w,h,*d in levels:
            x,y=(d+[0,0])[:2]
            pts=[]
            for i in range(n):
                a=(i+off)*pi*2/n
                u=x+w*cos(a);v=y+h*sin(a)
                pts.append((u,t,v) if axis=='y' else (u,v,t))
            rings.append(pts)
        for j,(a,b)in enumerate(zip(rings,rings[1:])):
            for i in range(n):
                color=colors(i,j) if callable(colors)else (colors if isinstance(colors,int)else colors[j%len(colors)])
                k=(i+1)%n
                v=(a[i],b[i],b[k],a[k])
                self.quad(color,*(v if axis=='y' else reversed(v)))
        self.fan(colors(0,0)if callable(colors)else colors if isinstance(colors,int)else colors[0],rings[0])
        self.fan(colors(0,len(levels)-2)if callable(colors)else colors if isinstance(colors,int)else colors[-1],rings[-1][::-1])
    def bulb(self,c,pos,r,n=8):
        x,y,z=pos;w,h,d=r
        self.layers(c,[(y+h*t,a*w,a*d,x,z)for t,a in [(-1,.09),(-.68,.72),(.04,1),(.73,.69),(1,.10)]],n)
    def jewel(self,c,at,w,h,z):
        x,y,d=at
        v=[(x-w,y,d),(x,y-h,d),(x+w,y,d),(x,y+h,d)]
        self.fan(c,v,(x,y,d+z),.77);self.fan(tint(c,.65),v[::-1],(x,y,d-z*.5))
    def ring(self,c,center,r,t,n=16,vertical=True):
        x,y,z=center
        def q(i,r):
            a=i*2*pi/n
            return (x+cos(a)*r,y+sin(a)*r,z)if vertical else(x+cos(a)*r,y,z+sin(a)*r)
        for i in range(n):self.quad(c,q(i,r),q(i+1,r),q(i+1,r-t),q(i,r-t))
    def ribbon(self,c,ps,widths,depth=False):
        l=[];r=[]
        for i,p in enumerate(ps):
            d=unit(sub(ps[min(i+1,len(ps)-1)],ps[max(0,i-1)]))
            side=unit(cross(d,(1,0,0)if depth else (0,0,1)))
            l.append(add(p,mul(side,widths[i])));r.append(sub(p,mul(side,widths[i])))
        for i in range(len(ps)-1):self.quad(c if isinstance(c,int)else c[i%len(c)],l[i],r[i],r[i+1],l[i+1])
def horn(p,pts,base,edge,thick):
    p.curve([base,tint(base,1.2),edge],pts,[thick,.82*thick,.49*thick,0],7)
def blade(b,x,z,y,length,w,edge=WHITE,core=STEEL,hilt=GOLD):
    for s in (-1,1):
        b.quad(core,(x,y,z+.055),(x+s*w,y,z),(x+s*w*.64,y+length*.78,z),(x,y+length,z))
        b.tri(edge,(x,y+length,z),(x+s*w*.64,y+length*.78,z),(x,y+length*.72,z+.06))
        b.tri(tint(core,.6),(x,y,z-.06),(x+s*w,y,z),(x,y+length,z))
        b.rod(hilt,(x,y,z),(x+s*w*2.4,y+.05,z),.049,.012)
    b.rod(hilt,(x,y,z+.063),(x,y+length*.56,z+.061),.014,.001,4)
    b.rod(INK,(x,y-.39,z),(x,y,z),.04,.035)
    b.jewel(edge,(x,y,z+.05),w*.51,w*.73,.046)
def hammer(b,at,width,base,metal,gem,petal=False):
    x,y,z=at
    w=width
    b.rod(INK,(x,y-w*1.27,z),(x,y,z),.062*w,.049*w)
    for i in range(5):
        b.rod(metal,(x,y-w*(.43+i*.177),z),(x,y-w*(.466+i*.177),z),w*.08,w*.08,8)
    if petal:
        b.bulb(base,(x,y,z),(.52*w,.53*w,.46*w),8)
        for i in range(8):
            a=i*pi/4
            pos=(x+w*.43*cos(a),y+w*.43*sin(a),z)
            b.rod(metal,pos,add(pos,(w*.17*cos(a),w*.17*sin(a),0)),w*.18,w*.105,6)
            b.jewel(gem,offset(pos,z=w*.15),w*.067,w*.094,w*.065)
        b.ring(metal,(x,y,z+.43*w),.29*w,.044*w,8)
        b.jewel(gem,(x,y,z+.48*w),.18*w,.23*w,.07*w)
    else:
        b.box(base,(x,y,z),(1.25*w,.55*w,.54*w))
        for s in (-1,1):
            for i in (.34,.55): b.box(metal,(x+s*w*i,y,z),(.066*w,.63*w,.6*w))
            b.box(tint(base,1.35),(x+s*w*.65,y,z),(.08*w,.6*w,.55*w))
        b.ring(metal,(x,y,z+.28*w),w*.24,w*.04,8)
        b.jewel(gem,(x,y,z+.282*w),.138*w,.18*w,.045*w)
