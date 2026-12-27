package com.douluo.ui.client;

import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.MinecraftClient;
import net.minecraft.world.RaycastContext;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Vec3d;
import java.util.List;
import static java.lang.Math.*;
import static com.douluo.ui.client.SpiritSurfaces.*;

/** Two moving light sources in camera-relative world space. The receiver
 * is reconstructed from the scene depth, never from the HUD or the sky. */
final class SurfaceLight {
    // Reject spill behind solid planes, including surfaces outside the view.
    // Reuse six short collision rays per lamp until it moves or the tick advances.
    private static final class Bounds{
        net.minecraft.client.world.ClientWorld world;
        private Vec3d previous=Vec3d.ZERO;
        private float extent,nx,ny,nz,px,py,pz;
        private int tick;
        void measure(Vec3d p,float radius){
            var client=MinecraftClient.getInstance();
            int now=SceneDirector.time();
            if(world==client.world && tick==now && Math.abs(radius-extent)<.06 &&
                    previous.squaredDistanceTo(p)<.0081)return;
            world=client.world;previous=p;extent=radius;tick=now;
            nx=distance(p,-radius,0,0);px=distance(p,radius,0,0);
            ny=distance(p,0,-radius,0);py=distance(p,0,radius,0);
            nz=distance(p,0,0,-radius);pz=distance(p,0,0,radius);
        }
        private float distance(Vec3d p,float x,float y,float z){
            var end=p.add(x,y,z);
            var hit=world.raycast(new RaycastContext(p,end,RaycastContext.ShapeType.COLLIDER,
                    RaycastContext.FluidHandling.NONE,MinecraftClient.getInstance().player));
            return hit.getType()==HitResult.Type.MISS?extent:(float)hit.getPos().distanceTo(p);
        }
    }
    private static final class Light {
        final Bounds limits=new Bounds();
        double score,age,life,radius,watts;
        Vec3d center=Vec3d.ZERO;
        int rgb,kind,style;
        Object key;
        void set(Object k,Vec3d p,int type,int color,double reach,double power,double time,double u,int phase,double weight){
            key=k;center=p;kind=type;rgb=color;radius=reach;watts=power;age=time;life=u;style=phase;score=weight;
        }
        void apply(ShaderProgram s,boolean second){
            if(watts>.003){
                limits.measure(eye.add(center),(float)radius);
                s.getUniformOrDefault(second?"LowB":"LowA").set(limits.nx,limits.ny,limits.nz,1f);
                s.getUniformOrDefault(second?"HighB":"HighA").set(limits.px,limits.py,limits.pz,0f);
            }
            s.getUniformOrDefault(second?"SourceB":"Source").set((float)center.x,(float)center.y,(float)center.z,(float)radius);
            s.getUniformOrDefault(second?"PowerB":"Power").set((rgb>>16&255)/255f,(rgb>>8&255)/255f,(rgb&255)/255f,(float)watts);
            s.getUniformOrDefault(second?"BeatB":"Beat").set((float)age,(float)life,(float)kind,(float)style);
        }
    }
    private static Light a=new Light(),b=new Light();
    private static Object before,after;
    private static Vec3d eye=Vec3d.ZERO;
    private static double quality;
    private static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
    static void reset(){
        before=after=a.key=b.key=null;
        a.score=b.score=a.watts=b.watts=0;
        a.limits.world=b.limits.world=null;
    }
    static void apply(ShaderProgram s){
        // Reuse the existing buffer for a single contact light under memory pressure.
        if(FrameBudget.pressured())b.watts=0;
        a.apply(s,false);b.apply(s,true);
    }
    static boolean any(){return a.watts>.003;}
    static void start(SceneFrame frame,List<Cue> cues){
        before=a.key;after=b.key;
        a.score=b.score=a.watts=b.watts=0;a.key=b.key=null;
        eye=frame.camera().getPos();
        if(SceneOptions.current.lighting==0 || FrameBudget.critical())return;
        quality=(SceneOptions.current.quality==0?.86:1)*(SceneOptions.current.lighting==1?.88:1.28);
        double time=SceneDirector.time()+(double)frame.tickDelta();
        for(var c:cues){
            double age=time-c.at;
            if(age<0 || age>=c.duration)continue;
            boolean sample=c.key.equals("status/water");
            if(c.attached!=null && (c.kind==FIRE || c.kind==VENOM || c.kind==FROST || c.kind==STORM))continue;
            Vec3d p=c.point(frame.tickDelta());
            double r=c.radius,u=c.u(frame.tickDelta()),wake=c.active<=0?1:ramp(age/c.active);
            double energy=(.09+.53*wake+.38*exp(-u*u*36))*(1-ramp((u-.22)/.77));
            int col=c.rgb;
            if(c.weapon==2)col=0x3282FF;
            if(c.weapon==9)col=0x8F56FF;
            int type=c.kind;
            if(type==FIRE || c.weapon==3){col=0xFF570E;type=FIRE;}
            if(type==FROST)col=0x53C8FF;
            if(type==SEA)col=0x258EFF;
            if(c.weapon==2 && type!=SEAL)type=STORM;
            double reach=max(1.58,r*(sample?5.6:c.slot>=7?5.05:4.44));
            if(sample){
                energy*=1-.73*ramp((u-.075)/.14)+1.24*ramp((u-.25)/.14);
                p=p.add(0,-.73*r,0);
            }
            if(c.key.startsWith("basic/"))energy*=.68;
            offer(c,p,type,col,reach,energy,age,u,sample?1:0,c.hero?1.44:c.boss!=null?1.3:1);
        }
        StatusScene.lights(frame);
        for(var tr:GroundImprint.traces()){
            int kind=tr.element();
            if(kind!=FIRE && kind!=FROST && kind!=STORM && kind!=SEA && kind!=VENOM)continue;
            double age=time-tr.at(),u=age/tr.lifetime();
            if(u<0 || u>=1)continue;
            if(tr.patch().faces(frame.world(),SceneDirector.time())==0)continue;
            var hub=tr.patch().tiles[tr.patch().hub];
            boolean wet=hub.medium()==SurfaceReactions.WATER || hub.medium()==SurfaceReactions.ICE;
            double power=kind==FIRE?(wet?.22:.78):kind==FROST?.65:kind==STORM?.56:.38;
            int col=kind==FIRE?(wet?0xADDBFF:0xFF4107):kind==FROST?0x6DDFFF:kind==STORM?0x2579FF:tr.color();
            double tail=ramp(age/5)*(1-ramp((u-.21)/.78));
            offer(tr,tr.p().add(0,kind==FIRE && !wet?.58:.42,0),kind,col,min(6.2,2.68*tr.size()+.75),
                    power*tail,age,u,2,.94);
        }
    }
    static void offer(Object key,Vec3d pos,int kind,int rgb,double radius,double power,double age,double u,int style,double priority){
        if(power<.004 || radius<.05)return;
        Vec3d p=pos.subtract(eye);
        double d2=p.lengthSquared();
        if(d2>48*48 || !Double.isFinite(d2+radius+power+age+u))return;
        double reach=SceneOptions.current.lighting==1?.79:.94;
        radius=min(5.8,radius*reach);
        if(style==2)power*=.63;
        if(kind==VENOM || kind==HAZE)power*=.62;
        double score=power*sqrt(radius)*priority/(1+.016*d2);
        if(key==before || key==after)score*=1.115;
        // Do not add together two layers of the same lamp. A bright spell
        // and its cooldown silhouette can share an origin for several ticks.
        boolean sameA=a.kind==kind && a.watts>0 && a.center.squaredDistanceTo(p)<.69;
        boolean sameB=b.kind==kind && b.watts>0 && b.center.squaredDistanceTo(p)<.69;
        if(sameA && score<=a.score || sameB && score<=b.score)return;
        if(score>a.score){
            if(!sameA){Light old=a;a=b;b=old;}
            a.set(key,p,kind,rgb,radius,power*quality,age,u,style,score);
        }else if(score>b.score)
            b.set(key,p,kind,rgb,radius,power*quality,age,u,style,score);
    }
    private SurfaceLight(){}
}
