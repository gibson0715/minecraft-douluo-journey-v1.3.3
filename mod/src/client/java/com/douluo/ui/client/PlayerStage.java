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
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.item.ArmorItem;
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
        final MartialRig rig;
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
            }
            rig=MartialRig.model("spirit_"+key);
        }
    }
    private static final Map<Integer,Binder> BINDERS=new HashMap<>();
    private static final Map<AbstractClientPlayerEntity,Body> BODIES=new WeakHashMap<>();
    private static final class Body {
        final PlayerBones bones=new PlayerBones();
        final float[] pose=new float[38],last=new float[38],handKey=new float[38];
        final GripSolver grip=new GripSolver();
        int w,seq,at,freeze,paused,until,outfit,drawAt=-1;
        float yaw,flightLean;
        boolean allowed,begin;
        Binder binder;
        boolean setup(int wid){
            if(wid<1 || wid>16)return false;
            if(wid!=w){
                if(!BINDERS.containsKey(wid)){
                    try{BINDERS.put(wid,new Binder(wid));}
                    catch(IOException|RuntimeException ex){
                        LoggerFactory.getLogger("douluoui/body").warn("读取武魂骨架失败 {}",wid,ex);
                        BINDERS.put(wid,null);
                    }
                }
                w=wid;binder=BINDERS.get(w);
                seq=0;begin=false;freeze=paused=0;
            }
            return binder!=null;
        }
        float elapsed(float delta){
            int now=SceneDirector.time();
            return Math.max(0,now-at-paused+Math.max(0,freeze-now)+(freeze>now?0:delta));
        }
        void begin(int wid,int motion){
            if(!setup(wid) || !binder.data.containsKey(motion))return;
            if(motion==-7 && seq!=-5)return;
            if(motion==-12 && seq!=0)return;
            if(motion==-5 && seq==-5)return;
            System.arraycopy(pose,0,last,0,pose.length);
            at=SceneDirector.time();seq=motion;paused=freeze=0;
        }
        boolean update(AbstractClientPlayerEntity p,float dt,boolean first){
            if(FlightStage.flying(p) && p.isAlive() && !p.isSpectator() && !p.isInvisible() && !p.hasVehicle() && !p.isFallFlying()){
                // V1.4.0 御气飞行：独立于战斗骨架的滑翔姿态，速度越快身体越前倾，双臂后掠，腿随气流后摆。
                w=FlightStage.wid(p);
                float speed=Math.max(FlightStage.speed(p),
                        (float)p.getVelocity().horizontalLength());
                float glide=MathHelper.clamp((speed-0.12f)/0.95f,0f,1f);
                flightLean=MathHelper.lerp(MathHelper.clamp(dt*0.14f,0f,1f),flightLean,glide);
                float t=SceneDirector.time()+dt;
                float sway=MathHelper.sin(t*0.13f)*2.4f;
                Arrays.fill(pose,0f);
                if(first){
                    // 第一人称：只显示向前下方伸展的双臂与灵装袖口，避免整只人物倾斜挡住镜头。
                    pose[6]=-30f;pose[9]=-30f;pose[7]=-10f;pose[10]=10f;pose[8]=-12f;pose[11]=12f;
                    pose[24]=pose[25]=24f;pose[30]=pose[33]=14f;
                    yaw=MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw);
                    bones.solve(pose,PlayerBones.slim(p),0,0,0,true);
                    return true;
                }
                float g=flightLean;
                float body=MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw);
                float head=MathHelper.lerpAngleDegrees(dt,p.prevHeadYaw,p.headYaw);
                float turn=MathHelper.wrapDegrees(head-body);
                yaw=body+.7f*turn;
                pose[0]=-26f+sway*.45f;                 // 抬头看路
                pose[1]=0;pose[2]=0;
                pose[3]=-9f;pose[4]=sway*.28f;pose[5]=0;
                pose[18]=17f+41f*g;                     // 悬停较直、前冲俯身
                pose[19]=0;pose[20]=0;
                float arm=24f+58f*g;
                pose[6]=arm-5f+sway;pose[7]=-9f-5f*g;pose[8]=-12f-8f*g;
                pose[9]=arm-2f-sway;pose[10]=9f+5f*g;pose[11]=12f+8f*g;
                pose[24]=18f+16f*g;pose[25]=18f+16f*g;
                pose[12]=3f+8f*g+sway*.5f;pose[13]=-2f;pose[14]=-4f;
                pose[15]=1f+2f*g-sway*.5f;pose[16]=2f;pose[17]=4f;
                pose[26]=10f+18f*g;pose[27]=10f+24f*g;
                pose[36]=-12f;pose[37]=-12f;
                pose[30]=18f+14f*g;pose[33]=15f+12f*g;
                pose[21]=0f;pose[22]=-2f+MathHelper.sin(t*.11f)*1.2f;pose[23]=0f;
                bones.solve(pose,PlayerBones.slim(p),p.getPitch(dt),turn*(1-.7f),0,false);
                return true;
            }
            if(binder==null || !allowed || !SceneOptions.current.skeleton || !p.isAlive() || p.isSpectator() ||
                    p.isInvisible() || p.hasVehicle() || p.isUsingItem() || p.isFallFlying() || p.isSwimming() ||
                    p.getPose()!=EntityPose.STANDING && p.getPose()!=EntityPose.CROUCHING)return false;
            if((outfit==0 || until<=SceneDirector.time()) && seq==0)return false;
            if(seq==0 && !SceneDirector.embodied(p) && !p.getMainHandStack().isEmpty()){
                var tag=p.getMainHandStack().getNbt();
                if(tag==null || tag.getInt("CustomModelData")!=1000+w)return false;
            }
            float t=elapsed(dt);
            float age=SceneDirector.time()+dt;
            float speed=MathHelper.clamp(p.limbAnimator.getSpeed(dt)*1.54f,0,1);
            float phase=p.limbAnimator.getPos(dt)*1.65f;
            Motion motion=binder.data.get(seq);
            if(seq==0){
                binder.data.get(-10).sample(pose,age%60,1);
                binder.data.get(-11).sample(pose,phase%16,speed);
            }else{
                if(motion==null)return false;
                motion.sample(pose,t,1);
                if(t<1.85f && begin && seq!=-5 && seq!=-6)blend(last,1-t/1.85f);
                float rest=MathHelper.clamp((t-motion.length+2.2f)/3.2f,0,1);
                if(seq!=-5 && rest>0){
                    unwind();
                    binder.data.get(-10).sample(pose,age%60,rest);
                    binder.data.get(-11).sample(pose,phase%16,speed*rest);
                }
            }
            begin=true;
            float body=MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw);
            float head=MathHelper.lerpAngleDegrees(dt,p.prevHeadYaw,p.headYaw);
            float turn=MathHelper.wrapDegrees(head-body);
            float aim=seq==0?.55f:.92f;
            yaw=(body+aim*turn);
            if(first){
                System.arraycopy(pose,0,handKey,0,pose.length);
                // Anchor both shoulders below the eye. Root spins are shown by the world rig only.
                handKey[18]=handKey[19]=handKey[20]=handKey[21]=handKey[22]=handKey[23]=0;
                handKey[3]*=.38f;handKey[4]*=.34f;handKey[5]*=.4f;
                for(int k=6;k<12;k+=3){
                    float right=k==6?1:-1;
                    handKey[k]=MathHelper.clamp(-51+handKey[k]*.35f,-101,-35);
                    handKey[k+1]=MathHelper.clamp(.34f*handKey[k+1]+right*4,-32,32);
                    handKey[k+2]*=.48f;
                }
                handKey[24]*=.47;handKey[25]*=.47;
                if(w==1 || w==5 || w==6){
                    handKey[30]=MathHelper.clamp(handKey[30]+7,-38,38);
                    handKey[31]=MathHelper.clamp(handKey[31]+9,-18,35);
                }
            }
            var key=first?handKey:pose;
            float pitch=first?0:p.getPitch(dt);
            bones.solve(key,PlayerBones.slim(p),pitch,first?0:turn*(1-aim),p.isSneaking()?1:0,first);
            grip.apply(bones.bind,w,seq,t,pitch,first,key);
            if(!first && seq>=-4 && seq<=-1)BasicTrails.trace(p,w,-seq,at,dt,bones,yaw);
            return true;
        }
        void unwind(){
            for(int k=18;k<=19;k++)pose[k]=MathHelper.wrapDegrees(pose[k]);
        }
        void blend(float[] v,float amount){
            for(int i=0;i<38;i++)pose[i]=MathHelper.lerp(amount,pose[i],v[i]);
        }
    }
    private static final EquipmentSlot[] EQUIPMENT={EquipmentSlot.HEAD,EquipmentSlot.CHEST,EquipmentSlot.LEGS,EquipmentSlot.FEET};
    private static final Set<String> MATERIALS=Set.of("leather","chainmail","gold","iron","diamond","netherite","turtle");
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
                if(w==0 && !BODIES.containsKey(p))return;
                Body layer=body(p);
                layer.outfit=w;layer.until=SceneDirector.time()+48;
                if(w!=0)layer.setup(w);
            });
        });
    }
    static void reset(){BINDERS.clear();BODIES.clear();Shoulder.reset();RingStage.reset();}
    static void ensureFlight(AbstractClientPlayerEntity p){body(p);}
    private static Body body(AbstractClientPlayerEntity p){return BODIES.computeIfAbsent(p,k->new Body());}
    static void start(AbstractClientPlayerEntity p,int w,int pose){
        if(SceneOptions.current.skeleton && p!=null){Body b=body(p);b.allowed=true;b.begin(w,pose);}
    }
    static void pause(AbstractClientPlayerEntity p,int t){
        Body b=BODIES.get(p);
        if(b!=null && SceneOptions.current.hitStop && b.seq!=0){
            int now=SceneDirector.time();b.paused+=Math.max(0,now+t-Math.max(now,b.freeze));b.freeze=now+t;
        }
    }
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
            if(p==null || p.isRemoved() || p.getWorld()!=mc.world || !p.isAlive() || (b.binder==null && !FlightStage.flying(p))){it.remove();continue;}
            boolean flight=FlightStage.flying(p);
            if(!flight && b.seq!=0 && b.seq!=-5 && b.elapsed(0)>b.binder.data.get(b.seq).length+1)b.seq=0;
            if(!flight && b.seq==-5 && now-b.at>350 && p!=mc.player)b.seq=0;
            if(!flight && b.seq==0 && (now>b.until || b.outfit==0)){it.remove();continue;}
            b.allowed=p==mc.player || p.squaredDistanceTo(mc.player)<32*32 && ++others<=FrameBudget.extras()+2;
        }
    }
    private static void held(AbstractClientPlayerEntity p,Body b,MatrixStack stack,VertexConsumerProvider buffers,int light,boolean left){
        // V1.4.0：武魂外显（附体/真身/战斗姿态/御气飞行）期间不叠加主副手物品与原版盔甲层，防止挡住武魂模型。
        if(b.outfit>0 || FlightStage.flying(p))return;
        var item=left?p.getOffHandStack():p.getMainHandStack();
        if(item.isEmpty() || !left && item.hasNbt() && item.getNbt().getInt("CustomModelData")==1000+b.w)return;
        if(!left && (b.seq!=0 || SceneDirector.embodied(p)))return;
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
        int light=dispatcher.getLight(p,delta);Vec3d anchor=p.getLerpedPos(delta);
        b.drawAt=SceneDirector.time();
        stack.push();
        stack.translate(anchor.x-x,anchor.y-y,anchor.z-z);
        stack.push();
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-b.yaw));
        b.bones.paint(p,stack,buffers,light,false,b.outfit>0||FlightStage.flying(p));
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
                if(p==null || b.drawAt!=SceneDirector.time() || b.binder==null || b.binder.rig==null || p.isInvisible()
                        || p==mc.player && !ctx.camera().isThirdPerson())continue;
                var pos=p.getLerpedPos(dt).subtract(ctx.camera().getPos());
                var base=new Matrix4f().translation((float)pos.x,(float)pos.y,(float)pos.z).rotateY(-b.yaw*PlayerBones.DEG);
                b.binder.rig.equip(batch,base,b.bones,SceneDirector.time()+dt,false);
            }
        }
    }
    public static boolean first(AbstractClientPlayerEntity p,float dt,MatrixStack stack,VertexConsumerProvider.Immediate buffers,int light){
        if(SceneOptions.current.skeleton && MeditationStage.sitting(p))return true;
        if(!SceneOptions.current.arms || !p.getOffHandStack().isEmpty() || !MinecraftClient.isHudEnabled() || !SceneOptions.current.skeleton)return false;
        Body b=BODIES.get(p);if(b==null || !b.update(p,dt,true))return false;
        stack.push();
        stack.translate(0,-1.446,-.158);
        stack.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180));
        stack.scale(.85f,.85f,.85f);
        b.bones.paint(p,stack,buffers,light,true,b.outfit>0||FlightStage.flying(p));
        buffers.draw();
        if(b.binder.rig!=null && !Tessellator.getInstance().getBuffer().isBuilding()){
            try(var batch=new FacetBatch(stack.peek().getPositionMatrix())){
                b.binder.rig.equip(batch,new Matrix4f(),b.bones,SceneDirector.time()+dt,true);
            }
        }
        stack.pop();
        return true;
    }
    private PlayerStage(){}
}
