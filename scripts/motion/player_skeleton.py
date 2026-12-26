"""Bake the player torso, pelvis, forearms, shins, toes and weapon sockets.
The authored ACT-03 shoulder/hip tracks are sampled in server ticks. Each skill
has a separate spine and grip cue. No MC swing or walk cycle is sampled.
"""
import json, struct, zipfile
from pathlib import Path
if __package__:
    from . import bone_poses
else:
    import bone_poses
from math import sin,cos,pi,exp,acos,degrees,radians
root = Path(__file__).resolve().parents[2]
assets=root/'mod/src/main/resources/assets'
book=json.loads((assets/'douluo/data/moves.json').read_text(encoding='utf8'))
archive=zipfile.ZipFile(root/'resourcepacks/Douluo_Motion.zip')
pa={Path(x).stem:x for x in archive.namelist() if x.endswith('.json')}
out=assets/'douluoui/player';out.mkdir(exist_ok=True,parents=True)
# Spine yaw, tilt, vertical lift (cm, negative = kneel), right & left elbow flex,
# right hand pronation, weapon attack angle and a silhouette rule. Order 1..9, divine.
# a=asymmetric thrust, s=turn, j=jump, d=drive low, p=palm, w=wings,
# h=two-hand pivot, k=kick, l=low sweep, f=somersault, r=rapid, v=levitate.
CUES=[
# Titan hammer
"""31 14 -16 18 53 -17 -66 h
-31 -21 -9 82 31 -58 81 h
49 12 -7 23 72 36 3 s
-22 2 -22 36 32 8 -46 d
37 -30 -26 11 39 -74 -8 l
-33 21 -10 55 34 -40 33 r
-8 -9 16 9 77 -9 0 j
47 16 8 15 66 73 -16 a
-39 -22 -12 52 25 -65 54 h
28 -17 45 13 18 -12 -83 f""",
# Blue lightning dragon
"""33 14 -9 29 83 44 -28 a
-23 -16 -13 72 37 -39 20 p
0 -9 9 47 53 82 32 w
25 13 -19 109 87 36 -5 h
-34 -7 -11 7 91 -72 6 a
18 15 -19 67 48 45 -14 r
39 -16 37 24 39 -61 49 j
-42 19 20 29 56 42 -60 d
-13 -32 15 44 18 83 8 a
14 3 41 20 22 18 -41 v""",
# Phoenix
"""-10 22 -8 91 47 -13 -5 a
26 -12 39 18 65 49 12 j
-29 -11 5 98 86 76 44 h
-41 17 -4 38 27 36 33 s
32 -34 24 23 54 -21 37 j
-8 15 7 11 18 -43 -13 a
7 6 44 22 27 83 -16 w
-29 7 16 16 34 23 42 p
21 -25 32 55 17 5 -56 f
-4 3 38 19 29 -21 16 v""",
# White tiger
"""14 4 -16 96 82 0 -8 a
-27 12 -13 77 62 -46 -40 h
42 15 -21 33 72 84 34 d
-27 -16 25 55 17 -24 24 j
9 -6 -11 12 33 17 -13 w
33 -18 -19 91 15 -42 37 a
-12 13 -24 24 72 57 33 l
16 -19 8 25 30 -34 -8 p
-38 -7 -28 72 36 14 -30 d
22 31 26 15 61 64 42 j""",
# Seven kills sword
"""55 17 -11 18 85 63 5 s
-19 5 -14 7 68 -36 -1 a
44 -20 19 36 50 31 54 j
-32 24 -31 49 18 159 -69 d
31 -22 -5 97 13 -128 34 w
-6 8 14 51 76 85 -72 p
14 -27 24 6 25 -42 0 a
41 13 -17 24 55 31 -61 h
-51 -31 -6 11 48 -79 14 s
-17 -7 38 24 61 39 73 v""",
# Angel
"""31 -21 -7 23 76 31 -30 a
-46 17 13 15 57 -63 3 w
-12 -10 15 14 80 -44 36 p
26 18 -5 91 86 26 22 h
-36 -12 12 13 58 48 68 j
16 -20 -16 65 86 18 -50 d
-9 3 44 17 24 -21 29 w
24 9 23 39 57 35 1 v
-27 27 12 18 41 -43 -66 r
42 -9 28 29 17 64 11 s""",
# Blue silver emperor
"""-24 13 -8 51 26 55 27 p
8 -8 -16 68 85 -14 10 h
42 -16 -12 24 46 -72 -3 a
-37 -19 -6 64 24 -19 31 s
21 9 -26 14 72 -34 -62 d
-14 11 9 29 63 55 19 p
-9 7 22 81 15 -42 30 w
39 23 -10 45 55 62 -26 r
-47 18 -19 90 21 87 31 h
14 -14 31 29 57 -11 69 v""",
# Jade snake
"""-33 -23 -16 18 66 -42 -11 a
31 -9 -6 55 24 87 -46 p
-11 14 5 81 44 61 46 w
47 32 -24 22 61 28 4 l
-39 -24 -12 55 83 -81 32 s
29 11 -14 75 16 -68 -25 p
-11 -16 -22 29 46 73 -34 l
-29 8 17 55 88 -26 60 v
14 -5 -8 22 13 -15 4 h
27 29 -23 48 29 36 -75 d""",
# Nether cat
"""-33 22 -17 12 76 -42 3 a
44 -19 -12 33 65 66 9 r
25 -31 34 11 34 29 -23 j
-46 26 -18 17 64 53 37 s
-12 -17 -24 96 55 73 12 l
41 19 -10 55 21 -77 -15 a
-23 6 -26 26 77 29 31 d
39 -16 16 47 21 53 30 r
-31 16 36 45 34 31 -63 f
-11 -27 29 16 26 -21 -8 j""",
# Chrysanthemum
"""-34 -12 -7 87 15 -27 22 a
21 6 -13 91 84 46 34 h
-8 21 16 55 34 77 49 p
48 -13 4 28 46 67 6 s
-42 -19 -8 77 29 -57 -6 p
31 26 17 34 54 84 7 s
-13 -8 27 18 61 -35 52 v
24 31 36 47 17 71 12 j
-37 -13 7 68 53 -57 -26 h
14 7 17 81 58 43 32 v""",
# Death spider
"""28 -23 -13 58 31 66 -12 p
-34 17 -17 93 32 -49 -22 a
39 -27 -24 13 46 31 -32 l
13 17 -14 87 93 42 -14 h
-27 -14 -19 16 51 -62 -71 d
51 13 -13 79 35 89 21 s
7 -10 -24 48 27 -17 -37 w
-31 21 15 75 13 48 68 j
27 -16 34 87 37 -44 54 f
-44 -19 4 17 65 -23 12 s""",
# Ghost
"""39 -14 -7 23 55 43 16 a
-38 23 -18 61 38 -65 19 l
23 12 -12 18 33 37 -13 p
-42 -22 7 78 25 53 63 s
13 -19 -32 55 75 -71 -65 d
47 16 -13 16 54 24 8 a
-8 11 21 53 72 -17 54 v
-28 -27 -11 64 26 -57 -23 w
21 26 31 48 29 39 -32 f
-3 -13 34 16 49 33 17 v""",
# Pagoda, begonia, sausage
"""-24 -11 -7 34 75 18 -13 p
36 13 11 62 13 -35 37 a
-19 -13 -15 75 41 73 -12 d
17 8 6 19 82 49 -4 h
-37 3 -8 13 76 -17 2 a
28 -13 -6 46 19 64 -17 w
-11 -5 21 79 53 37 13 v
22 23 -8 63 35 -69 -36 h
-22 -17 13 29 66 -7 33 p
41 16 25 18 39 76 11 s""",
"""24 -8 -5 29 76 31 18 p
-31 -12 7 73 34 -16 24 h
39 24 19 23 44 62 45 j
-27 -14 -10 61 20 -26 -18 a
18 7 -22 79 68 66 -43 d
-44 16 8 23 64 38 11 s
9 -7 21 25 32 -15 32 w
-13 -12 -25 15 64 56 -69 d
29 17 -4 47 21 -34 16 p
-17 -9 33 31 59 33 47 v""",
"""18 -16 -8 73 28 79 -9 p
-28 15 -4 83 48 -16 13 h
-7 11 -12 68 84 -49 0 h
34 -18 -6 33 58 48 27 s
-16 13 12 61 37 -67 27 j
35 9 -19 17 35 33 6 a
-22 -16 13 55 61 -72 24 p
29 19 -7 73 17 56 -16 a
-33 -6 -11 69 31 -49 30 h
14 17 21 21 65 57 68 v""",
# Soft bone rabbit
"""-34 23 18 43 61 46 11 k
41 -13 -16 74 32 -33 19 s
-33 27 29 49 38 31 26 r
49 -28 -9 28 65 -25 11 k
-47 29 21 62 26 66 19 j
-7 -13 11 8 19 -52 32 v
26 17 -19 77 61 23 -16 h
-33 -19 21 32 46 23 41 k
37 16 49 61 23 -43 27 f
-41 -29 27 31 61 33 44 s"""
]
def clamp(v,a,b):return min(max(v,a),b)
def smooth(a,b,t):
    v=clamp((t-a)/(b-a),0,1) if b!=a else int(t>=b)
    return v*v*(3-2*v)
