"""Creature joint fields and local albedo, baked independently of display quality."""
from transfer import *
INDEX={2:'chinese-dragon',3:'phoenix',4:'white-tiger',8:'basilisk',9:'lynx',
       11:'giant-forest-spider',16:'rabbit',17:'scorpion'}
def sat(x):return np.clip(x,0,1)
def fade(x,l,h):
    k=sat((x-l)/(h-l));return k*k*(3-2*k)
def cmix(a,b,f):return np.asarray(a)+(np.asarray(b)-np.asarray(a))*f[...,None]
def ramp(v,*colors):
    x=sat(v)*(len(colors)-1)
    lut=np.array([[(k>>i)&255 for i in (16,8,0)]for k in colors],'f8')
    j=np.minimum(np.floor(x).astype(int),len(lut)-2)
    return cmix(lut[j],lut[j+1],x-j)
def rotate_rows(x,y,angle):
    s,c=np.sin(angle),np.cos(angle)
    return c*x-s*y,s*x+c*y
def animal(w,folder,count):
    name=INDEX[w]
    p,n,c,f=load(folder/(name+'.glb'),count,folder)
    x,y,z=p.T.copy()
    r,g,b=c.T.astype('f8')/255.
    tone=sat((r*.32+g*.57+b*.11))
    white=sat((r+g+b)*.364)
    joint=np.zeros(len(x),'i4')
    weight=np.ones(len(x))
    style=20
    if w==2:
        # Serpentine Y axis charge: move the spine continuously down the neck.
        plate=fade(r-g*.79,.028,.229)
        col=cmix(ramp(tone,0x150948,0x211B7A,0x324AE4,0x1E9FFF,0x96F3FF),
                 ramp(tone,0x060D28,0x16297A,0x3F52AD,0x5395D1,0xC7E6FF),plate)
        x=(x+.12)*.503
        y=(y-2.36)*.51
        z=(z-.53)*.65
        s=fade(z,-1.78,1.31)
        x+=.57*np.sin(1.98*z+.24)*(1.-s*.73)
        y+=.11*np.cos(1.17*z)
        joint[:]=20
        weight=fade(y,-.15,.48)*fade(z,-.12,.66)
        style=20
    if w==3:
        # Fold the talons under the keel, stretch the train back, propel the neck
        # forward and spread the two layers of primary coverts, preserving the crest.
        heat=fade(g+.27*r-.074*b,.125,1.17)
        col=ramp(heat,0x31082B,0x871335,0xE02812,0xFF7521,0xFFBE49,0xFFF0AF)
        x=x+.19
        z=z-.29
        wing=fade(np.abs(.95*x+.34*z),.209,.592)*fade(y,.76,1.22)
        wing=np.maximum(wing,fade(y,1.42,1.64)*fade(np.abs(x),.254,.40))
        neck=(1.-wing)*fade(y,1.29,1.825)
        leg=fade(.883-y,0,.49)*fade(z,-.324,-.095)
        tail=fade(.984-y,.0,.62)*(1.-fade(z,-.424,-.125))
        x*=1+.733*wing-.066*neck
        y-=1.137
        y-=wing*(.10+.165*y)
        z-=wing*(.143+.193*np.abs(x))
        z+=neck*.312
        y+=neck*.232
        y,z=rotate_rows(y,z,(1.-.63*wing)*(.63-.21*neck+.86*leg))
        y+=tail*.10
        z-=.84*tail
        x*=1-.13*leg
        x-=.22*tail
        # Flap, lift the head against the air and stream the tail at different rates.
        joint[:]=21
        weight=wing
        wt=tail>.01;joint[wt]=22;weight[wt]=tail[wt]
        wt=(neck>.01)&(wing<.021);joint[wt]=23;weight[wt]=neck[wt]
        n[:,1],n[:,2]=rotate_rows(n[:,1],n[:,2],(1.-.63*wing)*(.63-.21*neck+.86*leg))
        style=21
    if w in (4,9):
        if w==4:
            x,z=rotate_rows(x,z,.347)
            y-=.615
            col=ramp(tone**2.48,0x030719,0x151937,0x505678,0xC0C9D4,0xFFF3CE)
            style=22
        else:
            x,z=rotate_rows(x,z,.48)
            x+=.048;y-=.325
            x*=2.04;y*=1.95;z*=2.54
            col=ramp(tone**1.2,0x090621,0x170F41,0x331359,0x6D43B5,0xC6BAFF)
            style=24
        front=fade(z,-.18,.22)
        paw=fade(-y,.04,.48)
        x=x*.982-.138;y+=.12*front+.122*paw
        z+=(.422 if w==4 else .375)*(2.*front-1)*paw
        y+=paw*.083*(np.tanh(x*12)*1.4-.42)*front
        joint[:]=24
        weight=paw
        t=z<(-1.07 if w==4 else -.982)
        joint[t]=25;weight[t]=fade(-z[t],.987,1.4)
    if w==8:
        x=(x-.114)*1.91
        y=(y-.38)*2.086
        z=z*1.77
        crown=fade(r-g*.79,.018,.192)
        col=cmix(ramp(tone,0x021820,0x034A38,0x11834F,0x80CB4B,0xC7F273),
                 ramp(tone,0x113027,0x246B3C,0xAFD152,0xDDF078,0xFFFEB1),crown)
        joint[:]=26;weight=fade(y,-.415,1.49)
        style=23
    if w==11:
        col=ramp(np.power(sat(r*.56+g*.44),.92),0x0B071A,0x1B0E43,0x582664,0xB9338A,0xF773B3,0xFFE4AE)
        y=(y-.254)*1.8;z*=1.504;x*=1.633
        y+=fade(z,-.1,-1.16)*.34
        joint[:]=27;weight=fade(abs(x),.342,1.485)
        style=25
    if w==16:
        # The ward has a pearl-white belly and a rose crest. Ears trail the leap.
        x=(x+.013)*5.17;y=(y-.14)*5.33;z=z*5.3
        ears=fade(y,1.01,1.52)
        x*=1.+.26*ears
        z+=.07*y-.57*ears
        col=ramp(tone**1.54,0x21092B,0x6B1C54,0xDE4780,0xF77E9C,0xFFDACF,0xFFF6D9)
        eye=(np.abs(x-.062)<.218)&(y>.853)&(y<1.017)&(z>.653)&(z<.822)&(tone<.25)
        col[eye]=np.array([39.,6.,42.])
        col=cmix(col,ramp(tone,0x662C57,0xF33C7D,0xFF979D),ears*.41)
        joint[:]=28;weight=ears
        style=26
    if w==17:
        x*=25.96;y=(y-.014)*29.;z*=26.
        col=ramp(tone**.778,0x041232,0x09406F,0x137B8B,0x32CABD,0x8DFFEB,0xF0FFFF)
        joint[:]=29;weight=fade(y,.238,1.01)
        style=27
    out=np.column_stack((x,y,z))
    # Blend with face normals in the new posed rest shape. No swelling at a UV seam.
    a,b,c=out[f].transpose(1,0,2)
    face=unit3(np.cross(b-a,c-a));v=np.zeros_like(out)
    for k in range(3):np.add.at(v,f[:,k],face)
    nn=unit3(n*.38+unit3(v)*.62)
    return out,nn,col,f,style,joint,weight
def build(w,folder,count):
    return transcribe(*animal(w,folder,count))
