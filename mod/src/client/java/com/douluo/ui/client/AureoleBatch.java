package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import static java.lang.Math.*;

/** Shared material for worn rings, rising rings and meditation. */
final class AureoleBatch implements AutoCloseable {
    private static ShaderProgram program;
    private static final double TURN=2*PI;
    private final Vec3d eye;
    private final Matrix4f view;
    private final BufferBuilder batch;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(e->e.register(new Identifier("douluoui","aureole"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT, s->program=s));
    }
    AureoleBatch(SceneFrame ctx){
        eye=ctx.camera().getPos();
        view=ctx.matrixStack().peek().getPositionMatrix();
        batch=Tessellator.getInstance().getBuffer();
        batch.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE_LIGHT);
    }
    private void corner(double x,double y,double z,int tone,int pulse,int extension,int opacity,
                        double u,double v,int chase,int phase) {
        batch.vertex(view,(float)x,(float)y,(float)z).color(tone,pulse,extension,opacity)
                .texture((float)u,(float)v).light(chase,phase).next();
    }
    private static int byteOf(double x){return (int)round(255*max(0,min(1,x)));}
    private static int unit(double x){return (int)round((x-floor(x))*4096);}
    void ring(Vec3d center,int tone,double radius,double width,double turn,double clock,
              double power,double gain,double clearance,int quality){
        if(program==null || radius<.045 || width<.004 || tone<1 || tone>12 || gain<.01)return;
        int petals=8;
        int n=quality==0?32:quality==1?48:72;
        double step=TURN/n,cs=cos(step),sn=sin(step),x=cos(turn),z=sin(turn);
        double cx=center.x-eye.x, cy=center.y-eye.y,cz=center.z-eye.z;
        double inside=max(-2.62,-radius*.86/width);
        double outside=2.82+clearance*3.58+power*.88;
        // Trim fully transparent skirts between neighbouring hoops.
        double limit=max(clearance,power);
        outside=min(outside,1.73+(outside-1.73)*limit+.03);
        double ri=radius+width*inside,ro=radius+width*outside;
        double u=0;
        int a=byteOf(gain),pulse=byteOf(power),edge=byteOf(clearance);
        int chase=unit(clock*.014+turn/PI),phase=unit(clock*.008);
        for(int i=1;i<=n;i++){
            double nx=x*cs-z*sn,nz=x*sn+z*cs,nu=(double)petals*i/n;
            corner(cx+ri*x,cy,cz+ri*z,tone,pulse,edge,a,u,inside,chase,phase);
            corner(cx+ro*x,cy,cz+ro*z,tone,pulse,edge,a,u,outside,chase,phase);
            corner(cx+ro*nx,cy,cz+ro*nz,tone,pulse,edge,a,nu,outside,chase,phase);
            corner(cx+ri*nx,cy,cz+ri*nz,tone,pulse,edge,a,nu,inside,chase,phase);
            x=nx;z=nz;u=nu;
        }
    }
    @Override public void close(){
        var strip=batch.endNullable();
        if(strip==null)return;
        var previous=RenderSystem.getShader();
        try{
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            RenderSystem.setShader(()->program);
            BufferRenderer.drawWithGlobalProgram(strip);
        }finally{
            RenderSystem.setShader(()->previous);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
        }
    }
}
