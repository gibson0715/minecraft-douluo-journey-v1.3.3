package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.fabric.api.client.rendering.v1.CoreShaderRegistrationCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gl.ShaderProgram;
import net.minecraft.client.render.*;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import java.util.ArrayDeque;
import java.util.Deque;

import static com.douluo.ui.client.SpiritSurfaces.*;
import static java.lang.Math.*;

/** A single translucent batch of post-contact marks. No gameplay geometry,
 * world writes, particles or second warning layer. Only the impacted floor
 * is sampled. The shader is free to animate inside that clipped footprint. */
final class GroundImprint {
    private static ShaderProgram shader;
    private static final Deque<Trace> TRACES=new ArrayDeque<>();
    record Trace(Vec3d p,double size,int at,int lifetime,int color,double heading,
                 int stamp,int shape,int seed,int element,boolean owner,SurfaceReactions.Patch patch,
                 ContactSculpt.Plan contact){}
    static Iterable<Trace> traces(){return TRACES;}
    private static int last,count;
    static void init(){
        CoreShaderRegistrationCallback.EVENT.register(e->e.register(new Identifier("douluoui","imprint"),
                VertexFormats.POSITION_COLOR_TEXTURE_LIGHT, s->shader=s));
    }
    static void clear(){TRACES.clear();count=0;}
    static void tick(){
        if(TRACES.isEmpty())return;
        int t=SceneDirector.time();
        TRACES.removeIf(tr->t<tr.at || t-tr.at>=tr.lifetime);
    }

    // Codes 0..159 are skills, 160..223 basic combos, 225..236 generic cues.
    // Deliberately ignore Cue.mark for this index. Multi-hit skills salt it.
    private static int stamp(Cue c,boolean basic){
        if(c.weapon>=1 && c.weapon<=16 && c.slot>=1 && c.slot<=(basic?4:10))
            return basic?160+4*(c.weapon-1)+c.slot-1:10*(c.weapon-1)+c.slot-1;
        return 224+max(0,min(c.kind,15));
    }
    private static int shape(Cue c,int stamp){
        if(stamp>=224)return 0;
        if(stamp>=160)return c.slot==4?2:3;
        return switch(CombatBook.skill(c.weapon,c.slot).geometry().shape()){
            case "线"->1;
            case "突"->2;
            case "扇"->3;
            case "锁"->4;
            case "点"->5;
            case "自"->6;
            case "群"->7;
            case "友"->8;
            case "链"->9;
            default->0;
        };
    }
    private static int lifetime(Cue c,boolean basic,int medium){
        if(basic)return 12;
        if(c.kind==FROST)return 80;
        if(c.kind==FIRE || c.weapon==3)
            return medium==SurfaceReactions.WATER || medium==SurfaceReactions.ICE?32:68;
        if(c.kind==EARTH)return 37;
        if(c.kind==SEA || medium==SurfaceReactions.WATER)return 32;
        if(c.weapon==7 || c.weapon==14 || c.weapon==10)return 31;
        return c.slot>=7?28:23;
    }
    static void touch(Cue c){
        var mc=MinecraftClient.getInstance();
        if(mc.world==null || mc.player==null || FrameBudget.critical())return;
        // Atmospheric haze remains airborne. The shadow spirit's numbered
        // attacks do have contact points, despite sharing the HAZE material.
        if(c.kind==HAZE && c.weapon!=12)return;
        if(c.key.startsWith("status/") && c.kind!=FIRE && c.kind!=FROST && !c.key.equals("status/water"))return;
        int now=SceneDirector.time();
        if(last!=now){last=now;count=0;}
        if(count>=(FrameBudget.tier>1?3:1))return;
        Vec3d q=c.end;
        if(!Double.isFinite(q.lengthSquared()+c.radius+c.yaw) || c.radius<=0 || mc.player.squaredDistanceTo(q)>28*28)return;
        if(!c.hero && FrameBudget.tier<=1 && c.kind!=FIRE && c.kind!=FROST && c.kind!=STORM && c.kind!=SEA)return;
        boolean basic=c.key.startsWith("basic/");
        int id=stamp(c,basic);
        boolean steam=c.key.equals("status/quench");
        if(steam)TRACES.removeIf(t->t.element==FIRE && q.squaredDistanceTo(t.p)<1.2);
        for(Trace tr:TRACES){
            double dx=tr.p.x-q.x,dz=tr.p.z-q.z;
            if(now-tr.at<6 && tr.stamp==id && dx*dx+dz*dz<.62 && abs(tr.p.y-q.y)<2.1)return;
        }
        double size=min(FrameBudget.tier>=2?2.44:1.51,c.radius*(basic?.88:1.34));
        if(size<.075)return;
        // Failed contacts consume one of the same bounded cast attempts.
        count++;
        var patch=SurfaceReactions.sample(mc,q,size);
        if(patch==null)return;
        var hub=patch.tiles[patch.hub];
        int ticks=lifetime(c,basic,hub.medium());
        int seed=(c.mark*31+now*13)&7;
        var contact=ContactSculpt.plan(c,patch,size,ticks,seed,basic);
        if(contact!=null)CelestialStage.prepare(24);
        TRACES.addFirst(new Trace(new Vec3d(q.x,hub.y(),q.z),size,now,ticks,c.rgb,toRadians(c.yaw),
                id,shape(c,id),seed,steam?SEA:c.weapon==3?FIRE:c.kind,c.hero,patch,contact));
        while(TRACES.size()>8)TRACES.removeLast();
    }

