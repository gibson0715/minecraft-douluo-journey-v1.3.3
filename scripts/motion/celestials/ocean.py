"""Coherent free surfaces, filmed from all sides. No sprite billboards or entities."""
from forge import *
DEEP=0x04478B
CYAN=0x21B8F5
PEARL=0xC3FAFF
REFLECT=0x64D3FF
FOAM=0xD0FEFF
def stream(f,path,w,alpha=0,twist=1.,count=48):
    f.tube(path,w,hue(REFLECT,FOAM),GLASS if alpha else WATER,
           lambda t:.393*spline(w,t),axis=Y,n=10,m=count,twist=twist,lobes=3)
def globe(f):
    def surface(t,v):
        a=tau*v;y=pi*(t-.5);k=cos(y)
        d=1+.038*k*sin(3*a+1.3*y)+.019*k*sin(7*a-5*y)+.029*cos(y*4.12)
        return radial(a,sin(y)*d,k*d)
    f.bind(30,.77)
    f.grid(42,80,lambda t,v:blend(CYAN,PEARL,.31+.318*cos(t*11)),WATER,surface)

def undertow(f):
    # A curled sheet wrapping around the globe. Two exits leave an open sky above.
    guide=[]
    for i in range(27):
        t=i/26
        a=-.63+3.87*t
        d=.514+.32*sin(pi*t)+.661*t*t
        guide.append((d*cos(a),.48-.733*sin(pi*t)+1.657*t*t*t,d*sin(a)))
    f.bind(30,[.37,.64,1.,1.])
    stream(f,guide,[.016,.083,.159,.142,.093,.047,.002],1,1.91,62)
    for d in SIDES:
        path=[add(pt,(d*.138*cos(.411*i),.055*d+.071*sin(i*.56),d*.097*sin(i*.52)))
              for i,pt in enumerate(guide)]
        stream(f,path,[.004,.049,.084,.012,.001],0,d*1.81,52)
        f.leaf(path,(1,.49*d,.3),[.012,.146,.203,.098,.003],hue(0x1888CF,0xCAFAFF),GLASS,None,
               2.71*d,52,9,wave=.172)
    f.bind()
def mirror(f):
    def sheet(t,s):
        a=s*tau
        r=t*(.964+.02*cos(7*a)+.014*sin(11*a))
        h=.013+.013*sin(t*16+.48*cos(3*a))
        return radial(a,h,r)
    f.bind(31,0.)
    f.grid(29,81,0x6AE7FF,JADE,sheet)
    f.bind()
def spire(f):
    # A twisting central mass is bounded by a few large, continuous veils.
    # The upper horn narrows separately from the lower water pressure node.
    guide=[]
    for j in range(41):
        v=j/40
        x=.092*cos(8*v)*v-.061*sin(14*v)+.052*v
        z=.061*sin(9.7*v)-.059*v*v
        guide.append((x,5.69*v,z))
    f.bind(31,[.17,.58,.88,.92,1.])
    f.tube(guide,[.04,.158,.267,.373,.427,.352,.417,.406,.324,.327,.163,.002],
           hue(0x269BFF,0x9EFFFF),WATER,[.03,.198,.26,.376,.441,.327,.419,.451,.364,.269,.133,.01],
           n=37,m=74,twist=4.76,lobes=7)
    for i in range(7):
        a=tau*i/7
        path=[]
        for j,pt in enumerate(guide):
            t=j/40;b=a+5.74*t+.218*sin(16*t+2*a)
            r=(.19+.273*sin(pi*t)**.41)*(.952+.081*cos(19.*t+a*3.))
            path.append(add(pt,radial(b,t*.109*cos(a*13),r)))
        stream(f,path,[.004,.081,.116,.144,.083,.049,.003],1,1.18+.577*i,47)
        if i%2==0:
            vanes=[add(pt,(.014*sin(k),.282*k/40,0))for k,pt in enumerate(path)]
            f.leaf(vanes,(cos(a),.14,sin(a)),[.024,.18,.21,.161,.253,.114,.002],
                   hue(DEEP,PEARL),GLASS,None,3.239,43,9,wave=.234)
    f.bind()
