"""Offline action staging. Angles are local Y-X-Z, positions are model units.
Damage, targeting, movement and immunity stay in BossBattle/BossPattern.
"""
from math import sin,cos,pi,radians as rad,atan2,asin,sqrt
from sculpt import BOOK
from sovereign_pose import solve, tr, mulv

# Same ID, intro and phase clock as BossPattern and EncounterPhase.
CAST = {
    'titan_ape':(1,122),'azure_bull_python':(2,128),'ice_scorpion':(3,108),
    'deep_sea_whale':(4,134),'hu_lie_na':(5,116),'xie_yue':(6,112),'yan':(7,106),
    'gu_rong':(8,122),'bo_sai_xi':(9,130),'tang_chen':(10,126),'tang_san':(11,112),
    'bi_dong':(12,124),'tang_hao':(13,132),'tangmen_trial':(14,50),'garden_guardian':(15,50)
}
CAST.update({trial['scene']['key']:(trial['scene']['number'],50) for trial in BOOK['additional']})
SHIFT={'deep_sea_whale':74,'tang_san':52,'bi_dong':64,'tang_chen':56}
ZERO=(0,)*6
# Anticipation peak, carry-through ticks, lead shoulder, guard elevation,
# counterbalance of the torso and stance width.
STYLE={
    'deep_sea_whale_2':(.73,9,1,12,-14,16),
    'hu_lie_na':(.57,7,-1,27,17,5), 'xie_yue':(.81,5,1,18,-28,13),
    'yan':(.68,8,1,31,-16,15), 'gu_rong':(.72,9,-1,14,22,7),
    'tang_san':(.61,6,-1,24,21,9), 'tang_san_2':(.83,9,1,12,-33,15),
    'tang_chen':(.71,7,1,32,-21,11), 'tang_chen_2':(.85,5,1,43,27,8),
    'bo_sai_xi':(.53,10,1,16,12,5),'bi_dong':(.64,8,1,26,17,7),
    'bi_dong_2':(.78,6,-1,34,-24,13),'tang_hao':(.81,11,1,9,-25,18),
    'tangmen_trial':(.88,4,1,47,9,11),
}
TRIAL_STYLE=[
    (.78,4,-1,15,31,13),(.88,5,1,22,-21,17),(.69,9,1,45,-14,19),
    (.64,7,-1,39,14,10),(.51,8,1,13,31,6),(.83,10,1,24,-25,13),
    (.77,5,-1,27,-29,15),(.57,9,1,45,11,7),(.8,11,1,19,-18,22),
    (.66,6,-1,22,33,11),None,(.63,6,1,32,19,8),(.73,9,1,23,-12,12),
    (.49,10,-1,37,22,5),(.8,4,-1,9,31,16),(.87,6,1,38,-17,14),
    (.59,10,1,26,18,6),(.68,9,-1,28,-23,18),(.56,11,1,21,17,6),None]
STYLE.update({'trial_%02d'%i:v for i,v in enumerate(TRIAL_STYLE,1) if v})


def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)


def pulse(t,a,b,c):
    return smooth((t-a)/max(.01,b-a))*smooth((c-t)/max(.01,c-b))


def delta(m,k,x=0,y=0,z=0,dx=0,dy=0,dz=0):
    a,b,c,d,e,f=m.get(k,ZERO)
    m[k]=(a+rad(x),b+rad(y),c+rad(z),d+dx,e+dy,f+dz)


def setpose(m,k,x=0,y=0,z=0,dx=0,dy=0,dz=0):
    m[k]=(rad(x),rad(y),rad(z),dx,dy,dz)


def side(s,prefix):
    return prefix+str(s)


def stance(m,key,t):
    if key not in STYLE:return
    _,_,lead,elevation,yaw,width=STYLE[key]
    wave=sin(t*pi/40+yaw*.07)
    counter=cos(t*pi/40+yaw*.07)
    delta(m,'spine',-2+1.7*wave,yaw*.52+2*counter,lead*1.5*wave)
    delta(m,'head',-1.8*wave,-yaw*.31-counter,-lead*wave)
    delta(m,'hip',1,-yaw*.21,lead*1.2*counter)
    for s in (-1,1):
        near=s==lead
        delta(m,side(s,'arm'),-(elevation if near else 7)+2*counter,s*3,s*(2+width*.35+wave))
        delta(m,side(s,'hand'),-12 if near else -22,0,s*4*wave)
        delta(m,side(s,'leg'),-width*(1.1 if near else .24)-wave,s*6,s*width*.39)
        delta(m,side(s,'knee'),width*(1.26 if near else .95)+wave*2)