def hat(l,m,r,t):
    return smooth(l,m,t) if t<m else 1-smooth(m,r,t)
def mix(x,y,t):return x+(y-x)*t
def vec(m):
    return [float(m[part].get(axis,0)) for part in ('head','torso','rightArm','leftArm','rightLeg','leftLeg')for axis in ('pitch','yaw','roll')]
def read(w,s):
    if s>0:
        f=archive.read(pa['dl_%02d_%02d'%(w,s)])
    else:f=(assets/'dl_motion/player_animation'/('basic_%02d_%02d.json'%(w,-s))).read_text(encoding='utf8')
    a=json.loads(f)['emote']
    assert a['degrees'] and a['beginTick']==0
    z=a['moves'][:a['endTick']+1]
    assert len(z)==a['endTick']+1 and all(row['tick']==i for i,row in enumerate(z)), (w,s,len(z),a['endTick'])
    return z
def sample(w,s,i,row,duration):
    q=vec(row)
    hd,hn,hr,px,py,pz,rx,ry,rz,lx,ly,lz,tx,ty,tz,fx,fy,fz=q
    spin=flip=weight=kw=0
    style=book['weapons'][w-1]
    if s>0:
        skill=style['skills'][s-1]
        active=skill['startupTicks'];wind=skill['ticks']['wind'];settle=skill['ticks']['settle']
        assert active==skill['ticks']['active'] and 0<active<duration+1
        a=CUES[w-1].splitlines()[s-1].split()
        yaw,bank,lift,rf,lf,twist,blade=[int(k)for k in a[:7]]
        technique=a[7];impact=hat(max(0,wind-1),active,min(duration,settle+1),i)
        preload=hat(0,max(wind,1),active+.2,i)
        follow=hat(active,max(active+1,settle),duration+1,i)
        weight=clamp(impact+.44*preload+.5*follow,0,1)
        roll=invert=0
        if technique=='r':
            t=max(0,i-active)
            phase=2*pi*t/max(2.8,skill['damage']['intervalTicks'])
            attack=clamp(1-smooth(max(active,skill['ticks']['last']-1),duration,i),0,1)*smooth(active-.8,active,i)
            py+=sin(phase)*23*attack;rx+=sin(phase)*32*attack;lx-=sin(phase)*29*attack
            weight=max(weight,attack*.89)
        if technique=='s':
            spin=(1 if yaw>0 else -1)*360*smooth(max(0,wind-1),min(duration,settle+1),i)
        if technique=='f':
            flip=360*smooth(max(0,wind-2),min(duration,settle+1),i)
            lift=max(32,lift)
        if technique=='k':
            kw=impact
            if s==8:kw=cos((i-active)*1.47)*weight
            if kw>=0:tx=mix(tx,-102 if s==1 else -119,kw);tz-=kw*28
            else:fx=mix(fx,-105,-kw);fz-=kw*31
        if technique=='l':px+=weight*17
        if technique=='d':px+=weight*11
        if technique=='j':fx+=weight*17
        py=py*.66+yaw*(.72*impact-.55*preload+.35*follow)
        pz=pz*.85+bank*(.75*impact-.31*preload+.48*follow)
        px=px*.92+(-11 if technique in 'wjv' else 4)*weight
        if technique=='a':rx=mix(rx,-90,.7*impact);ry*=1-.73*impact;rz*=1-.54*impact
        if technique=='p':lx-=24*preload;ly+=16*follow
        if technique=='w':rz+=13*weight;lz-=13*weight
        if technique=='h':ry+=16*weight;ly-=17*weight
        if lift<=0:rise=lift*.01*weight
        elif technique=='f':rise=lift*.01*hat(max(0,wind-2),active,min(duration,settle+1),i)
        else:rise=lift*.01*hat(max(0,wind-2),active,min(duration,settle+1),i)
        elbowR=mix(19,rf,weight)+preload*16
        elbowL=mix(24,lf,weight)+follow*10
        pron=twist*(weight-.26*preload)
        chop=blade*(impact-.49*preload+.57*follow)
        headYaw=-py*.62+hn*.3
        hipTurn=py*.31
        hipBank=pz*.19
    else:
        step=-s;run=step==11
        active=[0,0,0,0,0,2,2,1,9,4,30,8,2][step] or [7,4,4,5,4,5,5,4,3,4,5,3,4,4,4,3][w-1]+(4 if step==4 else int(step==3))
        weight=hat(0,active,duration,i) if step not in (5,10,11) else (1 if step!=5 else smooth(0,2,i))
        # A shared hold spends no extra network packets after the initial raise.
        ext=step in (5,6,7);guard=step==5
        if step==9:
            flip=360*smooth(0,duration-1,i) if w in (1,4,5,6,11,16)else 0
            spin=360*smooth(0,duration,i) if w in (7,9,10,14,15)else 0
        if step==8 and w in (5,8,10,11,16):spin=360*smooth(1,13,i)
        if step==8 and w in (9,16,3):flip=360*smooth(1,13,i)
        lift=(.17 if step==8 and w in (3,6,9,13,14,16) else -.15 if step in (4,8,9) else -.10 if ext else -.045)
        rise=lift*weight
        if run:rise=-.045+.067*abs(cos(2*pi*i/duration))
        if step==10:rise=-.05+.008*sin(2*pi*i/duration)
        if flip:rise+=.21*weight
        elbowR=mix(19,80 if ext else 55 if run else 39 if step==10 else 17,weight)
        elbowL=mix(24,65 if ext else 46 if run else 39,weight)
        pron=(38 if ext else -38 if step==3 else 21)*weight
        chop=([-16,-2,-18,34,-54,52,30,0,-55,24,25,-20,-22][step])*weight
        headYaw=hn*.92;hipTurn=py*.26;hipBank=pz*.24
    # Offset shoulder rotation by a portion of the added elbow bend so reach remains stable.
    # Opposing Z axes account for Minecraft's screen-facing rest conventions.
    elbows=[clamp(elbowR,0,117),clamp(elbowL,0,117)]
    rx+=elbows[0]*.53;lx+=elbows[1]*.53
    if w==1:rx+=5
    x=clamp(-hipTurn*.00165,-.08,.08);z=clamp(px*.0017,-.08,.08)
    pitch=clamp(px*.16,-12,10)
    crouch=max(0,-rise)
    legTune=.34 if kw else .64
    tx=clamp(tx,-142,80);fx=clamp(fx,-142,80)
    rstep=tx*(1 if abs(tx)>65 else legTune);lstep=fx*(1 if abs(fx)>65 else legTune)
    knee=degrees(2*acos(clamp(1-crouch/.74,0,1)))
    kneeR=clamp(knee+max(0,tx)*.55,4,122);kneeL=clamp(knee+max(0,fx)*.55,4,122)
    if kw>0:kneeR=mix(kneeR,110 if s==1 else 14,kw)
    elif kw<0:kneeL=mix(kneeL,18,-kw)
    if flip: kneeR+=weight*27;kneeL+=weight*13
    if s==-11:kneeR+=max(0,tx)*1.3;kneeL+=max(0,fx)*1.3
    thighR=clamp(rstep-kneeR*.49,-145,80)
    thighL=clamp(lstep-kneeL*.49,-145,80)
    if s!=-11 and abs(flip%360)<1:
        # The lowest planted heel defines pelvis clearance; positive lift is deliberate.
        down=max(cos(radians(a))+cos(radians(a+b)) for a,b in ((thighR,kneeR),(thighL,kneeL)))
        rise=max(0,rise)+max(-.35,down*.34-.68)
    scale=clamp(1-max(0,abs(py)-50)*.006,.4,1)
    return [
        clamp(hd,-57,55),clamp(headYaw,-69,69),clamp(hr,-35,35),
        clamp(px-pitch,-50,62),clamp(py-hipTurn,-73,73),clamp(pz-hipBank,-45,45),
        rx,ry*scale,-rz,lx,ly*scale,-lz,thighR,ty,-tz,thighL,fy,-fz,
        pitch+flip,hipTurn+spin,hipBank,x*100,rise*100,z*100,*elbows,kneeR,kneeL,
        pron,-pron*.6,chop,clamp(-ry*.52,-42,42),-pron*.21,
        chop*.58,clamp(-ly*.52,-42,42),pron*.19,clamp(-thighR-kneeR,-42,40),clamp(-thighL-kneeL,-42,40)]
