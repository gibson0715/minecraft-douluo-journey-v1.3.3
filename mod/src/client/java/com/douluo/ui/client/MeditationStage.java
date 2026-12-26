package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import com.douluo.ui.RingTiming;
import com.douluo.ui.client.mixin.NameAccess;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.*;
import java.util.*;
import static java.lang.Math.*;

/** Attunement is authoritative on the server. No display, projectile or marker is
 * created to hold either the moving ring or the spirit in the palm. */
final class MeditationStage {
    private static final int[] COLOR={0,0xCDEAFF,0xFFD342,0xDF68FF,0x8960DB,0xFF4434,0xFFD467,0xFFF3BD,0xFFAE74,0xABFE51,0xFE8707,0xAF72FF,0xFF6814};
    private static final double TURN=2*PI;
    private static final Map<AbstractClientPlayerEntity,Rite> LIVE=new WeakHashMap<>();
    private static final class Rite {
        int at,sync,total,left,tone;
        Vec3d origin;
        PlayerBones skin;
        SoulPoints spirit;
        boolean ended,blessing;
        double pullTicks;
        double progress(double now){
            double t=max(0,now-sync);
            return left<=0?1.:min(.998,max(0,1.-(left-min(12,t))/total));
        }
        boolean sitting(double now){return skin!=null && (!ended || now<sync+9);}
    }
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.MEDITATION,(mc,h,b,r)->{
            int id=b.readVarInt();
            UUID key=b.readUuid();
            int tone=b.readUnsignedByte(),left=b.readShort(),total=b.readShort(),wid=b.readUnsignedByte();
            Vec3d source=b.readableBytes()==24 || b.readableBytes()==29?SceneDirector.vec(b):null;
            int years=b.readableBytes()==5?b.readInt():0;
            boolean god=b.readableBytes()==1 && b.readBoolean();
            if(source!=null && !Double.isFinite(source.lengthSquared()))return;
            if(tone<1 || tone>=COLOR.length || left< -1 || left>total || total<1 || total>2400)return;
            mc.execute(()->{
                if(mc.world==null || !(mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p)
                        || !p.getUuid().equals(key))return;
                int now=SceneDirector.time();
                Rite a=LIVE.get(p);
                if(left==0 && a==null)return;
                if(a==null || left>0 && (a.ended || a.tone!=tone || a.total!=total || left>a.left+6)){
                    a=new Rite();LIVE.put(p,a);
                    a.at=now-Math.max(0,total-left);
                    a.pullTicks=RingTiming.pull(years,god);
                    a.blessing=god;
                    a.origin=source!=null && source.squaredDistanceTo(p.getPos())<=64?source:null;
                    if(left>0){
                        a.skin=new PlayerBones();
                        if(p==mc.player || p.squaredDistanceTo(mc.player)<12*12)
                            a.spirit=SceneDirector.spirit(wid);
                    }
                }
                a.tone=tone;a.sync=now;a.left=left;a.total=total;a.ended=left<=0;
                if(p==mc.player)RingStage.preview(0);
                if(left==-1 && !p.isInvisible())SpiritSurfaces.ring(p.getPos().add(0,.65,0),COLOR[tone],p==mc.player);
            });
        });
    }
    static void clear(){LIVE.clear();}
    static void tick(){
        var mc=MinecraftClient.getInstance();int now=SceneDirector.time();
        LIVE.entrySet().removeIf(e->{
            var p=e.getKey();Rite a=e.getValue();
            return p==null || p.isRemoved() || p.getWorld()!=mc.world || !p.isAlive() ||
                    now-a.sync>(a.ended?(a.left==0?10:26):40);
        });
    }
    static boolean sitting(AbstractClientPlayerEntity p){
        Rite a=LIVE.get(p);return a!=null && a.sitting(SceneDirector.time());
    }
    private static double ease(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
    static boolean render(AbstractClientPlayerEntity p,double x,double y,double z,float delta,MatrixStack stack,VertexConsumerProvider out){
        if(!SceneOptions.current.skeleton || !sitting(p) || p.isInvisible() || p.isSpectator() || p.hasVehicle())return false;
        Rite a=LIVE.get(p);
        float t=SceneDirector.time()+delta;
        float fold=(float)(ease((t-a.at)/10)*(a.ended?1-ease((t-a.sync)/9):1));
        a.skin.meditate(PlayerBones.slim(p),fold,t);
        var dispatcher=MinecraftClient.getInstance().getEntityRenderDispatcher();
        int light=dispatcher.getLight(p,delta);
        var feet=p.getLerpedPos(delta);
        stack.push();
        stack.translate(feet.x-x,feet.y-y,feet.z-z);
        stack.push();
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-MathHelper.lerpAngleDegrees(delta,p.prevBodyYaw,p.bodyYaw)));
        a.skin.paint(p,stack,out,light,false);
        stack.pop();
        if(dispatcher.getRenderer(p) instanceof NameAccess info && info.douluo$canName(p))
            info.douluo$label(p,p.getDisplayName(),stack,out,light);
        stack.pop();
        return true;
    }
    static boolean active(){return !LIVE.isEmpty() && !BossStage.showingIntro();}
    static void veils(SceneFrame ctx,VeilBatch b){
        if(!active() || FrameBudget.critical())return;
        var mc=MinecraftClient.getInstance();double now=SceneDirector.time()+ctx.tickDelta();
        int others=1;
        for(var entry:LIVE.entrySet()){
            var p=entry.getKey();var a=entry.getValue();
            if(p==null || p.isRemoved() || !p.isAlive() || p.isInvisible() || p.isSpectator() || p.hasVehicle() ||
                    p.getWorld()!=mc.world || p.squaredDistanceTo(ctx.camera().getPos())>17*17)continue;
            if(p==mc.player && !ctx.camera().isThirdPerson() || p!=mc.player && others--<=0)continue;
            double t=now-a.at;
            if(a.ended || t<14)continue;
            Vec3d pos=p.getLerpedPos(ctx.tickDelta());
            if(a.blessing){
                double fog=ease((t-a.pullTicks*.76)/12)*(1-ease((a.progress(now)-.89)/.1));
                double u=min(1,max(0,(t-a.pullTicks*.76)/26));
                b.face(pos.add(0,1.19,0),1.08,1.32,0,0xFFAC21,fog*.9,17,u);
                if(t<a.pullTicks*.76+39){
                    double pulse=sin(PI*ease((t-a.pullTicks*.76)/39));
                    b.face(pos.add(0,2.15,0),1.3*pulse,.73*pulse,.24,0xFFD666,pulse*.91,1,u);
                    b.plane(pos.add(0,2.08,0),.97+u,.97+u,0,PI*.46,0xFFE578,.71*pulse,8,u);
                }
            }else if(a.progress(now)>.61){
                double u=ease((a.progress(now)-.61)/.36);
                b.face(pos.add(0,1.04,0),.85,1.18,0,COLOR[a.tone],sin(u*PI)*.61,17,u);
            }
        }
    }
    static void draw(SceneFrame ctx,LightBatch fx){
        if(LIVE.isEmpty() || BossStage.showingIntro())return;
        var mc=MinecraftClient.getInstance();float dt=ctx.tickDelta();double now=SceneDirector.time()+dt;
        int nearby=FrameBudget.critical()?0:min(3,FrameBudget.extras());
        try(AureoleBatch ring=fx==null?new AureoleBatch(ctx):null){
            for(var entry:LIVE.entrySet()){
                var p=entry.getKey();var a=entry.getValue();
                if(p==null || p.isRemoved() || p.isInvisible() || !p.isAlive() || p.isSpectator() ||
                        p.getWorld()!=mc.world || p.hasVehicle())continue;
                boolean self=p==mc.player;
                if(!self && (p.squaredDistanceTo(ctx.camera().getPos())>24*24 || nearby--<=0))continue;
                boolean first=self && !ctx.camera().isThirdPerson();
                int color=COLOR[a.tone];
                int quality=self && FrameBudget.tier>=2?2:1;
                double gain=(first?.29:self?1:.53);
                Vec3d feet=p.getLerpedPos(dt);
                double age=now-a.at,dtEnd=now-a.sync;
                if(a.ended){
                    double u=min(1,dtEnd/(a.left==0?10:26));
                    double k=gain*(1-ease(u));
                    Vec3d root=feet.add(0,.064+u*.49,0);
                    if(a.left==0){
                        if(fx!=null)for(int i=0;i<28 && fx.left()>0;i++){
                            double angle=i*2.4,rad=.38+u*(.36+.18*sin(i*3.7));
                            fx.dot(feet.add(rad*cos(angle),.76+sin(i)+u*u*.52,rad*sin(angle)),.064,color,.43*k);
                        }
                        continue;
                    }
                    double radius=.48+1.96*(1-pow(1-u,3));
                    if(ring!=null)ring.ring(root,a.tone,radius,radius*.087,RingStage.orbit(now,0),now,1-u,k,1,quality);
                    else for(int i=0;i<40 && fx.left()>1;i++){
                        double angle=i*TURN/40,rad=radius*.92;
                        var p0=root.add(rad*cos(angle),0,rad*sin(angle));
                        var p1=p0.add(.017*cos(angle),(.38+.31*cos(i*3.21))*(1-u),.017*sin(angle));
                        fx.ray(p0,p1,.038,color,k*.64);fx.dot(p1,.06,color,k*.87);
                    }
                    continue;
                }
                double yaw=toRadians(MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw));
                double cy=cos(yaw),sy=sin(yaw);
                Vec3d palm=feet.add(-.144*cy-.454*sy,.663+.015*sin(now*.095),-.144*sy+.454*cy);
                double progress=a.progress(now);
                if(a.tone==11 && progress>=.8)color=COLOR[12];
                double hover=.055*sin(age*.09);
                double appear=ease(age/12),divine=a.blessing?1:0;
                double drawIn=ease((progress-.67)/.25),shrink=ease((progress-.61)/.32);
                double pearl=divine*(1-ease((age-a.pullTicks*.76)/11));
                Vec3d axis=feet.add(0,2.18+hover,0);
                Vec3d origin=axis.add(-1.42*sy,-1.61,1.42*cy);
                boolean wild=a.origin!=null;
                double drawTime=ease(age/a.pullTicks);
                if(wild)origin=a.origin;
                Vec3d crown=origin.lerp(axis,drawTime).add(0,wild?.69*sin(PI*drawTime):0,0);
                // A normal ring passes over the head, shrinks and meets the martial spirit in the right palm.
                // The bestowed pearl instead shatters into descending, spiralling golden vapour.
                Vec3d at=crown.lerp(divine>0?feet.add(0,.78,0):palm,drawIn);
                if(divine==0)at=at.add(-.56*sy*sin(PI*drawIn),0,.56*cy*sin(PI*drawIn));
                double strength=gain*(wild?1:appear)*(1-pearl)*(1-ease((progress-.94)/.06));
                double radius=(.78+.25*(wild?drawTime:appear)+.04*sin(age*.076))*(1-.875*shrink);
                if(ring!=null){
                    double seal=a.tone==11?ease((progress-.735)/.14):0;
                    if(seal<1)ring.ring(at,a.tone,radius,radius*.1,RingStage.orbit(now,0),now,.2+.36*shrink,strength*(1-seal),1,quality);
                    if(seal>0)ring.ring(at,12,radius,radius*.1,RingStage.orbit(now,0),now,.2+.36*shrink,strength*seal,1,quality);
                    continue;
                }
                if(wild && age<a.pullTicks+6){
                    double tail=min(1.,max(0.,age/a.pullTicks));
                    for(int i=0;i<36 && fx.left()>1;i++){
                        double u=max(0,tail-i/104.);
                        double k=ease(u),angle=i*2.4+age*.12;
                        double r=.16+.28*(1.-i/36.);
                        Vec3d point=origin.lerp(axis,k).add(r*cos(angle),.69*sin(k*PI)+.067*sin(i*2.4),r*sin(angle));
                        fx.dot(point,.067,color,gain*(1-i/36.)*(1-ease((age-a.pullTicks+3)/9))*.73);
                    }
                }
                if(divine>0 && !first)RingStage.blessing(fx,crown,.78,age/a.pullTicks,now,pearl*gain);
                if(pearl>0){
                    fx.dot(crown,.32,0xF6AA20,pearl*.79*gain);fx.dot(crown,.146,0xFFF4A2,pearl*gain);
                    for(int i=0;i<36 && fx.left()>0;i++){
                        double r=.121+.007*cos(i*3.2),b=acos(2.*(i+.5)/36-1),j=i*2.4+age*.036;
                        fx.dot(crown.add(r*cos(j)*sin(b),r*cos(b),r*sin(j)*sin(b)),.044,0xFFCB52,pearl*.76*gain);
                    }
                }
                if(divine>0 && age>a.pullTicks*.76){
                    double drain=gain*min(1,(age-16)/9)*(1-ease((progress-.9)/.1));
                    for(int i=0;i<108 && fx.left()>0;i++){
                        double f=(age/32.+i*.3731)%1;
                        double theta=i*2.4+.036*age+4*f;
                        double r=.25+.44*f;
                        fx.dot(feet.add(r*cos(theta),2.24-2.18*f,r*sin(theta)),.076+.075*sin(i*4.1),color,drain*sin(f*PI)*.55);
                    }
                }
                for(int i=0;i<76 && fx.left()>1;i++){
                    double theta=TURN*i/76-age*.032;
                    double f=(age/42.+i*.381966)%1,k=strength*sin(f*PI);
                    double r=radius*(.8+.2*sin(f*PI))+.06*sin(theta*3.);
                    var mote=at.add(r*cos(theta),.38*f-.16,r*sin(theta));
                    fx.ray(mote,mote.add(.08*sin(theta),.034,-.08*cos(theta)),.019,color,.44*k);
                    fx.dot(mote,.037,color,.96*k);
                }
                if(!first && a.spirit!=null && fx.left()>=198 && !FrameBudget.critical()){
                    int count=min(fx.left(),self?quality==2?784:396:234);
                    Vec3d center=palm.add(0,.22,0);
                    a.spirit.draw(age,appear,ease((progress-.91)/.09),count,(x,y,z,r,g,b,light,size,bone)->{
                        int rgb=((int)(255*r)<<16)|((int)(255*g)<<8)|(int)(255*b);
                        fx.dot(center.x-.083*(x*cy+z*sy),center.y+.083*y,center.z+.083*(z*cy-x*sy),
                                .0125*size,rgb,gain*.39*light);
                    });
                }
            }
        }
    }
    private MeditationStage(){}
}
