package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import com.douluo.ui.client.mixin.NameAccess;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.*;
import net.minecraft.client.render.model.json.ModelTransformationMode;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityPose;
import net.minecraft.util.Arm;
import net.minecraft.item.Items;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
import org.joml.Matrix4f;
import org.joml.Matrix3f;
import org.slf4j.LoggerFactory;
import java.util.*;
import java.io.*;

/** Local pose layers. The client can move a hand or a weapon but never a collider. */
public final class PlayerStage {
    private record Motion(int length,short[] values) {
        void sample(float[] into,float time,float weight){
            float t=MathHelper.clamp(time,0,length-1);
            int i=(int)t,j=Math.min(i+1,length-1);
            for(int k=0;k<38;k++){
                float target=MathHelper.lerp(t-i,values[i*38+k],(float)values[j*38+k])/64f;
                into[k]=MathHelper.lerp(weight,into[k],target);
            }
        }
    }
    private static final class Binder {
        final Map<Integer,Motion> data=new HashMap<>();
        final String rigKey;
        MartialRig rig(){return MartialRig.model(rigKey);}
        Binder(int w)throws IOException{
            String key=String.format(Locale.ROOT,"%02d",w);
            Identifier id=new Identifier("douluoui","player/"+key+".dlp");
            try(var input=new DataInputStream(new BufferedInputStream(MinecraftClient.getInstance().getResourceManager().open(id)))){
                if(input.readInt()!=0x444c5031 || input.readUnsignedByte()!=w || input.readUnsignedByte()!=38)
                    throw new IOException("Unknown pose format");
                int tracks=input.readUnsignedByte();
                if(tracks!=22 && tracks!=28)throw new IOException("Unexpected track count");
                for(int i=0;i<tracks;i++){
                    int seq=input.readByte(),n=input.readUnsignedShort();
                    if(n<2 || n>220 || seq==0 || seq>10 || seq< -18 || data.containsKey(seq))throw new IOException("Invalid set of poses");
                    short[] values=new short[38*n];
                    for(int k=0;k<values.length;k++)values[k]=input.readShort();
                    data.put(seq,new Motion(n,values));
                }
                if(!data.containsKey(-10) || !data.containsKey(-11) || input.read()!=-1)throw new IOException("Incomplete poses");
            }
            rigKey="spirit_"+key;MartialRig.prefetch(rigKey);
        }
    }
    private static final Map<Integer,Binder> BINDERS=new HashMap<>();
    private static final Map<AbstractClientPlayerEntity,Body> BODIES=new WeakHashMap<>();
    private static final class Body {
        final PlayerBones bones=new PlayerBones();
        final float[] pose=new float[38],last=new float[38],handKey=new float[38],base=new float[38];
        final GripSolver grip=new GripSolver();
        final PlayerLocomotion movement=new PlayerLocomotion();
        final MotionRhythm rhythm=new MotionRhythm();
        int w,seq,at,until,outfit,drawAt=-1,wind,using,hitSide=1,reaction=-20;
        float yaw;
        boolean allowed=true,begin,charged;
        Binder binder;
        Vec3d anchor;
        boolean setup(int wid){
            if(wid<1 || wid>16)return false;
            if(wid!=w || binder==null){
                if(!BINDERS.containsKey(wid)){
                    try{BINDERS.put(wid,new Binder(wid));}
                    catch(IOException|RuntimeException ex){
                        LoggerFactory.getLogger("douluoui/body").warn("读取武魂骨架失败 {}",wid,ex);
                        BINDERS.put(wid,null);
                    }
                }
                if(wid!=w){
                    seq=0;begin=false;rhythm.reset();
                }
                w=wid;binder=BINDERS.get(w);
            }
            return binder!=null;
        }
        float elapsed(float delta){
            return rhythm.sample(SceneDirector.time(),at,delta);
        }
        boolean basic(){return seq>=-4 && seq<=-1;}
        int duration(){
            int n=CombatPose.length(seq);
            if(n>0)return n;
            var m=binder.data.get(seq);
            if(m==null)return 0;
            return m.length+(basic()?wind-GripSolver.peak(w,seq):0);
        }
        void begin(int wid,int motion){
            if(!setup(wid) || CombatPose.length(motion)==0 && !binder.data.containsKey(motion))return;
            if(CombatPose.execution(seq) && elapsed(0)<duration())return;
            if(motion==-6)motion=CombatPose.PERFECT;
            if(motion==-7 && seq!=-5 || motion==-5 && seq==-5)return;
            if((seq==CombatPose.PERFECT || seq==CombatPose.REBOUND) &&
                    (motion==-12 || motion==seq || motion==-5) && elapsed(0)<duration())return;
            if(motion==-12){
                hitSide=-hitSide;
                if(seq>0 || basic() || seq==-5){reaction=SceneDirector.time();return;}
            }
            reaction=-20;
            System.arraycopy(pose,0,last,0,pose.length);
            at=SceneDirector.time();seq=motion;rhythm.reset();charged=false;
            if(basic())wind=GripSolver.peak(w,seq);
        }
        void blend(float[] v,float amount){
            for(int i=0;i<38;i++){
                if(i==18 || i==19 || i==20)pose[i]+=MathHelper.wrapDegrees(v[i]-pose[i])*amount;
                else pose[i]=MathHelper.lerp(amount,pose[i],v[i]);
            }
        }
        float sample(float t){
            System.arraycopy(base,0,pose,0,38);
            if(seq==0)return 0;
            float frame=basic()?CombatPose.frame(w,seq,t,wind):t;
            Motion m=binder.data.get(seq);
            if(m!=null)m.sample(pose,frame,1);
            if(basic())CombatPose.strike(pose,w,-seq,t,wind,charged);
            if(seq>0 || seq==-5 || CombatPose.length(seq)>0)CombatPose.accent(pose,w,seq,t,hitSide);
            if((seq<=-12 || seq==-7) && seq!=CombatPose.EXECUTE)SpiritChoreography.recovery(pose,w,seq,t,duration());
            float enter=seq==CombatPose.PERFECT || seq==-12 || seq==CombatPose.REBOUND?1:
                    PlayerLocomotion.smooth(t/(seq==-5?1.2f:1.8f));
            if(enter<1)blend(begin?last:base,1-enter);
            float rest=seq==-5?0:PlayerLocomotion.smooth(1-(duration()-t)/(CombatPose.execution(seq)?5:2.7f));
            if(rest>0)blend(base,rest);
            return 1-rest;
        }
        boolean update(AbstractClientPlayerEntity p,float dt,boolean first){
            var flight=FlightStage.state(p);
            if(!allowed || !SceneOptions.current.skeleton || !p.isAlive() || p.isSpectator() || p.isInvisible())return false;
            // V1.4.2 修复：本地玩家已退出战斗（dl_combat=0）时强制清掉残留的武魂外观与动作。
            // 尤其是防御抬架使用 seq=-5 的保持姿态；若在 Boss 胜利/退出战斗时未收到收架广播，
            // seq 会一直停在 -5，即使服务端已收回武魂，PlayerStage 仍会把锤子/附体模型画在身上。
            if(p==MinecraftClient.getInstance().player && flight==null && !CombatHud.combat() && !MantleStage.eating(p)){
                outfit=0;seq=0;using=0;until=0;
            }
            if(flight==null && (outfit==0 || until<=SceneDirector.time()) && seq==0 && !MantleStage.eating(p))return false;
            if(!setup(flight!=null?flight.wid:w))return false;
            float age=SceneDirector.time()+dt,t=elapsed(dt);
            float body=MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw);
            float head=MathHelper.lerpAngleDegrees(dt,p.prevHeadYaw,p.headYaw);
            float turn=MathHelper.wrapDegrees(head-body);
            binder.data.get(-10).sample(base,age%60,1);
            float stride=MathHelper.clamp(p.limbAnimator.getSpeed(dt),0,1);
            binder.data.get(-11).sample(base,p.limbAnimator.getPos(dt)*1.65f%16,stride*.56f);
            float walkAmt=MathHelper.clamp(stride*1.25f,0,1);
            SpiritChoreography.stance(base,w,age,walkAmt);
            movement.gait(p,base,dt,age,w);
            SpiritChoreography.stride(base,w,p.limbAnimator.getPos(dt)*.73f,stride,seq==0?0f:1f);
            float action=sample(t);
            float aim=.92f*action*PlayerLocomotion.smooth(t/1.3f);
            if(flight!=null)aim=MathHelper.lerp(flight.air(age),aim,.77f);
            yaw=body+aim*turn;
            if(p.isSleeping() && p.getSleepingDirection()!=null)yaw=p.getSleepingDirection().asRotation()+180;
            if(stride>.01f && (seq>0 || basic() || seq==-5) && w!=16){
                float gait=stride*action*(seq==-5?.94f:seq==-4?.21f:.49f);
                for(int k=12;k<=17;k++)pose[k]=MathHelper.lerp(gait,pose[k],base[k]);
                for(int k=26;k<=27;k++){
                    pose[k]=MathHelper.lerp(gait,pose[k],base[k]);
                    pose[k+10]=MathHelper.lerp(gait,pose[k+10],base[k+10]);
                }
            }
            if(age-reaction<8)CombatPose.accent(pose,w,-12,age-reaction,hitSide);
            float look=movement.special(p,pose,dt,age,action);
            bones.wingSpread=bones.wingBeat=bones.bank=0;
            if(flight!=null)flight.apply(pose,bones,age,dt,action);
            else if((w==3 || w==6) && action>0){
                float contact=basic()?wind:GripSolver.peak(w,seq);
                var clip=MartialScore.get(w,seq);
                bones.wingSpread=action;
                bones.wingBeat=clip!=null?clip.wingBeat(basic()?CombatPose.frame(w,seq,t,wind):t):
                        PlayerLocomotion.pulse(t,contact-6,contact-1,contact+3)
                        -.74f*PlayerLocomotion.pulse(t,contact-1,contact+2,contact+7);
                bones.bank=MathHelper.clamp(pose[5]/45,-1,1);
            }
            using=seq==0 && !p.isSleeping() && !inBattle(p)?PlayerLocomotion.item(p,pose,dt):0;
            // Root X and Z always follow the exact vanilla renderer anchor. Weapon
            // reach comes from the clavicles, hands and weapon, never a pelvis slide.
            if(using==0 && (seq==0 || w==15 && seq==5))MantleStage.bitePose(p,pose,age);
            pose[21]=0;
            if(!p.isSleeping())pose[23]=0;
            begin=true;
            var key=first?grip.cameraPose(pose,handKey):pose;
            float pitch=first?0:p.getPitch(dt)*look*(flight==null?1:1-.60f*flight.air(age));
            bones.solve(key,PlayerBones.slim(p),pitch,first?0:turn*(1-aim)*look,0,first);
            boolean standing=p.getPose()==EntityPose.STANDING || p.getPose()==EntityPose.CROUCHING;
            if(!first && standing && !p.hasVehicle() && !p.isClimbing() && p.isOnGround() &&
                    Math.abs(MathHelper.wrapDegrees(key[18]))<55){
                bones.plant(flight==null?Math.max(0,key[22]*.01f):0,flight==null?1:1-flight.air(age));
            }
            if(using!=0)grip.item(bones.bind,p,key,dt,first);
            else if(!MantleStage.eating(p) && (action>0 || flight==null && standing && !p.hasVehicle() && !p.isClimbing()))
                grip.apply(bones.bind,w,seq,basic()?CombatPose.frame(w,seq,t,wind):t,pitch,first,key);
            var rigNow=binder.rig();
            grip.clawRig=rigNow!=null && rigNow.isClaw();
            if(first && using==0)grip.project(bones.bind,w,seq,pose,key);
            if(!first && standing && p.isOnGround() && Math.abs(MathHelper.wrapDegrees(key[18]))>55)
                bones.clearRoll();
            if(!first && basic())BasicTrails.trace(p,w,-seq,at,dt,bones,yaw);
            return true;
        }
    }
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.OUTFIT,(mc,h,b,r)->{
            int id=b.readVarInt();UUID user=b.readUuid();int w=b.readUnsignedByte();
            int palette=b.readableBytes()>=4?b.readInt():0;
            int n=b.isReadable()?b.readUnsignedByte():0;
            boolean god=b.isReadable() && b.readBoolean();
            if(n>9 || god && n!=9 || b.readableBytes()<n)return;
            int[] years=new int[n];
            for(int i=0;i<n;i++)years[i]=Math.max(0,b.readVarInt());
            int whaleSlots=b.readableBytes()>=2?b.readUnsignedShort()&511:0;
            mc.execute(()->{
                if(mc.world==null || !(mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p) || !user.equals(p.getUuid()))return;
                RingStage.bind(p,palette,years,god,whaleSlots);
                Body layer=BODIES.get(p);
                if(w==0){
                    if(layer!=null){ layer.outfit=0; layer.seq=0; layer.using=0; layer.until=0; }
                    return;
                }
                layer=body(p);
                layer.outfit=w;layer.until=SceneDirector.time()+48;
                layer.setup(w);
            });
        });
    }
    static void reload(){
        BINDERS.clear();
        PlayerBones.reload();
        for(Body b:BODIES.values()){b.binder=null;b.drawAt=-1;}
    }
    static void reset(){BODIES.clear();reload();Shoulder.reset();RingStage.reset();}
    static void ensureFlight(AbstractClientPlayerEntity p){body(p);}
    static void ensureMeal(AbstractClientPlayerEntity p){
        if(!SceneOptions.current.skeleton)return;
        Body b=body(p);
        if(b.w==0)b.setup(15);
    }
    private static Body body(AbstractClientPlayerEntity p){return BODIES.computeIfAbsent(p,k->new Body());}
    static void start(AbstractClientPlayerEntity p,int w,int pose){
        if(SceneOptions.current.skeleton && p!=null){Body b=body(p);b.allowed=true;b.begin(w,pose);}
    }
    static void pause(AbstractClientPlayerEntity p,int t){
        Body b=BODIES.get(p);
        if(b!=null && SceneOptions.current.hitStop && b.seq!=0 && t>0){
            b.rhythm.impact(SceneDirector.time(),t);
        }
    }
    static void basicTiming(AbstractClientPlayerEntity p,int wind,boolean charged){
        Body b=BODIES.get(p);
        if(b!=null && b.basic()){b.wind=MathHelper.clamp(wind,1,40);b.charged=charged;}
    }
    static void perfectGuard(AbstractClientPlayerEntity p,int w){start(p,w,CombatPose.PERFECT);}
    static void rebound(AbstractClientPlayerEntity p,int w){start(p,w,CombatPose.REBOUND);}
    static void execute(AbstractClientPlayerEntity p,int w){start(p,w,CombatPose.EXECUTE);}
    static void executed(AbstractClientPlayerEntity p,int w){start(p,w,CombatPose.EXECUTED);}
    static void react(AbstractClientPlayerEntity p,int w){start(p,w,-12);}
    static void tick(){
        var mc=MinecraftClient.getInstance();
        int now=SceneDirector.time();
        if(mc.player==null)return;
        Shoulder.tick(mc);
        int others=0;
        var it=BODIES.entrySet().iterator();
        while(it.hasNext()){
            var entry=it.next(); Body b=entry.getValue();
            var p=entry.getKey();
            if(p==null || p.isRemoved() || p.getWorld()!=mc.world || !p.isAlive()){it.remove();continue;}
            var flight=FlightStage.state(p);
            if(!b.setup(flight==null?b.w:flight.wid)){it.remove();continue;}
            if(b.seq!=0 && b.seq!=-5 && b.elapsed(0)>=b.duration())b.seq=0;
            if(b.seq==-5 && now-b.at>350 && p!=mc.player)b.seq=0;
            if(flight==null && b.seq==0 && !MantleStage.eating(p) && (now>b.until || b.outfit==0)){it.remove();continue;}
            b.movement.tick(p,now);
            b.allowed=p==mc.player || p.squaredDistanceTo(mc.player)<32*32 && ++others<=FrameBudget.extras()+2;
        }
    }
    private static boolean inBattle(AbstractClientPlayerEntity p){
        return p==MinecraftClient.getInstance().player ? CombatHud.combat() : SceneDirector.embodied(p);
    }
    private static void held(AbstractClientPlayerEntity p,Body b,MatrixStack stack,VertexConsumerProvider buffers,int light,boolean left){
        if(inBattle(p) || MantleStage.eating(p) && !left)return;
        boolean off=left!=(p.getMainArm()==Arm.LEFT);
        boolean active=(b.using&(left?2:1))!=0 && (!p.isUsingItem() ||
                PlayerLocomotion.sideOf(p,p.getActiveHand())==(left?1:0));
        if(!active && b.outfit>0)return;
        var item=off?p.getOffHandStack():p.getMainHandStack();
        if(item.isEmpty() || item.hasNbt() && item.getNbt().getInt("CustomModelData")==1000+b.w)return;
        if(!active && !off && (b.seq!=0 || SceneDirector.embodied(p)))return;
        stack.push();
        var matrix=b.bones.bind[left?PlayerBones.LHAND:PlayerBones.RHAND];
        var entry=stack.peek();entry.getPositionMatrix().mul(matrix);entry.getNormalMatrix().mul(new Matrix3f(matrix));
        stack.translate(0,-.065,.03);
        stack.multiply(RotationAxis.POSITIVE_X.rotationDegrees(-90));
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180));
        MinecraftClient.getInstance().getEntityRenderDispatcher().getHeldItemRenderer().renderItem(p,item,
                left?ModelTransformationMode.THIRD_PERSON_LEFT_HAND:ModelTransformationMode.THIRD_PERSON_RIGHT_HAND,left,stack,buffers,light);
        stack.pop();
    }
    public static boolean render(Entity e,double x,double y,double z,float delta,MatrixStack stack,VertexConsumerProvider buffers){
        if(!(e instanceof AbstractClientPlayerEntity p))return false;
        var client=MinecraftClient.getInstance();
        if(SceneOptions.current.skeleton && p==client.getCameraEntity()
                && !client.gameRenderer.getCamera().isThirdPerson())return true;
        if(MeditationStage.render(p,x,y,z,delta,stack,buffers))return true;
        Body b=BODIES.get(p);
        if(b==null || !b.update(p,delta,false))return false;
        var mc=MinecraftClient.getInstance();var dispatcher=mc.getEntityRenderDispatcher();
        int light=dispatcher.getLight(p,delta);
        Vec3d anchor=b.anchor=new Vec3d(MathHelper.lerp(delta,p.lastRenderX,p.getX()),
                MathHelper.lerp(delta,p.lastRenderY,p.getY()),MathHelper.lerp(delta,p.lastRenderZ,p.getZ()));
        b.drawAt=SceneDirector.time();
        stack.push();
        stack.translate(anchor.x-x,anchor.y-y,anchor.z-z);
        stack.push();
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-b.yaw));
        b.bones.paint(p,stack,buffers,light,false,b.outfit>0);
        held(p,b,stack,buffers,light,false);held(p,b,stack,buffers,light,true);
        stack.pop();
        if(dispatcher.getRenderer(p) instanceof NameAccess info && info.douluo$canName(p))
            info.douluo$label(p,p.getDisplayName(),stack,buffers,light);
        stack.pop();
        return true;
    }
    static void mesh(SceneFrame ctx){
        if(BODIES.isEmpty() || !SceneOptions.current.skeleton)return;
        var mc=MinecraftClient.getInstance();float dt=ctx.tickDelta();
        try(var batch=new FacetBatch(ctx,false)){
            for(var en:BODIES.entrySet()){
                var b=en.getValue();var p=en.getKey();
                if(p==null || b.drawAt!=SceneDirector.time() || b.binder==null || p.isInvisible()
                        || p==mc.player && !ctx.camera().isThirdPerson())continue;
                b.drawAt=-1;
                var pos=b.anchor.subtract(ctx.camera().getPos());
                var base=new Matrix4f().translation((float)pos.x,(float)pos.y,(float)pos.z).rotateY(-b.yaw*PlayerBones.DEG);
                b.bones.ornaments=MantleStage.bind(p,b.anchor,b.yaw,b.bones,b.w,b.outfit,b.seq);
                var rig=b.binder.rig();
                if(rig!=null && (b.outfit!=0 || b.seq!=0))rig.equip(batch,base,b.bones,SceneDirector.time()+dt,false,b.using);
            }
        }
    }
    public static boolean first(AbstractClientPlayerEntity p,float dt,MatrixStack stack,VertexConsumerProvider.Immediate buffers,int light){
        if(SceneOptions.current.skeleton && MeditationStage.sitting(p))return true;
        if(!SceneOptions.current.arms || !MinecraftClient.isHudEnabled() || !SceneOptions.current.skeleton || p.isSleeping())return false;
        if(!inBattle(p) && (p.isUsingSpyglass() || p.getMainHandStack().isOf(Items.FILLED_MAP) ||
                p.getOffHandStack().isOf(Items.FILLED_MAP)))return false;
        Body b=BODIES.get(p);if(b==null || !b.update(p,dt,true))return false;
        stack.push();
        stack.translate(0,-1.446,-.158);
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180));
        stack.scale(.85f,.85f,.85f);
        var rig=(b.outfit!=0 || b.seq!=0)?b.binder.rig():null;
        boolean clawFirst=rig!=null && rig.isClaw();
        // 兽武魂利爪：跳过原版皮肤手臂，只画骨骼利爪，防止被皮肤手臂/旧取景挡住。
        if(!clawFirst)b.bones.paint(p,stack,buffers,light,true,b.outfit>0);
        else b.bones.paint(p,stack,buffers,light,true,true,true);
        held(p,b,stack,buffers,light,false);held(p,b,stack,buffers,light,true);
        buffers.draw();
        if(rig!=null && !Tessellator.getInstance().getBuffer().isBuilding()){
            try(var batch=new FacetBatch(stack.peek().getPositionMatrix())){
                rig.equip(batch,FIRST_IDENTITY,b.bones,SceneDirector.time()+dt,true,b.using);
            }
        }
        if(b.outfit>0 || b.seq!=0 || MantleStage.eating(p))
            CelestialStage.firstPerson(stack.peek().getPositionMatrix(),p,b.bones,b.w,b.seq,b.using,dt);
        stack.pop();
        return true;
    }
    private static final Matrix4f FIRST_IDENTITY=new Matrix4f();
    private PlayerStage(){}
}
