package com.douluo.ui.client;

import com.douluo.ui.BossPattern;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.Entity;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;

import static java.lang.Math.*;
import static com.douluo.ui.BossBattle.*;
import static com.douluo.ui.client.BossStage.ease;
import com.douluo.ui.client.BossStage.Shot;
import com.douluo.ui.client.BossStage.State;

/** Local view only. No entity movement or control of player aim. */
final class CinematicLens {
    record Frame(Vec3d at,Vec3d eye) {}

    // The near plane also has corners. Keep them out of pillars at any viewing angle.
    static double clearance(Entity player,Vec3d at,Vec3d eye){
        Vec3d f=eye.subtract(at);
        double d=f.length();
        if(d<.01)return 0;
        Vec3d right=new Vec3d(-f.z,0,f.x).normalize();
        if(right.lengthSquared()<.1)right=new Vec3d(1,0,0);
        Vec3d up=right.crossProduct(f).normalize();
        double allowed=d;
        for(int i=0;i<5;i++){
            Vec3d offset=i==0?Vec3d.ZERO:right.multiply((i&1)==0?.13:-.13).add(up.multiply(i<3?.095:-.095));
            Vec3d src=at.add(offset);
            HitResult hit=player.getWorld().raycast(new RaycastContext(src,eye.add(offset),
                    RaycastContext.ShapeType.VISUAL,RaycastContext.FluidHandling.NONE,player));
            if(hit.getType()!=HitResult.Type.MISS)allowed=min(allowed,max(0,src.distanceTo(hit.getPos())-.17));
        }
        return allowed/d;
    }

    /** Long blades track across the edge, heavy strikes fall with the blow, casters rise behind the seal. */
    static Frame finish(State s,Track track,double u){
        var mc=MinecraftClient.getInstance();
        // Keep the contact plane stable when the hero walks through the target or
        // the DEATH packet supplies a new hero position halfway through FINISH.
        Vec3d start=track.target;
        Vec3d torso=start.add(0,1.16,0),at=track.cut;
        Vec3d dir=at.subtract(torso).multiply(1,0,1);
        if(dir.lengthSquared()<.04)dir=track.axis.negate();
        else dir=dir.normalize();
        double d=at.distanceTo(torso);
        double lunge=ease(.13,.505,u),recover=ease(.505,.91,u);
        int family=switch(s.wid){case 1,2,4,9->1;case 3,6,8,13,14,15->2;case 7,10,11,16->3;default->0;};
        double side=(s.wid%2==0?-1:1);
        double tilt=switch(family){
            case 1->1.27-1.79*lunge+1.42*recover;
            case 2->-.64+1.13*lunge+1.01*recover;
            case 3->.62+.72*lunge-.8*recover;
            default->-.39+.31*lunge+.61*recover;
        };
        double yaw=switch(family){
            case 1->127-32*lunge-10*recover;
            case 2->146-48*lunge+17*recover;
            case 3->83+27*lunge+23*recover;
            default->123-47*lunge-13*recover;
        };
        // Distant kills stay beside the target, never fly across a chasm.
        Vec3d base=torso.lerp(at,Math.max(.45+.15*lunge,1-1.15/max(1,d)));
        double radius=(3.76-.81*lunge+1.18*recover)+min(2.5,d*.34)+(s.height()>3?.9:0);
        if(track.side==0){
            Vec3d chosen=base.add(BossPattern.turn(dir,side*yaw).multiply(radius)).add(0,tilt,0);
            Vec3d other=base.add(BossPattern.turn(dir,-side*yaw).multiply(radius)).add(0,tilt,0);
            double clear=clearance(mc.player,base,chosen);
            track.side=clear<.82 && clearance(mc.player,base,other)>clear+.11?-side:side;
        }
        Vec3d eye=base.add(BossPattern.turn(dir,track.side*yaw).multiply(radius)).add(0,tilt,0);
        eye=new Vec3d(eye.x,max(start.y+.38,eye.y),eye.z);
        return new Frame(base,eye);
    }

    // Scene time is paused with the client world. Widen before adding the fraction.
    static double clock(float delta){
        return SceneDirector.time()+MathHelper.clamp((double)delta,0,1);
    }

    private static Track current;
    static void clear(){current=null;}
    static double fov(float delta){
        // GameRenderer queries getFov before Camera.update, whereas filming is reset
        // on each client tick. The shot clock must be independent of that HUD flag.
        return current==null?0:current.zoom(clock(delta));
    }

    static Track begin(State s,double now,Shot live){
        if(current!=null && (now<current.seen-1 ||
                (s.action!=SHIFT || !current.matches(s)) && live.position().distanceTo(current.lastLive)>12))clear();
        if(current==null || !current.matches(s)){
            Shot start=current==null || current.last==null?live:current.last;
            double zoom=current==null?0:current.zoom(now);
            current=new Track(s,now,start,live.position(),zoom);
        }
        return current;
    }

    static Shot release(Entity player,Shot live,double now){
        if(current==null)return null;
        if(now<current.seen-1 || live.position().distanceTo(current.lastLive)>12){
            clear();return null;
        }
        Shot result=current.returnTo(player,live,now);
        if(result==null)clear();
        return result;
    }

    /** One continuously sampled camera per local action, across replicated State objects. */
    static final class Track {
        final java.util.UUID boss;
        final int action,serial,hero,origin,length;
        final Vec3d target,cut,axis;
        Vec3d focus;
        final Shot entry;
        final double seen,incoming,enter,exit;
        Shot last,leaving;
        Vec3d lastLive;
        double sample,side,radius=Double.NaN,orbit,turn,leaveTime,leaveZoom;
        boolean returning,blocked;

