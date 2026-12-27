package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.block.Blocks;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.VertexFormats;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.entity.EntityType;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import org.joml.Matrix4f;
import org.slf4j.LoggerFactory;

import static java.lang.Math.*;

/** Reliefs sit on authored masonry. Never place a block or an extra hitbox. */
final class CarvedStone {
    private static final String TIDES="architecture/tides.dlb", SEAL="architecture/seal.dlb",
            REGALIA="architecture/regalia.dlb", HAFT="architecture/haft.dlb", BLADE="architecture/blade.dlb";
    private static final Vec3d SEA=new Vec3d(-3849.5,118,229.5), HALL=new Vec3d(3584.5,101,891.5),
            ALTAR=new Vec3d(-95.5,-17,115.5);
    private static final BlockPos PEARL=new BlockPos(-3844,135,221), GATE=new BlockPos(3596,105,894);
    private static final Identifier TRIAL=new Identifier("douluo","seagod_realm");
    private static final Box SOCKET=new Box(ALTAR,ALTAR).expand(.06);
    private static ShaderProgram shader;
    private static boolean sea,hall,trial,grip,blocked;
    private static int pull=-1000;

    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(r->r.register(new Identifier("douluoui","carving"),
                VertexFormats.POSITION_COLOR,s->shader=s));
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.UNSEAL,(c,h,b,r)->{
            boolean self=b.readBoolean();
            c.execute(()->{
                if(c.world==null || !TRIAL.equals(c.world.getRegistryKey().getValue()))return;
                if(SceneDirector.time()-pull<15)return;
                pull=SceneDirector.time();
                trial=true;grip=false;
                FacetArchive.request(BLADE);
                if(self)CameraMotion.kick(14,.82,1,true);
            });
        });
    }

    static void reset(){
        sea=hall=trial=grip=blocked=false;
        pull=-1000;
    }
    private static boolean loaded(ClientWorld world,BlockPos pos){
        return world.getChunkManager().isChunkLoaded(pos.getX()>>4,pos.getZ()>>4);
    }

    static void tick(MinecraftClient mc){
        if(blocked || mc.player==null || mc.world==null || SceneDirector.time()%5!=0)return;
        var w=mc.world;
        var at=mc.player.getPos();
        boolean main=w.getRegistryKey().equals(World.OVERWORLD);
        sea=main && SEA.squaredDistanceTo(at)<25600 && loaded(w,PEARL) && w.getBlockState(PEARL).isOf(Blocks.GOLD_BLOCK);
        hall=main && HALL.squaredDistanceTo(at)<25600 && loaded(w,GATE) && w.getBlockState(GATE).isOf(Blocks.CHISELED_POLISHED_BLACKSTONE);
        trial=TRIAL.equals(w.getRegistryKey().getValue()) && ALTAR.squaredDistanceTo(at)<9216;
        if(sea){FacetArchive.request(TIDES);FacetArchive.request(SEAL);}
        if(hall)FacetArchive.request(REGALIA);
        if(trial){
            grip=!w.getEntitiesByType(EntityType.INTERACTION,SOCKET,e->e.squaredDistanceTo(ALTAR)<.01).isEmpty();
            if(grip)FacetArchive.request(HAFT);
            if(grip || SceneDirector.time()-pull<56)FacetArchive.request(BLADE);
        }else grip=false;
    }
    private static float ramp(double a,double b,double x){
        double t=min(1,max(0,(x-a)/(b-a)));
        return (float)(t*t*(3-2*t));
    }
    private static void draw(String file,Matrix4f view,Vec3d eye,Vec3d origin,float day,float alpha,float gold,float spin,float t){
        float fade=1-ramp(120,155,origin.distanceTo(eye));
        if(fade*alpha<.008f)return;
        var book=FacetArchive.get(file);
        if(book==null || book.get(0)==null)return;
        shader.getUniform("Carve").set(day,fade*alpha,gold,t);
        Matrix4f matrix=new Matrix4f(view).translate((float)(origin.x-eye.x),(float)(origin.y-eye.y),
                (float)(origin.z-eye.z)).rotateY(spin);
        book.get(0).draw(matrix,shader);
    }

    static void render(SceneFrame ctx){
        if(blocked || shader==null || !(sea||hall||trial))return;
        float age=SceneDirector.time()-pull+ctx.tickDelta();
        if(!sea && !hall && !grip && age>=56)return;
        var old=RenderSystem.getShader();
        try(var saved=new FacetArchive.Bindings()){
            RenderSystem.enableDepthTest();RenderSystem.depthMask(true);
            RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            RenderSystem.setShader(()->shader);
            Matrix4f view=new Matrix4f(RenderSystem.getModelViewMatrix()).mul(ctx.matrixStack().peek().getPositionMatrix());
            Vec3d eye=ctx.camera().getPos();
            float t=(SceneDirector.time()%4096+ctx.tickDelta())*.05f;
            float day=(1-ctx.world().getAmbientDarkness()*.075f)*(1-.26f*ctx.world().getRainGradient(ctx.tickDelta()));
            if(sea){
                draw(TIDES,view,eye,SEA,day,1,0,0,t);
                draw(SEAL,view,eye,SEA.add(0,4,-32),.24f,1,0,0,t);
            }
            if(hall)draw(REGALIA,view,eye,HALL,day,1,0,0,t);
            if(!trial)return;
            if(age>=56){
                if(grip)draw(HAFT,view,eye,ALTAR,.63f,1,0,0,t);
            }else if(age>=0){
                float rise=ramp(2,32,age), blast=ramp(8,24,age), lift=ramp(34,56,age);
                draw(BLADE,view,eye,ALTAR.add(0,-2.27+2.56*rise+1.12*lift,0),.65f+blast*.31f,
                    1-ramp(44,56,age),blast,1.54f*rise+.42f*lift,t);
            }
        }catch(RuntimeException ex){
            blocked=true;
            LoggerFactory.getLogger("Douluo/Relief").warn("Monument pass suspended until reload.",ex);
        }finally{
            RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.depthMask(true);RenderSystem.enableDepthTest();
            RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();
        }
    }
    private CarvedStone(){}
}
