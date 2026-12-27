package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** The eater owns the wings. A new serving refreshes the minute without stacking
 * speed or granting a permanent flight unlock. GrowthManager applies zone rules. */
public final class WingGift {
    public static final Identifier CHANNEL=new Identifier("douluoui","mushroom_wings");
    public static final int DURATION=60*20;
    private static final Map<UUID,Serving> GIFTS=new HashMap<>();
    private record Serving(int entity,int expires){}
    private WingGift(){}

    static void serve(ServerPlayerEntity p){
        if(!p.isAlive() || p.isSpectator() || p.getServer()==null)return;
        if(GrowthManager.grounded(p)){
            p.sendMessageToClient(Text.literal("§d蘑菇肠 · 此处禁飞，仅获得疾行"),true);
            return;
        }
        GIFTS.put(p.getUuid(),new Serving(p.getId(),p.getServer().getTicks()+DURATION));
        send(p,DURATION,true);
        p.sendMessageToClient(Text.literal("§d蘑菇肠 · 透明翼 60 秒  §f双击 ")
                .append(Text.keybind("key.jump")).append(" 起飞"),true);
    }
    static boolean active(ServerPlayerEntity p,int now){
        var g=GIFTS.get(p.getUuid());
        return g!=null && g.entity==p.getId() && g.expires>now && p.isAlive() && !p.isSpectator();
    }
    static boolean tick(ServerPlayerEntity p,int now,boolean zone,boolean innate){
        var g=GIFTS.get(p.getUuid());
        if(g==null)return false;
        if(zone || !active(p,now)){
            GIFTS.remove(p.getUuid());
            send(p,0,false);
            if(!zone && !innate)landing(p);
            return false;
        }
        int left=g.expires-now;
        if(left==100 && !innate)p.sendMessageToClient(Text.literal("§e蘑菇肠 · 5 秒后收翼，请降落"),true);
        if((now+p.getId())%30==0)send(p,left,false);
        return true;
    }
    private static void send(ServerPlayerEntity p,int remaining,boolean bite){
        for(var viewer:CombatEvents.watchers(p,CHANNEL)){
            var b=PacketByteBufs.create();
            b.writeVarInt(p.getId());b.writeUuid(p.getUuid());
            b.writeVarInt(remaining);b.writeBoolean(bite);
            ServerPlayNetworking.send(viewer,CHANNEL,b);
        }
    }
    private static void landing(ServerPlayerEntity p){
        if(!p.isAlive() || p.isCreative() || p.isSpectator() || p.isOnGround() || !p.getAbilities().flying)return;
        // On disconnect the effect saves with the guest, even if no client is listening.
        SkillEffects.potion(p,StatusEffects.SLOW_FALLING,240,0);
        p.fallDistance=0;
    }
    static void forget(ServerPlayerEntity p){
        if(GIFTS.remove(p.getUuid())==null || p.isCreative() || p.isSpectator())return;
        if(CombatEvents.score(p,"dl_awakened")==1 && CombatEvents.score(p,"dl_power")>=40)return;
        landing(p);
        p.getAbilities().flying=false;
        p.getAbilities().allowFlying=false;
    }
    static void clear(){GIFTS.clear();}
}