def coronet(f):
    def edge(a):
        h=.71+.283*max(0.,cos(11*a+.83*sin(7*a)))**1.4+.143*sin(5*a)+.046*sin(19*a)
        return h
    def bowl(t,v):
        a=v*tau
        d=.167+.542*t**.46+.17*t**3+.064*sin(7*a)*t+.046*cos(16*a)*t
        y=.043+t*t*edge(a)+.031*sin(a*3.)
        return radial(a,y,d)
    f.bind(31,[0,.117,.413,.677])
    f.grid(28,128,lambda t,v:blend(DEEP,PEARL,t**1.37),ICE,bowl)
    lip=[bowl(1,i/137)for i in range(138)]
    f.tube(lip,lambda t:.028+.017*sin(t*117),FOAM,GLASS,n=7,m=143,axis=Y)
    for i in range(12):
        a=i*tau/12
        guide=[bowl(.055,a/tau),bowl(.67,a/tau),bowl(1,a/tau),radial(a+.04,edge(a)*1.14,1.05),
               radial(a+.138,.82+.157*sin(24.*a),1.36)]
        stream(f,guide,[.006,.071,.056,.037,.002],1,.34*i,16)
    f.bind()

def breaker(f):
    def crest(t,u):
        x=3.604*(u-.5)
        z,y=spline([(-.71,.01),(-.49,.12),(-.34,.56),(-.323,1.033),(.021,1.63),(.691,1.85),
               (1.179,1.67),(1.256,1.341),(1.184,1.261)],t)
        s=(.864+.163*cos(4*x)+.081*sin(7*x))
        return (x*(.86+.17*t),y*s*(.26+.741*sin(pi*u)**.558),
                z+.11*sin(x*5.+t*3.41)+.12*cos(10*x)*t+.24*x*x)
    f.bind(31,[0.,.43,.83,.92])
    f.grid(45,93,hue(DEEP,PEARL),ICE,crest,False)
    for j in range(11):
        a=j/10
        guide=[crest(t/15,a)for t in range(16)]
        stream(f,guide,[.002,.037,.023,.062,.107,.019],1,-.73,35)
    for j in range(4):
        guide=[add(crest(.897+.067*cos(i*.418),i/46),(0,.051*j,-.13*j)) for i in range(47)]
        stream(f,guide,[.02,.09,.116,.093,.011],1,2.041,65)
    f.bind()
def vortex(f):
    def whirl(t,s):
        a=s*tau
        d=.09+t**.51+.14*t+.05*sin(11*a)*t*t
        y=.093+t**2.231*1.681+.19*sin(4*a-6.7*t)*t+.064*sin(13*a)*t
        return radial(a,y,d)
    f.bind(31,[.0,.495,.89,.61])
    f.grid(29,64,hue(DEEP,CYAN),ICE,whirl)
    for j in range(7):
        pts=[]
        for i in range(25):
            t=i/24.
            pts.append(whirl(t,t*1.24+j/7))
        stream(f,pts,[.002,.087,.124,.011],1,1.136,43)
    f.bind()
def dart(f):
    f.bind(30,[.96,.42,.13,0.])
    guide=[(.113,.033,-1.516),(-.09,-.053,-1.057),(.072,.013,-.21),(.012,-.012,.691),(0.,0.,1.451)]
    f.tube(guide,[.014,.119,.29,.203,.001],hue(CYAN,PEARL),WATER,n=24,m=47,twist=2.9,lobes=5)
    for i in range(6):
        a=i*tau/6
        path=[add(p,(r*cos(a+.71*j),r*sin(a+.71*j),0))for j,(r,p) in enumerate(zip([.084,.271,.242,.18,.0],guide))]
        stream(f,path,[.002,.099,.079,.033,.001],1,1.67,26)
    f.bind()
KITS={18:{0:globe,1:undertow,2:mirror,3:spire,4:coronet,5:breaker,6:vortex,7:dart}}
