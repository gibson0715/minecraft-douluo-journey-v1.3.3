"""Moving flame crests, whisker electricity, spectral legs and elemental wakes."""
from forge import *
SPLIT,INFERNO,TRAIL,LACE=28,29,30,31
def fibril(f,pts,width,color,style=TRAIL,twist=.123,res=15,depth=.38):
    profile=lambda v:max(.001,(sin(pi*v)**.66*(1.-.53*v)+.115*(1-v))*width)
    f.tube(pts,profile,color,style,lambda v:profile(v)*depth,axis=Y,n=7,m=res,twist=twist)
def aurora(f,guide,width,tint,tail,mat=TRAIL,twist=.34):
    fibril(f,guide,width,hue(tint,tail),mat,twist,20,.536)
    for d in SIDES:
        path=[(x+d*width*.43*sin(2.34*i),y+d*width*.66*sin(1.72*i),z+d*width*.56*cos(i*2.71))
              for i,(x,y,z) in enumerate(guide)]
        f.stroke(path,lambda t:max(.001,width*(.082+.03*d)*sin(pi*t)**.61),tail,mat,16)
def train(f):
    # The five plumes share the keel. A thin tubular shaft and individually
    # swept coverts read as feathers even with the emissive pass switched off.
    for i in range(-2,3):
        k=abs(i)
        phase=i*.51
        f.bind(22,[.21,.48,.81,1.,.96])
        guide=[]
        for j in range(13):
            t=j/12;v=t*t*(3-2*t)
            x=-.186-.13*sin(3.94*t)+i*(.034+.831*v)+.181*sin(t*6.64+.31*i)*t
            y=-.184-t*(.27+.13*k)+t*(.27+.39*k)*cos(5.62*t+phase*.56)+.26*t*sin(6.*t-phase)
            z=-.818-t*(3.66-.514*k)-.14*sin(t*pi)
            guide.append((x,y,z))
        twist=(-1 if i<0 else 1)*(.56+.26*k)
        axis=unit((1,.33*i,.16*i))
        f.leaf(guide,axis,[.013,.079,.145,.123,.08,.151,.195,.078,.001],
               hue(0x930A25,0xFF7812),PLUME,None,twist,39,10,wave=.18)
        f.stroke(guide,[.014,.027,.017,.012,.001],hue(0xFF6E15,0xFFFCA7),EYE,42)
        for side in SIDES:
            for j in range(7):
                t=.09+.103*j+.016*sin(j*14.7+i)
                p=spline(guide,t)
                mid=spline(guide,t+.08);end=spline(guide,t+.209)
                d=mul(axis,side*(.112+.081*sin(pi*t))*(.53+t))
                mid=add(mid,mul(d,.69))
                head=add(end,mul(d,.51))
                f.leaf([p,mid,head],axis,.069,hue(0xCC1423,0xFFD949),PLUME,None,twist*.58,8,3,tip=.018,wave=.22)
            f.bind(22,[.32,.7,1.,1.])
            plume=[add(q,(side*(.082+.081*sin(j*1.11))*(j/12.),.103*sin(.73*j+phase+side),-.051*j))
                   for j,q in enumerate(guide)]
            f.leaf(plume,axis,[.008,.188,.146,.228,.163,.110,.001],
                   hue(0xD9240C,0xFFFF89),INFERNO,None,twist+.72*side,39,7,wave=.274)
        f.bind(22,1)
    f.bind()

def firebird(f):
    train(f)
    # Fire rolls from the elbow into the tips rather than following a fixed circle.
    for d in SIDES:
        bounds=([(.64,.382,-.237),(.91,.57,-.6),(1.09,.783,-.73),(1.34,.855,-.87),
                 (1.59,.868,-1.05),(1.74,.751,-1.143)]
                if d<0 else [(.66,.31,.052),(.87,.352,-.096),(1.12,.48,-.26),
                 (1.35,.615,-.312),(1.58,.697,-.38),(1.86,.815,-.49),(2.11,.88,-.563),(2.26,.849,-.606)])
        for i in range(13):
            k=i/12
            x,h,g=spline(bounds,k)
            f.bind(21,.93+.07*k)
            guide=[(d*x,h-.106,g+.014),(d*(x+.09),h+.064,g-.197),
                   (d*(x+.24+.16*k),h+.139+.064*sin(9*k),g-.40),
                   (d*(x+.33+.31*k),h+.145+.193*sin(k*3.11),g-.631),
                   (d*(x+.58+.298*k),h+.305+.193*sin(5*k),g-.784-.156*cos(k*4.1))]
            f.leaf(guide,(.74,.53*d,.28),[.079,.118,.091,.065,.003],
                   hue(0xE53B0E,0xFFA514),INFERNO,None,.62*d,18,5,wave=.18)
            if i%2==0:
                f.leaf(guide[:4],(.55,.64*d,.19),[.03,.097,.118,.005],
                       hue(0xAB0D18,0xFFD452),PLUME,None,.23*d,13,4,wave=.143)
        f.bind(23)
        for i in range(3):
            guide=[(.037*d,.723,.782),(.058*d,.932,.742),((.082+.055*i)*d,1.214,.519),
                   ((.117+.091*i)*d,1.366-.035*i,.215),((.186+.083*i)*d,1.531-.013*i,-.199-.131*i)]
            f.leaf(guide,(.26,1.,.13),[.034,.058,.048,.024,.001],
                   hue(0xCF1023,0xFFDF35),PLUME,None,.328*d,25,5)
    f.bind()
