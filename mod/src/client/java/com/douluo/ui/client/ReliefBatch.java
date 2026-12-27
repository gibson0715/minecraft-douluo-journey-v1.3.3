package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import static java.lang.Math.*;

/** Closed, lit surfaces in world space. One bounded draw for all styles and their transparent edges. */
final class ReliefBatch implements AutoCloseable {
    static final int WATER=1,MOLTEN=2,GLACIER=3,STEEL=4,BASALT=5,ARC=6,JADE=7,GLASS=8,SILK=9,
            IVORY=10,OBSIDIAN=11,SMOKE=12,GLAZE=13;
    static final double TAU=2*PI;
    private static ShaderProgram program;
    static int pieces,patches;
    final Vec3d eye;
    final int quality;
    private final Matrix4f view;
    private final BufferBuilder out;
    final float dt;
    private int remaining,used,style,tint,alpha,stamp;
    private double x,y,z,cs,sn,scale;
    private final Vector3f normal=new Vector3f();
    private static final int WIDTH=7;
    private final float[][] grid=new float[2][(36+1)*WIDTH];
    private float[] row;
    private int stop;
    private int wanted,minimum;
    private double detail;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(reg->reg.register(new Identifier("douluoui","relief"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT_NORMAL,s->program=s));
    }
    ReliefBatch(SceneFrame frame){
        eye=frame.camera().getPos();dt=frame.tickDelta();view=frame.matrixStack().peek().getPositionMatrix();
        quality=FrameBudget.tier;
        remaining=program==null?0:FrameBudget.critical()?390:830+quality*810;stop=0;
        out=Tessellator.getInstance().getBuffer();
        out.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE_LIGHT_NORMAL);
        pieces=patches=0;
    }
    boolean room(){return remaining>48;}
    boolean start(Vec3d p,double yaw,double size,double alpha,int signature,int cap,double proximity){
        if(!room() || alpha<.035 || size<.002 || p.squaredDistanceTo(eye)>65*65)return false;
        x=p.x-eye.x;y=p.y-eye.y;z=p.z-eye.z;cs=cos(yaw);sn=sin(yaw);
        scale=size;this.alpha=max(1,min(255,(int)round(alpha*255)));
        // UV2.y stays a positive signed short. Low 11 bits are the pattern seed.
        stamp=(signature&2047)|((int)round(15*proximity)<<11);stop=max(0,remaining-cap);
        wanted=minimum=0;detail=-1;
        pieces++;return true;
    }
    // Preflight subdivisions before filling the buffer, preserving both wings
    // or the far lip of a wave even if individual surfaces need a coarser grid.
    private boolean survey(int cells,int least){
        if(detail>=0)return false;
        wanted+=cells;minimum+=least;
        return true;
    }
    void fit(){
        int limit=remaining-stop;
        detail=wanted<=limit?1:max(0,(limit-minimum)/(double)max(1,wanted-minimum));
    }
    private int divisions(int count,int least){
        return detail>=1?count:least+(int)((count-least)*detail);
    }
    private boolean cost(int quads,int kind,int rgb){
        if(quads+stop>remaining)return false;
        style=kind;tint=rgb;
        remaining-=quads;used+=quads;
        return true;
    }
    private void put(int i,double u,double v,double px,double py,double pz,double nx,double ny,double nz){
        int off=i*WIDTH;
        row[off]=(float)(x+scale*(cs*px-sn*pz));
        row[off+1]=(float)(y+scale*py);
        row[off+2]=(float)(z+scale*(sn*px+cs*pz));
        row[off+3]=(float)(cs*nx-sn*nz);row[off+4]=(float)ny;row[off+5]=(float)(sn*nx+cs*nz);
        row[off+6]=(float)v;
    }
    private void vertex(float[] ring,int n,float u){
        int i=n*WIDTH;
        normal.set(ring[i+3],ring[i+4],ring[i+5]).mulDirection(view);
        out.vertex(view,ring[i],ring[i+1],ring[i+2]).color(tint>>16&255,tint>>8&255,tint&255,alpha)
                .texture(u,ring[i+6]).light(style,stamp).normal(normal.x,normal.y,normal.z).next();
    }
    private void stitch(int k,int n,int slices){
        if(k==0)return;
        var a=grid[(k-1)&1];var b=grid[k&1];float lo=(k-1f)/n,hi=k/(float)n;
        for(int j=0;j<slices;j++){
            vertex(a,j,lo);vertex(a,j+1,lo);vertex(b,j+1,hi);vertex(b,j,hi);
        }
    }
    /** Torus, tapered vortex, fluted fountain, ice lance and water crown share a closed seam. */
    void shell(int kind,int color,int form,double px,double py,double pz,double r,double half,
               double phase,int sides,int height){
        if(r<.001 || abs(half)<.001)return;
        int around=min(sides,form==1?15:form==3 || form==5?5:6);
        int rows=min(height,form==0?4:3);
        if(survey(sides*height,around*rows))return;
        sides=divisions(sides,around);height=divisions(height,rows);
        if(!cost(sides*height,kind,color))return;
        for(int i=0;i<=height;i++){
            double t=(double)i/height;
            row=grid[i&1];
            double bend=sin(PI*t),w=2*t-1;
            for(int j=0;j<=sides;j++){
                double s=j/(double)sides,a=TAU*s,sa=sin(a),ca=cos(a);
                double width,ny=w,pyLocal=py+half*w;
                switch(form){
                    case 0 -> {
                        width=cos((t-.5)*PI);
                        double wave=1+.034*sin(a*3+phase+4*t)*bend+.023*cos(a*5-phase*1.41)*bend;
                        ny=sin((t-.5)*PI);pyLocal=py+half*ny*wave;width*=wave;
                    }
                    case 1 -> { // crown with drawn-out tips and a rolled lip
                        double tip=pow(.5+.5*cos(7*a+phase*.21),2);
                        width=.15+.79*t+.091*sin(phase+a*3)*t;
                        pyLocal=py+half*(.47+.80*tip)*t*t;
                        ny=.89-.36*t;
                    }
                    case 2 -> { // column, fluted surface with a pinched point
                        width=pow(max(.0,1-pow(t,8)),.62)*(.62+.23*bend+.083*cos(5*a+phase-12*t)+.045*sin(phase*1.35+21*t+2*a));
                        pyLocal=py+half*t;ny=t*t*t;
                    }
                    case 3 -> { // cut crystal
                        width=i==height?.003:i==0?.46:i==1?1.:.72;
                        pyLocal=py+half*t;ny=i==height?.99:i==height-1?.19:-.14;
                    }
                    case 4 -> { // rotating fire tail
                        width=pow(max(0,1-t),.57)*(.58+.39*bend+.13*cos(a*4-16*t-phase));
                        pyLocal=py+half*(t+.10*sin(3*a+phase)*bend);ny=.18+.73*t;
                    }
                    case 5 -> { // lens or tier of a pavilion
                        width=i==height?.08:i==0?.85:i==1?1.:.63;
                        pyLocal=py+half*t;ny=i<2?-.35:.55;
                    }
                    default -> {width=1;ny=0;}
                }
                double drift=form==4?t*t*.31:0;
                double norm=1/sqrt(1+ny*ny);
                if(form==0)norm=cos((t-.5)*PI);
                put(j,t,s,px+r*(width*ca+drift*cos(phase+5*t)),pyLocal,pz+r*(width*sa+drift*sin(phase+5*t)),
                        ca*norm,form==0?ny:ny*norm,sa*norm);
            }
            stitch(i,height,sides);
        }
    }
    /** Real elliptical cross sections. Tilt rotates the orbit out of the ground plane. */
    void sweep(int kind,int color,double px,double py,double pz,double radius,double start,double arc,
               double tilt,double roll,double width,double thickness,double lift,int n,int sides){
        if(radius<.002 || width<.0002)return;
        int steps=min(n,max(4,(int)ceil(abs(arc)*1.31)));
        if(survey(sides*n,steps*4))return;
        n=divisions(n,steps);sides=divisions(sides,4);
        if(!cost(sides*n,kind,color))return;
        double st=sin(tilt),ct=cos(tilt),sr=sin(roll),cr=cos(roll);
        boolean closed=abs(abs(arc)-TAU)<.001 && abs(lift)<.001;
        for(int i=0;i<=n;i++){
            double t=(double)i/n,angle=start+t*arc;
            double sa=sin(angle),ca=cos(angle),profile=closed?1:pow(max(.0002,sin(PI*t)),.57)*(.73+.44*t);
            double rx=ca*cr-sa*st*sr,ry=ca*sr+sa*st*cr,rz=sa*ct;
            double tx=-ct*sr,ty=ct*cr,tz=-st;
            row=grid[i&1];
            for(int j=0;j<=sides;j++){
                double v=j/(double)sides,a=TAU*v;
                double co=cos(a),si=sin(a),h=radius+width*profile*co,l=thickness*profile*si;
                put(j,t,v,px+h*rx+l*tx,py+h*ry+l*ty+lift*t,pz+h*rz+l*tz,rx*co+tx*si,ry*co+ty*si,rz*co+tz*si);
            }
            stitch(i,n,sides);
        }
    }
    /** Parallel-transported frame along a quadratic centreline. */
    void vane(int kind,int color,int shape,double x0,double y0,double z0,
              double xm,double ym,double zm,double x1,double y1,double z1,
              double w,double depth,double twist,int steps,int edges){
        if(w<.0002 || depth<.0002)return;
        int least=min(steps,steps<=3?2:3);
        if(survey(steps*edges,least*4))return;
        steps=divisions(steps,least);edges=divisions(edges,4);
        if(!cost(steps*edges,kind,color))return;
        double dx=x1-x0,dy=y1-y0,dz=z1-z0;
        boolean vertical=abs(dy)>.86*sqrt(dx*dx+dy*dy+dz*dz);
        double ax=vertical?1:0,ay=vertical?0:1,az=0;
        for(int i=0;i<=steps;i++){
            double u=(double)i/steps,v=1-u;
            double px=x0*v*v+2*v*u*xm+x1*u*u,py=y0*v*v+2*v*u*ym+y1*u*u,pz=z0*v*v+2*v*u*zm+z1*u*u;
            double fx=(xm-x0)*v+(x1-xm)*u,fy=(ym-y0)*v+(y1-ym)*u,fz=(zm-z0)*v+(z1-zm)*u;
            double norm=1/sqrt(max(1e-9,fx*fx+fy*fy+fz*fz));fx*=norm;fy*=norm;fz*=norm;
            double bx=fy*az-fz*ay,by=fz*ax-fx*az,bz=fx*ay-fy*ax;
            norm=bx*bx+by*by+bz*bz;
            if(norm<1e-7){bx=fz;by=0;bz=-fx;norm=max(1e-9,bx*bx+bz*bz);}
            norm=1/sqrt(norm);bx*=norm;by*=norm;bz*=norm;
            ax=by*fz-bz*fy;ay=bz*fx-bx*fz;az=bx*fy-by*fx;
            double f=switch(shape){
                case 0->min(1,min(.29+u*7,v*4.4));
                case 1->.025+.94*sqrt(v);
                case 2->pow(max(0,sin(PI*u)),.65)*(.38+u);
                case 3->v*(.81+.75*u);
                case 4->1;
                case 5->min(1,min(.27+u*5,.26+v*4));
                case 6->pow(max(0,sin(PI*u)),.29)*(1-.085*pow(cos(3*PI*u),8));
                case 7->sqrt(max(0,sin(PI*u)))*(.66+.34*cos(8*PI*u));
                default->pow(max(0,sin(PI*u)),.68);
            };
            double turn=twist*(.12+.88*u),tc=cos(turn),ts=sin(turn);
            row=grid[i&1];
            for(int j=0;j<=edges;j++){
                double s=(double)j/edges,a=s*TAU,co=cos(a),si=sin(a);
                double da=f*(w*co*tc-depth*si*ts),db=f*(w*co*ts+depth*si*tc);
                double ix=depth*co,iy=w*si,inv=1/sqrt(ix*ix+iy*iy);
                double na=(ix*tc-iy*ts)*inv,nb=(ix*ts+iy*tc)*inv;
                put(j,u,s,px+da*ax+db*bx,py+da*ay+db*by,pz+da*az+db*bz,na*ax+nb*bx,na*ay+nb*by,na*az+nb*bz);
            }
            stitch(i,steps,edges);
        }
    }
    void bar(int mat,int rgb,double x0,double y0,double z0,double x1,double y1,double z1,double w,int shape){
        vane(mat,rgb,shape,x0,y0,z0,(x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5,x1,y1,z1,w,.78*w,0,shape==4?1:3,4);
    }
    @Override public void close(){
        patches=used;
        var data=out.endNullable();if(data==null)return;
        var old=RenderSystem.getShader();int prior=RenderSystem.getShaderTexture(0);
        var win=MinecraftClient.getInstance().getWindow();
        try{
            int scene=VeilBatch.scene();
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.setShaderTexture(0,scene);
            RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();RenderSystem.disableCull();
            RenderSystem.setShader(()->program);
            program.getUniformOrDefault("Time").set((SceneDirector.time()%2400)+dt);
            program.getUniformOrDefault("WindowSize").set((float)win.getFramebufferWidth(),(float)win.getFramebufferHeight());
            program.getUniformOrDefault("UseScene").set(scene==0?0f:1f);
            BufferRenderer.drawWithGlobalProgram(data);
        }finally{
            RenderSystem.setShaderTexture(0,prior);RenderSystem.setShader(()->old);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();RenderSystem.depthMask(true);
        }
    }
}
