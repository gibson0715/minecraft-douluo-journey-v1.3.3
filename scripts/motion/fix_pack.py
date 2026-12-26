"""Generate a small high-priority overlay for invalid original item model JSONs.
Reads the user's resource ZIP. It never writes to the installation.
"""
from pathlib import Path
from math import radians,sin,cos
import json,zipfile,sys,collections
legal=(-45,-22.5,0,22.5,45)
def rotate(p,ax,degrees):
    a,b=(ax+1)%3,(ax+2)%3
    r=radians(degrees);c=cos(r);s=sin(r)
    v=list(p)
    v[a]=p[a]*c-p[b]*s;v[b]=p[b]*c+p[a]*s
    return v
def xyz(v):return [round(x,5)for x in v]
def adjust(e):
    r=e.get('rotation')
    if not r or r['angle'] in legal:return 0
    # Bake quarter turns into the box and rotate its centre exactly. Snap only the
    # remaining orientation. These legacy parts carry the same swatch on each face.
    ax='xyz'.index(r['axis']);deg=float(r['angle']);quarter=round(deg/90)*90
    residual=min(legal,key=lambda x:abs(x-(deg-quarter)))
    m=[(x+y)/2 for x,y in zip(e['from'],e['to'])]
    u=[(y-x)/2 for x,y in zip(e['from'],e['to'])]
    v=[abs(x)for x in rotate(u,ax,quarter)]
    pivot=r.get('origin',[8,8,8])
    mid=[x+y for x,y in zip(pivot,rotate([x-y for x,y in zip(m,pivot)],ax,deg))]
    e['from']=xyz(x-y for x,y in zip(mid,v));e['to']=xyz(x+y for x,y in zip(mid,v))
    if residual:r.update(angle=residual,origin=xyz(mid),rescale=False)
    else:e.pop('rotation')
    return 1
def correct(z,name,stats):
    src=z.read(name);bad=False
    try:body=json.loads(src)
    except json.JSONDecodeError:
        if not Path(name).name.startswith('seagod_'):raise
        body=json.loads(src+b'}');stats['braces']+=1;bad=True
    parts=body.get('elements',[])
    hits=sum(adjust(e)for e in parts)
    stats['angles']+=hits
    if hits:bad=True
    coords=[v for e in parts for k in ('from','to')for v in e[k]]
    if coords and (min(coords)<-16 or max(coords)>32):
        # One uniform scale about the model's bottom centre, keeping the feet down.
        def compress(vec,f):return xyz((a-c)*f+c for a,c in zip(vec,[8,0,8]))
        f=1
        for e in parts:
            for k in ('from','to'):
                for a,c in zip(e[k],[8,0,8]):
                    if a>32:f=min(f,(31.98-c)/(a-c))
                    if a< -16:f=min(f,(-15.98-c)/(a-c))
        for e in parts:
            for k in ('from','to'):e[k]=compress(e[k],f)
            if 'rotation'in e:e['rotation']['origin']=compress(e['rotation']['origin'],f)
        stats['scale']+=1;bad=True
    if not bad:return None
    assert all(-16<=v<=32 for e in parts for k in ('from','to')for v in e[k])
    assert all(e.get('rotation',{}).get('angle',0)in legal for e in parts)
    stats['models']+=1
    return json.dumps(body,ensure_ascii=False,separators=(',',':')).encode()
def build(src,dest):
    assert Path(src).resolve()!=Path(dest).resolve() and not Path(dest).exists()
    stats=collections.Counter()
    with zipfile.ZipFile(src)as source,zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as patch:
        patch.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':15,'description':'斗罗之旅  ·  旧资源模型兼容补丁   放在玩法资源包上方'}},ensure_ascii=False))
        for name in source.namelist():
            if name.startswith('assets/douluo/models/')and name.endswith('.json'):
                fixed=correct(source,name,stats)
                if fixed:patch.writestr(name,fixed)
    print(stats,Path(dest).stat().st_size)
if __name__=='__main__':build(*sys.argv[1:])