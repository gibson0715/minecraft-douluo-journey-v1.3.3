package com.douluo.ui;

import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.damage.DamageTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;

import static com.douluo.ui.CombatEvents.score;

/** Death receipts only. Quest progression, item grants and cooldowns stay in the datapack. */
final class EncounterDefeats {
    private EncounterDefeats() {}

    static void init() {
        ServerLivingEntityEvents.AFTER_DEATH.register(EncounterDefeats::credit);
        ServerPlayerEvents.AFTER_RESPAWN.register((before, after, alive) -> {
            if (!alive) abandon(after);
        });
        ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> abandon(handler.player));
    }

    private static void abandon(ServerPlayerEntity p) {
        p.removeScoreboardTag("dl_story_boss_fight");
        p.removeScoreboardTag("dl_shalu_fighting");
        p.removeScoreboardTag("dl_hr_active");
        if (score(p,"dl_tm_fight") > 0) {
            score(p,"dl_tm_fight",0);
            p.removeScoreboardTag("dl_nofly");
        }
        for (String god : new String[]{"asura","angel","rakshasa"})
            p.removeScoreboardTag("dl_gt_" + god + "_boss_spawned");
        p.removeScoreboardTag("dl_tm_defeated");
        p.removeScoreboardTag("dl_hr_defeated");
        p.removeScoreboardTag("dl_shalu_defeated");
        p.removeScoreboardTag("dl_scarlet_defeated");
        p.removeScoreboardTag("dl_gt_defeated");
    }

    private static void credit(LivingEntity e, DamageSource source) {
        if (!(e.getWorld() instanceof ServerWorld world) || e instanceof ServerPlayerEntity
                || source.isOf(DamageTypes.GENERIC_KILL) || source.isOf(DamageTypes.OUT_OF_WORLD)) return;
        var tags=e.getCommandTags();
        if (tags.isEmpty()) return;
        var killer=source.getAttacker() instanceof ServerPlayerEntity p ? p :
                e.getPrimeAdversary() instanceof ServerPlayerEntity other ? other : null;
        if (killer==null || killer.getWorld()!=world || killer.isSpectator()) return;
        String dim=world.getRegistryKey().getValue().toString();
        if (tags.contains("dl_story_foe") && dim.equals("minecraft:overworld")) {
            // Score holders for non-players are UUIDs. The summoner and every mob in
            // this particular wave share an id, even across chunk unloads.
            var board=world.getScoreboard();
            var obj=board.getObjective("dl_hunt_id");
            String id=e.getUuid().toString();
            if (obj==null || !board.playerHasObjective(id,obj)) return;
            int wave=board.getPlayerScore(id,obj).getScore();
            for (var owner:world.getPlayers()) {
                if (wave<=0 || score(owner,"dl_hunt_id")!=wave || !owner.isAlive()
                        || owner.isSpectator() || owner.squaredDistanceTo(e)>128*128) continue;
                int left=score(owner,"dl_hunt_left");
                if (left>0) score(owner,"dl_hunt_left",left-1);
            }
            return;
        }
        if (!(tags.contains("dl_tm_boss") || tags.contains("dl_story_boss") || tags.contains("dl_hr_boss")
                || tags.contains("dl_shalu_opp") || tags.contains("dl_gt_boss"))) return;
        for (var player:world.getPlayers()) {
            if (!player.isAlive() || player.isSpectator() || player.squaredDistanceTo(e)>80*80) continue;
            if (!tags.contains("dl_gt_boss") && !BossBattle.trialParticipant(e,player)) continue;
            var party=player.getCommandTags();
            switch (dim) {
                case "douluo:tangmen_realm" -> {
                    int fight=score(player,"dl_tm_fight");
                    if ((fight==1 && tags.contains("dl_boss_tangmen_trial"))
                            || (fight==2 && tags.contains("dl_boss_garden_guardian")))
                        player.addCommandTag("dl_tm_defeated");
                }
                case "douluo:scarlet_altar" -> {
                    if (tags.contains("dl_story_boss") && party.contains("dl_story_boss_fight")
                            && score(player,"dl_story")==13) player.addCommandTag("dl_scarlet_defeated");
                }
                case "douluo:slaughter_city" -> {
                    if (tags.contains("dl_hr_boss") && party.contains("dl_hr_active")
                            && tags.contains("dl_hr_s"+score(player,"dl_hr_stage"))
                            && score(player,"dl_hr_timer")>0) player.addCommandTag("dl_hr_defeated");
                    if (tags.contains("dl_shalu_opp") && party.contains("dl_shalu_fighting"))
                        player.addCommandTag("dl_shalu_defeated");
                }
                case "douluo:god_realm" -> {
                    String god=switch (score(player,"dl_god_trial")) {
                        case 2 -> "asura";
                        case 3 -> "angel";
                        case 4 -> "rakshasa";
                        default -> "";
                    };
                    if (!god.isEmpty() && tags.contains("dl_gt_"+god+"_boss")
                            && party.contains("dl_gt_"+god+"_boss_spawned"))
                        player.addCommandTag("dl_gt_defeated");
                }
            }
        }
    }
}
