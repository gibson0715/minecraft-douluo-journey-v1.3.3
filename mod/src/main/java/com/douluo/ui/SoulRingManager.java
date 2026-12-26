package com.douluo.ui;

import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;

import static com.douluo.ui.CombatEvents.score;

/** Soul rings are cosmetic. Encode ten slots in one integer alongside the existing outfit update. */
public final class SoulRingManager {
    public static final String TAG="dl_soul_ring";
    private SoulRingManager(){}

    static int palette(ServerPlayerEntity p) {
        if(!p.isAlive() || p.isSpectator() || !p.getCommandTags().contains("dl_wuhun_on"))return 0;
        int n=Math.min(9,score(p,"dl_rings"));
        int word=0;
        for(int i=0;i<n;i++){
            int tier=score(p,"dl_ring"+(i+1));
            if(tier<1)continue;
            int year=score(p,"dl_ringyr"+(i+1));
            if(year>0)tier=RingMeta.tierOfYear(year);
            // 6 is the god-bestowed tenth ring. The seventh visual key is reserved for platinum.
            int style=year>=1_000_000?7:Math.min(5,tier);
            word|=style<<(3*i);
        }
        if(n==9 && score(p,"dl_god_ring")>=1)word|=6<<27;
        return word;
    }

    private static boolean legacy(DisplayEntity.ItemDisplayEntity e){
        if(e.getCommandTags().contains("dl_absorb_ring"))return true;
        if(!e.getCommandTags().contains(TAG))return false;
        for(String tag:e.getCommandTags())if(tag.startsWith("dl_soul_ring_slot_"))return true;
        return false;
    }
    // Older saves may have a follower in an unloaded chunk. Only retire this module's tagged displays.
    private static void retire(ServerPlayerEntity p){
        var w=p.getServerWorld();
        for(var marker:w.getEntitiesByClass(net.minecraft.entity.MarkerEntity.class,p.getBoundingBox().expand(48,24,48),
                e->e.getCommandTags().contains("dl_break_cast")))marker.discard();
        for(var e:w.getEntitiesByClass(DisplayEntity.ItemDisplayEntity.class,
                p.getBoundingBox().expand(48,24,48),SoulRingManager::legacy))e.discard();
    }
    public static void tick(MinecraftServer server) {
        for(var p:server.getPlayerManager().getPlayerList())
            if(p.age==8 || (p.getId()+server.getTicks())%200==0)retire(p);
    }
    public static void clearAll(MinecraftServer server){
        for(var p:server.getPlayerManager().getPlayerList())retire(p);
    }
}