def entrance(m,key,t,duration,phase):
    u=t/duration
    # Phase one pulls into the seal, the returning form breaks it from within.
    gather=pulse(u,0,.32,.66)
    reveal=pulse(u,.39,.65,.91)
    settle=pulse(u,.65,.82,1)
    if key in STYLE:
        _,_,s,el,yaw,width=STYLE[key]
        if phase and not key.endswith('_2'):
            gather=smooth(u*2.9)
            reveal=settle=0
        delta(m,'hip',11*gather-7*reveal,s*18*(gather-reveal),s*6*settle)
        delta(m,'spine',15*gather-13*reveal+11*settle,yaw*(gather-.5*reveal))
        delta(m,'head',19*gather-16*reveal,-yaw*gather)
        for k in (-1,1):
            raised=1 if s==k else .56
            delta(m,side(k,'arm'),32*gather-el*raised*reveal,k*19*gather,k*(36*reveal-13*gather))
            delta(m,side(k,'hand'),-42*gather+15*reveal,-k*22*reveal)
            delta(m,side(k,'leg'),-22*gather-29*settle-23*reveal*raised)
            delta(m,side(k,'knee'),38*gather+42*settle+24*reveal*raised)
        if phase and key.endswith('_2'):
            delta(m,'base',0,s*64*gather,0,0,.29*reveal)
            if key=='tang_san_2':
                delta(m,'arm1',-83*reveal);delta(m,'weapon1',91*reveal)
            elif key=='tang_chen_2':
                delta(m,'weapon1',-53*gather,0,117*reveal)
            elif key=='bi_dong_2':
                delta(m,'abdomen',26*gather-21*reveal)
                for k in (-1,1):
                    for i in range(4):
                        delta(m,'leg%d_%d'%(k,i),0,k*(53*gather-47*reveal),k*(21-i*8)*reveal)
    elif 'jaw' in m:
        delta(m,'spine',13*gather-16*reveal,17*(gather-settle),-12*reveal,0,.32*reveal)
        delta(m,'jaw',25*reveal)
        delta(m,'fluke',24*settle-19*gather)
    elif key=='ice_scorpion':
        for i in range(7):delta(m,'tail'+str(i),-6*gather+9*reveal,4*settle)
    elif key=='titan_ape':
        for k in (-1,1):
            tap=pulse(u,.19+.08*k,.37+.09*k,.52+.09*k)
            delta(m,side(k,'hand'),-61*tap)
            delta(m,side(k,'arm'),-54*tap,-k*31*tap,k*23*reveal)
    else:
        for i in range(5):delta(m,'neck'+str(i),6*gather-8*reveal,5*(reveal-settle))


# Angular or lateral cues from the corresponding BossPattern.zone passes.
AIM={
    'wheel':(-24,24,-24,24),'cross':(0,-60),'blood':(-45,0,45),
    'lantern':(-25,0,25),'wave':(-23,23),'tomb':(0,-37,37,0,0),
    'edict':(34,0,-34),'field':(-32,32,32,-32),'tear':(35,-25,-12),
    'blizzard':(0,-22,22,-22,22),'surge':(-26,26),'orbs':(-21,-30,21,30,0),
    'queen':(-12,12),'asura':(9,-13)
}


