package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** One depth-tested additive batch. Long trails are stretched particles with analytic caps. */
final class LightBatch implements AutoCloseable {
    private static ShaderProgram shader;
    private final BufferBuilder out;
    private final Matrix4f transform;
    final Vec3d camera;
    private final Vector3f right, up, normal;
    private int left,hold;
    private final boolean glow;

    static void init() {
        CoreShaderRegistrationCallback.EVENT.register(ctx ->
            ctx.register(new Identifier("douluoui", "soul"), VertexFormats.POSITION_COLOR_TEXTURE, s -> shader = s));
    }

    LightBatch(SceneFrame context, int limit) {
        camera = context.camera().getPos();
        transform = context.matrixStack().peek().getPositionMatrix();
        right = new Vector3f(1,0,0).rotate(context.camera().getRotation());
        up = new Vector3f(0,1,0).rotate(context.camera().getRotation());
        normal = new Vector3f(right).cross(up);
        left = limit;
        glow = shader != null;
        out = Tessellator.getInstance().getBuffer();
        out.begin(VertexFormat.DrawMode.QUADS, glow ? VertexFormats.POSITION_COLOR_TEXTURE : VertexFormats.POSITION_COLOR);
    }

    // Reserve part of a frame for gameplay-critical layers rendered later in the same draw.
    void reserve(int amount){hold=Math.min(left,Math.max(0,amount));}
    int left() { return left-hold; }
    void dot(Vec3d p, double radius, int rgb, double intensity) {
        dot(p.x,p.y,p.z,radius,rgb,intensity);
    }
    void dot(double x,double y,double z,double radius,int rgb,double intensity) {
        ray(x,y,z,x,y,z,radius,rgb,intensity);
    }
    void ray(Vec3d a, Vec3d b, double radius,int rgb, double intensity) {
        ray(a.x,a.y,a.z,b.x,b.y,b.z,radius,rgb,intensity);
    }

    void ring(Vec3d center, double radius, double width, int rgb, double energy, int sides) {
        arc(center, radius, width, rgb, energy, sides, 0, Math.PI*2);
    }
    void arc(Vec3d p,double r,double width,int color,double energy,int sides,double from,double length) {
        double x=p.x+r*Math.sin(from), z=p.z+r*Math.cos(from);
        for (int i=1;i<=sides;i++) {
            double a=from+length*i/sides, x1=p.x+r*Math.sin(a), z1=p.z+r*Math.cos(a);
            ray(x,p.y,z,x1,p.y,z1,width,color,energy);
            x=x1; z=z1;
        }
    }

    void ray(double x,double y,double z,double bx,double by,double bz,double radius,int rgb,double intensity) {
        if (left <= hold || !(intensity>.009) || !(radius>.0001)) return;
        float dx=(float)(bx-x), dy=(float)(by-y), dz=(float)(bz-z);
        float a=(float)(x-camera.x), b=(float)(y-camera.y), c=(float)(z-camera.z);
        // 1.20.1 rotates local +Z onto the camera forward vector.
        float depth=a*normal.x+b*normal.y+c*normal.z;
        float along=dx*normal.x+dy*normal.y+dz*normal.z;
        float far=Math.max(depth,depth+along);
        if (!(far>.18f)) return;
        // Keep particles near the eyes from filling the screen.
        float gain=(float)Math.min(1,intensity * Math.min(1,(far-.18)*1.8));
        if(gain<=.009f)return;
        float r=(float)Math.min(Math.min(2.5,far*.23),Math.max(radius,far*.0025));
        float ax=dx-along*normal.x, ay=dy-along*normal.y, az=dz-along*normal.z;
        float len=(float)Math.sqrt(ax*ax+ay*ay+az*az);
        if(len<.0001f) {
            ax=right.x;ay=right.y;az=right.z;
        } else { ax/=len;ay/=len;az/=len; }
        if(!glow) r*=.35f;
        float ux=r*(normal.y*az-normal.z*ay),uy=r*(normal.z*ax-normal.x*az),uz=r*(normal.x*ay-normal.y*ax);
        float u=1+len/(2*r);
        int alpha=(int)(255*gain);
        float x0=a-ax*r, y0=b-ay*r, z0=c-az*r;
        float x1=a+dx+ax*r, y1=b+dy+ay*r, z1=c+dz+az*r;
        vertex(x0-ux,y0-uy,z0-uz,-u,-1,rgb,alpha);
        vertex(x1-ux,y1-uy,z1-uz, u,-1,rgb,alpha);
        vertex(x1+ux,y1+uy,z1+uz, u, 1,rgb,alpha);
        vertex(x0+ux,y0+uy,z0+uz,-u, 1,rgb,alpha);
        left--;
    }

    private void vertex(float x,float y,float z,float u,float v,int rgb,int alpha) {
        out.vertex(transform,x,y,z).color(rgb>>16&255,rgb>>8&255,rgb&255,alpha);
        if(glow)out.texture(u,v);
        out.next();
    }

    @Override public void close() {
        BufferBuilder.BuiltBuffer built = out.endNullable();
        if (built==null) return;
        ShaderProgram previous = RenderSystem.getShader();
        try {
            RenderSystem.enableDepthTest();
            RenderSystem.depthMask(false);
            RenderSystem.enableBlend();
            RenderSystem.disableCull();
            // Core descriptors use Minecraft's standard alpha mode so its shared GlBlendState
            // cache cannot override the next vignette. Additive light only lives inside this draw.
            RenderSystem.blendFuncSeparate(770,1,1,771);
            RenderSystem.setShader(() -> glow ? shader : GameRenderer.getPositionColorProgram());
            BufferRenderer.drawWithGlobalProgram(built);
        } finally {
            RenderSystem.setShader(() -> previous);
            RenderSystem.enableCull();
            RenderSystem.defaultBlendFunc();
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
        }
    }
}
