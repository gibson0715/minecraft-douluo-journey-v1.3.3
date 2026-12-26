package com.douluo.ui;

import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;

/** The datapack assigns an increasing round number to the eight accepted players.
 * A scoreboard value and a saved tag survive logout. A tag alone cannot join a later run. */
final class ArenaParty {
    static final int MAX=8;
    static final String INSIDE="dl_in_arena", LEADER="dl_arena_lead";
    private static final String ROUND="dl_arena_round";
    private ArenaParty(){}

    static int arenaScore(ServerWorld world,String key){
        var sb=world.getScoreboard();
        var objective=sb.getObjective(key);
        if(objective==null || !sb.playerHasObjective("#arena",objective))return 0;
        return sb.getPlayerScore("#arena",objective).getScore();
    }
    static int active(ServerWorld world){
        return arenaScore(world,"dl_arena_busy")==1?arenaScore(world,ROUND):0;
    }
    static boolean matches(boolean tagged,int own,int running){
        return tagged && running!=0 && own==running;
    }
    static boolean current(ServerPlayerEntity p){
        return ArenaAtlas.isArena(p.getServerWorld()) && current(p,active(p.getServerWorld()));
    }
    static boolean current(ServerPlayerEntity p,int round){
        return matches(p.getCommandTags().contains(INSIDE),CombatEvents.score(p,ROUND),round);
    }
    static void join(ServerPlayerEntity p){
        if(!current(p)){
            p.removeScoreboardTag(INSIDE);
            p.removeScoreboardTag(LEADER);
        }
    }

    static boolean needsLift(double y,double targetY){
        return targetY>=ArenaAtlas.HIGH-12 && y<ArenaAtlas.START+46;
    }
}
