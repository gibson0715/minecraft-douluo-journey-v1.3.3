"""Paint the 16 × 10 technique atlas and 64 clockwise cooldown masks.

Run with Python 3 and Pillow. Each row is a weapon in combat.json order.
All silhouettes are paths, with no external images or fonts.
"""
from pathlib import Path
from math import cos, sin, pi, hypot, atan2, radians
import json
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'mod/src/client/resources/assets/douluoui/textures/gui/techniques'
WEAPONS = json.loads((ROOT/'mod/src/main/resources/data/douluoui/combat.json').read_text('utf8'))['weapons']
ROWS = [
    'hammer shield cyclone rupture quake cross warlord comet sky crown',
    'claw bolt fury shield dragon beam wing storm rupture thunder',
    'beam plume flame ring meteor arrow wing phoenix sun rebirth',
    'beam shield fang meteor fury claw tiger ring roar crown',
    'sabre slash sigil blades quake rain sword mountain cross domain',
    'sabre wing sun shield sword roar angel ring blades judgement',
    'vine cage spear web spikes mirror orchid dragon shield tree',
    'fang mist eye ring shield maze snake hourglass beam poison',
    'arrow claw slash trace twins chain cat wings storm tiger',
    'needle shield seal bloom shards stream sun petals hourglass judgement',
    'web needle ring shield mist fang spider twins heart scythe',
    'claw trace skull mist hand gate ghost twins firepit crown',
    'fist wings shield seal sword shards tower sun mirror domain',
    'petals heart sun veil shield moon bloom rebirth ring tree',
    'meat leaf flame feast mushroom wings chef fly gem crown',
    'bow heart fist cyclone trace shield rabbit meteor moon web',
]
TONES = [
    ('ff982f','c53435'), ('50b9ff','6338e6'), ('ff672c','c91460'), ('8fe9ff','f6b34a'),
    ('74dcff','4259cd'), ('ffda62','fd6332'), ('3beda9','2988ed'), ('9cf63a','0c9f8b'),
    ('be76ff','7740e9'), ('ffbf32','ff6343'), ('db66ff','db184c'), ('809dff','802ecf'),
    ('51eeff','707afa'), ('ff8aad','dd3077'), ('ff9653','c92043'), ('ff99d7','a953ea'),
]
S = 3
N = 64*S

def mix(a,b,u):
    return tuple(round(x+(y-x)*u) for x,y in zip(a,b))

def polar(x,y,r,angle):
    a=radians(angle)
    return x+r*cos(a),y+r*sin(a)