def fork(f,start,end,width,seq,branches=1):
    path=[start]
    delta=sub(end,start)
    u=unit(cross(unit(delta),(.4,.75,-.2)))
    v=unit(cross(unit(delta),u))
    size=math.sqrt(dot(delta,delta))
    for j in range(1,12):
        a=j/12
        offset=add(mul(u,.044*sin(j*4.721+seq)+.052*sin(9*a+seq)),
                   mul(v,.048*cos(j*5.21+seq*1.75)))
        path.append(add(mix(start,end,a),mul(offset,size*(.326+.63*sin(pi*a)))))
    path.append(end)
    f.tube(path,[width*.29,width,width*.66,width*.49,.002],hue(0x4191FF,0xDDF9FF),SPLIT,n=5,m=12)
    if branches>0:
        ix=5+round(2*sin(seq))
        side=1 if cos(seq)>0 else -1
        fork(f,path[ix],add(path[ix+4],mul(u,side*size*.19)),width*.51,seq+43,branches-1)
def lightning(f):
    # Lightning is branched, irregular and local to the spine, never a glowing cage.
    f.bind(20,[.1,.05,.01,0.])
    for i in range(3):
        s=i*2.0944+.18
        path=[]
        for j in range(11):
            t=j/10;a=s+4.77*t
            z=-2.69+3.65*t
            h=.415*math.sin(3.21*z+2.61)
            path.append((.64*cos(a)+.29*sin(z*1.98),.087+h+.79*sin(a),z))
        for k in range(2,10,3):fork(f,path[k-2],path[k+1],.018+i*.003,12*i+k)
        fibril(f,path,.096,hue(0x1A23CD,0x18C8FF),TRAIL,.33,29)
    for d in SIDES:
        f.bind(20)
        for i in range(3):
            x=.325+.168*i
            fork(f,(x*d,.987,1.064),((x+.41)*d,1.476+.411*i,.24-i*.21),.027,i*15+d)
        # Discharges arc out of the antler tips and return to the mantle.
        f.bind(20,[1.,.86,.42,.11])
        for j in range(2):
            x=.39+.122*j
            fork(f,(x*d,1.697,.81),((1.01+.27*j)*d,1.2,-.51),.014+j*.008,2*j+d*1.43,2)
    f.bind()
def tiger(f):
    for d in SIDES:
        for i in range(4):
            f.bind(24,[.0,.01,.23,.58])
            x=.29+i*.105
            guide=[(d*.32,.401-i*.10,.912),(d*x,.512-i*.128,.52),
                   (d*x*1.31,.65+.08*cos(i*1.64),-.283),(d*x*1.64,.57+i*.21,-1.055)]
            fibril(f,guide,.035+.013*i,hue(0xEDD99C,0xCBA143),TRAIL,-.66*d,19)
        f.bind(24,.0)
        for i in range(3):
            guide=[(.13*d,.59,1.26-.134*i),(.398*d,.71,1.113-i*.146),(.582*d,.75,.843-i*.133)]
            fibril(f,guide,.013,0xFFDF87,LACE,-.5,12)
    f.bind()
def cat(f):
    f.bind(25,[.12,.62,.96,1.])
    f.tube([(-.09,.43,-.85),(-.18,.64,-1.39),(-.42,1.114,-1.543),(-.861,1.318,-1.334),
            (-1.103,.962,-1.123)], [.084,.134,.095,.062,.009],hue(0x210C52,0xB658FF),GHOST,m=26,n=10)
    for s in SIDES:
        f.bind(24,[.05,.178,.673,.58])
        for i in range(3):
            guide=[(.24*s,.44,.673),(.44*s,.525+.121*i,.289),(.66*s,.41+.23*i,-.726),
                   (s*(.73+.19*i),.52+.211*i,-1.852)]
            fibril(f,guide,.129-.013*i,hue(0xB983FF,0x3410BC),TRAIL,.86*s,12)
    f.bind()
