package com.douluo.ui.client;

import com.douluo.ui.*;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.entity.Entity;
import net.minecraft.entity.decoration.InteractionEntity;
import net.minecraft.item.Items;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;

import java.util.*;
import static java.lang.Math.*;
import static com.douluo.ui.RingTiming.ease;

/** A server-owned pickup survives chunk unload. Only the client draws its light. */
final class LooseRings {
    private static final int[] EDGE={0,0xB9E8FF,0xFFE039,0xCC64FF,0x906FED,0xFF4328,0xFFD569,0xFFEEAC,0,0,0,0xBB77FF};
    static int tone(int year,int sp){return year>=1_000_000?(sp==20?11:7):max(1,RingMeta.tierOfYear(year));}
    static int edge(int tone){return EDGE[tone];}
    static String label(int year,int sp){return RingMeta.speciesName(sp)+"  ·  "+(year>0?RingMeta.fmtYear(year)+" 年":"年份未定");}
    private static final double TAU=2*PI;
    private record Entry(InteractionEntity e,int year,int tone,String label,long localBirth,double base){
        double age(float dt){return max(0,(double)SceneDirector.time()-localBirth+dt);}
        double y(float dt){return RingTiming.height(base,e.getY()+.27,age(dt),year);}
        Vec3d hub(float dt){return new Vec3d(e.getX(),y(dt),e.getZ());}
    }
    private static final List<Entry> visible=new ArrayList<>();
    private static final Map<Integer,Entry> nearby=new HashMap<>();
    private static Entry hint;
    private static int waitUntil;
    private static boolean releaseUse,keyDown;
    static void clear(){visible.clear();nearby.clear();hint=null;waitUntil=0;releaseUse=keyDown=false;}
    static boolean isRing(Entity e){
        return e instanceof InteractionEntity && !e.isRemoved() && e.hasCustomName() &&
                e.getCustomName().getString().startsWith(RingDropManager.NAME_PREFIX);
    }
    private static Entry read(InteractionEntity e){
        try{
            if(!isRing(e))return null;
            String[] f=e.getCustomName().getString().split("\\|",-1);
            if(f.length<9)return null;
            int year=Integer.parseInt(f[1]),sp=Integer.parseInt(f[2]);
            if(year<1 || sp<0)return null;
            int tone=tone(year,sp);
            double start=f.length>9?Double.parseDouble(f[9]):e.getY()-.69;
            if(!Double.isFinite(start) || abs(start-e.getY())>2)return null;
            long birth=f.length>10?Long.parseLong(f[10]):e.getWorld().getTime()-120;
            return new Entry(e,year,tone,label(year,sp),
                    SceneDirector.time()-max(0L,min(24000L,e.getWorld().getTime()-birth)),start);
        }catch(IllegalArgumentException malformed){return null;}
    }
    static void tick(){
        var mc=MinecraftClient.getInstance();
        if(mc.world==null || mc.player==null){clear();return;}
        if(!mc.options.useKey.isPressed())releaseUse=false;
        if(SceneDirector.time()%3!=0)return;
        visible.clear();hint=null;
        for(var e:mc.world.getEntitiesByClass(InteractionEntity.class,mc.player.getBoundingBox().expand(34.,22.,34.),LooseRings::isRing)){
            Entry d=nearby.get(e.getId());
            if(d==null || d.e!=e)d=read(e);
            if(d!=null)visible.add(d);
        }
        nearby.clear();
        if(visible.isEmpty())return;
        visible.sort(Comparator.comparingDouble(x->x.e.squaredDistanceTo(mc.player)));
        for(Entry d:visible){
            nearby.put(d.e.getId(),d);
            if(hint==null && d.e.squaredDistanceTo(mc.player)<=5.5*5.5 && clearPath(mc,d.e))hint=d;
        }
    }
    private static boolean clearPath(MinecraftClient mc,InteractionEntity e){
        return mc.world.raycast(new RaycastContext(mc.player.getEyePos(),e.getPos().add(0,.27,0),
                RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,mc.player)).getType()==HitResult.Type.MISS;
    }
    static boolean pickup(Entity direct){
        var mc=MinecraftClient.getInstance();
        if(mc.player==null || mc.world==null || mc.player.isSpectator() || MeditationStage.sitting(mc.player))return false;
        // Do not let a held mouse button also use the ring just placed in an empty hotbar slot.
        boolean down=mc.options.useKey.isPressed();
        if(releaseUse && down)return true;
        if(!KeyCaps.active(DouluoUiClient.KEY_PICKUP) && LeadStage.following(mc)
                && (direct==null || isRing(direct)) && LeadStage.input(mc)){
            releaseUse=down;return true;
        }
        if(direct!=null && isRing(direct)){
            if(direct.squaredDistanceTo(mc.player)>36 || !send(direct.getId()))return false;
            releaseUse=down;return true;
        }
        var held=mc.player.getMainHandStack();
        if(held.isOf(Items.SNOWBALL)){
            int cmd=CustomItems.cmdOf(held);
            if(cmd>=2101 && cmd<=2106){releaseUse=down;return false;}
        }
        if(direct!=null)return false;
        var best=aimed(mc);
        if(best==null || !send(best.e.getId()))return false;
        releaseUse=down;return true;
    }
    private static Entry aimed(MinecraftClient mc){
        var eye=mc.player.getEyePos();
        var look=mc.player.getRotationVec(1.f);
        Entry best=null;
        double cost=Double.MAX_VALUE;
        for(Entry d:visible){
            if(d.e.isRemoved() || d.e.squaredDistanceTo(mc.player)>36)continue;
            Vec3d dir=d.hub(0).subtract(eye);
            double dot=look.dotProduct(dir),dist=dir.length();
            if(dot<=0 || dist>6)continue;
            double miss=max(0,dist*dist-dot*dot);
            if(miss>pow(min(.94,.4+dist*.14),2))continue;
            double weight=miss+.026*dist;
            if(weight>=cost || !clearPath(mc,d.e))continue;
            cost=weight;best=d;
        }
        return best;
    }
    // Drain queued taps, including a down+up within a single tick. OS repeats, a held
    // key or a screen closing under that key must not become a second confirmation.
    static void key(MinecraftClient mc,KeyBinding key,boolean physical){
        boolean queued=KeyCaps.tap(key);
        boolean down=physical;
        boolean tapped=RingTiming.tapped(queued,down,keyDown);
        keyDown=down;
        if(!tapped || !mc.isWindowFocused() || !KeyCaps.active(key) || mc.currentScreen!=null || mc.player==null || mc.world==null
                || mc.player.isSpectator() || MeditationStage.sitting(mc.player) || BossStage.showingIntro())return;
        send(-1);
    }
    private static Entry focus(MinecraftClient mc){
        if(mc.crosshairTarget instanceof net.minecraft.util.hit.EntityHitResult hit){
            Entry aimed=nearby.get(hit.getEntity().getId());
            if(aimed!=null && !aimed.e.isRemoved() && aimed.e.squaredDistanceTo(mc.player)<=36
                    && clearPath(mc,aimed.e))return aimed;
        }
        return visible.isEmpty()?null:aimed(mc);
    }
    static boolean send(int id){
        var mc=MinecraftClient.getInstance();
        if(mc.player==null || mc.getNetworkHandler()==null || !ClientPlayNetworking.canSend(DouluoUiMod.RING_PICKUP_CHANNEL))return false;
        if(id<0 && LeadStage.following(mc))return LeadStage.input(mc);
        if(SceneDirector.time()<waitUntil)return true;
        waitUntil=SceneDirector.time()+8;
        boolean guide=id<0 || mc.options.sneakKey.isPressed() || mc.player.isSneaking();
        if(id<0){
            var target=focus(mc);
            if(target!=null)id=target.e.getId();
            else if(hint==null || hint.e.isRemoved()){
                int cmd=CustomItems.cmdOf(mc.player.getMainHandStack());
                if(cmd>=2101 && cmd<=2106)id=-2;
            }
        }
        var buf=PacketByteBufs.create();
        buf.writeVarInt(id);
        buf.writeBoolean(guide);
        ClientPlayNetworking.send(DouluoUiMod.RING_PICKUP_CHANNEL,buf);
        return true;
    }
    static void hint(DrawContext g,MinecraftClient mc,int sw,int sh,KeyBinding key){
        if(mc.player==null || mc.player.isSpectator() || mc.currentScreen!=null || BossStage.showingIntro())return;
        if(LeadStage.hint(g,mc,sw,sh,key))return;
        if(hint==null || hint.e.isRemoved() || BossStage.engaged() || mc.player.hurtTime>0)return;
        Entry chosen=focus(mc);
        if(chosen==null)chosen=hint;
        String use=KeyCaps.name(mc.options.useKey);
        String tap=KeyCaps.active(key)?LeadStage.shortcut(key):KeyCaps.name(mc.options.sneakKey)+"+"+use;
        String help=tap+" 跟随   ·   "+use+" 收存";
        LeadStage.card(g,mc,sw,sh,chosen.label,help,EDGE[chosen.tone],false);
    }
    static void draw(SceneFrame ctx,LightBatch fx){
        if(visible.isEmpty() || BossStage.showingIntro())return;
        var camera=ctx.camera().getPos();
        double t=SceneDirector.time()+ctx.tickDelta();
        int detailed=FrameBudget.critical()?0:FrameBudget.tier>=2?10:4;
        try(AureoleBatch batch=fx==null?new AureoleBatch(ctx):null){
            for(Entry d:visible){
                var e=d.e;
                if(e.isRemoved() || e.getWorld()!=ctx.world())continue;
                double dist=camera.distanceTo(e.getPos());
                if(dist>36)continue;
                int level=dist>20 || detailed--<=0?0:dist<12 && FrameBudget.tier>=2?2:1;
                double age=d.age(ctx.tickDelta()),travel=RingTiming.loose(d.year);
                double rise=ease((age-RingTiming.FREE_GATHER)/travel);
                double born=ease((age-2.5)/min(12,travel*.48));
                double u=sin(PI*rise),k=ease((36.-dist)/10);
                if(age>=RingDropManager.EXPIRE_MS/50-600 && age<=RingDropManager.EXPIRE_MS/50)k*=.8+.2*cos(t*.32);
                k*=BossStage.engaged()?.55:1;
                double angle=RingStage.orbit(t,0);
                int rgb=EDGE[d.tone];
                Vec3d hub=d.hub(ctx.tickDelta()).add(0,.032*sin((t+e.getId())*.098)*rise,0);
                double r=.22+.56*born+.047*u;
                if(batch!=null){
                    batch.ring(hub,d.tone,r,r*.106,angle,t,.13+.65*u,born*k,1,level);
                    continue;
                }
                if(level==0 || fx.left()<26)continue;
                // Soul motes coalesce on the ground, then roll inward behind the rim.
                double seed=sin(PI*ease(age/(RingTiming.FREE_GATHER+travel*.5)));
                int points=level==2?32:16;
                for(int j=0;j<points && fx.left()>=3;j++){
                    double a=angle+TAU*j/points;
                    double f=(age*.031+j*.381966)%1.,lift=sin(f*PI);
                    if(seed>.012){
                        double s=.15+(.59+.31*cos(j*4.6))*(1-born*.48);
                        double h=.09+(.67+.32*cos(j*2.4))*f;
                        Vec3d v=new Vec3d(e.getX()+s*cos(a),d.base+h,e.getZ()+s*sin(a));
                        fx.ray(v,v.add(-cos(a)*.074,.092,-sin(a)*.074),.025,rgb,k*seed*lift*.67);
                        fx.dot(v,.055,rgb,k*seed*lift);
                    }
                    double phase=a+f*.46,rad=r*(1-.42*f+.075*sin(j));
                    var v=hub.add(rad*cos(phase),.13*f+(.16+.55*u)*f*f,rad*sin(phase));
                    double sparkle=k*born*lift*(.35+.61*u);
                    fx.dot(v,.044+.037*u,rgb,sparkle);
                    if(u>.01 && fx.left()>=1)fx.ray(v,v.add(.078*sin(phase),-.13*u,-.078*cos(phase)),.024,rgb,.63*sparkle*u);
                }
                if(u>.065 && level>=2 && fx.left()>65){
                    for(int wing=0;wing<4;wing++){
                        Vec3d last=null;
                        for(int i=0;i<=16;i++){
                            double s=i/16.,a=angle+wing*TAU/4.+1.51*(1-s);
                            double rad=r*(.26+.74*ease(s));
                            var v=hub.add(rad*cos(a),-(hub.y-d.base)*(1-s),rad*sin(a));
                            if(last!=null)fx.ray(last,v,.025,rgb,k*u*sqrt(s)*.79);
                            last=v;
                        }
                    }
                }
            }
        }
    }
    private LooseRings(){}
}