class Painter:
    def __init__(self,seed,tone,echo,slot):
        rng=random.Random(seed)
        self.tone=tone
        self.lit=mix(tone,(255,255,252),.73)
        self.ink=mix(tone,(7,11,27),.91)
        self.edge=mix(tone,(3,4,18),.68)
        self.pearl=(255,255,237)
        self.echo=echo
        self.base=Image.new('RGB',(64,64))
        for y in range(64):
            for x in range(64):
                glow=max(0,1-hypot(x-32,y-30)/45)
                a=mix((4,8,22),echo,(.08+.42*glow)*(1-y/83))
                self.base.putpixel((x,y),mix(a,tone,glow**2*.58))
        self.base=self.base.resize((N,N),Image.Resampling.BILINEAR)
        self.pen=ImageDraw.Draw(self.base)
        for i in range(14):
            a=rng.randrange(360)
            self.poly(mix(self.ink,echo,rng.uniform(.15,.41)),polar(32,32,rng.randrange(24,44),a-7),
                      polar(32,32,49,a+1),polar(32,32,rng.randrange(10,25),a+7))
        for a in (25,203):
            self.arc(32,32,27,a+slot*17,a+slot*17+117,mix(echo,self.ink,.32),1.1)
        for i in range(23):
            x,y=polar(32,32,rng.randrange(14,39),rng.randrange(360))
            self.star(x,y,rng.choice([.6,.9,1.5,2.4]),rng.choice([tone,self.lit,echo]))
        if slot==10:
            self.arc(32,32,28,0,360,(234,170,60),1.5)
            for a in range(0,360,45):self.star(*polar(32,32,27,a),3,(255,246,171))
        self.layer=Image.new('RGBA',(N,N))
        self.pen=ImageDraw.Draw(self.layer)

    def pts(self,points):
        return [(round(x*S),round(y*S)) for x,y in points]

    def poly(self,c,*points):
        self.pen.polygon(self.pts(points),fill=c)

    def line(self,c,weight,*points):
        self.pen.line(self.pts(points),fill=c,width=max(1,round(weight*S)),joint='curve')

    def arc(self,x,y,r,a,b,c,weight):
        self.pen.arc(self.pts([(x-r,y-r),(x+r,y+r)]),a,b,fill=c,width=max(1,round(weight*S)))

    def star(self,x,y,r,c,n=4):
        self.poly(c,*(polar(x,y,r if i%2==0 else .31*r,i*180/n) for i in range(n*2)))

    def shard(self,p,q,w,hue=None):
        x,y=p
        dx,dy=q[0]-x,q[1]-y
        f=w/max(.01,hypot(dx,dy))
        mid=(x+dx*.33,y+dy*.33)
        l=(mid[0]-dy*f,mid[1]+dx*f)
        r=(mid[0]+dy*f,mid[1]-dx*f)
        self.poly(hue or self.tone,p,l,q,r)
        self.poly(self.lit,p,r,q)
        self.poly(self.edge,p,l,mid)
        self.line(self.pearl,1,p,r,q)

    def burst(self,x,y,n,r,w,angle=0):
        for a in range(n):
            t=a*360/n+angle
            self.shard(polar(x,y,4,t),polar(x,y,r,t),w)

    def spin(self,x,y,r,angle,span=130,weight=6):
        a=[angle+span*i/18 for i in range(19)]
        points=[polar(x,y,r,t) for t in a]
        inner=[polar(x,y,r-weight*(1-i/18),t) for i,t in enumerate(a)]
        self.poly(self.tone,*points,*reversed(inner))
        self.line(self.lit,1.7,*points)
        self.star(*points[1],3.8,self.pearl)

    def sword(self,x,y,angle,length=45):
        def p(u,v):
            a=radians(angle)
            return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
        self.line(self.tone,4,p(-12,0),p(1,0))
        self.line(self.lit,2,p(-12,-1),p(1,-1))
        self.shard(p(0,0),p(length-11,0),4.8)
        self.line(self.echo,4,p(3,-10),p(-1,0),p(3,10))
        self.line(self.pearl,1.6,p(4,-10),p(0,0),p(4,10))
        self.star(x,y,4,self.lit)

    def face(self,kind):
        for side in (-1,1):
            def p(x,y):return 32+side*x,y
            if kind=='rabbit':
                self.shard(p(7,32),p(16,3),5.4)
                self.shard(p(7,27),p(14,8),2,self.echo)
            elif kind in ('dragon','fury','warlord','ghost'):
                self.poly(self.tone,p(5,26),p(18,14),p(23,4),p(22,20),p(12,33))
                self.line(self.lit,2,p(9,24),p(18,14),p(23,4))
            elif kind not in ('skull','roar'):
                self.poly(self.tone,p(6,23),p(22,9),p(20,31))
                self.poly(self.echo,p(11,22),p(19,14),p(17,26))
            self.poly(self.tone,p(0,16 if kind!='rabbit' else 24),p(18,24),p(20,38),p(9,49),p(0,55))
            self.poly(self.edge,p(0,32),p(16,28),p(8,45),p(0,52))
            self.poly(self.lit,p(0,34),p(7,22),p(20,24),p(6,29))
            self.poly(self.ink,p(2,37),p(17,29),p(12,38),p(6,40))
            self.line(self.pearl,2.6,p(5,36),p(12,33))
            if kind in ('dragon','tiger','roar','fury'):
                for i in range(3):
                    self.poly(self.lit,p(13-i*2,38+i*4),p(25-i*3,31+i*5),p(17-i*2,43+i*4))
        self.shard((32,32),(32,13 if kind!='rabbit' else 20),3)
        self.poly(self.ink,(27,42),(37,42),(32,47))
        if kind in ('tiger','roar','skull','dragon'):
            self.poly(self.ink,(24,46),(40,46),(38,55),(26,55))
            for x in (26,38):self.poly(self.pearl,(x-2,46),(x+2,46),(x,54))

    def finish(self):
        alpha=self.layer.getchannel('A')
        aura=Image.new('RGB',(N,N),self.tone)
        glow=Image.composite(aura,Image.new('RGB',(N,N)),alpha.filter(ImageFilter.GaussianBlur(4*S)))
        img=ImageChops.screen(self.base,glow)
        img.paste(self.ink,(0,0,N,N),alpha.filter(ImageFilter.MaxFilter(7)))
        img.paste(self.layer,(0,0),alpha)
        highlights=self.layer.getchannel('G').filter(ImageFilter.GaussianBlur(2*S))
        img=ImageChops.screen(img,Image.composite(aura,Image.new('RGB',(N,N)),highlights).point(lambda x:x*.26))
        return img.resize((64,64),Image.Resampling.LANCZOS)

    def paint(self,k):
        a,b,c,d,e,f=self.tone,self.lit,self.pearl,self.echo,self.edge,self.ink
        P,L,A,S,T,R=self.poly,self.line,self.arc,self.shard,self.star,self.spin
        if k=='hammer':
            L(a,7,(15,54),(39,21))
            L(b,2,(13,54),(38,20))
            P(a,(13,24),(25,5),(57,26),(45,45))
            P(e,(13,24),(22,19),(50,38),(45,45))
            P(b,(25,5),(57,26),(47,26),(20,12))
            for x,y in [(25,5),(51,23)]: L(c,2.5,(x,y),(x-12,y+19))
            T(35,23,8,c)
        elif k=='shield':
            pts=[(32,6),(53,15),(50,38),(32,57),(14,38),(11,15)]
            P(a,*pts)
            P(e,(32,12),(46,19),(44,35),(32,49),(20,35),(18,19))
            L(b,3,*pts,pts[0])
            S((32,43),(32,17),8)
            L(c,2,(17,18),(23,21),(32,15),(42,20))
        elif k in ('cyclone','maze','stream','poison'):
            for i in range(3):
                R(32,32,25,i*120+26,108,9)
                R(32,32,16,i*120-24,125,5)
            if k=='poison': self.face('skull')
            if k=='maze': T(32,32,9,c,5)
            if k=='stream': S((6,52),(58,12),6)
        elif k in ('quake','mountain','spikes','firepit'):
            for i in range(5):
                h=9+abs(2-i)*8
                if k=='spikes':h=16+i%2*8
                S((16+8*i,48),(7+12*i,h),6.5)
            if k=='quake':
                P(f,(31,7),(25,27),(35,28),(30,47),(43,23),(33,20))
                L(c,2,(31,6),(27,26),(39,25),(30,47))
            L(b,2,(5,46),(23,52),(40,52),(57,45))
            if k=='firepit':T(32,40,18,d,7)
        elif k in ('sabre','sword','cross','sky','rain','blades','judgement','spear'):
            if k=='sabre':
                R(29,34,25,154,196,6)
                self.sword(20,44,-44,58)
            if k=='cross':
                self.sword(17,45,-44,55)
                self.sword(47,45,-136,55)
            if k=='blades':
                for ang in range(0,360,60):
                    S(polar(32,32,7,ang),polar(32,32,28,ang),4.5)
                A(32,32,21,0,360,b,2)
            if k=='spear':
                L(c,4,(9,55),(37,27))
                S((24,40),(57,7),9)
                S((28,37),(51,31),4)
            if k=='sky':
                S((32,56),(32,3),8)
                for x in (8,55):S((32,51),(x,21),5)
            if k=='rain':
                for i in range(3): self.sword(19+i*16,18+6*(i%2),105,44)
            if k in ('sword','judgement'):
                A(32,31,20,0,360,a,2)
                self.sword(32,45,-90,52)
                if k=='judgement':
                    for x in (5,59):S((32,40),(x,22),6)
        elif k in ('claw','slash','trace','needle'):
            if k=='slash':
                R(8,9,46,6,100,13)
                L(b,2,(13,43),(33,32),(44,15))
            else:
                for i in range(3):
                    if k=='trace':R(13+i*9,10+i*7,32,22,92,9)
                    elif k=='claw':
                        P(a,(6+i*10,55),(12+i*10,32),(34+i*11,7),(19+i*10,36))
                        L(c,2,(6+i*10,55),(14+i*10,33),(34+i*11,7))
                    else:S((12,51),(24+i*17,7+i*10),4.5)
        elif k in ('warlord','dragon','fury','tiger','roar','skull','cat','ghost','rabbit'):
            self.face(k)
            if k in ('roar','ghost'):
                A(32,32,27,15,161,b,2)
                A(32,32,27,195,342,a,3)
            if k=='fury':T(32,23,10,c,5)
        elif k in ('bolt','thunder','storm'):
            for offset in ([-14,14] if k!='bolt' else []):
                S((32+offset,12),(24+offset,49),5,d)
            P(a,(36,5),(53,5),(34,26),(50,26),(15,59),(28,36),(13,36))
            P(b,(36,5),(45,5),(23,32),(13,36))
            L(c,2,(49,5),(30,29),(44,29),(15,59))
            if k=='thunder':A(32,32,25,145,255,b,3)

        elif k in ('flame','rebirth','phoenix','wing','wings','angel','plume','veil','fly'):
            if k=='plume':
                L(c,2,(6,58),(53,11))
                for i in range(5):
                    S((16+6*i,48-6*i),(17+i*9,18-i*3),4)
                    S((16+6*i,48-6*i),(43+i*4,49-i*8),4)
            elif k=='flame':
                P(a,(31,58),(16,52),(9,34),(21,42),(19,25),(36,5),(37,21),(44,31),(53,20),(53,40),(46,53))
                P(b,(31,56),(21,44),(31,31),(34,17),(45,40),(40,51))
                S((31,57),(35,33),6)
            else:
                for sign in (-1,1):
                    for j in range(4 if k!='fly' else 2):
                        height=13+j*10
                        if k in ('angel','rebirth'):height-=6
                        if k=='veil':height=52-j*12
                        S((32+sign*5,34+j*4),(32+sign*(27-j*4),height),5.2)
                if k=='wings':T(32,26,13,c)
                elif k=='fly':S((32,50),(32,16),9)
                elif k in ('rebirth','phoenix'):
                    S((32,57),(32,13),8)
                    P(c,(30,22),(36,11),(44,20),(34,18))
                else:
                    S((32,54),(32,18),6)
                    A(32,16,8,0,360,b,2)
                if k=='angel':T(32,15,8,c,6)
        elif k in ('beam','arrow','comet','meteor','shards','rupture'):
            if k in ('beam','arrow'):
                S((10,52),(58,6),8)
                if k=='arrow':
                    L(b,5,(28,13),(53,10),(48,35))
                    L(c,2,(7,42),(23,26))
                else:
                    T(18,45,16,c,6)
                    L(a,3,(22,55),(56,21))
            elif k in ('comet','meteor'):
                for x,y,h in ([(21,42,12)] if k=='comet' else [(14,37,7),(29,46,9),(45,49,6)]):
                    S((x-4,y+4),(x+18,y-36),h)
                    A(x,y,h,0,360,b,h)
                    T(x,y,h,c,5)
            else:
                for j in range(8):
                    v=j*45+30
                    S(polar(32,32,7,v),polar(32,32,27 if j%2 else 19,v),4)
                if k=='rupture':
                    T(32,32,14,c,6)
                    A(32,32,20,0,360,a,2)
        elif k in ('bloom','petals','orchid','sun','ring','seal','sigil','domain','mirror'):
            if k in ('ring','seal','domain','mirror','sigil'):
                A(32,32,23,0,360,a,4)
                A(32,32,18,0,360,b,1.5)
                if k in ('seal','sigil','domain'):
                    self.burst(32,32,6 if k=='seal' else 4,20,4.4,45 if k=='sigil' else 0)
                else:T(32,32,13,b)
                if k=='domain':
                    for i in range(4):self.sword(*polar(32,32,18,90*i),90*i,21)
                if k=='mirror':
                    L(c,4,(13,50),(49,14))
                    L(b,2,(30,45),(46,29))
                if k=='ring':T(14,22,10,c)
            else:
                count=12 if k=='sun' else 8 if k=='bloom' else 5
                self.burst(32,32,count,26,3 if k=='sun' else 6 if k=='bloom' else 9,-90)
                A(32,32,9,0,360,d,9)
                T(32,32,10,c,6)
                if k=='petals':R(32,32,26,30,210,4)
                if k=='orchid':S((32,54),(32,9),4)
        elif k in ('web','spider','cage'):
            if k=='web':
                for i in range(8):
                    L(b,2,(32,32),polar(32,32,28,i*45))
                for r in (13,22):L(a,2,*(polar(32,32,r,i*45) for i in range(9)))
                T(32,32,9,c)
            if k=='cage':
                A(32,32,25,0,360,b,3)
                for x in (16,26,38,48):S((x,48),(x,15),4.7)
                L(b,3,(9,28),(54,28))
            if k=='spider':
                for sign in (-1,1):
                    for i in range(4):
                        L(a,3,(32,29+i*2),(32+sign*(10+3*i),9+i*11),(32+sign*(21+2*i),5+i*16))
                S((32,55),(32,8),11)
                A(32,19,7,0,360,b,7)
                T(32,38,6,c)
        elif k in ('vine','snake','tree','leaf','mist'):
            if k in ('vine','snake','mist'):
                for shift in ([-12,0,12] if k=='mist' else [0]):
                    curve=[(32+shift+sin(i*.24)*(7 if shift else 13),9+i*1.32) for i in range(34)]
                    L(a,5 if k=='mist' else 10,*curve)
                    L(b,2,*[(x-2,y)for x,y in curve])
                if k=='snake':
                    S((39,13),(10,16),7)
                    T(21,14,3,f)
                    L(d,2,(13,17),(7,22))
                if k=='vine':
                    for y in (16,27,38):S((34,y+9),(11 if y!=27 else 54,y-8),5)
            else:
                if k=='leaf':
                    S((12,52),(53,9),17)
                    L(c,2,(6,56),(41,21))
                else:
                    L(b,5,(32,52),(32,18))
                    for sign in (-1,1):
                        for i in range(3):
                            S((32,39-8*i),(32+(26-6*i)*sign,23-8*i),6)
                        L(a,3,(32,44),(32+sign*17,51))
                    T(32,15,8,c)
        elif k in ('fang','eye','hourglass','moon','heart'):
            if k=='fang':
                L(b,3,(9,18),(32,9),(55,18))
                for x in (16,48):S((x,15),(x+(5 if x<32 else -5),51),7)
                T(32,28,8,d)
            if k=='eye':
                P(a,(4,32),(16,18),(32,14),(48,18),(60,32),(44,44),(32,47),(20,44))
                A(32,31,14,0,360,f,14)
                S((32,44),(32,18),4)
                T(25,24,4,c)
            if k=='hourglass':
                for y in (10,53):L(b,4,(13,y),(51,y))
                for x in (16,48):L(a,3,(x,12),(64-x,51))
                P(c,(22,19),(42,19),(32,31))
                P(a,(20,49),(44,49),(32,39))
            if k=='moon':
                A(31,30,23,0,360,b,23)
                A(42,23,22,0,360,f,22)
                T(40,27,13,a)
                T(51,14,5,c)
            if k=='heart':
                P(a,(32,55),(8,30),(11,16),(20,11),(32,18),(44,11),(54,16),(56,30))
                L(b,4,(11,27),(17,16),(23,16))
                L(c,5,(22,30),(42,30))
                L(c,5,(32,20),(32,40))

        elif k in ('tower','gate','crown','chef'):
            if k in ('crown','chef'):
                if k=='chef':
                    for x,y,r in [(18,27,11),(46,27,11),(32,20,14)]:A(x,y,r,0,360,b,r)
                    P(a,(14,28),(50,28),(46,50),(18,50))
                else:
                    P(a,(8,17),(23,28),(32,8),(42,28),(56,17),(49,47),(15,47))
                    L(b,3,(8,17),(23,28),(32,8),(42,28),(56,17))
                    for x,y in [(8,17),(32,8),(56,17)]:T(x,y,6,c)
                L(c,3,(15,48),(49,48))
                S((32,44),(32,23),6,d)
            else:
                for x in (21,43):L(a,4,(x,55),(x,18))
                for i in range(3 if k=='tower' else 1):
                    y=21+12*i
                    w=13+5*i if k=='tower' else 26
                    P(a,(32,y-13),(32+w,y),(32+w-8,y+3),(32-w+8,y+3),(32-w,y))
                    L(c,1.8,(32-w,y-2),(32-w+6,y),(32+w-6,y),(32+w,y-2))
                L(b,3,(11,54),(53,54))
                if k=='gate':T(32,37,10,d,5)
        elif k in ('fist','hand'):
            P(a,(16,37),(42,27),(48,39),(39,55),(21,55))
            for i in range(4):
                x=17+i*9
                S((x,40),(x-4,(18 if k=='fist' else 6)+abs(i-1)*3),6)
            L(b,7,(15,45),(10,32),(26,30))
            L(c,2,(9,28),(26,28))
        elif k in ('chain','twins'):
            for x,y in [(22,22),(42,42)]:
                if k=='chain':A(x,y,13,0,360,a,5)
                else:
                    T(x,y-5,10,b,7)
                    P(a,(x-12,y+15),(x-9,y+4),(x,y+1),(x+10,y+6),(x+13,y+15))
            if k=='chain':L(c,4,(24,24),(40,40))
        elif k in ('meat','mushroom','feast','gem'):
            if k=='meat':
                R(17,18,35,4,90,16)
                for x,y in [(44,25),(36,36),(25,44)]:L(d,3,(x,y),(x+5,y+5))
                T(17,46,6,b)
            if k=='mushroom':
                S((32,56),(32,22),10)
                A(32,31,23,180,360,a,23)
                L(c,3,(9,31),(55,31))
                for x in (21,40):T(x,21,6,b)
            if k=='feast':
                A(32,36,22,180,360,b,22)
                L(c,4,(5,37),(59,37))
                P(a,(12,41),(52,41),(42,49),(22,49))
                T(32,13,8,a)
            if k=='gem':
                P(a,(6,25),(18,12),(46,12),(58,25),(32,54))
                P(b,(18,12),(32,54),(9,25))
                L(c,2,(7,25),(56,25))
                L(c,2,(18,12),(23,25),(32,54),(41,25),(46,12))
        elif k=='scythe':
            L(a,5,(14,55),(36,14))
            R(27,38,27,208,151,11)
            T(34,15,8,c)
        elif k=='bow':
            A(19,32,27,-83,83,a,5)
            L(b,2,(21,6),(10,32),(21,58))
            S((10,32),(57,32),4)
            L(c,3,(45,24),(57,32),(45,40))
        else:
            raise ValueError(k)
        return self.finish()

