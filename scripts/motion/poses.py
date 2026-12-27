"""Author attack accents and bake local rotations at the Minecraft tick rate."""
from sculpt import *
import boss_choreography as stage
from boss_regalia import enrich
# Each entry: tag, waist coil, waist delivery, arm pull, arm delivery, hand roll,
# lateral lean, take-off, ground lift. Successive hits use independent stage beats.
POSES={
 'hu_lie_na':[
 ('gaze',-16,22,45,89,12,16,0,0),('lantern',46,-42,87,122,48,-13,0,.08),
 ('fox',-72,102,34,108,78,33,.32,.28),('nine',4,-8,153,42,112,-4,.18,.5)],
 'xie_yue':[
 ('cast',-68,76,61,123,83,18,0,.1),('cross',75,-81,122,74,111,-29,0,.12),
 ('chase',-29,38,42,119,38,24,.34,.11),('moon',-79,245,171,48,155,20,.29,.86)],
 'yan':[
 ('flare',-49,27,153,94,7,19,.1,.2),('climb',43,-65,61,151,38,-17,0,.08),
 ('spin',-51,136,134,92,61,24,.05,.22),('lord',14,-8,181,49,35,-12,.03,.49)],
 'tang_san':[
 ('bind',-23,39,63,109,37,15,0,.08),('pierce',52,-47,61,128,26,19,.26,.12),
 ('meteor',-68,50,174,46,104,33,.16,.84),('eye',-13,8,99,84,12,-4,0,.19)],
 'gu_rong':[
 ('bone',-48,38,50,135,28,26,0,.1),('rear',66,-109,39,88,94,-18,.11,.23),
 ('howl',-18,0,166,34,31,3,.21,.08),('tomb',-52,74,58,159,67,12,0,.55)],
 'tang_hao':[
 ('wheel',-93,83,134,62,80,30,.12,.23),('peak',-47,61,178,42,35,-8,.06,1.08),
 ('guard',34,-23,95,109,44,6,0,0),('quake',73,-36,137,27,118,36,.17,.62)],
 'bo_sai_xi':[
 ('trident',-54,48,107,85,21,-11,.12,.23),('wave',54,-62,31,126,139,17,0,.28),
 ('pillar',-18,26,186,55,9,9,0,.55),('ocean',-81,109,84,138,84,-5,0,.66)],
 'bi_dong':[
 ('web',36,-55,74,94,61,-21,.05,.07),('claw',-72,74,116,61,152,26,.22,.29),
 ('tear',-57,42,134,95,45,-28,0,.45),('queen',20,8,149,27,33,-9,0,.62),('edict',-41,49,86,156,11,12,0,.37)],
 'tang_chen':[
 ('scar',71,-70,122,71,82,18,.29,.28),('field',-48,34,174,38,157,-18,0,.35),
 ('blood',-97,101,146,83,94,-27,.23,.16),('asura',72,-27,172,26,39,9,.12,.84)],
 'ice_scorpion':[
 ('sting',-32,27,33,19,44,6,.2,.13),('ice',16,-9,68,114,82,-7,.16,.27),
 ('blizzard',-37,39,109,29,48,17,0,.17),('shell',0,0,77,90,17,0,0,0)],
 'titan_ape':[
 ('fist',-42,43,172,26,54,21,.29,.28),('stomp',18,-12,137,23,18,-9,.13,.7),
 ('roar',-14,4,78,132,38,0,.05,.18),('fall',-61,52,176,39,23,17,.37,1.4)],
 'azure_bull_python':[
 ('horn',-21,11,80,30,46,6,.28,.32),('sweep',63,-76,92,67,87,-8,.03,.26),
 ('ray',-38,35,73,98,28,11,0,.18),('mist',54,-32,149,32,112,-18,0,.27)],
 'deep_sea_whale':[
 ('maelstrom',-29,49,90,76,13,12,0,.4),('fluke',61,-71,86,43,47,25,0,.49),
 ('surge',-19,19,132,79,28,-15,.09,.68),('devour',0,0,141,24,35,1,.24,.85),
 ('mace',-61,79,116,87,52,17,0,.12),('orbs',29,-33,81,154,9,-18,0,.51),
 ('heart',32,-26,86,66,109,5,.2,.32),('twin',-64,52,181,23,71,9,.22,.85)],
 'tangmen_trial':[('arrow',-41,40,16,103,18,13,.06,.1),('blast',21,-19,127,46,75,7,.1,.24)],
 'garden_guardian':[('bloom',-34,26,125,68,11,-12,0,.27),('mix',45,-52,89,91,133,6,.1,.48)]
}
D=pi/180
def clamp(x):return min(1,max(0,x))
def smooth(x):
    f=clamp(x)
    return f*f*(3-2*f)