def fighter(m,key,tag,t,beats):
    peak,carry,s,el,twist,width=STYLE[key]
    i=min(range(len(beats)),key=lambda i:abs(t-beats[i]))
    at=beats[i]
    gap=at-(beats[i-1] if i else 0)
    dt=t-at
    # Passes on short combos hand over at mid-recovery. No late blow
    # can steal the wind-up of its predecessor.
    wind=at-gap*(.49 if i else 1)
    pre=pulse(t,wind,wind+(at-wind)*.36,at-1)
    brace=pulse(t,wind,wind+(at-wind)*peak,at)
    hit=pulse(dt,-min(3.6,gap*.27),0,min(4.3,carry*.61))
    stop=min(carry,(beats[i+1]-at)*.5) if i+1<len(beats) else carry
    passby=pulse(dt,0,stop*.42,stop)
    catch=pulse(dt,stop*.23,stop*.74,stop)
    steer=AIM.get(tag,(0,))[i%len(AIM.get(tag,(0,)))]
    if i%2 and tag in ('blood','cross','scar','cast','surge','pierce','claw','web','orbs'):
        s=-s
    if tag=='wheel':s=1
    weight=1.12 if key.endswith('_2') else .88
    rock=s*(pre*.56-brace+hit*.6+passby*.31)
    delta(m,'hip',4*pre-7*brace+6*hit,12*rock,-s*4*passby,.045*rock,0,.036*hit)
    delta(m,'spine',-8*brace+6*passby,twist*.52*brace+steer*.63*hit,-s*(5*hit-7*brace))
    delta(m,'head',6*brace-5*hit,-twist*.51*brace+steer*.28*hit,-4*rock)
    for k in (-1,1):
        q=1 if k==s else .42
        delta(m,side(k,'leg'),-width*(brace*q+1.2*passby*(1.35-q))-12*q*hit,k*7*brace,k*5*hit)
        delta(m,side(k,'knee'),width*(1.76*brace*q+2.1*passby*(1.35-q))+14*q*hit)
        delta(m,side(k,'arm'),q*(13*pre-11*brace-17*hit+19*passby)*weight,
              steer*hit*.36,k*(el*.43*brace-16*q*hit+14*catch))
        delta(m,side(k,'hand'),-31*q*brace+12*q*hit-16*(1-q)*passby,-13*rock,k*16*passby)
        delta(m,side(k,'weapon'),19*brace-23*passby+9*catch,steer*hit*.25,k*(20*pre-32*passby))
    if tag=='basic' and key=='trial_17':
        # Mirage: a low left-hand spiral carries the casting hand up into line.
        delta(m,'arm-1',-66*pre-46*passby,27*brace,-54*hit)
        delta(m,'spine',-16*brace,38*pre-28*passby)
        delta(m,'base',0,0,-7*hit,0,.16*pre)
    elif tag=='basic' and key=='trial_18':
        # Dragon: knee chamber, opposite claw on the plant, pull the elbow back.
        delta(m,'arm1',42*brace-25*passby,16*pre,44*brace)
        delta(m,'arm-1',-51*brace+37*hit,0,-27*passby)
        delta(m,'knee1',36*brace)
        delta(m,'leg1',-26*brace)
        delta(m,'head',-16*brace+12*hit)
    if key=='tang_chen_2':
        # The awakened sword opens from behind the left shoulder with a rising pivot.
        delta(m,'base',0,-37*pre+13*brace,-10*pre,0,.13*pre)
        delta(m,'hip',-8*pre,32*brace-18*hit)
        delta(m,'spine',21*pre-22*brace,-48*brace+21*passby,18*passby)
        delta(m,'head',-17*pre+11*brace,31*brace)
        delta(m,'arm-1',-84*pre+71*hit,24*brace,-59*passby)
        delta(m,'hand-1',-57*pre,-29*brace)
        delta(m,'arm1',75*brace-24*passby,16*rock,36*pre)
        delta(m,'weapon1',66*pre-29*brace,0,-74*brace)
        delta(m,'leg-1',-49*pre-12*hit,0,-16*brace)
        delta(m,'knee-1',57*pre+34*brace)
        for k in (-1,1):delta(m,side(k,'fin'),27*pre,k*36*brace,k*29*hit)
    if key=='tang_san_2':
        delta(m,'arm-1',-48*brace-38*passby,-21*brace,12*hit)
        delta(m,'spine',18*hit-16*brace,-21*pre)
        delta(m,'knee1',27*brace)
    if key=='hu_lie_na':
        if tag=='gaze':
            setpose(m,'spine',11*pre-4*hit,9*brace-13*hit,-11*brace+3*hit)
            setpose(m,'head',-11*pre+7*brace-6*hit,9*hit,14*brace-6*hit)
            setpose(m,'arm-1',-34-31*brace-48*hit,24-54*brace,-22-21*passby)
            setpose(m,'hand-1',-34-58*brace+17*hit,16,22*hit)
        elif tag=='lantern':
            delta(m,'arm-1',-61*pre+44*hit,-steer*hit,31*hit)
            delta(m,'hand1',-26*hit,16*passby,41*catch)
        elif tag=='fox':
            delta(m,'base',0,0,-9*brace,0,.27*brace)
            delta(m,'leg-1',-39*brace+21*hit)
            delta(m,'knee-1',58*brace)
            delta(m,'arm1',39*brace-16*passby)
        elif tag=='nine':
            delta(m,'base',0,360*smooth((t-at+16)/16))
            for k in (-1,1):delta(m,side(k,'arm'),-39*passby,0,k*47*hit)
    if tag in ('peak','quake','meteor','gate_break','bifurcate','falling_star'):
        delta(m,'spine',-13*brace+17*hit+11*passby)
        delta(m,'arm-1',-41*brace-34*hit)
        delta(m,'hand-1',-19*brace,12*hit)
    if tag in ('wrist_cut','recoil_thrust','javelin','execution_spear','trident','arrow'):
        delta(m,'spine',11*hit,-21*brace)
        delta(m,'arm-1',39*hit,-13*passby,18*brace)
    if tag in ('guard','brand_gaze','siren','blood_pool','eye','mirage','howl','dragon_roar','tide_clock'):
        for k in (-1,1):
            delta(m,side(k,'arm'),-33*pre,-k*22*brace,k*34*passby)
            delta(m,side(k,'hand'),-23*brace,k*11*hit)
    if key.startswith('bi_dong') or key=='tang_san':
        for k in (-1,1):
            for n in range(4):
                lash=pulse(dt,-4+n*.48,n*.36,4+n*.5)
                delta(m,'leg%d_%d'%(k,n),14*(pre-lash),k*(-24*lash+16*brace),k*(n-1.5)*9*passby)
        delta(m,'abdomen',-8*brace+12*hit,-12*rock)

