"""Generate original procedural WebGL spark sprites and use the reviewed
band-synthesis cues. See timbre/impact.py for the editable generator."""
import base64, math, random, shutil, struct, zlib
from pathlib import Path

def write_sounds(dest):
    dest.mkdir(parents=True,exist_ok=True)
    source=Path(__file__).resolve().parent/'timbre'/'sounds'
    for cue in source.glob('*.wav'):
        shutil.copyfile(cue,dest/cue.name)

# The runtime expects two 4-by-2 arrays of flashes plus a single lens glint.
# Emit PNG bytes directly, so the public kit can be built using the standard library.
def png(w,h,rgb):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    scan=b''.join(b'\0'+bytes(rgb[y*w*3:(y+1)*w*3])for y in range(h))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+
            chunk(b'IDAT',zlib.compress(scan,9))+chunk(b'IEND',b''))

def brush(kind):
    cell=128
    glint=kind=='glint'
    perfect=kind=='deflect'
    frames=1 if glint else 8
    w=cell if glint else cell*4
    h=cell if glint else cell*2
    sheet=bytearray(w*h*3)
    for frame in range(frames):
        t=frame/7
        intensity=1.0-.73*t
        seed=random.Random('forge-05/'+kind)
        rays=[]
        for i in range(23 if perfect else 13):
            theta=seed.uniform(0,math.tau)
            rays.append((math.cos(theta),math.sin(theta),seed.uniform(.47,.97),
                         seed.uniform(.007,.017),seed.uniform(.48,1.23)))
        for y in range(cell):
            for x in range(cell):
                u=(x+.5)/cell*2-1
                v=(y+.5)/cell*2-1
                r2=u*u+v*v
                if r2>.98:continue
                if glint:
                    edge=math.exp(-abs(v)*54-u*u*4.6)+.45*math.exp(-abs(u)*76-v*v*14)
                    core=1.6*math.exp(-r2*86)
                    air=.2*math.exp(-r2*8.7)
                else:
                    r=math.sqrt(r2)
                    core=1.45*math.exp(-r2*128)*math.exp(-t*5.9)
                    air=.41*math.exp(-r2*(18-9*t))*math.exp(-t*2.2)
                    edge=0
                    for a,b,radius,width,strength in rays:
                        d=u*a+v*b
                        if d<.04+t*.29 or d>radius*(.47+.55*t):continue
                        gap=abs(v*a-u*b)
                        if gap>width*3.6:continue
                        blade=math.exp(-(gap/width)**2)
                        edge+=strength*blade*(.29+.71*d/radius)
                    if perfect:
                        edge+=.28*math.exp(-((r-(.16+.53*t))/.021)**2)
                offset=3*((frame//4*cell+y)*w+frame%4*cell+x)
                for j,(c,e,p)in enumerate([(1,1,1),(.98,.78,.56),(.92,.47,.19)]):
                    sheet[offset+j]=min(255,round((core*c+edge*e*intensity+air*p)*255*min(1,(.98-r2)*8)))
    return png(w,h,sheet)

def atlases():
    return {key:base64.b64encode(brush(effect)).decode('ascii') for key,effect in
            [('s31401','deflect'),('s11610','impact'),('s01003','glint')]}
