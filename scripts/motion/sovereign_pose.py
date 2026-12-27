"""Keyed combat and entrance choreography for the ascended whale. Lengths in game ticks."""
from sculpt import *
from math import radians as deg
def clamp(x):return min(1,max(0,x))
def smooth(t):
    f=clamp(t);return f*f*(3-2*f)
def ramp(t,a,b):return smooth((t-a)/(b-a))
def hit(t,a,b,c):return ramp(t,a,b)*(1-ramp(t,b,c))
def matmul(a,b):return [[sum(a[i][k]*b[k][j]for k in range(3))for j in range(3)]for i in range(3)]
def tr(a):return list(zip(*a))
def mulv(a,x):return tuple(sum(v*w for v,w in zip(row,x))for row in a)
def matrix(x,y,z):
    return matmul(matmul([[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]],[[1,0,0],[0,cos(x),-sin(x)],[0,sin(x),cos(x)]]),
        [[cos(z),-sin(z),0],[sin(z),cos(z),0],[0,0,1]])
def solve(r,angles,target):
    a=matrix(0,0,0);o=(0,0,0);chain=[]
    p=next(p for p in r.parts if p.name==target)
    while p:
        chain.append(p);p=p.parent
    for part in reversed(chain):
        v=angles.get(part.name,[0]*6)
        o=add(o,mulv(a,add(part.origin,v[3:])))
        a=matmul(a,matrix(*v[:3]))
    return o,a
