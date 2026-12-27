package com.douluo.ui.client;

import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;

import java.util.*;

import static com.douluo.ui.CombatEvents.*;
import static java.lang.Math.*;

final class StatusScene {
    private record Key(int entity,int kind){}
    private record Fx(int entity,UUID uuid,int kind,int start,int end,Vec3d initial) {}
    private static final Map<Key,Fx> LIVE=new LinkedHashMap<>();
    private static final Vec3d NORTH=new Vec3d(0,0,1);
    private StatusScene(){}
    private static final Set<Fx> surfaced=Collections.newSetFromMap(new IdentityHashMap<>());
    static void reset(){LIVE.clear();surfaced.clear();}
    static boolean present(SceneFrame frame){
        surfaced.clear();
        for(var f:LIVE.values()){
            if(ConditionScore.part(f.kind)<0)continue;
            var e=resolve(f);
            var at=e==null?f.initial:e.getPos();
            if(at.squaredDistanceTo(frame.camera().getPos())<36*36)return true;
        }
        return false;
    }
    static void lights(SceneFrame frame){
        double now=SceneDirector.time()+(double)frame.tickDelta();
        var player=MinecraftClient.getInstance().player;
        for(var f:LIVE.values()){
            if(f.kind!=BURN && f.kind!=ICE && f.kind!=SLOW && f.kind!=POISON &&
                    f.kind!=THUNDER && f.kind!=HEAL && f.kind!=WARD)continue;
            var e=resolve(f);
            if(e==null || !e.isAlive() || e.isInvisibleTo(player) || e.squaredDistanceTo(frame.camera().getPos())>32*32)continue;
            boolean burn=f.kind==BURN,icy=f.kind==ICE;
            if(burn && e.isTouchingWater())continue;
            int kind=switch(f.kind){
                case BURN->SpiritSurfaces.FIRE;
                case ICE,SLOW->SpiritSurfaces.FROST;
                case THUNDER->SpiritSurfaces.STORM;
                case POISON->SpiritSurfaces.VENOM;
                default->SpiritSurfaces.SEAL;
            };
            int hue=switch(f.kind){
                case BURN->0xFF6214;
                case ICE,SLOW->0x59D5FF;
                case THUNDER->0x506EFF;
                case POISON->0x93E92A;
                default->0x61ECBF;
            };
            double t=now-f.start;
            // Vanilla fire refreshes on a 4 tick poll. Let the light coast for
            // a few ticks on expiry so the poll itself cannot produce flashes.
            double fade=CelestialStage.ramp(-1,3,t)*CelestialStage.ramp(0,5,f.end-now);
            double y=f.kind==SLOW?.25:min(1.8,.52*e.getHeight())+(burn?.129*sin(t*.263):0);
            var p=e.getLerpedPos(frame.tickDelta()).add(0,y,0);
            double energy=burn?.93:icy?.83:f.kind==THUNDER?.92:f.kind==SLOW?.30:.35;
            SurfaceLight.offer(e,p,kind,hue,burn?5.9:icy?5.35:3.95,energy*fade,t,
                    min(1,t/Math.max(1,f.end-f.start)),3,e==player?1.22:1.04);
        }
    }
    static void surfaces(SceneFrame frame,FacetArchive.Book book,boolean priority){
        if(book==null)return;
        double clock=SceneDirector.time()+frame.tickDelta();
        for(var f:LIVE.values()){
            int kind=f.kind;
            if(ConditionScore.part(kind)<0 || priority!=ConditionScore.accent(kind))continue;
            var e=resolve(f);
            if(e==null && kind<GUARD || e!=null && e.isInvisibleTo(MinecraftClient.getInstance().player))continue;
            var p=e==null?f.initial:e.getLerpedPos(frame.tickDelta());
            if(ConditionScore.play(frame,book,e,p,kind,clock-f.start,f.end-clock))surfaced.add(f);
        }
    }
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(EFFECT,(c,h,b,r)->{
            int entity=b.readVarInt(),kind=b.readUnsignedByte(),life=b.readVarInt();
            UUID uuid=b.readUuid();Vec3d pos=SceneDirector.vec(b);
            int w=b.isReadable()?b.readUnsignedByte():0;
            c.execute(()->{
                add(entity,uuid,kind==REBOUND?GUARD:kind,life,pos);
                if(w>=1 && w<=16 && life>0 && c.world!=null &&
                        c.world.getEntityById(entity) instanceof net.minecraft.client.network.AbstractClientPlayerEntity p &&
                        p.getUuid().equals(uuid)){
                    if(kind==EVADE)PlayerStage.start(p,w,-9);
                    if(kind==PARRY)PlayerStage.perfectGuard(p,w);
                    if(kind==REBOUND)PlayerStage.rebound(p,w);
                    if(kind==HIT || kind==STUN)PlayerStage.react(p,w);
                }
            });
        });
    }
    private static void add(int entity,UUID uuid,int kind,int life,Vec3d pos){
        if(kind==DOUSE){
            Fx burn=LIVE.get(new Key(entity,BURN));
            if(burn!=null && burn.uuid.equals(uuid))LIVE.remove(new Key(entity,BURN));
            SpiritSurfaces.quench(entity,uuid,pos);
            return;
        }
        Key key=new Key(entity,kind);
        if(life<1){LIVE.remove(key);return;}
        if(LIVE.size()>280)LIVE.remove(LIVE.keySet().iterator().next());
        int now=SceneDirector.time();
        Fx prev=LIVE.get(key);
        int start=prev!=null && prev.uuid.equals(uuid) && kind<=STUN?prev.start:now;
        boolean arriving=prev==null || prev.end<now || !prev.uuid.equals(uuid);
        if(ConditionScore.part(kind)>=0)CelestialStage.prepare(19);
        if(arriving || ConditionScore.accent(kind))SpiritSurfaces.status(entity,uuid,kind,pos,life);
        int end=now+life;
        if(!arriving && (kind==BURN || kind==POISON))end=Math.max(end,prev.end);
        LIVE.put(key,new Fx(entity,uuid,kind,start,end,pos));
    }
    static void tick(MinecraftClient c){
        int t=SceneDirector.time();
        LIVE.values().removeIf(f->f.end<=t);
        if(t%4!=0 || c.player==null)return;
        var p=c.player;
        if(p.isFrozen())add(p.getId(),p.getUuid(),ICE,10,p.getPos());
        // The short, hidden amplifier-255 lock used by meditation and cutscenes is not frost.
        var slow=p.getStatusEffect(StatusEffects.SLOWNESS);
        if(slow!=null && (slow.getAmplifier()<128 || slow.shouldShowParticles()))
            add(p.getId(),p.getUuid(),SLOW,10,p.getPos());
        if(p.hasStatusEffect(StatusEffects.POISON))add(p.getId(),p.getUuid(),POISON,10,p.getPos());
        if(p.isOnFire())add(p.getId(),p.getUuid(),BURN,10,p.getPos());
    }
    private static LivingEntity resolve(Fx f){
        var c=MinecraftClient.getInstance();
        if(c.world!=null && c.world.getEntityById(f.entity) instanceof LivingEntity e && e.getUuid().equals(f.uuid))return e;
        return null;
    }
    static void mesh(SceneFrame ctx) {
        if(LIVE.isEmpty())return;
        float clock=SceneDirector.time()+ctx.tickDelta();
        try(FacetBatch m=new FacetBatch(ctx,true)){
            int total=0;
            for(Fx f:LIVE.values()){
                int kind=f.kind;
                if(surfaced.contains(f))continue;
                if(kind!=ICE && kind!=SHATTER && kind!=SLOW && kind!=AFTERIMAGE)continue;
                LivingEntity e=resolve(f);
                if(e!=null && e.isInvisibleTo(MinecraftClient.getInstance().player))continue;
                Vec3d p=e==null || kind==AFTERIMAGE?f.initial:e.getLerpedPos(ctx.tickDelta());
                if(ctx.camera().getPos().squaredDistanceTo(p)>40*40 || ++total>28)continue;
                double t=clock-f.start,life=min(1,min((t+1)/3,(f.end-clock)/2.));
                if(life<.03)continue;
                double r=e==null?.5:min(2.3,.22+e.getWidth()*.62);
                double h=e==null?1.8:e.getHeight();
                boolean near=ctx.camera().getPos().squaredDistanceTo(p)<4.1;
                Matrix4f mat=m.basis(p,NORTH,1);
                if(kind==AFTERIMAGE){
                    phantom(m,mat,t,life,near);
                    continue;
                }
                if(kind==ICE){
                    // Separate translucent mantle, opaque-looking edges, rising facets around the ankles.
                    m.alpha=near?39:74;
                    m.plate(mat,0x5ECFFA,0,h*.42*life,0,r,h*.42*life,r,.87,6);
                    m.plate(mat,0xBBFBFF,0,h*.94*life,0,r*.87,h*.10*life,r*.87,.32,6);
                    m.alpha=near?85:164;
                }
                for(int i=0;i<(kind==SHATTER?14:10);i++){
                    double a=i*2.3999,s=sin(a),c=cos(a),k=.56+.4*sin(i*3.8+.2);
                    if(kind==SHATTER){
                        double q=t/max(1,f.end-f.start);
                        m.alpha=(int)(210*(1-min(1,q)));
                        m.gem(FacetBatch.joint(mat,s*(r+q*1.4),h*k*.72+q*(2.4-3.2*q),c*(r+q*1.4),q*4,a,a+q*5),
                                i%2==0?0xA2ECFF:0xE6FFFF,0,0,0,.06,.19,.07);
                    }else{
                        double high=(kind==ICE?.42+k*.83:.09+.18*k)*life;
                        if(kind==SLOW)m.alpha=(int)(139*life);
                        var ice=FacetBatch.joint(mat,r*.91*s,0,r*.91*c,.12+k*.35,a,.15*sin(i));
                        m.plate(ice,i%3==0?0xBFFCFF:0x69C7EF,0,high*.28,0,r*.2,high*.3,r*.2,.8,5);
                        m.plate(ice,0xCEFDFF,0,high*.79,0,r*.16,high*.22,r*.16,.015,5);
                    }
                }
            }
        }
    }
    /** A point of interest for the navigation AI, drawn only here. No marker entity. */
    private static void phantom(FacetBatch m,Matrix4f base,double t,double fade,boolean near){
        double breath=.017*sin(t*.27);
        int dark=0x442375, lilac=0xB588FE;
        int old=m.alpha;
        m.alpha=(int)((near?51:136)*fade);
        Matrix4f chest=FacetBatch.joint(base,0,.69+breath,.19,-.14,0,0);
        m.plate(chest,dark,0,0,0,.28,.265,.43,.70,8);
        m.plate(chest,lilac,0,.15,.30,.19,.20,.18,.64,7);
        m.plate(chest,0x663FB9,0,.27,.46,.242,.20,.19,.77,8);
        for(int s:new int[]{-1,1}){
            Matrix4f ear=FacetBatch.joint(chest,.148*s,.42,.445,0,0,-.29*s);
            m.plate(ear,lilac,0,.104,0,.092,.14,.064,.04,4);
            m.alpha=(int)((near?127:244)*fade);
            m.plate(chest,0x91FCFF,s*.12,.29,.622,.053,.025,.021,.6,5);
            m.alpha=(int)((near?51:136)*fade);
            Matrix4f fore=FacetBatch.joint(base,.168*s,.35,.54,.31,0,.075*s);
            m.plate(fore,dark,0,0,0,.091,.32,.093,.83,6);
            m.plate(base,lilac,.19*s,.086,.48,.115,.063,.19,.70,6);
            m.plate(base,dark,.207*s,.32,-.16,.17,.26,.236,.85,7);
            m.plate(base,lilac,.216*s,.10,-.066,.16,.104,.18,.66,6);
        }
        for(int n=0;n<14;n++){
            double v=n/13.,x=.45*sin(v*3.7+t*.086)*v;
            m.plate(base,n>10?0xDFBCFF:lilac,x,.58+.88*v,-.11-.48*sin(v*PI*.69),.058,.078,.069,.83,5);
        }
        m.alpha=old;
    }
    static void draw(LightBatch b,float delta){
        int floor=b.left()-Math.min(3100,b.left()/3);
        double now=SceneDirector.time()+delta;
        for(Fx f:LIVE.values()){
            if(b.left()<=floor)break;
            if(surfaced.contains(f))continue;
            var e=resolve(f);
            if(e==null && f.kind<GUARD || e!=null && e.isInvisibleTo(MinecraftClient.getInstance().player))continue;
            double t=now-f.start,span=max(1,f.end-f.start),k=max(0,min(1,t/span));
            double gain=max(0,min(1,(f.end-now)/min(5,span*.33)));
            Vec3d p=e==null||f.kind==MIST||f.kind==AFTERIMAGE?f.initial:e.getLerpedPos(delta);
            if(b.camera.squaredDistanceTo(p)>48*48)continue;
            double h=e==null?1.8:min(5,e.getHeight()),r=e==null?.6:min(2.6,.28+e.getWidth()*.58);
            Vec3d body=p.add(0,h*.55,0);
            int n=SceneOptions.current.quality==0?3:6;
            switch(f.kind){
                case AFTERIMAGE -> {
                    for(int i=0;i<3;i++)
                        b.arc(p.add(0,.05+.13*i,0),.77-.08*i,.045,0xAA69FF,gain*.58,13,t*.09+i*2.09,2.6);
                    for(int i=0;i<n;i++){
                        double q=(t*.025+.618*i)%1,a=i*2.4+t*.058;
                        b.dot(p.add(cos(a)*.56,.11+q*1.56,sin(a)*.59),.059,0xC8CAFF,gain*(1-q));
                    }
                }
                case ICE,SLOW -> {
                    boolean freeze=f.kind==ICE;
                    b.ring(p.add(0,.045,0),r*1.33,.072,0x76DAFF,gain*.8,32);
                    for(int i=0;i<6;i++){
                        double a=i*PI/3, x=r*cos(a),z=r*sin(a);
                        b.ray(p.add(0,.05,0),p.add(1.24*x,.05,1.24*z),.056,0xCEFFFF,gain*.8);
                        for(int side:new int[]{-1,1})
                            b.ray(p.add(.67*x,.05,.67*z),p.add(.85*x+.31*z*side,.05,.85*z-.31*x*side),.037,0xA8F3FF,gain);
                        if(freeze)b.ray(p.add(x,.04,z),p.add(.88*x,h*.81,.88*z),.084,0xABF3FF,gain);
                    }
                    for(int i=0;i<n;i++){
                        double a=i*2.4+t*.049,y=h*((i*.17+t*.018)%1)*(freeze?1:.38);
                        b.dot(p.x+cos(a)*r*1.04,p.y+y,p.z+sin(a)*r*1.04,.042+.03*sin(i*5),0xBAFBFF,gain);
                    }
                }
                case POISON,BURN,HEAL,MIST -> {
                    int rgb=switch(f.kind){case POISON->0x93EA58;case BURN->0xFF6E20;case HEAL->0x69FFD0;default->0xB18CFF;};
                    for(int i=0;i<n*2;i++){
                        double q=(t*(f.kind==BURN?.091:.042)+i*.618)%1, a=i*2.39+t*.09+q;
                        double z=p.z+sin(a)*r*(1-q*.38),x=p.x+cos(a)*r*(1-q*.38),y=p.y+.08+h*q;
                        b.dot(x,y,z,.036+.115*(1-q),rgb,(1-q)*gain);
                        if(i%3==0)b.dot(x,y,z,.33,rgb,gain*.12);
                        if(f.kind==BURN)b.ray(x,y,z,x-.06*sin(a),y+.32,z+.06*cos(a),.10,0xFFBB36,(1-q)*gain*.84);
                        if(f.kind==HEAL && i%4==0){
                            b.ray(x-.09,y,z,x+.09,y,z,.04,rgb,gain);
                            b.ray(x,y-.09,z,x,y+.09,z,.04,rgb,gain);
                        }
                    }
                }
                case THUNDER -> {
                    for(int j=0;j<3;j++){
                        Vec3d a=body.add(0,h*.83,0);
                        for(int i=1;i<=10;i++){
                            double d=i*6.12+j*1.74+floor(t)*.8;
                            Vec3d v=p.add(r*cos(d)*sin(i*5.),h*(1.35-.13*i),r*sin(d)*cos(i*3.));
                            b.ray(a,v,.048,0x93DCFF,gain);a=v;
                        }
                    }
                }
                case WARD -> {
                    for(int i=0;i<3;i++)
                        b.arc(p.add(0,.15+h*(.2+.13*i)+.12*sin(t*.14+i),0),r+.04,.08,0x56E9CD,gain*.42,12,t*.105+2.09*i,1.95);
                }
                case MARK,STUN -> {
                    double y=h+.29;
                    for(int i=0;i<4;i++){
                        double a=t*.15+i*PI*.5;
                        Vec3d v=p.add(cos(a)*r*.57,y,sin(a)*r*.57);
                        b.dot(v,.09,f.kind==STUN?0xFFDE63:0xFFB892,gain);
                        b.ray(v,v.add(.06*sin(a),.12,-.06*cos(a)),.053,0xFFF3BD,gain*.93);
                    }
                }
                case PARRY,GUARD,HIT,EXECUTE,SHATTER -> {
                    int color=switch(f.kind){case PARRY->0xFFDD76;case GUARD->0xC8E7FA;case EXECUTE->0xFF7C4C;case SHATTER->0x9EE0FF;default->0xFFCC92;};
                    double size=f.kind==EXECUTE?2.35:f.kind==PARRY?1.45:f.kind==HIT?.68:.9;
                    Vec3d center=body;
                    if(e!=null && (f.kind==PARRY||f.kind==GUARD))center=body.add(e.getRotationVec(1).multiply(.78));
                    for(int i=0;i<n*2;i++){
                        double a=i*2.3999,d=size*(.4+.6*abs(sin(i*1.73)));
                        Vec3d dir=new Vec3d(cos(a),sin(i*4.99),sin(a)).multiply(d);
                        b.ray(center.add(dir.multiply(k*.77)),center.add(dir.multiply(.32+k)),.061,color,gain);
                    }
                    b.dot(center,.48*size,color,gain*.87);
                }
                case EVADE -> {
                    Vec3d start=f.initial.add(0,h*.45,0);
                    b.ray(start,body,.16,0x9DC7FF,.50*gain);
                    for(int i=0;i<6;i++)b.dot(start.lerp(body,i/6.),.45,0x87ABEB,.18*gain);
                }
                case TETHER -> {
                    for(int i=0;i<4;i++){
                        double a=PI*.5*i+t*.12;
                        b.ray(p.add(r*cos(a),0,r*sin(a)),p.add(r*cos(a+2.2),h*.82,r*sin(a+2.2)),.062,0x8BEFC0,gain);
                    }
                }
            }
        }
    }
}
