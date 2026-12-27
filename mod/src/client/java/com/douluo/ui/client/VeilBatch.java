package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.*;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.gl.SimpleFramebuffer;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;
import org.slf4j.LoggerFactory;

import static java.lang.Math.*;

/** One bounded translucent pass. Glass is generated on quads in world space and depth-tested. */
final class VeilBatch implements AutoCloseable {
    private static ShaderProgram shader;
    private static SimpleFramebuffer copy;
    private static boolean blocked;
    private static int lastCopy=-200;
    private static int copies;
    private final Vector3f right,up,front;
    final Vec3d eye;
    private final Matrix4f view;
    private final BufferBuilder out;
    private int left;
    private float coverage;
    private final float dt;
    private boolean needScene;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(h->h.register(new Identifier("douluoui","veil"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT,s->shader=s));
    }
    private static int sharedTexture;
    static int scene(){return SpellLens.active() && FrameBudget.refraction()?SpellLens.backdrop():sharedTexture;}
    static void reset(){blocked=false;release();}
    static void release(){
        sharedTexture=0;
        if(copy!=null){copy.delete();copy=null;}
        lastCopy=-200;
    }
    static int copies(){return copies;}
    static void idle(){
        if(copy!=null && (SceneDirector.time()-lastCopy>140 || FrameBudget.tier==0))release();
    }
    private static boolean capture(int w,int h){
        if(blocked || !FrameBudget.refraction() || w<270 || h<160)return false;
        int draw=GL11.glGetInteger(GL30.GL_DRAW_FRAMEBUFFER_BINDING);
        int read=GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING);
        var primary=MinecraftClient.getInstance().getFramebuffer();
        // A shader pack may target a private multisampled colour buffer at this stage.
        if(draw!=primary.fbo || primary.textureWidth!=w || primary.textureHeight!=h || draw<=0)return false;
        int save=RenderSystem.getShaderTexture(0);
        if(GL11.glGetInteger(0x80A9)>1)return false;
        try{
            int cap=FrameBudget.tier>2?960:704;
            double s=min(.5,min((double)cap/w,(double)cap*.60/h));
            int width=max(2,(int)round(w*s)),height=max(2,(int)round(h*s));
            if(copy==null || width!=copy.textureWidth || height!=copy.textureHeight){
                if(copy!=null)release();
                copy=new SimpleFramebuffer(width,height,false,MinecraftClient.IS_SYSTEM_MAC);
                copy.setTexFilter(GL11.GL_LINEAR);
            }
            GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,draw);
            GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,copy.fbo);
            GL30.glBlitFramebuffer(0,0,w,h,0,0,width,height,GL11.GL_COLOR_BUFFER_BIT,GL11.GL_LINEAR);
            lastCopy=SceneDirector.time();copies++;
            return true;
        }catch(RuntimeException|LinkageError ex){
            blocked=true;
            LoggerFactory.getLogger("douluoui/veil").warn("局部折射不可用，保留水膜高光",ex);
            return false;
        }finally{
            GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,read);
            GL30.glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER,draw);
            RenderSystem.viewport(0,0,w,h);
            RenderSystem.setShaderTexture(0,save);
        }
    }
    VeilBatch(SceneFrame ctx){
        sharedTexture=0;
        dt=ctx.tickDelta();
        eye=ctx.camera().getPos();
        right=new Vector3f(1,0,0).rotate(ctx.camera().getRotation());
        up=new Vector3f(0,1,0).rotate(ctx.camera().getRotation());
        front=new Vector3f(right).cross(up);
        view=ctx.matrixStack().peek().getPositionMatrix();
        left=shader==null?0:FrameBudget.critical()?3:6+FrameBudget.tier*9;
        coverage=.25f+FrameBudget.tier*.114f;
        out=Tessellator.getInstance().getBuffer();
        out.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE_LIGHT);
    }
    int left(){return left;}
    private void vert(double x,double y,double z,float u,float v,int rgb,int alpha,int kind,int life){
        out.vertex(view,(float)x,(float)y,(float)z).color(rgb>>16&255,rgb>>8&255,rgb&255,alpha).texture(u,v).light(kind,life).next();
    }
    void face(Vec3d pos,double w,double h,double angle,int rgb,double gain,int type,double life){
        if(left<=0 || gain<.01)return;
        double c=cos(angle),s=sin(angle);
        quad(pos,w,h,right.x*c+up.x*s,right.y*c+up.y*s,right.z*c+up.z*s,
                up.x*c-right.x*s,up.y*c-right.y*s,up.z*c-right.z*s,rgb,gain,type,life);
    }
    void plane(Vec3d pos,double w,double h,double yaw,double pitch,int rgb,double gain,int type,double life){
        double c=cos(yaw),s=sin(yaw),t=sin(pitch);
        quad(pos,w,h,c,0,-s,s*t,cos(pitch),c*t,rgb,gain,type,life);
    }
    private void quad(Vec3d pos,double w,double h,double rx,double ry,double rz,double ux,double uy,double uz,
                      int rgb,double gain,int type,double life){
        if(left<=0 || coverage<.007 || gain<.01 || w<=.001 || h<=.001)return;
        double x=pos.x-eye.x,y=pos.y-eye.y,z=pos.z-eye.z;
        double depth=x*front.x+y*front.y+z*front.z;
        if(depth<.41 || depth>64 || abs(x*right.x+y*right.y+z*right.z)>depth*2+w+h ||
                abs(x*up.x+y*up.y+z*up.z)>depth*1.26+w+h)return;
        double area=w*h/(depth*depth);
        if(area>.9 || area>.45 && type==2)return;
        double alpha=min(1,gain)*min(1,max(0,(.89-area)*1.43))*min(1,(depth-.41)*1.77);
        if(alpha<.012)return;
        coverage-=(float)min(coverage,area);
        int light=(int)(alpha*255);
        int t=(int)round(max(0,min(1,life))*16384);
        if(type==0 || type==2)needScene=true;
        rx*=w;ry*=w;rz*=w;ux*=h;uy*=h;uz*=h;
        vert(x-rx-ux,y-ry-uy,z-rz-uz,-1,-1,rgb,light,type,t);
        vert(x+rx-ux,y+ry-uy,z+rz-uz, 1,-1,rgb,light,type,t);
        vert(x+rx+ux,y+ry+uy,z+rz+uz, 1, 1,rgb,light,type,t);
        vert(x-rx+ux,y-ry+uy,z-rz+uz,-1, 1,rgb,light,type,t);
        left--;
    }
    @Override public void close(){
        var buffer=out.endNullable();if(buffer==null)return;
        var mc=MinecraftClient.getInstance();int w=mc.getWindow().getFramebufferWidth(),h=mc.getWindow().getFramebufferHeight();
        var old=RenderSystem.getShader();int tex=RenderSystem.getShaderTexture(0);
        try{
            boolean scene=needScene && !SpellLens.active() && capture(w,h);
            sharedTexture=scene?copy.getColorAttachment():0;
            sharedTexture=scene();scene=sharedTexture!=0;
            RenderSystem.setShaderTexture(0,sharedTexture);
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();RenderSystem.disableCull();
            RenderSystem.setShader(()->shader);
            shader.getUniformOrDefault("Time").set((SceneDirector.time()%4800)+dt);
            shader.getUniformOrDefault("WindowSize").set((float)w,(float)h);
            shader.getUniformOrDefault("UseScene").set(scene?1f:0f);
            BufferRenderer.drawWithGlobalProgram(buffer);
        }finally{
            RenderSystem.setShaderTexture(0,tex);RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();RenderSystem.depthMask(true);
        }
    }
}
