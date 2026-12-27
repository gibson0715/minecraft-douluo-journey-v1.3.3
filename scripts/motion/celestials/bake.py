"""Build the indexed, gzip compressed battle sculptures. See README.md in this folder."""
import argparse
from forge import *

def forge_kit(w,src):
    if w in (2,3,4,8,9,11,16,17):
        import bestiary
        yield from bestiary.build(w,src)
        return
    if w in (7,10,14):
        from botanical import KITS
    elif w in (13,15):
        from regent import KITS
    elif w in (6,12):
        from otherworld import KITS
    elif w==18:
        from ocean import KITS
    elif w==19:
        from afflictions import KITS
    elif w==24:
        from contacts import KITS
    elif w==23:
        from reliquary import KITS
    elif w==22:
        from mantles import KITS
    elif w in (20,21):
        from challengers import KITS
    else:
        from armory import KITS
    for i,fn in sorted(KITS[w].items()):
        form=Form();fn(form)
        yield i,form.dump()

def archive(w,src,out):
    parts=dict(forge_kit(w,src))
    assert 0 in parts and len(parts)<=14 and all(0<=i<24 for i in parts)
    mesh=bytearray(b'DLN1'+bytes([len(parts)]))
    used=0;stats=[]
    for i,item in sorted(parts.items()):
        nv,ni=struct.unpack_from('>II',item)
        assert len(item)==8+nv*20+ni*2 and 3<=nv<65536 and ni%3==0 and 0<ni<=189000,(w,i,nv,ni)
        assert max(struct.unpack_from('>'+str(ni)+'H',item,8+20*nv))<nv
        used+=nv*32+ni*2
        stats.append('%d=%d'%(i,ni//3))
        mesh.append(i);mesh.extend(item)
    assert used<=6*1024**2
    out.mkdir(parents=True,exist_ok=True)
    f=out/('%02d.dln'%w)
    data=gzip.compress(mesh,compresslevel=7,mtime=0)
    print(f.name,' '.join(stats),'triangles;',len(data),'packed;',used,'resident',flush=True)
    if not f.exists() or f.read_bytes()!=data:f.write_bytes(data)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--sources',type=Path,required=True)
    ap.add_argument('--out',default=ASSETS,type=Path)
    ap.add_argument('weapons',type=int,nargs='*')
    opt=ap.parse_args()
    for w in opt.weapons or range(1,25):archive(w,opt.sources,opt.out)
