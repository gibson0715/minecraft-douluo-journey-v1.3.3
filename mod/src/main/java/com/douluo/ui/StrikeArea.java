package com.douluo.ui;

import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.decoration.ArmorStandEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.passive.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;

import java.util.*;

/** Server snapshot. All extents are in blocks, angles are the complete aperture in degrees. */
record StrikeArea(CombatBook.Area area,Vec3d origin,Vec3d eye,Vec3d end,Vec3d forward,UUID locked) {
    static boolean enemy(ServerPlayerEntity caster,LivingEntity e) {
        if (!e.isAlive() || e.isRemoved() || e.isInvulnerable() || e.isSpectator() || e.isTeammate(caster)
                || e instanceof net.minecraft.entity.player.PlayerEntity || e instanceof ArmorStandEntity
                || e instanceof VillagerEntity || e instanceof IronGolemEntity || e instanceof MerchantEntity
                || (e instanceof TameableEntity pet && pet.isTamed()))return false;
        var tags=e.getCommandTags();
        return !tags.contains("dl_npc") && !tags.contains("dl_in_dialog") &&
                (tags.contains("dl_boss") || tags.contains("dl_soulbeast") || !(e instanceof PassiveEntity));
    }

    static Vec3d limit(Entity actor,Vec3d start,Vec3d desired) {
        HitResult ray=actor.getWorld().raycast(new RaycastContext(start,desired,
                RaycastContext.ShapeType.COLLIDER, RaycastContext.FluidHandling.NONE,actor));
        if(ray.getType()==HitResult.Type.MISS)return desired;
        Vec3d leg=ray.getPos().subtract(start);
        return start.add(leg.normalize().multiply(Math.max(0,leg.length()-.045)));
    }
    static boolean visible(Entity actor,Vec3d start,Vec3d target) {
        return actor.getWorld().raycast(new RaycastContext(start,target,
                RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,actor)).getType()==HitResult.Type.MISS;
    }
    static Vec3d horizontal(Vec3d v) {
        return new Vec3d(v.x,0,v.z).normalize();
    }
    static Vec3d flatFromYaw(float yaw) {
        double radians=Math.toRadians(yaw);
        return new Vec3d(-Math.sin(radians),0,Math.cos(radians));
    }
    static Vec3d closest(Box box,Vec3d origin) {
        return new Vec3d(MathHelper.clamp(origin.x,box.minX,box.maxX),
                MathHelper.clamp(origin.y,box.minY,box.maxY),MathHelper.clamp(origin.z,box.minZ,box.maxZ));
    }
    /** Measure reach from the eye to animated flesh, including low tails and extended limbs. */
    static Vec3d contactPoint(ServerPlayerEntity p,LivingEntity e,double reach,boolean sight){
        Vec3d eye=p.getEyePos(),best=null;
        double limit=reach*reach;
        for(Box box:BossBattle.boxes(e)){
            Vec3d at=closest(box,eye);
            double d=at.squaredDistanceTo(eye);
            if(d>limit || sight && !visible(p,eye,at))continue;
            limit=d;best=at;
        }
        return best;
    }
    private static boolean footing(ServerPlayerEntity p, Box body,double depth){
        double x=(body.minX+body.maxX)*.5,z=(body.minZ+body.maxZ)*.5;
        // The centre of the sole must be supported. The outer edge can overlap a ledge
        // by a fraction of a pixel and still round off the block on the client.
        var sole=new Box(x-.029,body.minY-depth,z-.029,x+.029,body.minY+.001,z+.029);
        return p.getWorld().getBlockCollisions(p,sole).iterator().hasNext();
    }
    /**
     * V1.4.0 突进落点：沿朝向逐步推进，允许上/下半砖、台阶和最多 1.5 格的小落差；
     * 无法继续时在最后一个合法落脚点停下（由调用方原地完成后续判定），不再整体判失败。
     */
    static Vec3d travelEnd(ServerPlayerEntity p,Vec3d dest){
        Vec3d start=p.getPos();
        if(p.hasVehicle() || p.isSleeping() || !p.isAlive())return start;
        Vec3d delta=dest.subtract(start);
        Vec3d flat=new Vec3d(delta.x,0,delta.z);
        double distance=flat.length();
        if(!Double.isFinite(distance) || distance<.15 || distance>32.001)return start;
        if(Math.abs(delta.y)>1.3)return start;
        Vec3d dir=flat.normalize();
        var world=p.getServerWorld();
        Box body=p.getBoundingBox();
        double feetY=start.y;
        boolean grounded=p.isOnGround() || footing(p,body,.2);
        double step=.12;
        int steps=(int)Math.ceil(distance/step);
        double traveled=0;
        // 首选原地形；其次沿台阶/半砖下落或抬升。抬升顺序放在下落之后，避免在平地上误吸附到空中。
        double[] offsets={0,-.5,-1.0,-1.5,.5,1.0};
        // An edge can carry the front of the foot up a stair, or the heel on the way down.
        // A dash can end only after the centre of the sole has support again.
        double stableY=feetY, stableDistance=0;
        double edgeReach=body.getXLength()*.5/Math.max(Math.abs(dir.x),Math.abs(dir.z))+.005;
        for(int n=1;n<=steps;n++){
            double d=Math.min(distance,n*step);
            double dx=dir.x*d,dz=dir.z*d;
            boolean ok=false;
            double nextY=feetY;
            if(!grounded){
                Box probe=body.offset(dx,0,dz);
                if(world.getWorldBorder().contains(probe) && world.isSpaceEmpty(p,probe)){traveled=d;ok=true;}
            }else{
                for(double off:offsets){
                    double candidate=feetY+off;
                    Box probe=body.offset(dx,candidate-start.y,dz);
                    if(!world.getWorldBorder().contains(probe) || !world.isSpaceEmpty(p,probe))continue;
                    if(off>0){
                        var lift=body.offset(dir.x*traveled,feetY-start.y,dir.z*traveled).stretch(0,off,0);
                        if(!world.isSpaceEmpty(p,lift))continue;
                    }
                    if(footing(p,probe,.34)){
                        stableDistance=d;
                        stableY=candidate;
                    }else if(off<0 || d-stableDistance>edgeReach+step || !stepSupport(world,p,probe))continue;
                    nextY=candidate;traveled=d;ok=true;break;
                }
            }
            if(!ok)break;
            feetY=nextY;
        }
        if(grounded){traveled=stableDistance;feetY=stableY;}
        Vec3d end=new Vec3d(start.x+dir.x*traveled,feetY,start.z+dir.z*traveled);
        return end.squaredDistanceTo(start)<.01?start:end;
    }
    private static boolean stepSupport(ServerWorld world,ServerPlayerEntity p,Box body){
        var sole=new Box(body.minX,body.minY-.075,body.minZ,body.maxX,body.minY+.001,body.maxZ);
        return world.getBlockCollisions(p,sole).iterator().hasNext();
    }
    static StrikeArea snapshot(ServerPlayerEntity actor,CombatBook.Area g) {
        return snapshot(actor,g,false);
    }
    static StrikeArea snapshot(ServerPlayerEntity actor,CombatBook.Area g,boolean targetFriends) {
        Vec3d eye=actor.getEyePos(),origin=actor.getPos(),f=flatFromYaw(actor.getYaw());
        Vec3d aim=actor.getRotationVec(1).normalize();
        Vec3d end=origin;
        UUID lock=null;
        if(g.line()){
            boolean dash=g.shape().equals("突");
            Vec3d far=limit(actor,eye,eye.add((dash?f:aim).multiply(g.length())));
            if(dash){
                end=travelEnd(actor,origin.add(f.multiply(far.distanceTo(eye))));
            } else end=far.subtract(0,.95,0);
        } else if(g.reach()>0){
            boolean ally=g.shape().equals("友");
            Vec3d far=limit(actor,eye,eye.add(aim.multiply(g.reach())));
            LivingEntity target=best(actor,eye,aim,far.distanceTo(eye),ally,ally?.19:g.shape().equals("点")?.08:.145);
            if(targetFriends && g.ground()){
                // A mixed heal/strike may be aimed straight at a friendly body. Respect block occlusion.
                LivingEntity friend=best(actor,eye,aim,far.distanceTo(eye),true,.055);
                if(friend!=null && (target==null || friend.squaredDistanceTo(eye)<target.squaredDistanceTo(eye)))
                    target=friend;
            }
            if(target!=null){
                end=target.getPos(); lock=target.getUuid();
            } else if(!ally) {
                Vec3d drop=limit(actor,far,far.add(0,-3,0));
                end=Math.abs(drop.y-far.y)<2.99?drop:far.subtract(0,Math.max(0,actor.getStandingEyeHeight()),0);
            }
        } else if(g.shape().equals("扇"))end=origin.add(f.multiply(g.radius()));
        return new StrikeArea(g,origin,eye,end,f,lock);
    }
    /** Aim assist never rotates the player or chooses a target behind a solid face. */
    static LivingEntity best(ServerPlayerEntity p,Vec3d start,Vec3d aim,double reach,boolean ally,double widen) {
        LivingEntity best=null;
        double bestScore=Double.MAX_VALUE;
        for(LivingEntity candidate:p.getServerWorld().getEntitiesByClass(LivingEntity.class,
                new Box(start,start.add(aim.multiply(reach))).expand(14+reach*widen),e->ally?
                        (e instanceof ServerPlayerEntity && e!=p && e.isAlive() && !e.isSpectator()):enemy(p,e))){
            for(Box box:BossBattle.boxes(candidate)){
            double along=aim.dotProduct(box.getCenter().subtract(start));
            if(closest(box,start).squaredDistanceTo(start)>reach*reach)continue;
            along=Math.max(0,along);
            Vec3d touch=DragonSweep.contact(start,aim,reach,.14+widen*along,box);
            if(touch==null || !visible(p,start,touch))continue;
            double score=1-aim.dotProduct(touch.subtract(start).normalize())+along*.00038;
            if(score<bestScore || (score==bestScore && best!=null && candidate.getId()<best.getId())){
                best=candidate; bestScore=score;
            }
            }
        }
        return best;
    }

