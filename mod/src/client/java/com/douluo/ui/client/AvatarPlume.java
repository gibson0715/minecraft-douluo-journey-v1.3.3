package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.gl.VertexBuffer;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import org.joml.Matrix4f;

/**
 * The summoner's body of light stays on the GPU. Only time and the root matrix change.
 * Reserve the ordinary light batch for moving glints, remote silhouettes and gameplay cues.
 */
final class AvatarPlume {
    private static ShaderProgram shader;
    private static VertexBuffer mesh;
    private static SoulPoints owner;
    private static int touched,lastBuild=-900;
    private static boolean failed;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(event->event.register(
                new Identifier("douluoui","plume"),VertexFormats.POSITION_COLOR_TEXTURE,s->shader=s));
    }
    static void reset(){
        if(!RenderSystem.isOnRenderThread()){
            RenderSystem.recordRenderCall(AvatarPlume::reset);return;
        }
        release();lastBuild=-900;failed=false;
    }
    static void idle(){
        if(mesh!=null && (FrameBudget.pressured() || SceneDirector.time()-touched>120))release();
    }
    private static void release(){
        if(mesh!=null)mesh.close();
        owner=null;mesh=null;
    }
    private static void compile(SoulPoints f){
        release();
        var data=Tessellator.getInstance().getBuffer();
        data.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE);
        for(int i=0;i<f.count;i++){
            float x=f.attribute(i,0),y=f.attribute(i,1),z=f.attribute(i,2);
            int r=(int)(f.attribute(i,3)*255),g=(int)(f.attribute(i,4)*255),b=(int)(f.attribute(i,5)*255);
            int energy=Math.min(255,Math.round(f.attribute(i,6)*145));
            float code=f.attribute(i,8)+f.attribute(i,9)*.48f;
            float size=f.attribute(i,7);
            for(int n=0;n<4;n++)data.vertex(x,y,z).color(r,g,b,energy).texture(code,size).next();
        }
        var built=data.end();
        mesh=new VertexBuffer(VertexBuffer.Usage.STATIC);
        mesh.bind();
        mesh.upload(built);
        owner=f;
        lastBuild=SceneDirector.time();
    }
    static boolean render(SceneFrame ctx,AbstractClientPlayerEntity p,SoulPoints shape,double age,double fade){
        if(shader==null || shape==null || failed || FrameBudget.critical() || FrameBudget.pressured() ||
                FrameBudget.tier<1 || !p.isAlive() || p.isSpectator() || p.isInvisible() || fade>=1)return false;
        int tick=SceneDirector.time();
        if(owner!=shape && tick-lastBuild<5)return false;
        float dt=ctx.tickDelta();
        var pos=p.getLerpedPos(dt).subtract(ctx.camera().getPos());
        double a=Math.toRadians(MathHelper.lerpAngleDegrees(dt,p.prevBodyYaw,p.bodyYaw));
        var m=new Matrix4f(RenderSystem.getModelViewMatrix()).mul(ctx.matrixStack().peek().getPositionMatrix())
            .translate((float)pos.x,(float)(pos.y+2.82+Math.sin(age*.09)*.065),(float)pos.z)
            .rotateY((float)-a).translate(0,0,-1.56f).scale(-1,1,1);
        var old=RenderSystem.getShader();
        try{
            BufferRenderer.resetCurrentVertexBuffer();
            if(owner!=shape)compile(shape);
            touched=tick;
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();RenderSystem.disableCull();
            RenderSystem.setShader(()->shader);
            float back=ctx.camera().isThirdPerson() && pos.lengthSquared()>4?1:.38f;
            shader.getUniformOrDefault("Rise").set((float)age,(float)Math.min(1,(age+.5)/11),(float)fade,(float)shape.id);
            shader.getUniformOrDefault("Opacity").set(back);
            mesh.bind();
            mesh.draw(m,RenderSystem.getProjectionMatrix(),shader);
            return true;
        }catch(RuntimeException | LinkageError ex){
            failed=true;release();
            org.slf4j.LoggerFactory.getLogger("douluoui/avatar").warn("真身改用逐帧粒子绘制",ex);
            return false;
        }finally{
            VertexBuffer.unbind();BufferRenderer.resetCurrentVertexBuffer();
            RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();
            RenderSystem.disableBlend();RenderSystem.depthMask(true);
        }
    }
    private AvatarPlume(){}
}