        Track(State s,double now,Shot entry,Vec3d live,double zoom){
            boss=s.uuid;serial=s.serial;action=s.action;hero=s.hero;
            target=s.target;cut=s.cut;axis=s.axis;
            seen=sample=now;origin=s.start;length=max(1,s.duration);
            this.entry=entry;incoming=zoom;lastLive=live;
            enter=s.finishing()?7.1:min(16,max(8,length*.145));
            exit=s.finishing()?8.2:min(22,max(9,length*.215));
        }
        boolean matches(State s){
            return boss.equals(s.uuid) && (serial==s.serial && action==s.action ||
                    action==FINISH && s.action==DEATH && s.executed && hero==s.hero);
        }
        double u(double now){return MathHelper.clamp((max(now,sample)-origin)/length,0.,1.);}
        double zoom(double now){
            if(blocked)return 0;
            now=max(now,sample);
            if(leaving!=null)return leaveZoom*(1-ease(0,6.5,now-leaveTime));
            double u=u(now),in=ease(0,enter,now-seen),out=ease(0,exit,origin+length-now);
            double target=action==SHIFT?-5*sin(2*PI*u):-(action==INTRO?6:4.25)*sin(PI*u);
            return (incoming*(1-in)+target*in)*out;
        }

        // Choose the short arc once per dissolve, then follow it across the branch cut.
        private static double unwrap(double last,double next){
            return last+MathHelper.wrapDegrees(next-last);
        }
        private Shot mix(Entity player,Shot from,Shot to,Vec3d at,double k){
            if(k<=0)return from;
            if(k>=1){
                orbit=turn=0;
                return to;
            }
            Vec3d a=from.position().subtract(at),b=to.position().subtract(at);
            Vec3d eye=from.position().lerp(to.position(),k);
            double r0=a.horizontalLength(),r1=b.horizontalLength();
            double arc=ease(.25,1,r0)*ease(.25,1,r1)*ease(.8,2.6,a.distanceTo(b));
            if(arc>0){
                double aa=atan2(a.x,a.z),bb=atan2(b.x,b.z);
                orbit=unwrap(orbit,toDegrees(bb-aa));
                double angle=aa+toRadians(orbit)*k,r=r0+(r1-r0)*k;
                eye=eye.lerp(new Vec3d(at.x+sin(angle)*r,eye.y,at.z+cos(angle)*r),arc);
            }else orbit=0;
            // At k=0 the checked vanilla camera is the exact endpoint, even near a wall.
            Vec3d source=from.position().lerp(at,k);
            eye=source.lerp(eye,clearance(player,source,eye));
            turn=unwrap(turn,to.yaw()-from.yaw());
            return new Shot(eye,(float)(from.yaw()+turn*k),(float)(from.pitch()+(to.pitch()-from.pitch())*k));
        }
        private Shot remember(Shot pose,Shot live){
            double base=last==null?live.yaw():last.yaw();
            lastLive=live.position();
            last=new Shot(pose.position(),(float)unwrap(base,pose.yaw()),pose.pitch());
            return last;
        }
        Shot resolve(Entity player,Vec3d at,Vec3d requested,Shot live,double now){
            if(blocked)return null;
            if(leaving!=null)return returnTo(player,live,now);
            double step=max(0,now-sample);
            sample=max(sample,now);
            double remaining=origin+length-sample;
            if(remaining<=0){last=null;return null;}
            double d=at.distanceTo(requested);
            double allowed=d*clearance(player,at,requested);
            if(allowed<.6){
                // A blocked opening cannot become a hard cut halfway through the shot.
                // If already filming, keep only a visible pose for the return.
                if(last==null){blocked=true;return null;}
                Vec3d old=last.position();
                double safe=clearance(player,focus,old);
                if(safe<1)last=new Shot(focus.lerp(old,safe),last.yaw(),last.pitch());
                return returnTo(player,live,sample);
            }
            // A new wall wins immediately. Withdraw from a corner over several frames.
            radius=Double.isNaN(radius)?allowed:min(allowed,radius+step*.58);
            Vec3d eye=at.lerp(requested,radius/d),view=at.subtract(eye);
            Shot ideal=new Shot(eye,(float)toDegrees(atan2(-view.x,view.z)),
                    (float)-toDegrees(atan2(view.y,view.horizontalLength())));
            double in=ease(0,enter,sample-seen),out=ease(0,exit,remaining);
            if(!returning && out<1){
                returning=true;
                turn=orbit=0;
            }
            focus=at;
            if(in*out==0 && entry.position().squaredDistanceTo(live.position())<1e-8 && last==null && incoming==0)return null;
            return remember(mix(player,returning?live:entry,ideal,at,in*out),live);
        }
        // A cancelled finisher or early stage change can outlive its server State.
        // Retain the outgoing pose only for a short, bounded return to live control.
        Shot returnTo(Entity player,Shot live,double now){
            if(last==null || leaving==null && now>=origin+length)return null;
            sample=max(sample,now);
            if(leaving==null){
                leaveTime=sample;leaveZoom=zoom(sample);leaving=last;
                turn=orbit=0;
            }
            double k=1-ease(0,6.5,sample-leaveTime);
            if(k==0){last=null;return null;}
            return remember(mix(player,live,leaving,focus,k),live);
        }
    }
    private CinematicLens(){}
}