def beast(m,key,tag,t,beats):
    i=min(range(len(beats)),key=lambda i:abs(t-beats[i]))
    at=beats[i]
    dt=t-at
    wind=-(beats[i]-beats[i-1])*.49 if i else -at
    load=pulse(dt,wind,.24*wind,0)
    hit=pulse(dt,-3.5,0,4.8)
    carry=pulse(dt,0,3,6 if len(beats)>1 else 11)
    if 'jaw' in m:
        # A travelling S wave from head to flukes. The biting phase closes
        # the jaw on contact, the vortex keeps it open through the sustain.
        bite=tag in ('devour','predation','basic')
        sweep=tag in ('fluke','phantom_wake')
        setpose(m,'jaw',4+(41 if bite else 13)*load+(2 if bite else 19)*hit+6*carry)
        steer=AIM['surge'][i] if tag=='surge' else 0
        delta(m,'spine',-7*load+8*carry,steer*hit,(-1)**i*(11*load-9*hit),0,.18*load)
        if tag=='predation':delta(m,'base',14*hit-19*load,0,-17*carry,0,.49*load)
        if tag=='phantom_wake':delta(m,'base',-19*load+13*hit,0,26*carry,0,1.07*load)
        for k in (-1,1):
            delta(m,side(k,'fin'),19*load,-k*13*carry,k*(17*load-11*carry))
            delta(m,side(k,'gill'),-8*load,k*(17*load+13*hit),k*6*carry)
            delta(m,side(k,'ray'),16*carry,k*13*(load-hit),k*(10*load-13*hit))
        for n in range(3):
            wave=pulse(dt,-6+n*.8,-2+n,4+n*1.1)
            delta(m,'tail'+str(n),5*load-8*wave,-9*load+(13 if sweep else 6)*wave,4*carry)
        delta(m,'fluke',-24*load+23*hit,27*hit if sweep else 0,16*carry)
    elif key=='titan_ape':
        delta(m,'spine',-13*load+22*hit+8*carry,-14*load,6*carry)
        for s in (-1,1):
            both=tag in ('fall','roar','stomp','field')
            q=1 if both or s==1 else -.24
            delta(m,side(s,'arm'),q*(-19*load+18*hit),s*13*load,s*5*hit)
            delta(m,side(s,'hand'),q*(-32*load+29*hit),s*9*carry)
            delta(m,side(s,'ridge'),-10*load,s*8*hit,s*14*carry)
        if tag=='stomp':delta(m,'leg1',-54*load+16*carry)
        if tag=='fall':delta(m,'base',-14*load+8*hit)
    elif key=='ice_scorpion':
        for n in range(7):
            thrust=pulse(dt,-6+n*.66,-3+n*.5,3+n*.33)
            delta(m,'tail'+str(n),-3.5*load+(4 if tag=='sting' else 1.5)*thrust,3*carry)
        for s in (-1,1):
            delta(m,side(s,'arm'),-11*load,s*17*(hit-load),s*9*carry)
            delta(m,side(s,'frost'),13*load,s*13*carry,s*18*hit)
            if tag=='shell':delta(m,side(s,'arm'),-21*hit,-s*35*hit)
    else:
        for n in range(5):
            spring=pulse(dt,-6+n*.7,-2+n*.5,3+n*.6)
            delta(m,'neck'+str(n),(-4*load+2*spring) if tag=='horn' else 3*(load-carry),
                  (-1)**i*4*spring,2*carry)
        for s in (-1,1):
            delta(m,side(s,'mane'),-21*load+13*carry,s*21*hit,s*13*load)
        if tag=='sweep':
            for n in range(10):
                delta(m,'tail'+str(n),0,-7*load+4*pulse(dt,-7+n*.4,-3+n*.34,4+n*.5))