def bake():
    OUT.mkdir(parents=True,exist_ok=True)
    icons=Image.new('RGB',(640,1024))
    assert len(ROWS)==len(WEAPONS)==16
    for i,row in enumerate(ROWS):
        assert len(row.split())==len(set(row.split()))==10 and WEAPONS[i]['wid']==i+1
        tone,echo=(tuple(bytes.fromhex(x)) for x in TONES[i])
        for j,motif in enumerate(row.split()):
            hue=mix(tone,echo,[.05,.32,0,.54,.18,.3,.05,.48,0,.12][j])
            if j==9:hue=mix(hue,(255,205,101),.53)
            tile=Painter(i*10+j,hue,echo,j+1).paint(motif)
            icons.paste(tile,(64*j,64*i))
    icons.save(OUT/'arts.png')
    masks=Image.new('RGBA',(512,512))
    for frame in range(1,65):
        sweep=Image.new('RGBA',(N,N))
        brush=ImageDraw.Draw(sweep)
        a=270-360*frame/64
        brush.pieslice((-N,-N,2*N,2*N),a,270,fill=(5,10,22,189))
        if frame<64:
            brush.line([(N//2,N//2),polar(N//2,N//2,N,a)],fill=(210,245,255,203),width=S)
        masks.paste(sweep.resize((64,64),Image.Resampling.LANCZOS),((frame-1)%8*64,(frame-1)//8*64))
    masks.save(OUT/'sweep.png')

if __name__=='__main__':
    bake()
