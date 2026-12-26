package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.douluo.ui.CombatEvents;
import com.douluo.ui.DouluoUiMod;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import com.mojang.blaze3d.systems.RenderSystem;
import org.joml.Matrix4f;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.fabricmc.fabric.api.resource.ResourceManagerHelper;
import net.fabricmc.fabric.api.resource.SimpleSynchronousResourceReloadListener;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.resource.ResourceManager;
import net.minecraft.resource.ResourceType;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.util.*;

/** All packet data is copied before hopping from Netty to the render thread. */
public final class SceneDirector {
    private record Cast(UUID player,int start,CombatBook.Skill skill,MotionClip clip,Vec3d origin,
                        Vec3d end,float yaw,boolean form,boolean owner) {}
    private record Form(int wid,int start,int refreshed,int until,SoulPoints points) {}
    private static final List<Cast> CASTS = new ArrayList<>();
    private static final Map<UUID, Form> FORMS = new LinkedHashMap<>();
    private static final Map<Integer,SoulPoints> MODELS = new HashMap<>();
    private static ClientWorld lastWorld;
    private static int ticks;
    private static boolean dense;

    private SceneDirector() {}
    static boolean embodied(AbstractClientPlayerEntity p){return FORMS.containsKey(p.getUuid());}
    static int time() { return ticks; }
    static Vec3d vec(PacketByteBuf b) { return new Vec3d(b.readDouble(),b.readDouble(),b.readDouble()); }
    static void init() {
        SceneOptions.init();
        FlightStage.init();
        LightBatch.init();SpiritSurfaces.init(); FacetBatch.init();AvatarPlume.init();RingStage.init();MeditationStage.init();LeadStage.init();
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.CAST_CHANNEL,(c,h,b,r) -> {
            int entity=b.readVarInt(),wid=b.readVarInt(),slot=b.readVarInt();
            if(wid<1 || wid>16 || slot<1 || slot>10) return;
            if(!b.isReadable()) {
                c.execute(() -> {
                    if(c.world!=null && c.world.getEntityById(entity) instanceof AbstractClientPlayerEntity p)
                        SkillAnimPlayer.play(p,wid,slot,SceneOptions.current.arms);
                });
                return;
            }
            UUID player=b.readUuid();
            Vec3d origin=vec(b),end=vec(b);
            float yaw=b.readFloat();
            boolean form=b.readBoolean();
            c.execute(() -> cast(c,entity,player,wid,slot,origin,end,yaw,form));
        });
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.BONE,(c,h,b,r)->{
            int entity=b.readVarInt();UUID user=b.readUuid();
            int w=b.readUnsignedByte(),part=b.readUnsignedByte(),q=b.readUnsignedByte();
            Vec3d origin=vec(b);float yaw=b.readFloat();
            if(w<1 || w>16 || part>5 || q<1 || q>5 || !Float.isFinite(yaw) || !Double.isFinite(origin.lengthSquared()))return;
            c.execute(()->{
                if(c.world==null || !(c.world.getEntityById(entity) instanceof AbstractClientPlayerEntity p)
                        || !p.getUuid().equals(user))return;
                boolean self=p==c.player;
                SkillAnimPlayer.action(p,w,13+part,self && SceneOptions.current.arms);
                SpiritSurfaces.bone(part,q,origin,yaw,self);
            });
        });
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.FORM,(c,h,b,r) -> {
            UUID id=b.readUuid();
            int wid=b.readVarInt(),remain=b.readVarInt();
            c.execute(() -> form(id,wid,remain));
        });
        ResourceManagerHelper.get(ResourceType.CLIENT_RESOURCES).registerReloadListener(
            new SimpleSynchronousResourceReloadListener() {
                @Override public Identifier getFabricId(){return new Identifier("douluoui","motion");}
                @Override public void reload(ResourceManager manager) {
                    MotionClip.clear();PhotonLayer.afterReload();
                    SkillAnimPlayer.clear();PlayerStage.reset();MeditationStage.clear();LooseRings.clear();LeadStage.clear();PhotonLayer.clear();SpiritSurfaces.clear();
                    FlightStage.clear();
                    MartialRig.clear();
                    MODELS.clear();AvatarPlume.reset();
                    FORMS.clear();
                }
            });
        ClientPlayConnectionEvents.DISCONNECT.register((handler,c) -> reset());
        ClientTickEvents.END_CLIENT_TICK.register(c -> {
            if(c.world!=lastWorld){ reset();lastWorld=c.world; }
            PhotonLayer.prepare(c);
            if(c.world==null || c.isPaused())return;
            ticks++;
            CASTS.removeIf(f -> ticks-f.start>=f.clip.length);
            FORMS.entrySet().removeIf(e -> ticks>e.getValue().until || ticks-e.getValue().refreshed>43);
            SkillAnimPlayer.tick();PlayerStage.tick();FlightStage.tick(c);MeditationStage.tick();LooseRings.tick();LeadStage.tick();PhotonLayer.tick();SpiritSurfaces.tick();
            CombatInput.tick(c);
            StatusScene.tick(c);
            BossStage.tick(c);
        });
        WorldRenderEvents.AFTER_TRANSLUCENT.register(SceneDirector::worldPass);
        HudRenderCallback.EVENT.register((dc,delta) -> {
            var c=MinecraftClient.getInstance();
            if(c.player==null || c.world==null || c.options.hudHidden || c.currentScreen!=null)return;
            CameraMotion.overlay(dc,delta);
            BossStage.hud(dc,delta);
            CombatInput.hud(dc,delta);
        });
        PlayerStage.init();
        CombatInput.init();
        BossStage.init();
        StatusScene.init();
    }
    private static void reset() {
        deferred=null; CASTS.clear(); FORMS.clear(); lastWorld=null; ticks=0;
        AvatarPlume.reset();CameraMotion.reset(); FrameBudget.reset(); SkillAnimPlayer.clear();PlayerStage.reset();MeditationStage.clear();LooseRings.clear();LeadStage.clear();PhotonLayer.clear();SpiritSurfaces.clear();
        FlightStage.clear();
        StatusScene.reset(); BossStage.reset(); CombatInput.reset();
    }
    private static void cast(MinecraftClient mc,int entity,UUID uuid,int wid,int slot,
                             Vec3d from,Vec3d to,float yaw,boolean form) {
        if(mc.world==null || mc.player==null || !(mc.world.getEntityById(entity) instanceof AbstractClientPlayerEntity p)
                || !p.getUuid().equals(uuid) || !Double.isFinite(from.lengthSquared()+to.lengthSquared()+yaw))return;
        boolean local=p==mc.player;
        CombatInput.cast(p);RingStage.call(p,slot);
        SkillAnimPlayer.play(p,wid,slot,local && SceneOptions.current.arms);
        CombatBook.Skill skill=CombatBook.skill(wid,slot);
        MotionClip clip=MotionClip.load(skill);
        if(clip==null)return;
        if(CASTS.size()>=48)CASTS.remove(CASTS.size()-1);
        SpiritSurfaces.cast(wid,skill,from,to,yaw,local);
        CASTS.add(local?0:CASTS.size(),new Cast(uuid,ticks,skill,clip,from,to,yaw,form,local));
        if(local && (slot>=7 || skill.damage().full()>=180)) {
            CameraMotion.kick(clip.active,slot==10?1.22:slot==7?1.0:slot>=9?.92:.64,
                    ((wid+slot)&1)*2-1,slot==7 || slot>=9 || skill.damage().full()>=280);
        }
    }
    private static void form(UUID id,int wid,int remaining) {
        if(wid<=0 || wid>16 || remaining<=0){FORMS.remove(id);return;}
        var points=spirit(wid);
        Form f=FORMS.get(id);
        int start=f==null||f.wid!=wid?ticks:f.start;
        FORMS.put(id,new Form(wid,start,ticks,ticks+Math.min(remaining,300),points));
    }
    static SoulPoints spirit(int wid){
        if(wid<1 || wid>16)return null;
        if(!MODELS.containsKey(wid)){
            var path=new Identifier("douluoui",String.format(Locale.ROOT,"forms/%02d.sdp",wid));
            try(var stream=MinecraftClient.getInstance().getResourceManager().open(path)){
                SoulPoints model=SoulPoints.read(stream);
                if(model.id!=wid)throw new IOException("Wrong spirit");
                MODELS.put(wid,model);
            }catch(IOException | RuntimeException ex){
                LoggerFactory.getLogger("douluoui/scene").warn("无法读取真身 {}",wid,ex);
                MODELS.put(wid,null);
            }
        }
        return MODELS.get(wid);
    }

    private static SceneFrame deferred;
    private static final Matrix4f projection=new Matrix4f(), eye=new Matrix4f();
    private static final net.minecraft.client.util.math.MatrixStack sceneStack=new net.minecraft.client.util.math.MatrixStack();

    // A shader pack can replace the colour buffer after AFTER_TRANSLUCENT.
    // Keep just the original view, then draw once after that composite, before hand depth is cleared.
    private static void worldPass(WorldRenderContext context){
        deferred=null;
        if(context.world()==null || context.matrixStack()==null)return;
        if(!FrameBudget.iris()){
            render(new SceneFrame(context.world(),context.matrixStack(),context.camera(),context.tickDelta()));
            return;
        }
        sceneStack.peek().getPositionMatrix().set(context.matrixStack().peek().getPositionMatrix());
        eye.set(RenderSystem.getModelViewMatrix());
        projection.set(RenderSystem.getProjectionMatrix());
        deferred=new SceneFrame(context.world(),sceneStack,context.camera(),context.tickDelta());
    }
    public static void composite(){
        SceneFrame frame=deferred;
        deferred=null;
        if(frame==null)return;
        var client=MinecraftClient.getInstance();
        if(frame.world()!=client.world || client.player==null)return;
        var stack=RenderSystem.getModelViewStack();
        var original=new Matrix4f(RenderSystem.getProjectionMatrix());
        var sorting=RenderSystem.getVertexSorting();
        stack.push();
        try{
            client.getFramebuffer().beginWrite(true);
            stack.peek().getPositionMatrix().set(eye);
            RenderSystem.applyModelViewMatrix();
            RenderSystem.setProjectionMatrix(projection,sorting);
            render(frame);
        }finally{
            stack.pop();RenderSystem.applyModelViewMatrix();
            RenderSystem.setProjectionMatrix(original,sorting);
        }
    }

    private static void render(SceneFrame ctx) {
        if(ctx.world()==null || ctx.matrixStack()==null)return;
        var mc=MinecraftClient.getInstance();
        if(mc.player==null || ctx.world()!=mc.world)return;
        int budget=FrameBudget.start(mc);
        float delta=ctx.tickDelta();
        GroundImprint.draw(ctx);
        BossStage.mesh(ctx);
        PlayerStage.mesh(ctx);
        StatusScene.mesh(ctx);
        RingStage.draw(ctx,null);MeditationStage.draw(ctx,null);LooseRings.draw(ctx,null);LeadStage.draw(ctx,null);
        AvatarPlume.idle();
        Form local=FORMS.get(mc.player.getUuid());
        dense=local!=null && AvatarPlume.render(ctx,mc.player,local.points,ticks+delta-local.start,
                Math.max(0,1-(local.until-ticks-delta)/12));
        SpiritSurfaces.render(ctx);
        try (LightBatch fx=new LightBatch(ctx,budget)){
            boolean self=false;
            for(Cast cast:CASTS)if(cast.owner){self=true;break;}
            int layered=SpiritSurfaces.allowance(budget);
            int keepLocal=layered+(self?budget/4:0)+(FORMS.containsKey(mc.player.getUuid())?budget/5:0);
            fx.reserve(keepLocal);
            BossStage.draw(fx,delta);
            CombatInput.draw(fx,delta);
            StatusScene.draw(fx,delta);
            fx.reserve(layered+(FORMS.containsKey(mc.player.getUuid())?budget/5:0));
            int visible=0;
            for(int group=0;group<=1;group++)for(Cast c:CASTS) {
                if(c.owner!=(group==0))continue;
                if(!c.owner && ++visible>FrameBudget.extras())break;
                if(fx.left()<=0)break;
                double d=fx.camera.squaredDistanceTo(c.origin);
                if(!c.owner && d>64*64)continue;
                int count=Math.min(fx.left(),c.owner?budget/2:budget/(d>28*28?12:5));
                double gain=(c.form?1.12:1)*(c.owner?1:d>24*24?.54:.78);
                c.clip.draw(fx,c.origin,c.yaw,c.end,c.skill.geometry().travel()||c.skill.geometry().shape().equals("友"),
                        ticks+delta-c.start,count,gain);
            }
            fx.reserve(layered);
            drawForm(fx,mc.player,delta,budget/2);
            GroundImprint.sparks(fx,delta);
            fx.reserve(0);
            SpiritSurfaces.sparks(fx,delta);
            RingStage.draw(ctx,fx);MeditationStage.draw(ctx,fx);LooseRings.draw(ctx,fx);LeadStage.draw(ctx,fx);
            int allies=0;
            for(var p:mc.world.getPlayers()){
                if(fx.left()<300)break;
                if(p!=mc.player && !p.isInvisibleTo(mc.player) && fx.camera.squaredDistanceTo(p.getPos())<48*48 && FORMS.containsKey(p.getUuid()) && ++allies<=FrameBudget.extras())
                    drawForm(fx,p,delta,budget/5);
            }
            FrameBudget.finish(fx.left());
        }
    }
    private static void drawForm(LightBatch fx,AbstractClientPlayerEntity p,float delta,int limit) {
        Form f=FORMS.get(p.getUuid());
        if(f==null || f.points==null || fx.left()<256 || !p.isAlive() || p.isInvisible() || p.isSpectator())return;
        double age=ticks+delta-f.start, fade=Math.max(0,1-(f.until-ticks-delta)/12);
        Vec3d pos=p.getLerpedPos(delta);
        double rot=Math.toRadians(MathHelper.lerpAngleDegrees(delta,p.prevBodyYaw,p.bodyYaw));
        double s=Math.sin(rot),c=Math.cos(rot);
        double baseY=pos.y+2.82+Math.sin(age*.09)*.065;
        boolean accents=dense && p==MinecraftClient.getInstance().player;
        int count=Math.min(fx.left(),accents?Math.min(1320,limit):limit);
        double radius=accents?.046:Math.min(.12,.038*Math.sqrt(8192./count));
        f.points.draw(age,Math.min(1,(age+.5)/11),fade,count,(x,y,z,r,g,b,light,size,bone)-> {
            double depth=z-1.56;
            int rgb=((int)(255*r)<<16)|((int)(255*g)<<8)|(int)(255*b);
            fx.dot(pos.x-x*c-depth*s,baseY+y,pos.z-x*s+depth*c,radius*size,rgb,light*(accents?.37:.72));
        });
    }
}
