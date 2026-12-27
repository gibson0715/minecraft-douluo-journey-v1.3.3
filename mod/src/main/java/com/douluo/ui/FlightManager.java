package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.MovementType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Level and zone checks belong to GrowthManager. No flight ability is granted here. */
public final class FlightManager {
    public static final Identifier STATE=new Identifier("douluoui","flight_state");
    private static final Map<UUID,Track> LAST=new HashMap<>();
    private static final class Track {
        int wid,id;
        boolean borrowed;
        Vec3d pos;
        float speed,climb;
    }
    private FlightManager(){}
    public static boolean winged(int wid){return wid==3 || wid==6;}
    private static boolean eligible(PlayerEntity p){
        return p.getAbilities().allowFlying && p.getAbilities().flying && p.isAlive() &&
                !p.isCreative() && !p.isSpectator() && !p.hasVehicle() && !p.isFallFlying() &&
                !p.isSwimming() && !p.isTouchingWater() && !p.isInLava() && !p.isSleeping();
    }
    public static void tick(MinecraftServer server){
        if(server==null)return;
        int ticks=server.getTicks();
        for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList()){
            Track track=LAST.get(p.getUuid());
            boolean borrowed=WingGift.active(p,ticks);
            int w=eligible(p) && (borrowed || GrowthManager.readScore(server.getScoreboard(),p,"dl_awakened")==1 &&
                    GrowthManager.readScore(server.getScoreboard(),p,"dl_power")>=40)
                    ? GrowthManager.readScore(server.getScoreboard(),p,"dl_wuhun"):0;
            // Unawakened party guests borrow the flight pose, never the caster's powers.
            if(borrowed && eligible(p) && (w<1 || w>16))w=15;
            boolean on=w>=1 && w<=16;
            if(!on && track==null)continue;
            boolean changed=!on || track==null || track.wid!=w || track.id!=p.getId() || track.borrowed!=borrowed;
            if(on){
                if(changed){
                    track=new Track();track.wid=w;track.borrowed=borrowed;track.id=p.getId();track.pos=p.getPos();
                    LAST.put(p.getUuid(),track);
                }
                // Player movement packets update position, not necessarily server velocity.
                Vec3d d=p.getPos().subtract(track.pos);
                track.pos=p.getPos();
                if(d.lengthSquared()>9)d=Vec3d.ZERO;
                track.speed=MathHelper.lerp(.4f,track.speed,(float)d.horizontalLength());
                track.climb=MathHelper.lerp(.4f,track.climb,(float)d.y);
            }else LAST.remove(p.getUuid());
            if(!changed && (ticks+p.getId())%6!=0)continue;
            for(ServerPlayerEntity viewer:p.getServerWorld().getPlayers()){
                if(viewer!=p && viewer.squaredDistanceTo(p)>128*128 || !ServerPlayNetworking.canSend(viewer,STATE))continue;
                var buf=PacketByteBufs.create();
                buf.writeVarInt(p.getId());buf.writeUuid(p.getUuid());buf.writeVarInt(track.wid);
                buf.writeBoolean(on);buf.writeFloat(track.speed);buf.writeFloat(track.climb);buf.writeBoolean(track.borrowed);
                ServerPlayNetworking.send(viewer,STATE,buf);
            }
        }
        if(ticks%200==0)LAST.keySet().removeIf(uuid->server.getPlayerManager().getPlayer(uuid)==null);
    }
    public static void clear(){LAST.clear();}

    /** Controls are installed only on the logical client, from the authenticated STATE packet. */
    public interface Pilot {
        int spirit(PlayerEntity actor);
        int lift();
        default boolean borrowed(PlayerEntity actor){return false;}
    }
    private static Pilot pilot;
    public static void install(Pilot value){pilot=value;}
    public static boolean travel(PlayerEntity p,Vec3d input){
        if(!p.getWorld().isClient || pilot==null || !eligible(p) || !p.isLogicalSideForUpdatingMovement())return false;
        int wid=pilot.spirit(p);
        if(wid<1 || wid>16)return false;
        int lift=pilot.lift();
        // ClientPlayerEntity adds the vanilla vertical impulse immediately before travel.
        Vec3d prior=p.getVelocity().add(0,-lift*p.getAbilities().getFlySpeed()*3,0);
        Vec3d motion=thrust(prior,input,p.getYaw(),p.getPitch(),lift,p.isSprinting(),winged(wid) || pilot.borrowed(p));
        Vec3d from=p.getPos();
        p.setVelocity(motion);
        p.move(MovementType.SELF,motion);
        Vec3d moved=p.getPos().subtract(from);
        p.onLanding();
        p.updateLimbs(true);
        p.increaseTravelMotionStats(moved.x,moved.y,moved.z);
        return true;
    }
    /** A flying wing coasts through turns, trades height for speed and brakes on a flare.
     *  Soul flight accelerates along the commanded vector and holds position on release. */
    static Vec3d thrust(Vec3d prior,Vec3d input,float yaw,float pitch,int lift,boolean sprint,boolean wing){
        double factor=Math.max(1,input.horizontalLength());
        double forward=input.z/factor,side=input.x/factor;
        double a=Math.toRadians(yaw),tilt=Math.toRadians(MathHelper.clamp(pitch,-85,85));
        double sin=Math.sin(a),cos=Math.cos(a);
        double dive=Math.max(0,Math.sin(tilt))*Math.max(0,forward);
        double cruise=wing?(sprint?1.17:.88)+dive*.28:(sprint?1.06:.76)+dive*.10;
        double along=forward<0?forward*.40:forward*cruise*Math.cos(tilt);
        if(wing)along+=dive*.36;
        if(lift<0)along*=wing?.56:.42;
        double cross=side*(wing?.42:.58);
        double vertical=lift==0?-Math.sin(tilt)*Math.max(0,forward)*(wing?.84:.63):lift*(lift>0?.48:.54);
        double response=forward<-.05?.29:input.horizontalLengthSquared()<.002?(wing?.155:.34):(wing?.13:.215);
        double x=MathHelper.lerp(response,prior.x,cross*cos-along*sin);
        double z=MathHelper.lerp(response,prior.z,cross*sin+along*cos);
        double y=MathHelper.lerp(lift!=0?.30:wing?.19:.29,prior.y,vertical);
        double cap=wing?1.34:1.16;
        double scale=Math.max(1,Math.hypot(x,z)/cap);
        return new Vec3d(Math.abs(x)<.002?0:x/scale,Math.abs(y)<.002?0:MathHelper.clamp(y,-.90,.58),
                Math.abs(z)<.002?0:z/scale);
    }
}
