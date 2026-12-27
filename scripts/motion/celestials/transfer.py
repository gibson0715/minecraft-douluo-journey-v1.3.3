"""Import static public-domain sculpt data and bake its colours onto a compact 3D spell rig.
Input files are downloaded separately; the client uses only small, reproducible vertex buffers.
The importer never loads shaders, scripts or external buffer URIs from a model.
"""
import os
os.environ['OMP_NUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
from forge import *
import sys,json,hashlib
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import fast_simplification as quadric

SOURCES={
 'lynx':'96ae1f15603a8df74673fef29579d2b7e1b96ce07ed7a7ea230e00fbe74310f0',
 'rabbit':'64775e30af953a1e3007508efb8ec39fbdf4b46269f193cd9c9211e994aeba59',
 'basilisk':'f72564fef1f76cc5f43ec6570f8d3ca916603b161aaf7ab4f4c392275243c574',
 'giant-forest-spider':'f18ecc110201dd3d39b1eca95193924e8f0ad89ce208211207a1dca3d3b55130',
 'scorpion':'0fd73f0936721fb99846a36149f03e49fbed24bee9977ff23be2e57ac01a76d1',
 'chinese-dragon':'20efc219f26dccd9ca8dba4ee92e559918f45dace451bbc06ec072f47dbc01e5',
 'phoenix':'44802f73ea1ee3c7d9a64924d35d7307ee2532bdbdbb81b46bfcccdc81306e3c',
 'white-tiger':'cd8b1ee7a9582d83c91cdc723ca6626fd0ae7ed144c834203df255e6cbd9afa0',
}
def unit3(n):return n/np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True))
def source(file):
    s=file.read_bytes()
    if hashlib.sha256(s).hexdigest()!=SOURCES[file.stem]:raise ValueError(file.name)
    magic,v,size,ln,desc=struct.unpack_from('<4sIII4s',s)
    assert magic==b'glTF' and v==2 and size==len(s) and desc==b'JSON'
    data=json.loads(s[20:20+ln])
    off=28+ln
    assert s[off-4:off]==b'BIN\0' and data['nodes'][0]['extras']['license']=='CC0-1.0'
    mesh=data['meshes'][0]['primitives'][0]
    assert mesh['mode']==4 and len(data['nodes'])==1
    views=data['bufferViews']
    def attrib(i):
        a=data['accessors'][i]
        n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        t={5126:'<f4',5125:'<u4'}[a['componentType']]
        b=views[a['bufferView']]
        sa=off+b.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],n),t,s,sa,strides=(b.get('byteStride',n*4),4)).copy()
    xyz,normal,uv=[attrib(mesh['attributes'][k])for k in ('POSITION','NORMAL','TEXCOORD_0')]
    faces=attrib(mesh['indices']).reshape(-1,3)
    bi=data['materials'][mesh['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    im=data['images'][data['textures'][bi]['source']]
    b=views[im['bufferView']];start=off+b.get('byteOffset',0)
    with Image.open(io.BytesIO(s[start:start+b['byteLength']])) as pic:
        assert pic.width<=4096 and pic.height<=4096 and pic.mode=='RGB'
        # Decode the diffuse map once during the offline transfer. No runtime image allocation.
        rgb=np.asarray(pic)
        ij=np.clip(np.rint(uv*(pic.width-1)),0,pic.width-1).astype('i4')
        colors=rgb[ij[:,1],ij[:,0]].copy()
    return xyz,normal,colors,faces

def load(asset,n,cache):
    short=cache/(asset.stem+'_'+str(n)+'.npz')
    if short.exists():
        with np.load(short,allow_pickle=False)as bits:return tuple(bits[k]for k in ('p','n','c','f'))
    p,g,c,f=source(asset)
    weld,sel=np.unique(np.rint(p*120000.).astype('i4'),axis=0,return_inverse=True)
    down,cells=quadric.simplify(weld.astype('f8')/120000.,sel.reshape(-1)[f].astype('i4'),target_count=n,agg=6.5)
    del weld,sel,f
    # Transfer a blend of original normal and albedo, constrained by surface orientation
    # so opposing sides of paper-thin feathers don't contaminate each other.
    p0,p1,p2=down[cells].transpose(1,0,2)
    gn=unit3(np.cross(p1-p0,p2-p0))
    vn=np.zeros_like(down)
    for k in range(3):np.add.at(vn,cells[:,k],gn)
    vn=unit3(vn)
    dist,idx=cKDTree(p).query(down,k=7,workers=1)
    d=np.sum(g[idx]*vn[:,None,:],axis=2)
    weight=(.028+.972*np.maximum(0,d))**2/(dist**2+.00000013)
    weight/=np.sum(weight,axis=1,keepdims=True)
    nn=unit3(np.sum(g[idx]*weight[:,:,None],axis=1)*.84+vn*.16)
    col=np.rint(np.sum(c[idx]*weight[:,:,None],axis=1)).clip(0,255).astype('u1')
    np.savez(short,p=down,n=nn,c=col,f=cells)
    print(asset.stem,len(p),len(down),len(cells),np.round(down.min(0),3),np.round(down.max(0),3),flush=True)
    return down,nn,col,cells
def transcribe(positions,normals,colors,triangles,materials,rigs,weights):
    assert len(positions)<65536 and len(triangles)<63000
    assert np.isfinite(positions).all() and np.isfinite(normals).all()
    assert np.all(np.abs(positions)<14)
    assert np.min(triangles)>=0 and np.max(triangles)<len(positions)
    data=np.zeros(len(positions),dtype=[('a','>i2',3),('b','u1',4),('c','>i2',2),('d','u1',3),('e','i1',3)])
    data['a']=np.rint(positions*2048.)
    data['b'][:,1:]=np.rint(colors).clip(0,255)
    data['c']=np.rint(positions[:,[1,2]]*2048.)
    data['d'][:,0]=materials;data['d'][:,1]=rigs;data['d'][:,2]=np.rint(weights*255).clip(0,255)
    data['e']=np.rint(normals*127).clip(-127,127)
    return struct.pack('>II',len(positions),triangles.size)+data.tobytes()+triangles.astype('>u2').tobytes()
if __name__=='__main__':
    place=Path(sys.argv[1])
    for name in sys.argv[2:]:load(place/(name+'.glb'),39000,place)
