package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.Framebuffer;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.gl.SimpleFramebuffer;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;
import org.slf4j.LoggerFactory;
import java.util.List;
import static java.lang.Math.*;

/**
 * Keep opaque spell surfaces out of the world's depth buffer. Bloom is measured from
 * the energy added by the spell alone, so quartz, clouds and the HUD stay unchanged.
 */
final class SpellLens {
    private static ShaderProgram lens;
    private static Framebuffer target;
    private static SimpleFramebuffer stage,hot,mist;
    private static boolean drawing,blocked,blur;
    private static int w,h,read,draw,last;
    private static final Matrix4f pv=new Matrix4f(),inv=new Matrix4f();
    private static final Vector4f screen=new Vector4f();
    private static final int[] saved=new int[4];

    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(r->r.register(
                new Identifier("douluoui","spell_lens"),VertexFormats.POSITION,s->lens=s));
    }
    static boolean active(){return drawing;}
    static int backdrop(){return drawing?target.getColorAttachment():0;}
    static void idle(){
        if(!drawing && stage!=null && (SceneDirector.time()-last>124 || FrameBudget.critical()))release();
    }
    static void reset(){
        blocked=false;SurfaceLight.reset();
        if(RenderSystem.isOnRenderThread())release();else RenderSystem.recordRenderCall(SpellLens::release);
    }
    private static void release(){
        if(stage!=null){stage.delete();stage=null;}
        if(hot!=null){hot.delete();hot=null;}
        if(mist!=null){mist.delete();mist=null;}
        target=null;
    }
    private static void save(){
        for(int i=0;i<4;i++)saved[i]=RenderSystem.getShaderTexture(i);
    }
    private static void restore(ShaderProgram old){
        for(int i=0;i<4;i++)RenderSystem.setShaderTexture(i,saved[i]);
        RenderSystem.setShader(()->old);
        RenderSystem.enableCull();RenderSystem.depthMask(true);RenderSystem.enableDepthTest();
        RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();
    }
    private static void returnToWorld(){
        GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,read);
        GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,draw);
        RenderSystem.viewport(0,0,w,h);
    }
    private static float smooth(double x){
        float a=(float)min(1,max(0,x));return a*a*(3-2*a);
    }
    static void begin(SceneFrame ctx,List<SpiritSurfaces.Cue> cues,boolean form){
        drawing=false;
        if(blocked || lens==null || FrameBudget.critical())return;
        SurfaceLight.start(ctx,cues);
        if(!form && cues.isEmpty() && !SurfaceLight.any())return;
        int clock=SceneDirector.time();
        Vec3d eye=ctx.camera().getPos();
        pv.set(RenderSystem.getProjectionMatrix()).mul(RenderSystem.getModelViewMatrix())
                .mul(ctx.matrixStack().peek().getPositionMatrix());
        SpiritSurfaces.Cue focus=null;
        double best=0;
        for(var c:cues){
            if(c.at>clock || c.at+c.duration<=clock)continue;
            Vec3d p=c.point(ctx.tickDelta()).subtract(eye);
            double rr=c.radius;
            if(p.lengthSquared()>48*48)continue;
            pv.transform(screen.set((float)p.x,(float)p.y,(float)p.z,1f));
            if(screen.w<-2*rr || abs(screen.x)>screen.w+rr*4 || abs(screen.y)>screen.w+rr*6)continue;
            double score=rr*(c.hero?2.3:c.boss!=null?1.62:1)/(1+.009*p.lengthSquared());
            score*=1-.82*smooth(c.u(ctx.tickDelta()));
            if(score>best){best=score;focus=c;}
        }
        if(focus==null && !form && !SurfaceLight.any())return;
        target=MinecraftClient.getInstance().getFramebuffer();
        w=target.textureWidth;h=target.textureHeight;
        if(w<256 || h<144 || (long)w*h>4300000L || target.fbo<=0 ||
                target.getDepthAttachment()<=0 || target.getColorAttachment()<=0)return;
        if(FrameBudget.pressured() && (stage==null || w!=stage.textureWidth || h!=stage.textureHeight))return;
        draw=GL11.glGetInteger(GL30.GL_DRAW_FRAMEBUFFER_BINDING);
        read=GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING);
        if(draw!=target.fbo || GL11.glGetInteger(GL30.GL_SAMPLES)>1)return;
        blur=focus!=null && SceneOptions.current.quality!=0 && !FrameBudget.pressured() &&
                (FrameBudget.tier>0 || FrameBudget.frame<32 && FrameBudget.work<3.8);
        ShaderProgram old=RenderSystem.getShader();save();
        try{
            if(stage!=null && (w!=stage.textureWidth || h!=stage.textureHeight)){
                Framebuffer temp=target;release();target=temp;
            }
            if(stage==null)stage=new SimpleFramebuffer(w,h,true,MinecraftClient.IS_SYSTEM_MAC);
            if(blur && hot==null){
                int n=max(3,(int)ceil(max(w/704.,h/408.)));
                hot=new SimpleFramebuffer(max(2,w/n),max(2,h/n),false,MinecraftClient.IS_SYSTEM_MAC);
                mist=new SimpleFramebuffer(hot.textureWidth/2,hot.textureHeight/2,false,MinecraftClient.IS_SYSTEM_MAC);
                hot.setTexFilter(GL11.GL_LINEAR);mist.setTexFilter(GL11.GL_LINEAR);
            }
            GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,draw);
            GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,stage.fbo);
            GL30.glBlitFramebuffer(0,0,w,h,0,0,w,h,GL11.GL_COLOR_BUFFER_BIT|GL11.GL_DEPTH_BUFFER_BIT,GL11.GL_NEAREST);
            last=clock;
            if(SurfaceLight.any()){
                inv.set(pv).invert();
                lens.getUniformOrDefault("ToWorld").set(inv);
                lens.getUniformOrDefault("ToClip").set(pv);
                lens.getUniformOrDefault("Heat").set(FrameBudget.refraction()?1f:0f);
                SurfaceLight.apply(lens);
                pass(0,stage,target.getColorAttachment(),target.getDepthAttachment(),0,0);
            }
            stage.beginWrite(true);drawing=true;
        }catch(RuntimeException|LinkageError ex){
            returnToWorld();blocked=true;
            LoggerFactory.getLogger("douluoui/lens").warn("无法建立独立深度层，沿用直接绘制",ex);
            release();returnToWorld();
        }finally{restore(old);}
    }
    private static void pass(int mode,Framebuffer out,int a,int b,int c,int d){
        out.beginWrite(true);
        RenderSystem.disableDepthTest();RenderSystem.depthMask(false);
        RenderSystem.disableBlend();RenderSystem.disableCull();
        RenderSystem.setShader(()->lens);
        RenderSystem.setShaderTexture(0,a);RenderSystem.setShaderTexture(1,b);
        RenderSystem.setShaderTexture(2,c);RenderSystem.setShaderTexture(3,d);
        lens.getUniformOrDefault("Phase").set((float)mode);
        lens.getUniformOrDefault("Stride").set(1f/out.textureWidth,1f/out.textureHeight);
        var q=Tessellator.getInstance().getBuffer();
        q.begin(VertexFormat.DrawMode.TRIANGLES,VertexFormats.POSITION);
        q.vertex(-1,-1,0).next();q.vertex(3,-1,0).next();q.vertex(-1,3,0).next();
        BufferRenderer.drawWithGlobalProgram(q.end());
    }
    private static void copyBack(){
        GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,stage.fbo);
        GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,draw);
        GL30.glBlitFramebuffer(0,0,w,h,0,0,w,h,GL11.GL_COLOR_BUFFER_BIT,GL11.GL_NEAREST);
    }
    static void end(){
        if(!drawing)return;
        drawing=false;
        var old=RenderSystem.getShader();save();
        try{
            if(!blur){copyBack();return;}
            pass(1,hot,stage.getColorAttachment(),target.getColorAttachment(),0,0);
            pass(2,mist,hot.getColorAttachment(),0,0,0);
            // No target texture is sampled during the final pass.
            pass(3,target,stage.getColorAttachment(),0,hot.getColorAttachment(),mist.getColorAttachment());
        }catch(RuntimeException|LinkageError ex){
            blocked=true;copyBack();
            LoggerFactory.getLogger("douluoui/lens").warn("关闭本轮资源加载的局部辉光",ex);
        }finally{restore(old);returnToWorld();}
    }
    private SpellLens(){}
}