    Vec3d beamEnd() { return area.shape().equals("线")?end.add(0,.95,0):end.add(eye.subtract(origin)); }
    boolean includes(LivingEntity e) {
        return includes(area,origin,eye,end,forward,locked,e);
    }
    static boolean includes(CombatBook.Area g,Vec3d origin,Vec3d eye,Vec3d end,Vec3d f,UUID locked,LivingEntity entity) {
        for(Box box:BossBattle.boxes(entity))
            if(touches(g,origin,eye,end,f,locked,entity.getUuid(),box))return true;
        return false;
    }
    static boolean touches(CombatBook.Area g,Vec3d origin,Vec3d eye,Vec3d end,Vec3d f,UUID locked,UUID entity,Box box) {
        return contact(g,origin,eye,end,f,locked,entity,box)!=null;
    }
    private static Vec3d contact(CombatBook.Area g,Vec3d origin,Vec3d eye,Vec3d end,Vec3d f,UUID locked,UUID entity,Box box) {
        if(g.line()){
            Vec3d delta=(g.shape().equals("线")?end.add(0,.95,0):end.add(eye.subtract(origin))).subtract(eye);
            return DragonSweep.contact(eye,delta.normalize(),delta.length(),g.halfWidth(),box);
        }
        if(g.shape().equals("锁") || g.shape().equals("链")){
            if(!entity.equals(locked))return null;
            Vec3d v=closest(box,eye);
            return v.squaredDistanceTo(eye)<=g.reach()*g.reach()?v:null;
        }
        Vec3d p=g.ground() || g.shape().equals("友") ?end:origin;
        if(box.maxY<p.y-2.5 || box.minY>p.y+2.5)return null;
        double y=Math.max(Math.max(box.minY,p.y-2.5),Math.min(eye.y,Math.min(box.maxY,p.y+2.5)));
        return sector(p,f,g.radius(),g.shape().equals("扇")?g.angleDeg():360,box,y);
    }
    /** The disk and horizontal box are convex. If their closest point is outside
     * the cone, a valid contact must cross one of the two radial boundary segments. */
    static Vec3d sector(Vec3d p,Vec3d f,double r,double angle,Box box,double y){
        double dx=Math.min(box.maxX,Math.max(box.minX,p.x))-p.x;
        double dz=Math.min(box.maxZ,Math.max(box.minZ,p.z))-p.z;
        double d2=dx*dx+dz*dz;
        if(r<0 || angle<0 || d2>r*r+1.e-7)return null;
        double a=Math.toRadians(angle*.5);
        if(d2<1.e-12 || angle>=360 || dx*f.x+dz*f.z+1.e-9>=Math.sqrt(d2)*Math.cos(a))
            return new Vec3d(p.x+dx,y,p.z+dz);
        double c=Math.cos(a),s=Math.sin(a);
        double x=f.x*c+f.z*s,z=f.z*c-f.x*s;
        double u=boundary(p,x,z,box,r);
        double ox=f.x*c-f.z*s,oz=f.z*c+f.x*s;
        double v=boundary(p,ox,oz,box,r);
        if(u<=v && u<=r)return new Vec3d(p.x+u*x,y,p.z+u*z);
        if(v<=r)return new Vec3d(p.x+v*ox,y,p.z+v*oz);
        return null;
    }
    private static double boundary(Vec3d p,double x,double z,Box b,double r){
        double near=0,far=r;
        if(Math.abs(x)<1.e-10){
            if(p.x<b.minX || p.x>b.maxX)return Double.POSITIVE_INFINITY;
        }else{
            double u=(b.minX-p.x)/x,v=(b.maxX-p.x)/x;
            near=Math.max(near,Math.min(u,v));far=Math.min(far,Math.max(u,v));
        }
        if(Math.abs(z)<1.e-10){
            if(p.z<b.minZ || p.z>b.maxZ)return Double.POSITIVE_INFINITY;
        }else{
            double u=(b.minZ-p.z)/z,v=(b.maxZ-p.z)/z;
            near=Math.max(near,Math.min(u,v));far=Math.min(far,Math.max(u,v));
        }
        return near<=far+1.e-8?Math.min(near,r):Double.POSITIVE_INFINITY;
    }
    private boolean touchesVisiblePart(ServerPlayerEntity actor,LivingEntity e,Vec3d from){
        for(Box box:BossBattle.boxes(e)){
            Vec3d point=contact(area,origin,eye,end,forward,locked,e.getUuid(),box);
            if(point==null || !visible(actor,eye,point))continue;
            if(!area.ground() || visible(actor,from,point))return true;
        }
        return false;
    }
    List<LivingEntity> hits(ServerPlayerEntity actor,int cap) {
        if(area.shape().equals("自") || area.shape().equals("友") || area.shape().equals("群"))return List.of();
        double r=area.extent()+area.radius()+14;
        Vec3d from=area.ground()?end.add(0,1,0):eye;
        List<LivingEntity> chosen=actor.getServerWorld().getEntitiesByClass(LivingEntity.class,new Box(origin,origin).expand(r),
                e->enemy(actor,e)&&touchesVisiblePart(actor,e,from));
        Vec3d direction=area.line()?beamEnd().subtract(eye).normalize():forward;
        chosen.sort(Comparator.<LivingEntity>comparingInt(e -> e.getUuid().equals(locked)?0:1)
                .thenComparingDouble(e -> area.ground()?e.squaredDistanceTo(end):
                        1-direction.dotProduct(e.getBoundingBox().getCenter().subtract(eye).normalize()))
                .thenComparingDouble(e -> e.squaredDistanceTo(origin)).thenComparingInt(Entity::getId));
        if(area.shape().equals("链") && !chosen.isEmpty()){
            while(chosen.size()<cap){
                LivingEntity last=chosen.get(chosen.size()-1);
                double jump=area.jumpRadius();
                var next=actor.getServerWorld().getEntitiesByClass(LivingEntity.class,last.getBoundingBox().expand(jump),
                    e -> enemy(actor,e)&&!chosen.contains(e)&&last.squaredDistanceTo(e)<=jump*jump
                            && visible(actor,last.getEyePos(),e.getBoundingBox().getCenter()))
                    .stream().min(Comparator.<LivingEntity>comparingDouble(e -> last.squaredDistanceTo(e))
                                .thenComparingInt(Entity::getId)).orElse(null);
                if(next==null)break;
                chosen.add(next);
            }
        }
        return chosen.size()>cap?chosen.subList(0,cap):chosen;
    }
    static boolean supportsAtImpact(int code){
        return switch(code){case 603,709,1010,1406,1408,1610 -> true;default -> false;};
    }
    Vec3d benefitCenter(){
        return area.ground() || area.shape().equals("友")?end:origin;
    }
    boolean inBenefitArea(int code,UUID id,Vec3d feet,Box body){
        if(area.ground()){
            // Use the actual marker's disk and vertical tolerance for both effects of a mixed skill.
            return touches(area,origin,eye,end,forward,locked,id,body);
        }
        // Sacred beam attacks down the line, but its cleanse and shield apply to the party in range.
        if(code==610)return feet.squaredDistanceTo(origin)<=area.length()*area.length();
        if(area.shape().equals("友") && locked!=null){
            if(locked.equals(id))return origin.squaredDistanceTo(feet)<=area.reach()*area.reach();
            if(area.radius()==0)return false;
        }
        return feet.squaredDistanceTo(benefitCenter())<=area.radius()*area.radius()+.25;
    }
    List<ServerPlayerEntity> allies(ServerPlayerEntity actor,int cap,int code) {
        Vec3d p=benefitCenter();
        boolean directed=area.shape().equals("友");
        Vec3d from=area.ground()?p.add(0,1,0):directed?actor.getEyePos():eye;
        List<ServerPlayerEntity> allies=new ArrayList<>();
        if(area.shape().equals("自"))return List.of(actor);
        StrikeArea live=this;
        if(directed){
            var receiver=locked==null?actor:actor.getServerWorld().getPlayerByUuid(locked);
            if(receiver==null || !receiver.isAlive() || receiver.isSpectator() || receiver.getWorld()!=actor.getWorld()
                    || receiver.squaredDistanceTo(actor)>area.reach()*area.reach()
                    || !visible(actor,from,receiver.getEyePos()))return allies;
            // Follow the selected person's identity, including a self-cast.
            // The party disk moves with the receiver until the actual contact tick.
            p=receiver.getPos();
            live=new StrikeArea(area,actor.getPos(),from,p,forward,receiver.getUuid());
        }
        for(ServerPlayerEntity a:actor.getServerWorld().getPlayers()){
            if(!a.isAlive() || a.isSpectator())continue;
            if(!live.inBenefitArea(code,a.getUuid(),a.getPos(),a.getBoundingBox()) ||
                    !visible(actor,from,a.getEyePos()))continue;
            allies.add(a);
        }
        final var hub=p;
        UUID favorite=live.locked;
        allies.sort(Comparator.<ServerPlayerEntity>comparingInt(a->a.getUuid().equals(favorite)?0:1)
                .thenComparingDouble(a->a.squaredDistanceTo(hub)).thenComparingInt(Entity::getId));
        return allies.size()>cap?allies.subList(0,cap):allies;
    }
}