def topple(m,key,index,t):
    # FINISH can hand over to DEATH on the impact packet. They share every
    # joint and accessory until and including that tick.
    if index==-5:
        recoil=pulse(t,0,2,7)
        bend=smooth(t/8)*(1-smooth((t-30)/10))
        knock=fall=0
    else:
        recoil=0
        knock=pulse(t,11,13,18)
        fall=smooth((t-13)/9) if index==-6 else 0
        bend=1-.31*pulse(t,3,10,14)-(smooth((t-16)/8) if index==-8 else 0)
    if key in STYLE:
        _,_,s,e,yaw,width=STYLE[key]
        delta(m,'hip',-4*bend,9*s*bend,3*s*bend)
        delta(m,'spine',31*bend-39*knock-21*recoil+29*fall,
              yaw*(.51*bend-knock),s*(9*bend+17*fall-15*recoil))
        delta(m,'head',21*bend-24*knock,19*s*recoil,-s*(8*bend+17*fall))
        for k in (-1,1):
            lead=s==k
            delta(m,side(k,'leg'),-(52 if lead else 16)*bend+8*knock,k*7*bend,k*4*bend)
            delta(m,side(k,'knee'),(77 if lead else 107)*bend-9*knock)
            delta(m,side(k,'arm'),(32 if lead else 11)*bend+34*knock-15*fall,
                  -k*22*recoil,k*(36*knock+7*bend+e*.56*fall))
            delta(m,side(k,'hand'),-31*recoil+17*knock-13*bend)
            delta(m,side(k,'weapon'),42*knock-27*bend,0,k*43*fall)
        if key=='deep_sea_whale_2':
            for k in (-1,1):
                delta(m,side(k,'arm'),13*bend-31*knock,0,k*(24*bend+12*knock))
                delta(m,side(k,'weapon'),41*bend+16*knock,0,k*16*bend)
        if key=='hu_lie_na':
            for i in range(9):
                delta(m,'tail'+str(i),-23*bend+31*knock,9*knock,(i-4)*(2*knock-5*bend))
    elif 'jaw' in m:
        delta(m,'base',3*bend-11*knock,8*recoil,11*bend-17*knock+39*fall,0,-.48*bend)
        delta(m,'jaw',14*bend+29*knock-9*fall)
        for k in (-1,1):delta(m,side(k,'fin'),7*bend,0,k*(-18*bend+31*knock))
        for i in range(3):delta(m,'tail'+str(i),9*knock-6*bend,6*bend,2*fall)
    elif key=='ice_scorpion':
        delta(m,'spine',7*bend-12*knock,9*recoil,5*fall,0,-.17*bend)
        for i in range(7):delta(m,'tail'+str(i),-7*bend+9*knock,4*fall)
        for k in (-1,1):delta(m,side(k,'hand'),8*bend-24*knock,k*18*fall)
    elif key=='titan_ape':
        delta(m,'spine',23*bend-36*knock+29*fall,17*recoil,-9*bend)
        delta(m,'head',24*bend-18*knock)
        for k in (-1,1):
            delta(m,side(k,'arm'),-29*bend+18*knock,k*8*bend,k*24*knock)
            delta(m,side(k,'hand'),-17*bend+14*fall)
    else:
        for i in range(5):delta(m,'neck'+str(i),11*bend-9*knock+6*fall,4*recoil,-4*fall)
        delta(m,'head',19*bend-28*knock)


