"""Anatomical accents for the six relic slots. Retain each spirit's own rest pose and grip."""
from math import sin,cos,pi
import json
# In each tuple the upper body, arms, hip, leading foot and independent wrists are articulated.
CONTACT=(5,0,4,6,0,3)
DURATION=(16,19,14,20,12,16)
NAMES=('精神冲击','骨甲护盾','裂空爪','崩山拳','疾影步','踏空')
def smooth(a,b,v):
    v=max(0,min(1,(v-a)/(b-a)))
    return v*v*(3-2*v)
def build(w,part,rest):
    wind=CONTACT[part]
    end=DURATION[part]
    frames=[]
    for t in range(end+1):
        x=rest[:]
        # Ease from the actual stance while leading one shoulder by a different amount per weapon.
        k=smooth(0,max(2,wind),t)*(1-smooth(wind+4,end,t))
        l=sin(pi*min(1,t/max(2,wind)))
        m=smooth(wind,wind+3,t)*(1-smooth(wind+4,end,t))
        e=sin(pi*t/end)
        off=sin(w*2.4)*.84+.11*cos(w)
        def set1(n,v,weight=k):
            x[n]=x[n]*(1-weight)+v*weight
        def press(a,b,c):
            for i,v in enumerate((a,b,c),3):set1(i,v)
        def arm(hand,r,s,a,b,twist):
            at=6+hand*3
            for i,v in enumerate((r,s,a)):set1(at+i,v)
            set1(24+hand,b);set1(28+hand,twist)
        if part==0:
            # Two fingers by the temple, then the opposite palm drives through the projection.
            press(-7+16*m,17-27*m,7*off);set1(0,-15+25*m)
            arm(0,-69,-34,-25,107,58);arm(1,-40-61*m,38-27*m,31-17*m,56-46*m,-57)
            set1(19,-13+17*m);set1(30,-44-14*m);set1(12,-24);set1(26,43)
            x[0]+=12*l;x[22]-=3*l
        if part==1:
            # Forearms cross at the sternum, then separate, palms out, as the plates hinge closed.
            press(12-24*m,7*off,1)
            arm(0,-49,-42+61*m,41-71*m,81-22*m,67)
            arm(1,-49,46-70*m,-48+83*m,86-28*m,-63)
            set1(19,9*off);set1(22,-7.3);set1(12,-25);set1(15,-18)
            set1(26,52);set1(27,38);set1(30,-43)
        if part==2:
            # Lead left. Pull diagonally from high left to the right hip. Trailing hand protects the jaw.
            press(16+11*m,-39+18*m,19-29*m)
            arm(0,-33,-14,21,86,21);arm(1,-122+72*m,-32+59*m,43-93*m,12+17*m,-40+109*m)
            set1(19,-21+17*m);set1(22,-11);set1(15,-41);set1(27,62);set1(12,14)
            x[4]+=32*l;x[10]+=36*l;x[9]-=53*l
        if part==3:
            # Drive the right fist into the stone. Feet are planted before the sternum drops.
            press(39,32,12);set1(0,-23)
            arm(0,-83,8,-8,13,-64);arm(1,23,6,63,32,52)
            set1(18,13);set1(19,21);set1(22,-28);set1(26,97);set1(27,70)
            set1(12,-74);set1(15,-19);set1(36,-16);set1(37,-38);set1(30,-76)
            x[6]-=106*l;x[3]-=19*l;x[4]-=43*l;x[22]+=9*l
        if part==4:
            # Left foot drives, right forearm slices across the face. Velocity is entirely server-side.
            press(34,-26,14);arm(0,-129,27,-18,28,-14);arm(1,68,-17,23,28,51)
            set1(18,9);set1(19,28);set1(20,9);set1(22,-11)
            set1(12,-71+101*m);set1(15,29-93*m);set1(26,73+16*m);set1(27,42+53*m)
            set1(36,-21);set1(37,-32);set1(30,-64)
        if part==5:
            # Right heel launches. Bend the left knee, spread both arms and brake into the float.
            press(-15+32*m,23-52*m,-14+17*m)
            arm(0,-112+76*m,13,-65,25,-38);arm(1,-42,12,68+22*m,34,50)
            set1(19,29-64*m);set1(12,21-58*m);set1(15,-89+113*m)
            set1(26,24+69*m);set1(27,114-74*m);set1(36,-43);set1(37,-27)
            x[22]-=14*l;x[15]-=30*l
        x[1]+=4.5*off*e;x[3]+=2.4*off*e;x[28]+=9.4*off*e
        x[19]+=2.7*off*e;x[31]+=3*off*e
        frames.append(x)
    return frames
def fallback(w,part,frames,dest,label):
    rows=[]
    for i,x in enumerate(frames):
        row=dict(tick=i,easing="linear")
        for j,b in enumerate(('head','torso','rightArm','leftArm','rightLeg','leftLeg')):
            v=x[3*j:3*j+3]
            if j in (2,3):v[0]-=.53*x[24+j-2]
            if j>=2:v[2]*=-1
            if j==1:v[1]+=x[19]
            row[b]=dict(zip(('pitch','yaw','roll'),(round(d,3) for d in v)))
        rows.append(row)
    name=f'basic_{w:02d}_{part+13:02d}'
    obj=dict(name=name,version=3,description=label+' · '+NAMES[part],
        emote=dict(beginTick=0,endTick=len(rows)-1,stopTick=len(rows)+1,isLoop=False,returnTick=0,degrees=True,moves=rows))
    (dest/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf8')
