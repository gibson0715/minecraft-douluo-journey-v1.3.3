package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.Vec3d;
import java.util.*;

import static com.douluo.ui.CombatEvents.*;

/** One independent timer per equipped bone. Values and aim are snapshotted before the pose. */
final class BoneActions {
    private record Cast(Fighter f,ServerWorld world,int trigger,int part,int quality,StrikeArea area,double raw,Vec3d look){}
    private static final List<Cast> WAITING=new ArrayList<>();
    static void clear(){WAITING.clear();}
    static void cancel(ServerPlayerEntity p){WAITING.removeIf(c->c.f.player==p);}
    private static CombatBook.Area shape(int part){
        return switch(part){
            case 0->new CombatBook.Area("身",8,0,0,0,0,0);
            case 2->new CombatBook.Area("扇",8,0,0,0,100,0);
            case 3,5->new CombatBook.Area("身",5.5,0,0,0,0,0);
            default->new CombatBook.Area("自",0,0,0,0,0,0);
        };
    }
    static double base(int part,int q){
        return switch(part){
            case 0->q==5?42:4+3*q;
            case 2->q==5?63:6+4.5*q;
            case 3->q==5?54:5+4*q;
            case 5->q==5?30:3+2*q;
            default->0;
        };
    }
    static void start(ServerPlayerEntity player,int part,int quality){
        Fighter f=fighter(player);
        if(!f.active() || part<0 || part>=SoulBoneData.PART_COUNT || quality<1 || quality>5)return;
        if(player.hasVehicle() && part>=4)return;
        if(BossBattle.inCut(player)){message(player,"§7演出中，魂骨冷却未消耗");return;}
        String key="dl_bc"+part;
        int left=score(player,key);
        if(left>0){
            message(player,"§7"+SoulBoneData.PART_NAMES[part]+"冷却中，还需 "+((left+19)/20)+" 秒");
            return;
        }
        var path=StrikeArea.snapshot(player,shape(part));
        int wind=SoulBoneData.boneWind(part);
        score(player,key,SoulBoneData.COOLDOWN_TICKS);
        var c=new Cast(f,player.getServerWorld(),f.now()+wind,part,quality,path,
                base(part,quality)*f.multiplier(),player.getRotationVec(1));
        for(var p:watchers(player,BONE)){
            var buf=PacketByteBufs.create();
            buf.writeVarInt(player.getId());buf.writeUuid(player.getUuid());
            buf.writeByte(f.wid);buf.writeByte(part);buf.writeByte(quality);
            write(buf,path.origin());buf.writeFloat(player.getYaw());
            ServerPlayNetworking.send(p,BONE,buf);
        }
        if(wind==0)resolve(c);else WAITING.add(c);
        message(player,"§d魂骨技 · §e"+SoulBoneData.PART_NAMES[part]+" · "+SoulBoneData.skillName(part)+
                " §7("+SoulBoneData.QUALITY_NAMES[quality-1]+")");
    }
    static void tick(){
        if(WAITING.isEmpty())return;
        List<Cast> ready=null;
        for(var it=WAITING.iterator();it.hasNext();){
            Cast c=it.next();ServerPlayerEntity p=c.f.player;
            if(p.isRemoved() || p.getWorld()!=c.world || !c.f.active() || fighter(p)!=c.f ||
                    SoulBoneManager.qualityOf(p,c.part)!=c.quality || p.squaredDistanceTo(c.area.origin())>12*12){
                it.remove();continue;
            }
            if(c.trigger<=c.f.now()){
                if(ready==null)ready=new ArrayList<>();
                ready.add(c);it.remove();
            }
        }
        if(ready!=null)for(var c:ready)if(c.f.active() && !c.f.player.isRemoved())resolve(c);
    }
    private static void apply(LivingEntity e,StatusEffect status,int ticks,int power){
        e.addStatusEffect(new StatusEffectInstance(status,ticks,power,true,false,true));
    }
    private static void resolve(Cast c){
        ServerPlayerEntity p=c.f.player;int q=c.quality;
        SoundEvent sound=switch(c.part){
            case 0->SoundEvents.ENTITY_ILLUSIONER_CAST_SPELL;
            case 1->SoundEvents.BLOCK_BEACON_ACTIVATE;
            case 2->SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP;
            case 3->SoundEvents.ENTITY_GENERIC_EXPLODE;
            case 4->SoundEvents.ENTITY_ENDER_DRAGON_FLAP;
            default->SoundEvents.ENTITY_PHANTOM_FLAP;
        };
        c.world.playSound(null,p.getX(),p.getY(),p.getZ(),sound,SoundCategory.PLAYERS,c.part==3?.48f:.76f,c.part==3?.86f:1.28f);
        if(c.part==1){
            apply(p,StatusEffects.ABSORPTION,20*(8+2*q),q-1);
            apply(p,StatusEffects.RESISTANCE,20*(4+q),0);
            return;
        }
        if(c.part==4){
            p.addVelocity(c.look.x*.95,Math.max(.16,c.look.y*.35+.18),c.look.z*.95);
            p.velocityModified=true;
            apply(p,StatusEffects.SPEED,20*(4+q),1);return;
        }
        for(var e:c.area.hits(p,c.part==2?5:c.part==0?8:6)){
            if(!hit(p,e,c.raw,1) || !e.isAlive())continue;
            if(c.part==0){apply(e,StatusEffects.GLOWING,160,0);fx(e,MARK,18);}
            if(c.part!=2){
                int duration=c.part==0?100:c.part==3?80:60;
                apply(e,StatusEffects.SLOWNESS,duration,c.part==5?0:1);
                fx(e,SLOW,duration);
            }
            if(BossBattle.isBoss(e))continue;
            if(c.part==0){
                Vec3d inward=StrikeArea.horizontal(p.getPos().subtract(e.getPos())).multiply(.46);
                e.addVelocity(inward.x,.15,inward.z);
            }else if(c.part==2)e.addVelocity(c.look.x*.8,.28,c.look.z*.8);
            else if(c.part==3)push(p,e,2.35);
            else e.addVelocity(0,.25,0);
            e.velocityModified=true;
        }
        if(c.part==5 && !p.hasVehicle()){
            p.addVelocity(c.look.x*.35,.82,c.look.z*.35);p.velocityModified=true;
            apply(p,StatusEffects.SLOW_FALLING,160,0);
        }
    }
    private BoneActions(){}
}