def bake(w):
    data=bytearray(struct.pack('>IBBB',0x444c5031,w,38,28))
    canary=set()
    for s in list(range(1,11))+list(range(-1,-13,-1)):
        clip=read(w,s);frames=len(clip)
        data.extend(struct.pack('>bH',s,frames))
        tmp=bytearray()
        for i,row in enumerate(clip):
            v=sample(w,s,i,row,frames-1)
            assert len(v)==38
            tmp.extend(struct.pack('>38h',*(round(z*64)for z in v)))
        assert bytes(tmp) not in canary,(w,s)
        canary.add(bytes(tmp));data.extend(tmp)
    idle=read(w,-10)
    neutral=sample(w,-10,0,idle[0],len(idle)-1)
    for part in range(6):
        frames=bone_poses.build(w,part,neutral)
        bone_poses.fallback(w,part,frames,assets/'dl_motion/player_animation',book['weapons'][w-1]['name'])
        tmp=b''.join(struct.pack('>38h',*(round(x*64) for x in row))for row in frames)
        assert tmp not in canary
        data.extend(struct.pack('>bH',-13-part,len(frames)))
        canary.add(tmp);data.extend(tmp)
    assert len(canary)==28
    (out/('%02d.dlp'%w)).write_bytes(data)
    return len(data)
if __name__=='__main__': print('448 tracks',sum(bake(i) for i in range(1,17)),'bytes')