def pulse(t,a,b,c):
    return smooth((t-a)/max(.01,b-a))*(1-smooth((t-b)/max(c-b,.01)))
def basekey(r):return r.key[:-2]if r.key.endswith('_2')else r.key
def timings(r,index):
    if index<0:
        key=basekey(r)
        number,intro=stage.CAST[key]
        wind=10+number%4
        return {-8:(12,1,0,24),-7:(0,1,0,stage.SHIFT.get(key,74)),-6:(12,1,0,24),
                -5:(0,1,0,40),-4:(0,1,0,80),-3:(0,1,0,intro),
                -2:(40,3,40,132),-1:(wind,1,0,wind+12)}[index]
    s=BOSS[basekey(r)]['moves'][index]
    return s['lockTicks'],max(1,s['hits']),s['intervalTicks'],s['totalTicks']
def pose(r,index,t):
    key=basekey(r);wid=list(POSES).index(key)
    wind,n,gap,duration=timings(r,index)
    u=t/max(1,duration)
    idle=index==-4; cast=index>=-2;intro=index in (-3,-7)
    held=index==-5;dead=index==-6
    a=POSES[key][index] if index>=0 else (("field",-23,31,166,75,37,17,0,.35) if index==-2 else
        ("idle",0,0,14,14,0,0,0,0)if idle else ("basic",(-1)**wid*(36+wid%4*7),(-1)**(wid+1)*(44+wid%5*6),65+(wid*13)%87,55+(wid*7)%61,32+wid*3,(-1)**wid*17,.144,.096))
    tag,coil,swing,windR,hitR,wr,lean,drift,height=a
    creature=key in ('trial_11','trial_20','deep_sea_whale','titan_ape','ice_scorpion','azure_bull_python','garden_guardian')and not r.key.endswith('_2')
    ape=key=='titan_ape'
    ticks=[wind+j*gap for j in range(n)]
    hit=max(pulse(t,at-min(4.5,wind*.30),at,at+6.35)for at in ticks) if cast else 0
    pull=pulse(t,0,wind*.72,wind) if cast else 0
    step=0
    if cast:
        for i,at in enumerate(ticks[1:]):
            pull=max(pull,pulse(t,at-gap+2,at-3.1,at))
            if t>at-gap*.5:step=i+1
    sign=-1 if (step%2==1 and tag in ('wheel','cross','blood','mace','twin','scar','cast','surge'))else 1
    hit*=sign;pull*=sign
    strike=abs(hit);load=abs(pull)
    entrance=pulse(u,0,.54,.94)if intro else 0
    breath=sin(t*pi/40+wid)*(.014 if idle else .007)
    jump=height*pulse(t,0,wind*.61,wind) if cast else 0
    drop=smooth(u*2) if held else smooth((u-.25)/.72)if dead else 0
    twist=(coil*pull+swing*hit)*D
    turn=sin(pi*u)*.25 if intro else 0
    if tag in ('moon','spin'):twist=(-.65*load+2*pi*smooth((t-wind+7)/(max(1,(n-1)*gap)+10)))
    shift=sin(u*pi*3)*.22 if tag in ('fox','chase','rear') else 0
    out={}
    def joint(name,px=0,py=0,pz=0,x=0,y=0,z=0):
        out[name]=(px,py,pz,x,y,z)
    joint('base',-.14*load+.14*strike,.19*twist+turn,.055*hit,shift,
        jump+breath+entrance*.062-drop*(.41 if not creature else .17),drift*strike)
    if creature:
        if key in ('deep_sea_whale','trial_11','trial_20'):
            pitch=(-.13*load+.2*strike) if tag not in ('devour','predation') else .22*load-.21*strike
            joint('spine',pitch+.036*sin(pi*t/40),twist*.53,.17*hit-.09*pull+.091*entrance,0,breath*6+(.24*entrance),0)
            joint('jaw',.046+.052*(1+sin(.113*t))+(.6 if tag in ('devour','predation')else .172)*strike+.186*load)
            for i in range(3):
                joint('tail'+str(i),.128*sin(.157*t-i*.74)+.174*load-.236*strike,
                      (.436 if tag=='fluke'else .144)*hit+.053*sin(t*.157-i),.074*pull)
            joint('fluke',.211*sin(t*.157-2.23)+.363*strike,-.25*pull,.23*hit)
            for s in (-1,1):
                joint('fin'+str(s),.12*pull,.14*strike,s*(.18*sin(.157*t+.52)+.59*strike-.25*load-.13*entrance))
        elif key in ('azure_bull_python','garden_guardian'):
            joint('spine',.16*strike,-.27*twist,.06*pull,0,0,0)
            for i in range(5):
                joint('neck'+str(i),.093*strike-.096*load+.016*sin(t*.157+i),twist*.17,.033*cos(t*.157+i))
            joint('head',.35*strike-.18*load-.19*entrance,.07*hit,.19*pull)
            for i in range(10):joint('tail'+str(i),0,(.251 if tag=='sweep'else .027)*hit+.017*sin(pi*t/40-i*.61),.011*load)
        elif key=='ice_scorpion':
            joint('spine',.24*strike-.117*load,twist*.63,.117*hit)
            for i in range(7):
                strength=.232 if tag=='sting' else .064
                joint('tail'+str(i),strength*strike-.078*load+.0165*sin(.157*t-i),.058*hit,-.07*pull)
            for s in (-1,1):
                joint('arm'+str(s),-.38*load+.226*strike,s*(-.41*strike+.19*load+.098*sin(.157*t)),s*.23*entrance)
                joint('hand'+str(s),.07*sin(t*.157),-s*.201*strike,s*.36*load)
                for i in range(4):joint('leg'+str(s)+'_'+str(i),0,.081*sin(.157*t+i),.06*cos(t*.157+i)*s)
        else:
            joint('spine',-.21*load+.19*strike,twist*.74,.19*hit)
            joint('head',-.24*load+.36*strike-.29*entrance,-twist*.321,0)
            for s in (-1,1):
                strength=(1 if s==1 or tag in ('stomp','fall','roar')else .31)
                joint('arm'+str(s),-.11-strength*(windR*D*.88*load+.481*strike),.19*twist,s*(.13*entrance+.42*load+.09*strike))
                joint('hand'+str(s),.06*load-.26*strike,0,0)
                joint('leg'+str(s),s*.2*load,0,s*.14)
    else:
        joint('hip',-.084*load+.05*strike,.24*twist,shift*.72,0,-.08*load-.11*strike,-.05*strike)
        joint('spine',-.09*load+.24*strike+.72*drop+.018*sin(t*pi/40),.57*twist,D*lean*(hit-.39*pull)+.12*drop)
        joint('head',-.11*strike+.07*load+.33*drop-.123*entrance,-.69*twist,-lean*.53*hit*D)
        joint('hair',.12+.098*sin(t*.157)+.18*load,.21*twist,-.23*hit)
        joint('cloak',.079+.33*load+.091*entrance+.05*sin(pi*t/40),-.32*twist,.14*hit)
        joint('crest',0,0,t*pi/40 if idle else t*.054)
        if r.key=='deep_sea_whale_2':
            joint('core',0,0,-t*pi/40 if duration<122 else -t*pi/70)
            for s in (-1,1):
                for k in range(3):
                    joint('strand%d_%d'%(s,k),-.037+.08*sin(t*pi/40+k)+.2*pull,.24*twist,s*(.055*cos(t*pi/40+k)+.13*hit))
                for i in range(6):
                    joint('tasset%d_%d'%(s,i),(-.11*load+.19*hit)*cos(i*.49+.22),0,s*(.03+.111*load+.053*hit+.043*idle*sin(t*pi/40+i)))
        for s in (-1,1):
            both=tag in ('twin','heart','queen','nine','field','cross','spin','pierce','web','lord','wave','ocean','shear','falling_star','dragon_roar','siren','rift_leap','ghost_walk')
            leading=s==sign
            strength=1 if leading or both else .38
            baseArm=.141+.044*cos(wid+s*3)
            arm=-(baseArm+D*(windR*load+hitR*strike)*strength)
            arm-=entrance*(1.124 if s==1 else .64)
            if tag=='heart':arm=-.26-load*1.71-strike*1.17
            spread=.101+.031*sin(t*pi/40+s+wid)+load*.42+strike*(.1+.34*abs(lean)/34)+entrance*.59
            if key=='deep_sea_whale':spread+=.107
            joint('arm'+str(s),arm+.27*drop,-.38*twist+s*.19*load,s*spread)
            joint('hand'+str(s),-.157-.214*load+.224*strike,s*(-.142-.142*entrance),s*.102*strike)
            roll=(.07+.027*wid+wr*D*(pull-.76*hit))*s
            px=.27+strength*(.55*strike+.73*load)
            if key in ('tang_hao','tang_san')and s==1:px+=.23;roll*=.65
            if key=='deep_sea_whale' and not creature:
                roll=s*(-.32-.28*load-.29*strike)
                # The wrist carries the head beyond the elbow throughout an overhead attack.
                px=.65+strength*(load*1.55+strike*1.29)+entrance*.86
                if tag=='twin':px=.67+load*2.48+strike*1.53
                if tag=='heart':roll=s*(-.32-.94*load-.25*strike)
            joint('weapon'+str(s),px,-.23*twist,roll)
            gait=(.22*load-.363*strike)*(1 if s>0 else -.91)
            joint('leg'+str(s),gait-.61*drop,0,s*(.068+.11*load+.16*strike))
            joint('knee'+str(s),.12*load+.247*strike+drop*.984,0,0)
            joint('fin'+str(s),.21*load+breath*3,.31*s*strike-.15*s*load,s*(.21*sin(pi*t/40)+.348*entrance))
            for i in range(4):
                joint('leg'+str(s)+'_'+str(i),.19*sin(t*.157+i)*.43,s*(-.23*load-1.19*strike-.04*sin(t*.157+i)),
                        s*(.091*cos(t*.157+i)+.253*load-.109*strike))
        for i in range(9):
            q=i*.724
            joint('tail'+str(i),.12*sin(t*.157+q)+.13*load,(.13+.17*entrance)*cos(.157*t+q)+.52*hit,
                  .071*sin(t*.157-q)+(.085*strike-.055*load)*(i-4))
    if key.startswith('trial_'):
        joint('seal',.12*pull,0,.55*twist+.315*sin(2*pi*u)+.42*strike)
        for side in (-1,1):
            joint('ribbon'+str(side),-.19*pull+.46*strike,.51*twist,
                  side*(.125*sin(t*pi/20)+.75*load-.4*strike))
        if key=='trial_14':
            for side in (-1,1):
                joint('arm'+str(side),-.31-1.29*strike-.842*load,-.3*twist,side*(.18+.25*strike+.61*load))
                joint('weapon'+str(side),.72*strike,.36*side*strike,side*(-.52*strike-.8*load))
        if key=='trial_16' and index==0:
            joint('arm1',-.42-1.45*load-1.07*strike,-.55*twist,.21+.97*load)
            joint('weapon1',.57+2.42*strike+1.58*load,0,-.21)
    if r.key=='deep_sea_whale_2':
        from sovereign_pose import pose_king
        pose_king(r,t,index,out,duration)
    return out