def compose(r,index,t,m,timing,tag):
    key=r.key
    wind,count,gap,length=timing
    if index==-4:stance(m,key,t)
    elif index in (-8,-6,-5):topple(m,key,index,t)
    elif index in (-3,-7):entrance(m,key,t,length,index==-7)
    else:
        beats=[wind+n*gap for n in range(count)]
        if key in STYLE:
            if key!='deep_sea_whale_2' or index<4:
                fighter(m,key,tag,t,beats)
        else:beast(m,key,tag,t,beats)
    return m


def mix(a,b,u):
    # Take the shortest equivalent arc at clip boundaries, keeping authored turns.
    return tuple(x+u*((y-x+pi)%(2*pi)-pi if i<3 else y-x)
                 for i,(x,y) in enumerate(zip(a,b)))


def blend(m,target,u):
    for k,v in target.items():m[k]=mix(m[k],v,u)


def arc(x):return (x+pi)%(2*pi)-pi


def momentum(r,frames,index):
    key=r.key
    n=len(frames)-1
    for t,m in enumerate(frames):
        past=frames[(t-2)%n if index==-4 else max(0,t-2)]
        x,y,z,*_=m['spine']
        px,py,pz,*_=past['spine']
        sway=max(-1,min(1,arc(y-py)*1.24))
        pitch=max(-1,min(1,arc(x-px)*2.8))
        clock=t+20 if index in (-8,-6) else t
        phase=clock*pi/40
        # The finishing pose inherits the settled DOWN cloth at its first frame.
        fade=1-smooth((t-13)/10) if index==-6 else 1
        if 'hair' in m:
            delta(m,'hair',11*pitch,-19*sway,4*sin(phase)*fade)
        if 'cloak' in m:
            delta(m,'cloak',13*pitch,-15*sway,7*sway)
        for s in (-1,1):
            def add_to(prefix,*angles):
                name=side(s,prefix)
                if name in m:delta(m,name,*angles)
            wave=sin(phase*2+s*.72)*fade
            add_to('train',9*pitch+3*wave,-19*sway,s*(6+4*wave)-11*sway)
            add_to('lock',-11*pitch+3*wave,13*sway,s*4*wave)
            add_to('mantle',11*pitch+4*wave,s*8*wave,s*(4-17*pitch)-11*sway)
            add_to('gill',3*wave,s*5*wave)
            add_to('ray',6*wave,-7*sway,7*s*wave)
            add_to('mane',8*wave,15*sway,s*4*wave)
            add_to('ridge',7*pitch,3*sway,s*4*wave)
            add_to('frost',4*wave,5*sway)
            add_to('latch',0,0,s*(22*abs(pitch)+5*wave))
            add_to('tide',0,0,s*(360*clock/max(80,n)+25*sway))
            if side(s,'bell') in m:
                a=side(s,'arm')
                delta(m,side(s,'bell'),6*wave-33*arc(m[a][0]-past[a][0]),0,s*12*sway)
            if key=='deep_sea_whale_2':
                for k in range(6):delta(m,'tasset%d_%d'%(s,k),7*pitch,0,s*(3*wave-6*sway))
        if key=='hu_lie_na':
            for i in range(9):
                tail='tail'+str(i)
                wave=sin(2*phase-i*.64)*fade
                f=0
                if index in (1,2,3):
                    at=(18+8*(i//3)) if index==1 else (22 if index==2 else 34)
                    f=pulse(t,at-6,at+abs(i-4)*.41,at+9)
                delta(m,tail,9*f,7*wave-16*sway,(i-4)*3.4*f)
                delta(m,'brush'+str(i),12*wave-13*pitch,-31*sway+14*wave,
                      (i-4)*(4*f+2*wave))

def row(m,part):
    # Y row of the world transform, exactly the Y-X-Z order used in BodyRig.frame.
    if part.parent is None:
        x,y,z,h=0.,1.,0.,0.
    else:
        x,y,z,h=row(m,part.parent)
    a,b,c,dx,dy,dz=m[part.name]
    u,v,w=part.origin
    h+=x*(u+dx)+y*(v+dy)+z*(w+dz)
    x,z=x*cos(b)-z*sin(b),x*sin(b)+z*cos(b)
    y,z=y*cos(a)+z*sin(a),-y*sin(a)+z*cos(a)
    return x*cos(c)+y*sin(c),-x*sin(c)+y*cos(c),z,h


def sole_probes(r):
    names=('leg-1','leg1') if r.key=='titan_ape' else ('knee1','knee-1')
    return [(p,list({point for _,*v in p.faces for point in v}))
            for p in r.parts if p.name in names]


def ground(frame,probes,lift):
    if not probes:return
    floor=5
    for p,points in probes:
        x,y,z,h=row(frame,p)
        floor=min(floor,h+min(x*u+y*v+z*w for u,v,w in points))
    delta(frame,'base',dy=lift-floor)


def prepare(r,index,samples,timing,rest,probes):
    duration=timing[-1]
    frames=[{p.name:frame.get(p.name,ZERO) for p in r.parts}for frame in samples]
    # Smooth legacy alternating lead swaps without moving the active ticks.
    if index>=-2:
        wind,count,gap,_=timing
        active={wind+i*gap for i in range(count)}
        original=frames
        frames=[dict(m) for m in original]
        for t in range(1,duration):
            if t in active:continue
            for k,v in original[t].items():
                if k.startswith('weapon') and r.key=='deep_sea_whale_2':continue
                frames[t][k]=mix(mix(v,original[t-1][k],.24),original[t+1][k],.19)
    if index>=-1:aim_weapons(r,frames,timing,index)
    if index>=-2:limit_turns(frames,timing)
    momentum(r,frames,index)
    for t,m in enumerate(frames):
        if index==-4:
            if t>duration-9:blend(m,frames[0],smooth((t-duration+9)/9))
        elif index not in (-8,-6):
            if t<=4:blend(m,rest,1-smooth(t/4))
        if index not in (-4,-6) and t>=duration-6:
            u=smooth((t-duration+6)/6)
            # A single equivalent rest rotation for the whole exit. Switching
            # between +pi and -pi halfway through a return causes a visible snap.
            start=frames[duration-6]
            for k,v in m.items():
                target=mix(start[k],rest[k],1)
                m[k]=tuple(a+(b-a)*u for a,b in zip(v,target))
        lift=max(0,m['base'][4]-.014)*smooth(t/4)*smooth((duration-t)/6) if index not in (-8,-6,-5,-4) else 0
        ground(m,probes,lift)
        balance_weapon(r,m)
    return frames

# Angle of the implement's centre line in the bind mesh, including the
# original artist's Z cant in champions.weaponry / trials.equipment.
CANT={'tang_hao':-.73,'tang_san_2':-.73,'tang_chen':0.,'tang_chen_2':0.,
      'bo_sai_xi':-.151,'trial_16':-.35,'trial_02':-.35,'trial_06':-.35,
      'trial_09':-.623,'trial_19':-.35}


def aim_weapons(r,frames,timing,index):
    key=r.key
    if key not in CANT:return
    if key=='tang_hao' and index==2:return
    if key=='tang_san_2' and index==3:return
    wind,count,gap,duration=timing
    hammer=key in ('tang_hao','tang_san_2')
    crush=(hammer and index not in (-1,0,1)) or (key=='tang_hao' and index==1) or key=='trial_09'
    sword=key.startswith('tang_chen')
    paladin=key=='tang_chen_2'
    for i in range(count):
        at=wind+i*gap
        shift=0
        if key=='tang_hao' and index==0:shift=(-24,24)[i%2]
        if sword and index==2:shift=(i-1)*45
        if key=='bo_sai_xi' and index==1:shift=(-22,22)[i]
        arc_dir=rad(shift)
        # First solve clavicle and grip at the impact. Then recover the
        # implement's local pitch and roll from the desired world-space ray.
        mark=dict(frames[at])
        bend=23 if crush else -4 if paladin else 7
        setpose(mark,'spine',bend,shift*.44+(-17 if paladin else 9),(-1 if i%2 else 1)*7)
        setpose(mark,'head',-bend*.77,-shift*.12+(17 if paladin else -9),-4)
        body=sum(mark[k][1] for k in ('base','hip','spine'))
        setpose(mark,'arm1',-62 if crush else -76 if sword else -85,
                shift*.77-body*180/pi-19,7 if crush else 11)
        setpose(mark,'hand1',-9 if crush else -21,-6,4)
        if hammer:
            setpose(mark,'arm-1',-61 if crush else -73,39,-6)
            setpose(mark,'hand-1',-28,13,-7)
        if crush:delta(mark,'base',dz=.15)
        ground(mark,sole_probes(r),0)
        grip,_=solve(r,mark,'weapon1')
        _,hand=solve(r,mark,'hand1')
        target=(2.8*sin(arc_dir),.28 if crush else 1.30 if paladin else .94,2.8*cos(arc_dir))
        if crush:target=(.06,.33,grip[2]+.65)
        direction=mulv(tr(hand),tuple(x-y for x,y in zip(target,grip)))
        dx,dy,dz=direction
        pitch=atan2(dz,dy)
        roll=-asin(max(-1,min(1,dx/sqrt(dx*dx+dy*dy+dz*dz))))-CANT[key]
        mark['weapon1']=(pitch,0,roll,0,0,0)
        keys=['spine','head','arm1','hand1','weapon1']
        if hammer:keys+=['arm-1','hand-1']
        if crush:keys+=['base']
        span=min(6,gap//2) if count>1 else 7
        target={k:mix(frames[at][k],mark[k],1) for k in keys}
        for t in range(max(0,at-span),min(duration,at+span)+1):
            weight=pulse(t,at-span,at,at+span)
            current=frames[t]
            for k in keys:
                current[k]=tuple(a+(b-a)*weight for a,b in zip(current[k],target[k]))
            travel=max(-1,min(1,(t-at)/3))
            delta(current,'weapon1',travel*weight*(31 if crush else -13 if paladin else 9),
                  travel*weight*(32 if sword else 8)*(-1 if i%2 else 1))

def limit_turns(frames,timing):
    wind,count,gap,n=timing
    stops=sorted({0,n,*(wind+i*gap for i in range(count))})
    for name in frames[0]:
        cap=.39 if name in ('base','hip','head','spine') else .64
        if name.startswith(('neck','tail')):cap=.24
        for lo,hi in zip(stops,stops[1:]):
            first,last=frames[lo][name],frames[hi][name]
            for axis in range(3):
                max_step=max(cap,abs(last[axis]-first[axis])/(hi-lo)+.0001)
                vals=[frames[t][name][axis]for t in range(lo,hi+1)]
                if all(abs(b-a)<=max_step for a,b in zip(vals,vals[1:])):continue
                # Meet both fixed endpoints. Only subframes between the authored
                # contact marks can change, even for short double strikes.
                for i in range(1,len(vals)-1):
                    remaining=(len(vals)-1-i)*max_step
                    floor=max(vals[i-1]-max_step,vals[-1]-remaining)
                    ceil=min(vals[i-1]+max_step,vals[-1]+remaining)
                    vals[i]=max(floor,min(ceil,vals[i]))
                for i in range(1,len(vals)-1):
                    v=list(frames[lo+i][name])
                    v[axis]=.18*vals[i-1]+.64*vals[i]+.18*vals[i+1]
                    frames[lo+i][name]=tuple(v)


def balance_weapon(r,m):
    # Sample the support points of the actual implement, not its bounding
    # sphere. Pivot a low point around the grip, never translate the actor.
    if not hasattr(r,'weapon_probes'):
        r.weapon_probes=[]
        for bone in r.parts:
            if not bone.name.startswith('weapon') or not bone.faces:continue
            pts=sorted({p for _,*face in bone.faces for p in face})
            if max(x*x+y*y+z*z for x,y,z in pts)<.41:continue
            hull={max(pts,key=lambda p:a*p[0]+b*p[1]+c*p[2])
                  for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1)}
            r.weapon_probes.append((bone,tuple(hull)))
    for bone,points in r.weapon_probes:
        name=bone.name
        original=m[name]
        def distance():
            x,y,z,h=row(m,bone)
            return h+min(x*u+y*v+z*w for u,v,w in points)
        level=distance()
        if level>=.009:continue
        best=original
        for k in range(1,23):
            for axis in (0,2,1):
                for sign in (-1,1):
                    v=list(original)
                    v[axis]+=sign*k*.043
                    m[name]=tuple(v)
                    value=distance()
                    if value>level:best,level=m[name],value
            if level>=.019:break
        m[name]=best
