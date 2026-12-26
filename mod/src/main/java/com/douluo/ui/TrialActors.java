package com.douluo.ui;

import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.server.MinecraftServer;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** The datapack still owns spawning, quest state, completion and normal rewards. */
final class TrialActors {
    private static final String PREFIX="dl_scene_trial_";
    private record Entry(LivingEntity actor,String key) {}
    private static final Map<UUID,Entry> actors=new HashMap<>();
    static void init(){
        ServerEntityEvents.ENTITY_LOAD.register((entity,world)->{
            if(!(entity instanceof LivingEntity e))return;
            for(String tag:e.getCommandTags())if(tag.startsWith(PREFIX)){
                String key=tag.substring("dl_scene_".length());
                if(CombatBook.trial(key)!=null){
                    actors.put(e.getUuid(),new Entry(e,key));
                    break;
                }
            }
        });
        ServerEntityEvents.ENTITY_UNLOAD.register((entity,world)->{
            var old=actors.get(entity.getUuid());
            if(old!=null && old.actor==entity)actors.remove(entity.getUuid());
        });
    }
    static boolean contains(LivingEntity e){
        var entry=actors.get(e.getUuid());
        return entry!=null && entry.actor==e;
    }
    static void tick(MinecraftServer server){
        if(actors.isEmpty())return;
        for(var entry:java.util.List.copyOf(actors.values())){
            var actor=entry.actor;
            if(actor.isRemoved() || !actor.isAlive() || actor.getServer()!=server)continue;
            var model=actor.getFirstPassenger() instanceof DisplayEntity.ItemDisplayEntity item?item:null;
            BossBattle.drive(actor,entry.key,model);
        }
    }
    static void clear(){actors.clear();}
    private TrialActors(){}
}