def bake(r):
    # atelier.py and trials.py both call bake after the base mesh. Encode the
    # additional bones here too, so a regeneration always yields matching pairs.
    enrich(r)
    r.encode()
    entries=list(range(-8,len(POSES[basekey(r)])))
    probes=stage.sole_probes(r)
    clips={}
    for i in [-4,-5,-8,-6]+[k for k in entries if k not in (-4,-5,-8,-6)]:
        timing=timings(r,i)
        tag=POSES[basekey(r)][i][0] if i>=0 else 'field' if i==-2 else 'basic'
        samples=[]
        for t in range(timing[-1]+1):
            if i in (-6,-8,-5):
                clock=t+(20 if i!=-5 else 0)
                frame=pose(r,-4,clock)
                stage.stance(frame,r.key,clock)
            else:frame=pose(r,i,t)
            samples.append(stage.compose(r,i,t,frame,timing,tag))
        clips[i]=stage.prepare(r,i,samples,timing,None if i==-4 else clips[-4][0],probes)
        if i==-8:clips[i][0]=clips[-5][20]
        if i==-6:
            assert clips[i][1:13]==clips[-8][1:13]
            clips[i][0]=clips[-5][20]
    b=bytearray(struct.pack('>IHH',0x444C4131,len(r.parts),len(entries)))
    for i in entries:
        b.extend(struct.pack('>bH',i,len(clips[i])))
        for t,frame in enumerate(clips[i]):
            for bone in r.parts:
                v=[round(q*3072) for q in frame[bone.name]]
                assert min(v)>=-32768 and max(v)<=32767,(r.key,i,t,bone.name,v)
                b.extend(struct.pack('>6h',*v))
    (OUT/(r.key+'.dla')).write_bytes(b)
    return len(b)