def pose_king(r,t,index,out,duration):
    if index not in (-7,-4,-3,4,5,6,7):return
    def joint(k,x=0,y=0,z=0,dx=0,dy=0,dz=0):
        out[k]=(deg(x),deg(y),deg(z),dx,dy,dz)
    def arm(s,pitch=12,spread=17,yaw=0,elbow=14,haft=54,sweep=-21,tilt=0):
        joint('arm'+str(s),-pitch,s*yaw,s*spread)
        joint('hand'+str(s),-elbow,-s*9,0)
        joint('weapon'+str(s),haft,s*tilt,s*sweep)
    def leg(s,thigh,bend,split=6):
        joint('leg'+str(s),-thigh,s*5,s*split)
        joint('knee'+str(s),bend)
    u=t/duration
    w=sin(t*pi/40)
    # Lowering the arm on one side lets the ribs and collar catch the light between the mauls.
    for s in (-1,1):
        arm(s,9+s*3+w*2,17+s*2-w*2,0,15+s*4,58+s*9,-20+s*4,5)
        leg(s,5+s*4,7+s)
    joint('base',0,0,0,0,-.003,0)
    joint('hip',0,-3,0,0,0,0)
    joint('spine',-1+w*1.2,6,0,0,.006*w,0)
    joint('head',3-w*1.4,-3+w*1.8,0)
    motion=lift=0
    if index in (-7,-3):
        rise=hit(u,0,.48,.96);unfold=hit(u,.39,.75,1);land=hit(u,.71,.84,1)
        joint('base',0,-42*rise,0,0,.52*rise-.082*land,0)
        joint('spine',16*rise-11*unfold+9*land,7*rise)
        joint('head',27*rise-21*unfold,22*rise)
        for s in (-1,1):
            # Opening arms allow the vortex to move from behind him into the heart.
            arm(s,12+42*rise-24*unfold,17-11*rise+58*unfold,0,14+19*rise,
                56+81*rise-40*unfold,-21+29*rise-23*unfold,8)
            leg(s,6+(.5*s+.5)*36*rise+22*land,7+33*rise+23*land)
        lift=rise;motion=unfold
    if index==4:
        # Alternating throws. The two real meshes leave the hand and return along separate paths.
        for s,at in ((1,20),(-1,34)):
            wind=hit(t,at-(19 if s==1 else 11),at-6,at-1)
            fly=hit(t,at-6,at-2,at+10)
            pull=hit(t,at+1,at+6,at+13)
            arm(s,11+77*wind+79*fly,19+48*wind-13*fly+6*pull,8+32*wind-17*fly,
                15+47*wind-14*fly+27*pull,55+86*wind+106*fly,-26+6*wind+35*fly,-9*wind)
            leg(s,5+24*wind+9*fly,8+30*wind+24*fly,6+10*wind)
            fac=wind-.89*fly
            # Transfer load across the ribs while the first maul is returning.
            if s==1:
                joint('base');joint('hip',2,0);joint('spine');joint('head')
            blend=ramp(t,21,28)
            weight=blend if s<0 else 1-blend
            for name,values in [('base',(0,0,0,.11*s*wind,-.061*abs(fac),.14*fly)),
                     ('hip',(0,-14*s*fac,0,0,0,0)),
                     ('spine',(-6*wind+17*fly,-35*s*fac,10*s*wind,0,0,0)),
                     ('head',(6*wind-11*fly,35*s*fac,-6*s*wind,0,0,0))]:
                out[name]=tuple(q+weight*(deg(v) if i<3 else v) for i,(q,v) in enumerate(zip(out[name],values)))
            motion=max(motion,fly)
        for s,at in ((1,20),(-1,34)):
            if at-5<t<at+9:
                amount=hit(t,at-5,at+.7,at+9)
                origin,a=solve(r,out,'hand'+str(s))
                key='weapon'+str(s)
                bind=next(x.origin for x in r.parts if x.name==key)
                # Convert from world trajectory to bind space only once, at bake time.
                off=mul(sub(mulv(tr(a),sub((s*(.64+.52*sin((t-at)*.55)),1.04+.23*cos(t*.58),6.92),origin)),bind),amount)
                old=out[key];angle=2*pi*ramp(t,at-5,at+9)
                out[key]=(old[0]+angle,old[1],old[2],*off)
            elif t>=at+9:
                key='weapon'+str(s);old=out[key]
                out[key]=(old[0]+2*pi,*old[1:])
    elif index==5:
        # One hammer anchors the floor, the other conducts five separate pulses.
        p=hit(t,0,19,67)
        sustain=ramp(t,5,19)*(1-ramp(t,52,68))
        fire=max(hit(t,at-4,at,at+5)for at in (24,31,38,45,52))
        joint('base',0,0,0,-.08*p,-.051*p,0)
        joint('hip',2,15*sustain)
        joint('spine',2-11*sustain+5*fire,22*sustain,8*sustain)
        look=sum(turn*hit(t,at-4,at,at+4)for at,turn in zip((24,31,38,45,52),(-23,-35,23,35,0)))
        joint('head',1-13*sustain+5*fire,-28*sustain+look,-6*sustain)
        arm(-1,9+14*p,16-3*p,0,12+11*p,48+105*p,-18+10*p)
        arm(1,14+131*sustain-23*fire,19+16*sustain,15*fire+look*.66,18+17*sustain,
            64+132*sustain-21*fire,-16-17*sustain+39*fire,16*fire)
        leg(1,7+22*p,8+32*p,7+7*p);leg(-1,6+14*p,9+17*p,5+6*p)
        motion=fire
    elif index==6:
        # Hammers open from a closed shell on the first beat, the second blast drops to a low stance.
        charge=hit(t,0,17,24)+hit(t,26,36,41)
        fire=hit(t,18,24,33)+hit(t,35,40,55)
        floatUp=hit(t,3,23,42)
        low=hit(t,34,42,57)
        joint('base',0,0,0,0,.34*floatUp-.186*low,0)
        joint('spine',9*charge-15*fire+21*low)
        joint('head',15*charge-7*fire)
        for s in (-1,1):
            arm(s,11+42*charge+22*fire,17-31*charge+66*fire,0,15+23*charge,54+41*charge-41*fire,
                -21+27*charge-4*fire,6)
            leg(s,6+42*low+12*floatUp,7+56*low+26*floatUp,7+14*low)
        lift=floatUp;motion=fire
    elif index==7:
        # Both mauls lift above the crown, then pivot through the palms into the sea.
        coil=hit(t,0,9,17)
        high=hit(t,8,24,32)+hit(t,35,45,51)
        crash=hit(t,25,32,40)+hit(t,45,51,68)
        hop=hit(t,9,19,32)+.68*hit(t,35,44,51)
        face=1-2*ramp(t,33,40)
        joint('base',0,0,0,0,.886*hop-.156*crash-.109*coil,.172*crash)
        joint('spine',12*coil-18*high+29*crash,face*(25*coil-19*high+8*crash))
        joint('head',1+12*coil+21*high-14*crash,-face*(16*coil-15*high))
        for s in (-1,1):
            arm(s,11+142*high+14*crash-8*coil,17+8*high-3*crash+16*coil,6*high-2*crash,14+18*high-9*crash,
                56+121*high+67*crash, -21+17*high+15*crash,5*high)
            leg(s,6+42*crash+33*coil+(23+25*s*face)*hop,8+46*crash+39*coil+50*hop,6+6*crash+9*coil)
        lift=hop;motion=crash
    joint('hair',4+8*sin(t*.106)+16*lift+11*motion,2*w,-6*motion)
    for s in (-1,1):
        for i in range(6):
            joint('tasset%d_%d'%(s,i),(-13*lift-11*motion)*cos(i*.49+.22),0,s*(2+8*lift+6*motion+2*sin(t*pi/40+i)))