def asp(f):
    # A cobra hood grows out of the shoulder. The curved membranes and raised ribs
    # join at both ends, leaving the jaw unoccluded.
    for d in SIDES:
        f.bind(26,lambda t:1.-.83*t*t)
        def fan(t,u):
            v=.205*(1-t)+.743*max(0,sin(t*pi))**.86*(1.-.41*t)
            return (.103+d*(.095+v*u),1.62-t*1.23-.12*u+.19*sin(6*t)*u,
                    -.29-.445*sin(pi*t)+.379*u*u+.066*cos(8*t)*u)
        def glint(t,u):
            base=blend(0x041929,0x05814C,.24+.629*u)
            eyes=((t-.321)/.087)**2+((u-.62)/.206)**2
            if .16<eyes<.84:return 0xD9BC3C
            if eyes<.96:return 0x071620
            return blend(base,0xA5E938,.713*u**7)
        f.grid(34,21,glint,SCALE,fan,False)
        f.stroke([fan(i/29,1.) for i in range(30)],[.021,.037,.014,.001],0x8DCC42,JADE,m=26)
        for i in range(10):
            b=i/12+.047
            path=[add(fan(b+.12*u*u,u),(0,0,.013))for u in (0,.24,.54,.77,1.)]
            f.bind(26,1.-.83*b*b)
            f.stroke(path,[.032,.029,.013,.001],hue(0x48C286,0x0FA04E),SCALE,m=13)
        f.bind(26,1)
        path=[(.08,1.637,-.115),(.108+d*.214,1.79,-.334),(.113+d*.35,1.883,-.514),
              (.132+d*.376,2.13,-.861)]
        f.tube(path,[.076,.069,.041,.003],hue(0x085938,0xA1E52D),JADE,n=12,m=15,lobes=4)
        f.bind(26,lambda t:.67-.47*t)
        fibril(f,[fan(i/23,1.06+.21*sin(11*i/23)) for i in range(24)],.078,
               hue(0x5FCC24,0x139B68),TRAIL,d*.617,28)
    f.bind()
    for i in range(2):
        a=pi*i
        g=[radial(a+2.96*t,-.61+.37*t+.374*sin(t*3.),.944+.28*t+.128*sin(t*7.+a))for t in (0,.25,.50,.75,1.)]
        fibril(f,g,.117,hue(0x09874C,0x7DB634),TRAIL,-.42,21)
def spider(f):
    for d in SIDES:
        f.bind(27,.118)
        for i in range(4):
            k=i/3.
            base=(.462*d,.38,.82-1.6*k)
            elbow=(d*(1.11+.49*sin(pi*k)),1.19-.317*k,.9-1.617*k)
            point=(d*(1.684+.519*sin(pi*k)),-.191,1.741-2.899*k)
            f.tube([base,elbow,point],[.151,.088,.003],hue(0x490F48,0xE0228C),HIDE,
                   [.132,.071,.002],n=6,m=9,flat=True)
            f.stroke([base,add(elbow,(0,.09,0)),point],[.022,.042,.002],0xEC57C2,EDGE)
            if i:
                a=add(elbow,(0,-.26,0))
                for t in (.24,.48,.74):
                    guide=[mix(a,point,t),add(mix(a,point,t),(-.045*d,-.126,.298)),
                           add(mix(a,point,t),(.11*d,-.013,.766))]
                    f.stroke(guide,[.006,.011,.003],0xF58FFF,LACE,7)
    f.bind()
def rabbit(f):
    for d in SIDES:
        f.bind(28,0)
        for i in range(2):
            k=.154*i
            a=(d*.152,.237,.373)
            path=[a,(d*.44,.182,-.18),(d*(.87+k),.416,-.717),
                  (d*(1.21+.112*i),.512+k,-.815),(d*(1.45+.23*i),.266+k,-1.249)]
            f.leaf(path,Y,.099-.031*i,hue(0xF95599,0xFFAAD3),SILK,0xFFD2AD,.66*d,17,6)
            fibril(f,path,.043,0xF276A9,TRAIL,.62*d)
        f.bind(28,.15)
        root=(.28*d,.215,.19)
        f.band(root,(d*.67,.24,.45),.116,.024,0xDA9139,BRASS,n=23,k=7)
        f.gem(root,.072,0xDF426F,JADE,n=13,m=8)
        path=[root,(.389*d,.025,.29),(.415*d,-.183,.12),(.402*d,-.25,.026)]
        for i in range(2):
            f.stroke([add(p,(d*.018*cos(i*pi+j*1.9),.012,.013*i)) for j,p in enumerate(path)],
                     .014,0xFFCB60,BRASS,m=15)
        f.gem(path[-1],.049,0xE57993,GLASS)
    f.bind()
def emperor(f):
    for d in SIDES:
        f.bind(29,0)
        for i in range(5):
            p=(d*.37,0,.71-.234*i)
            q=add(p,(d*.633,.444-.049*i,.508-.127*i))
            end=add(q,(d*.713,.781-.09*i,.53-.37*i))
            f.tube([p,q,end],[.164,.142,.001],hue(0x08446F,0x9DFFFF),ICE,[.108,.141,.001],n=5,m=6,flat=True)
    f.bind()
EXTRAS={2:lightning,3:firebird,4:tiger,8:asp,9:cat,11:spider,16:rabbit,17:emperor}
