package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;

import java.util.*;
import static com.douluo.ui.CombatEvents.*;
import static java.lang.Math.*;

/** One moving visual per owner. Its only item is already in the normal inventory.
 * Nothing here can mint a second item or write a soul-ring score. */
public final class RingLead {
    public static final Identifier CHANNEL=new Identifier("douluoui","ring_lead");
    private static final Map<UUID,Link> LIVE=new HashMap<>();
    private static int sequence;
    public static final int READY=0, MOVING=1, DANGER=2, BUSY=3, LEVEL=4, FULL=5, CAP=6;
    public static String reason(int state){
        return switch(state){
            case MOVING -> "停稳后可入定";
            case DANGER -> "先脱离战斗";
            case BUSY -> "等当前动作结束";
            case LEVEL -> "尚未达到吸收等级";
            case FULL -> "九环已满";
            case CAP -> "当前环位年份超限";
            default -> "可入定";
        };
    }
    private static final class Link {
        final ServerPlayerEntity owner;
        final ServerWorld world;
        final int token=++sequence,cmd,year,sp;
        int idle,threat,age,state=MOVING,nextCommand;
        Vec3d last,source,point;
        Link(ServerPlayerEntity p,ItemStack item,Vec3d where){
            owner=p;world=p.getServerWorld();
            cmd=CustomItems.cmdOf(item);
            var n=item.getNbt();
            year=n==null?0:n.getInt("dl_year");sp=n==null?0:n.getInt("dl_sp");
            last=p.getPos();source=point=where;
        }
        int slot(){return SoulRingAbsorbManager.findRing(owner,cmd,year,sp);}
        boolean fighting(){
            Fighter f=fighter(owner);
            return owner.hurtTime>0 || owner.isOnFire() || f.guarding() || f.dodging()
                    || f.now()-max(f.lastCast,f.lastBasic)<30 || BossBattle.inArena(owner);
        }
        boolean targeted(){
            return !world.getEntitiesByClass(MobEntity.class,owner.getBoundingBox().expand(12,7,12),
                    m->m.isAlive() && m.getTarget()==owner && m.squaredDistanceTo(owner)<=144).isEmpty();
        }
        int ready(boolean immediate){
            if(owner.getCommandTags().contains("dl_in_dialog") || owner.isSleeping() || owner.hasVehicle())return BUSY;
            if(threat>0 || fighting() || immediate && targeted())return DANGER;
            if(idle<8 || !owner.isOnGround() || owner.isFallFlying() || owner.isTouchingWater() || owner.isInLava()
                    || owner.squaredDistanceTo(last)>.0025 || age<12)return MOVING;
            int next=score(owner,"dl_rings")+1;
            if(next>9)return FULL;
            if(score(owner,"dl_awakened")<1 || score(owner,"dl_power")<10*next)return LEVEL;
            if(next<=3 && year>=10_000 || next<=6 && year>=100_000)return CAP;
            return READY;
        }
        void move(){
            age++;
            if(owner.squaredDistanceTo(last)>.0025 || !owner.isOnGround())idle=0;
            else idle=min(20,idle+1);
            if(threat>0)threat--;
            if(fighting() || age%6==1 && targeted())threat=32;
            state=ready(false);
            Vec3d feet=owner.getPos();
            double yaw=toRadians(owner.bodyYaw),x=cos(yaw),z=sin(yaw);
            double trail=idle>=8?.62:1.07;
            Vec3d goal=feet.add(x*.89+z*trail,.59+.054*sin(age*.085),z*.89-x*trail);
            double take=RingTiming.ease(age/12.);
            Vec3d next=age<=12?source.lerp(goal,take).add(0,.32*sin(take*PI),0):point.lerp(goal,.219);
            if(age>=12){
                if(next.squaredDistanceTo(feet)>6.25)next=goal;
                Vec3d center=feet.add(0,.68,0);
                var hit=world.raycast(new RaycastContext(center,next,RaycastContext.ShapeType.COLLIDER,
                        RaycastContext.FluidHandling.NONE,owner));
                if(hit.getType()!=HitResult.Type.MISS)next=center.lerp(hit.getPos(),.61);
            }
            point=next;last=feet;
        }
        void sync(boolean active){
            for(var v:watchers(owner,CHANNEL)){
                if(v!=owner && v.squaredDistanceTo(owner)>28*28)continue;
                var b=PacketByteBufs.create();
                b.writeVarInt(owner.getId());b.writeUuid(owner.getUuid());b.writeInt(token);b.writeBoolean(active);
                if(active){
                    b.writeVarInt(year);b.writeVarInt(sp);b.writeByte(state);b.writeByte(min(60,age));
                    write(b,point);
                }
                ServerPlayNetworking.send(v,CHANNEL,b);
            }
        }
    }
    static void register(){
        ServerPlayNetworking.registerGlobalReceiver(CHANNEL,(s,p,h,b,r)->{
            if(b.readableBytes()!=5)return;
            int token=b.readInt(),input=b.readUnsignedByte();
            if(input>1)return;
            s.execute(()->{
                if(s.getPlayerManager().getPlayer(p.getUuid())!=p)return;
                Link a=LIVE.get(p.getUuid());
                if(a==null || a.owner!=p || token!=a.token)return;
                if(s.getTicks()<a.nextCommand)return;
                a.nextCommand=s.getTicks()+5;
                if(input==0)cancel(p,"§b引导结束，魂环保留在背包。");
                else confirm(p,a);
            });
        });
    }
    static boolean active(ServerPlayerEntity p){return p!=null && LIVE.containsKey(p.getUuid());}
    static boolean canBegin(ServerPlayerEntity p){
        if(p==null || !p.isAlive() || p.isSpectator() || p.isRemoved() || p.getCommandTags().contains("dl_in_dialog")
                || BossBattle.inCut(p) || SoulRingAbsorbManager.isAbsorbing(p))return false;
        if(active(p)){message(p,"§e已有魂环跟随，请先收存或吸收。");return false;}
        return true;
    }
    static boolean begin(ServerPlayerEntity p,ItemStack item,Vec3d where){
        if(!canBegin(p) || !item.isOf(Items.SNOWBALL) || where==null || p.squaredDistanceTo(where)>64)return false;
        var a=new Link(p,item,where);
        if(a.cmd<2101 || a.cmd>2106 || a.year<0 || a.sp<0 || a.slot()<0)return false;
        LIVE.put(p.getUuid(),a);a.sync(true);
        if(!ServerPlayNetworking.canSend(p,CHANNEL))message(p,"§b跟随中 · 到安全处右键入定");
        return true;
    }
    static boolean useItem(ServerPlayerEntity p,ItemStack item){
        if(p==null || item==null || !item.isOf(Items.SNOWBALL))return false;
        int cmd=CustomItems.cmdOf(item);
        if(cmd<2101 || cmd>2106)return false;
        Link a=LIVE.get(p.getUuid());
        if(a!=null){
            if(item.hasNbt() && a.cmd==cmd && a.year==item.getNbt().getInt("dl_year") && a.sp==item.getNbt().getInt("dl_sp")){
                if(p.isSneaking())cancel(p,"§b已停止引导，魂环保留在背包。");
                else confirm(p,a);
            }else message(p,"§e请先收存正在跟随的魂环。");
            return true;
        }
        if(p.isSneaking())return begin(p,item,p.getPos().add(0,1.1,0));
        return SoulRingAbsorbManager.drawFrom(p,item,null);
    }
    private static boolean confirm(ServerPlayerEntity p,Link a){
        if(p!=a.owner || !p.isAlive() || p.isRemoved() || p.isSpectator() || a.world!=p.getWorld() || a.point.squaredDistanceTo(p.getPos())>64)
            return false;
        int slot=a.slot();
        if(slot<0){cancel(p,"§7引导结束，魂环已离开背包。");return false;}
        int status=a.ready(true);
        if(status!=READY){
            a.state=status;a.sync(true);
            if(!ServerPlayNetworking.canSend(p,CHANNEL))message(p,"§e"+reason(status));
            return false;
        }
        SoulRingAbsorbManager.drawFrom(p,p.getInventory().getStack(slot),a.point);
        return SoulRingAbsorbManager.isAbsorbing(p);
    }
    static void cancel(ServerPlayerEntity p,String notice){
        Link a=LIVE.remove(p.getUuid());
        if(a==null)return;
        if(!p.isRemoved())a.sync(false);
        if(notice!=null)message(p,notice);
    }
    static void tick(MinecraftServer s){
        if(LIVE.isEmpty())return;
        for(var it=LIVE.values().iterator();it.hasNext();){
            var a=it.next();var p=a.owner;
            if(!p.isAlive() || p.isRemoved() || p.isSpectator() || !p.getWorld().equals(a.world)
                    || s.getPlayerManager().getPlayer(p.getUuid())!=p || SoulRingAbsorbManager.isAbsorbing(p)
                    || p.squaredDistanceTo(a.last)>144 || a.slot()<0){
                it.remove();
                if(!p.isRemoved())a.sync(false);
                continue;
            }
            int previous=a.state;a.move();
            if(a.age<=15 || a.age%(a.idle>=8?8:3)==0 || previous!=a.state)a.sync(true);
        }
    }
    static void clear(){LIVE.clear();}
    private RingLead(){}
}
