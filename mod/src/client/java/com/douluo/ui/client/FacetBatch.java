package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.render.*;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Lit untextured facets for articulated armour, crystals and status shells. */
final class FacetBatch implements AutoCloseable {
    private static net.minecraft.client.gl.ShaderProgram armour;
    static void init(){
        net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback.EVENT.register(event ->
                event.register(new net.minecraft.util.Identifier("douluoui","facets"),VertexFormats.POSITION_COLOR,s->armour=s));
    }
    private final Matrix4f view;
    private final Vec3d camera;
    private final BufferBuilder buffer;
    private final boolean transparent;
    // 6B：渲染线程串行使用，复用同一组顶点临时向量，避免每帧 new 36 个 Vector3f。
    private static final Vector3f[] scratch = new Vector3f[36];
    static { for(int i=0;i<scratch.length;i++)scratch[i]=new Vector3f(); }
    private final Vector3f n=new Vector3f(), edge=new Vector3f();
    int alpha=255;
    int detail=1;
    FacetBatch(Matrix4f projection){
        view=projection;camera=Vec3d.ZERO;transparent=false;
        buffer=Tessellator.getInstance().getBuffer();
        buffer.begin(VertexFormat.DrawMode.TRIANGLES,VertexFormats.POSITION_COLOR);
    }
    FacetBatch(SceneFrame ctx,boolean translucent) {
        view=ctx.matrixStack().peek().getPositionMatrix();
        camera=ctx.camera().getPos();
        buffer=Tessellator.getInstance().getBuffer();
        buffer.begin(VertexFormat.DrawMode.TRIANGLES,VertexFormats.POSITION_COLOR);
        transparent=translucent;
    }
    Matrix4f basis(Vec3d anchor,Vec3d facing,double scale) {
        return new Matrix4f().translate((float)(anchor.x-camera.x),(float)(anchor.y-camera.y),(float)(anchor.z-camera.z))
                .rotateY((float)Math.atan2(facing.x,facing.z)).scale((float)scale);
    }
    static Matrix4f joint(Matrix4f base,double x,double y,double z,double pitch,double yaw,double roll) {
        return new Matrix4f(base).translate((float)x,(float)y,(float)z)
                .rotateYXZ((float)yaw,(float)pitch,(float)roll);
    }
    private Vector3f point(Matrix4f m,int i,double x,double y,double z){
        return scratch[i].set((float)x,(float)y,(float)z).mulPosition(m);
    }
    private void vertex(Vector3f p,int r,int g,int b) {
        buffer.vertex(view,p.x,p.y,p.z).color(r,g,b,alpha).next();
    }
    private void face(Vector3f a,Vector3f b,Vector3f c,int rgb,double light) {
        if(n.set(b).sub(a).cross(edge.set(c).sub(a)).lengthSquared()<1e-13f)return;
        n.normalize();
        double f=light*(.76+.22*n.y+.19*Math.abs(n.x*.65+n.z*.76));
        int r=(int)Math.min(255,(rgb>>16&255)*f),g=(int)Math.min(255,(rgb>>8&255)*f),bl=(int)Math.min(255,(rgb&255)*f);
        vertex(a,r,g,bl);vertex(b,r,g,bl);vertex(c,r,g,bl);
    }
    void tri(Matrix4f m,int color,double x,double y,double z,double u,double v,double w,double i,double j,double k){
        face(point(m,0,x,y,z),point(m,1,u,v,w),point(m,2,i,j,k),color,1.06);
    }
    void block(Matrix4f m,int color,double x,double y,double z,double w,double h,double d){
        double a=w*.5,b=h*.5,c=d*.5;
        for(int i=0;i<8;i++)point(m,i,x+((i&1)==0?-a:a),y+((i&2)==0?-b:b),z+((i&4)==0?-c:c));
        quad(4,5,7,6,color);quad(1,0,2,3,color);quad(0,4,6,2,color);
        quad(5,1,3,7,color);quad(2,6,7,3,color);quad(0,1,5,4,color);
    }
    private void quad(int a,int b,int c,int d,int color){
        face(scratch[a],scratch[b],scratch[c],color,1);
        face(scratch[a],scratch[c],scratch[d],color,1);
    }
    /** Elliptical frustum with optional taper and caps. Width/depth are radii. */
    void plate(Matrix4f m,int color,double x,double y,double z,double rx,double half,double rz,double taper,int sides) {
        int count=Math.max(3,Math.min(16,detail==0&&sides>6?6:sides));
        for(int i=0;i<count;i++){
            double a=(i+.5)*Math.PI*2/count,dx=rx*Math.cos(a),dz=rz*Math.sin(a);
            point(m,i,x+dx,y-half,z+dz);
            point(m,i+count,x+dx*taper,y+half,z+dz*taper);
        }
        for(int i=0;i<count;i++){
            int j=(i+1)%count;
            quad(i,i+count,j+count,j,color);
            if(i>0 && j!=0) {
                face(scratch[0],scratch[i],scratch[j],color,1);
                face(scratch[count],scratch[j+count],scratch[i+count],color,1);
            }
        }
    }
    void gem(Matrix4f m,int color,double x,double y,double z,double rx,double ry,double rz){
        plate(m,color,x,y+ry*.52,z,rx,ry*.52,rz,0,6);
        plate(m,color,x,y-ry*.43,z,rx*.22,ry*.43,rz*.22,4.54,6);
    }
    void stone(Matrix4f m,int color,double x,double y,double z,double rx,double ry,double rz) {
        int sides=detail==0?6:10;
        for(int i=0;i<sides;i++){
            double a=(i+.5)*Math.PI*2/sides,dx=rx*Math.cos(a),dz=rz*Math.sin(a);
            point(m,i,x+dx*.65,y-ry*.76,z+dz*.65);
            point(m,i+sides,x+dx,y,z+dz);
            point(m,i+2*sides,x+dx*.65,y+ry*.76,z+dz*.65);
        }
        Vector3f top=point(m,32,x,y+ry,z),base=point(m,33,x,y-ry,z);
        for(int i=0;i<sides;i++){
            int j=(i+1)%sides;
            quad(i,i+sides,j+sides,j,color);
            quad(i+sides,i+2*sides,j+2*sides,j+sides,color);
            face(top,scratch[j+2*sides],scratch[i+2*sides],color,1.04);
            face(base,scratch[i],scratch[j],color,.94);
        }
    }
    void rod(Matrix4f m,int color,double x,double y,double z,double tx,double ty,double tz,double r,double end){
        Vector3f d=new Vector3f((float)(tx-x),(float)(ty-y),(float)(tz-z));
        float len=d.length();if(len<.0001 || r<=0)return;
        Matrix4f local=new Matrix4f(m).translate((float)x,(float)y,(float)z)
                .rotate(new Quaternionf().rotationTo(0,1,0,d.x/len,d.y/len,d.z/len));
        plate(local,color,0,len*.5,0,r,len*.5,r,end/r,detail==0?4:7);
    }
    @Override public void close(){
        BufferBuilder.BuiltBuffer built=buffer.endNullable();
        if(built==null)return;
        var previous=RenderSystem.getShader();
        try{
            RenderSystem.enableDepthTest();
            RenderSystem.depthMask(!transparent);
            RenderSystem.disableCull();
            if(transparent){RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();}
            else RenderSystem.disableBlend();
            RenderSystem.setShader(()->transparent || armour==null?GameRenderer.getPositionColorProgram():armour);
            BufferRenderer.drawWithGlobalProgram(built);
        }finally{
            RenderSystem.setShader(()->previous);
            RenderSystem.depthMask(true);RenderSystem.enableCull();RenderSystem.disableBlend();
        }
    }
}