    static void draw(SceneFrame ctx){
        if(shader==null || TRACES.isEmpty() || FrameBudget.critical() || ctx.world()==null)return;
        var eye=ctx.camera().getPos();
        var m=ctx.matrixStack().peek().getPositionMatrix();
        var buffer=Tessellator.getInstance().getBuffer();
        buffer.begin(VertexFormat.DrawMode.QUADS,VertexFormats.POSITION_COLOR_TEXTURE_LIGHT);
        int now=SceneDirector.time(),remaining=2+FrameBudget.tier;
        for(var tr:TRACES){
            if(remaining<=0)break;
            if(!tr.owner && FrameBudget.tier<=1 && tr.element!=FIRE && tr.element!=FROST && tr.element!=STORM && tr.element!=SEA)continue;
            double distance=eye.squaredDistanceTo(tr.p);
            if(distance>34*34 || eye.y<tr.p.y)continue;
            double age=now+ctx.tickDelta()-tr.at;
            if(age<=0 || age>=tr.lifetime)continue;
            long faces=tr.patch.faces(ctx.world(),now);
            if(faces==0)continue;
            // Both light shorts stay below 32768. All four vertices of a
            // face carry identical integer data so material IDs never blend.
            int timeline=(tr.shape<<11)|(int)round(2047*age/tr.lifetime);
            int code=tr.stamp | (tr.seed<<12);
            if(FrameBudget.tier<=1 || distance>16*16)code|=1<<11;
            double c=cos(tr.heading)/tr.size,s=sin(tr.heading)/tr.size;
            int alpha=tr.owner?211:132;
            for(;faces!=0;faces&=faces-1){
                int k=Long.numberOfTrailingZeros(faces);
                var f=tr.patch.tiles[k];
                if(eye.y<f.y())continue;
                int material=code | (f.medium()<<8);
                // Clip small footfalls before rasterization. Keep fluid vertices
                // at their measured corners so adjacent sloped quads still meet.
                boolean wet=f.medium()==SurfaceReactions.WATER || f.medium()==SurfaceReactions.LAVA;
                double x0=wet?f.x0():max(f.x0(),tr.p.x-tr.size),x1=wet?f.x1():min(f.x1(),tr.p.x+tr.size);
                double z0=wet?f.z0():max(f.z0(),tr.p.z-tr.size),z1=wet?f.z1():min(f.z1(),tr.p.z+tr.size);
                if(x1<=x0 || z1<=z0)continue;
                for(int i=0;i<4;i++){
                    double x=i==1||i==2?x1:x0,z=i<2?z0:z1;
                    double y=f.y()+tr.patch.slope[4*k+i];
                    double u=x-tr.p.x,v=z-tr.p.z;
                    buffer.vertex(m,(float)(x-eye.x),(float)(y-eye.y),(float)(z-eye.z))
                            .color(tr.color>>16&255,tr.color>>8&255,tr.color&255,alpha)
                            .texture((float)(c*u+s*v),(float)(c*v-s*u)).light(material,timeline).next();
                }
            }
            remaining--;
        }
        var built=buffer.endNullable();if(built==null)return;
        var prev=RenderSystem.getShader();
        try{
            RenderSystem.enableDepthTest();RenderSystem.depthMask(false);
            RenderSystem.disableCull();RenderSystem.enableBlend();RenderSystem.defaultBlendFunc();
            RenderSystem.setShader(()->shader);
            BufferRenderer.drawWithGlobalProgram(built);
        }finally{
            RenderSystem.setShader(()->prev);
            RenderSystem.enableCull();RenderSystem.defaultBlendFunc();RenderSystem.disableBlend();RenderSystem.depthMask(true);
        }
    }

    // SceneDirector still calls this hook. Heat, conduction and dissolved
    // edges are now continuous surface shaders, with no LightBatch dot budget.
    static void sparks(LightBatch fx,float dt){}
    private GroundImprint(){}
}
