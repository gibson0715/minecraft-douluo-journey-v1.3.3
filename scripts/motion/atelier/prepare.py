"""Build Atelier materials, optionally merging the public pack's item dispatch."""
from surface import *
import argparse

def stone(name,col,kind='ashlar',polish=88,veins=.38,age=1):
    s=Surface(name,col,polish,10,35 if polish<105 else 13)
    m=cloud(name+'veil',2,3)
    fine=noise(name+'speck',57)
    p=cloud(name+'shard',6)
    s.tone((3.3*m+2.4*p+2.3*fine)*age)
    s.z+=age*(.014*m+.042*p+.022*fine)
    s.shine+=p*9
    phase=TAU*(U+V+.089*m+.028*p)
    ore=np.abs(np.sin(phase))
    thin=np.exp(-ore*ore*70)*np.clip(.60+.56*cloud(name+'flake',4),0,1)
    s.tone(veins*(5*np.cos(phase)-18*thin+4*np.exp(-((ore-.21)/.12)**2)))
    s.z-=thin*.06
    s.tint('998875',thin*veins*.065)
    if kind=='raw':return s
    if kind in ('brick','ashlar','bevel','tiles','long','flag','herringbone'):
        w,h={'brick':(32,16),'ashlar':(64,64),'bevel':(64,64),'tiles':(32,32),'long':(64,32),'flag':(16,16),'herringbone':(32,16)}[kind]
        XX,YY=X,Y
        if kind=='herringbone':
            tx,ty=np.floor(X/16).astype(int),np.floor(Y/16).astype(int)
            hor=(tx-ty)%4<2
            cutA=(((tx-ty)%4)==1).astype(int)
            cutB=(((tx-ty)%4)==2).astype(int)
            XX=np.where(hor,X%16+16*cutA,Y%16+16*cutB)
            YY=np.where(hor,Y,X)
            anchors=np.where(hor,(tx-cutA)%4+4*ty,tx+4*((ty-cutB)%4))
            slab=pattern(name).normal(size=16)[anchors]
        else:
            if kind in ('brick','long'):XX=(X+w/2*((Y//h)%2))%N
            ii=(XX//w).astype(int);jj=(YY//h).astype(int)
            slab=pattern(name).normal(size=(N//h,N//w))[jj,ii]
        dist=np.minimum(edge(XX,w),edge(YY,h))+.07*p*age
        s.rim(dist,2.2 if kind=='bevel'else 1.33,.51 if polish>110 else .76,12 if polish>90 else 19)
        s.tone(slab*min(6,3.8*age) if kind not in ('ashlar','bevel') else 0)
        if kind=='bevel':
            s.tone(-6*line(dist-3.5,.8))
            s.z+=.14*line(dist-4.5,1.35)
    if kind=='pillar':
        d=edge(X,16)
        s.z+=.48*smooth(d/4)-.55*(1-smooth(d/1.6))
        s.tone(-8*(1-smooth(d/2))+3*np.cos((d-4)*PI/4))
        s.z+=.48*line(d-3,1.5)
        s.tint('827660',.14*line(d-.45,.82))
    if kind in ('head','floret'):
        d=32-np.maximum(x,y)
        s.rim(d,2.3,.68,13)
        s.z+=.28*band(d,3,5)
        s.z-=.49*line(d-6,1.7)
        s.tone(-10*line(d-6,1.5))
        if kind=='head':
            s.z-=.20*band(d,10,13)
            s.tone(-7*line(d-11,.8))
        else:
            diamond=(x+y-25)*.707
            s.z-=.46*line(diamond,2)
            s.z+=.47*line(diamond+2.2,1.6)
            s.tone(-11*line(diamond-.5,1.4))
            lotus=11+6.1*np.cos(4*a)**2
            s.z+=.8*cut(r-lotus)+.18*line(r-lotus+3,2.1)
            s.z-=.65*line(r-lotus,2.25)
            s.tone(-14*line(r-lotus,1.55)+6*cut(r-lotus))
            s.z+=.56*cut(r-4)-.35*line(r-5,1)
            s.z+=.37*trace(x,y,[(9,23),(22,23),(23,22),(23,9)],1.7)
            s.z-=.33*line(x+y-37)*band(x,16,21)
            if 'chiseled_marble'in name:
                gild(s,line(r-4.1,1.9))
                gild(s,line(diamond-1,1.25)*band(np.minimum(x,y),2,10))
    return s

def alloy(name,brass=True):
    s=Surface(name,'c6944e' if brass else '949fa8',191,231 if brass else 230,0)
    d=32-np.maximum(x,y)
    wave=np.sin(TAU*(U+.045*np.sin(TAU*V))+.48)
    reflection=np.exp(-np.square((V-.24+.052*wave)*3.2))
    s.tint('ffd994' if brass else 'd9e7f0',reflection*.16+wave*.052+.155)
    s.tone(noise(name,5,51)*1.74+noise(name+'grain',53)*1.15+cloud(name+'polish',3)*1.1)
    s.z+=.012*noise(name+'brush',3,59)
    s.shine+=8*wave
    s.rim(d,1.8,.43,12)
    s.z+=.26*line(d-2.75,1.40)
    s.z-=.27*line(d-4.3,1.)
    s.tone(-13*line(d-4.3,1.2))
    m=trace(x,y,[(27,14),(25,16),(25,22),(22,25),(16,25),(14,27)],1.2)
    m+=trace(x,y,[(21,18),(19,20),(21,22),(23,20),(21,18)],1.2)
    m=np.maximum(m,m.T)
    s.z+=m*.46
    s.tone(m*14)
    s.shine+=13*m
    return s

def lamp(name,palette,phase=0,cap=False):
    center,dark,trim,cold=palette
    s=Surface(name,center,151,12,5)
    d=32-np.maximum(x,y)
    light=cloud(name+'alabaster',4)
    field=smooth((d-4)/24)
    s.tint(cold,.21+.14*np.cos(TAU*(U+V)+light+phase))
    s.tone(16*field+4*light+1.5*np.cos(phase+r*.33)+6*np.sin(phase-2*a+r*.29)*np.cos(2*a))
    s.z+=.56*field
    cutout=np.minimum(d,(52-x-y)*.707)
    e=cut(cutout-4)
    s.tint(dark,e)
    s.tone(12*light*e)
    s.z+=.81*e
    lip=line(cutout-3,1.3)
    hh=trace(x,y,[(28,10),(25,13),(25,18),(18,25),(13,25),(10,28)],1.55)
    ray=trace(x,y,[(27,6),(21,0),(14,0)],1.2)
    motif=np.maximum(np.maximum(hh,ray),ray.T)
    if cap:motif=np.maximum(motif,line(r-10-3*np.cos(4*a),1.5)*.58)
    s.tint(dark,motif*.78)
    s.tint(trim,lip*.95+motif*.27)
    s.z+=.35*lip+.51*motif
    s.light=(97+39*field+4*np.cos(phase))*(1-e)*(1-.69*motif)
    s.rim(d,2,.5,10)
    return s

def wood(name,color):
    s=Surface(name,color,74,9,42)
    fl=cloud(name,3,10)
    wiggle=1.16*np.sin(U*TAU*2+np.cos(V*TAU)*2.5)+.48*fl
    boards=Y//16
    offset=(X+32*(boards%2))%64
    plank=pattern(name+'hue').uniform(-8,8,size=4)[boards.astype(int)]
    grain=np.sin((Y+.74*wiggle)*TAU*.31)
    knots=np.hypot((offset-28)*.48,Y%16-9)
    knots2=np.hypot((offset-48)*.64,Y%16-6)
    k=np.where(boards==2,knots,np.where(boards==1,knots2,100.))
    whorl=(1-smooth(k/6))*np.sin(4*k+.42*fl)
    s.tone(plank+fl*4.2+grain*2.6+noise(name+'f',6,49)*3.1+whorl*15-17*cut(k-1.2))
    s.z+=grain*.034+.025*fl+.039*whorl
    s.rim(np.minimum(edge(Y,16)+fl*.08,edge(offset,64)),1.48,.61,15)
    return s

def brocade(name,color):
    s=Surface(name,color,26,7,63)
    warp=np.sin(X*PI/2)*np.sin(Y*PI/2)
    d=np.abs(edge(X+Y,32)-9)
    b=np.abs(edge(X-Y,32)-9)
    lace=np.maximum(line(d-4,1.3),line(b-4,1.3))
    medallion=line(np.hypot(edge(X,16),edge(Y,16))-4.85,1.0)
    s.tone(4.7*warp+2.8*noise(name+'tuft',42)+6*lace+5*medallion+1.6*cloud(name,7))
    s.z+=.082*lace+.042*warp+.052*medallion
    return s

def run(out,gameplay=None):
    lib=Library()
    for tag,col,power,v in [('quartz','dfdbce',118,.55),('blockus:marble','d7d3c8',132,1.12),('blockus:limestone','cdbf9e',70,.38)]:
        quartz=tag=='quartz'
        parts={'_pillar':'pillar','_pillar_top':'head'}
        if quartz:
            parts.update({'_block_side':'ashlar','_block_top':'ashlar','_block_bottom':'raw'})
        else:
            parts.update({'':'raw','_tiles':'tiles','_bricks':'long'})
            n=tag.replace(':',':polished_')
            lib.material(n,stone(n,col,'bevel',156,v,.58))
        for suf,kind in parts.items():
            n=tag+suf
            lib.material(n,stone(n,col,kind,power,v,.74))
        n='chiseled_quartz_block' if quartz else tag.replace(':',':chiseled_')
        lib.material(n,stone(n,col,'floret',power,v*.48,.64))
        if quartz:lib.material(n+'_top',stone(n+'_top',col,'head',power,v*.45,.58))
    for name,col,kind,polish,v,age in [
        ('stone_bricks','77797b','brick',61,.19,1.15),
        ('chipped:stone/layed_stone_bricks','828385','long',68,.17,1.18),
        ('blockus:stone_tiles','868788','tiles',93,.29,.90),
        ('blockus:herringbone_deepslate_bricks','414450','herringbone',83,.22,.90),
        ('polished_blackstone_bricks','36313d','long',80,.27,.80),
        ('polished_blackstone','322e39','bevel',112,.24,.85),
        ('deepslate_tiles','343842','brick',88,.17,.75),
        ('deepslate_bricks','454852','long',62,.16,1.08),
        ('polished_deepslate','4a4d54','bevel',121,.43,.74),
        ('prismarine_bricks','59938e','tiles',97,.64,.91),
        ('dark_prismarine','235052','tiles',84,.47,.79),
        ('oxidized_cut_copper','508b82','tiles',102,.4,1.03),
        ('polished_andesite','858789','ashlar',94,.42,.77),
        ('blue_terracotta','383650','raw',63,.13,.50),
        ('calcite','e3deda','raw',73,.95,1.32)]:
        lib.material(name,stone(name,col,kind,polish,v,age))
    lib.material('prismarine',[stone('prismarine',col,'raw',92,.91,1.37)for col in ('548b84','518685','52888b','578c86')],180)
    for name,col in [('spruce','765236'),('dark_oak','513529'),('oak','a97b51'),('birch','cdb483'),('mangrove','76342a'),('cherry','d09f96')]:
        lib.material(name+'_planks',wood(name,col))
    for name,col in [('red','941d2b'),('blue','293e70'),('light_blue','4d8fae'),('white','e4e0d1'),('purple','582b70'),('black','292535'),('cyan','1d636c')]:
        lib.material(name+'_wool',brocade(name,col))
    lib.material('gold_block',alloy('gold'))
    lib.material('iron_block',alloy('iron',False))
    lib.material('sea_lantern',[lamp('sea',('b9f1ee','245b5b','8cd3be','68b9df'),p*PI*.5,True)for p in range(4)],16)
    for base,pal in [('ochre',('ffdc9e','765236','efb65b','f5af5f')),
                     ('verdant',('c1eab2','325951','a5c38a','82db9b')),
                     ('pearlescent',('f2e6ed','6c5469','d6b4ac','cca6e5'))]:
        for side in ('top','side'):
            t=base+'_froglight_'+side
            lib.material(t,lamp(t,pal,0,side=='top'))
    from emblem import crest
    lib.write('pack.png',crest())
    if gameplay is not None:
        from item_seals import extend_items
        extend_items(lib, Path(gameplay), Path(out))
    lib.save(out)
    return lib
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--gameplay',type=Path,help='Original Douluo_Gameplay.zip from the public 1.4.1 pack')
    args=parser.parse_args()
    run(args.out,args.gameplay)
