package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.network.PacketByteBuf;

import java.util.HashMap;
import java.util.Map;

/**
 * 客户端数值读取：优先使用服务端通过网络同步过来的魂师数值，避免 dummy 计分板未同步导致 HUD 全是 0。
 */
public final class ScoreUtil {
    // 与 DouluoUiMod.STAT_NAMES 顺序保持一致
    private static final String[] STAT_NAMES = {
            "dl_power", "dl_realm", "dl_wuhun", "dl_awakened", "dl_rings",
            "dl_mana", "dl_mana_max", "dl_xtg", "dl_cd_meditate",
            "dl_cd_skill1", "dl_cd_skill2", "dl_cd_skill3", "dl_cd_skill4",
            "dl_exp", "dl_exp_need", "dl_cap",
            // v27 魂环年份 / 来源魂兽 / 魂环加成（与 DouluoUiMod.STAT_NAMES 同序）
            "dl_ring_bonus",
            "dl_ringyr1", "dl_ringyr2", "dl_ringyr3", "dl_ringyr4", "dl_ringyr5",
            "dl_ringyr6", "dl_ringyr7", "dl_ringyr8", "dl_ringyr9",
            "dl_ringsp1", "dl_ringsp2", "dl_ringsp3", "dl_ringsp4", "dl_ringsp5",
            "dl_ringsp6", "dl_ringsp7", "dl_ringsp8", "dl_ringsp9",
            // v1.3.0 魂骨/生活职业/仙草/唐门数据（与 DouluoUiMod.STAT_NAMES 同序）
            "dl_sb_q0", "dl_sb_q1", "dl_sb_q2", "dl_sb_q3", "dl_sb_q4", "dl_sb_q5",
            "dl_sb_a0", "dl_sb_a1", "dl_sb_a2", "dl_sb_a3", "dl_sb_a4", "dl_sb_a5",
            "dl_forge_lv", "dl_forge_exp", "dl_alch_lv", "dl_alch_exp",
            "dl_herb_mask", "dl_tm_passive", "dl_tm_story", "dl_tm_harvest",
            // v1.3.0 金币栏余额与魂导器档位（与 DouluoUiMod.STAT_NAMES 同序）
            "dl_gold", "dl_tool",
            // v1.3.3 战力（C 面板显示）与 5~10 魂技冷却（与 DouluoUiMod.STAT_NAMES 同序）
            "dl_combat_power",
            "dl_cd_skill5", "dl_cd_skill6", "dl_cd_skill7", "dl_cd_skill8", "dl_cd_skill9", "dl_cd_skill10",
            // v1.3.4 三重瓶颈主线进度（与 DouluoUiMod.STAT_NAMES 同序）
            "dl_plot_step", "dl_plot_cap",
            // v49：神位完成标记（客户端判定百级上限用，与 DouluoUiMod.STAT_NAMES 同序）
            "dl_god_done",
            "dl_ring7", "dl_zhen_time", "dl_cd_true",
            "dl_bc0", "dl_bc1", "dl_bc2", "dl_bc3", "dl_bc4", "dl_bc5", "dl_god_skill",
            // V1.4.1 双模式：1 = 战斗态（按 G 开启武魂），0 = 探索态（与 DouluoUiMod.STAT_NAMES 同序，必须放末尾）
            "dl_combat"
    };

    private static volatile Map<String, Integer> synced = null;

    private ScoreUtil() {}

    /** 接收服务端同步包（在客户端网络线程读取完毕后再替换不可变快照）。 */
    public static void applySync(PacketByteBuf buf) {
        Map<String, Integer> map = new HashMap<>();
        for (int i = 0; i < STAT_NAMES.length; i++) {
            if (!buf.isReadable()) {
                break;
            }
            map.put(STAT_NAMES[i], buf.readInt());
        }
        synced = map;
    }

    public static void clearSync() {
        synced = null;
    }

    public static int get(MinecraftClient client, String objectiveName) {
        Map<String, Integer> map = synced;
        if (map != null) {
            Integer value = map.get(objectiveName);
            return value == null ? 0 : value;
        }
        // 回退：若尚未收到同步包，尝试读取已同步到客户端的计分板（仅对可见计分板有效）
        if (client == null || client.world == null || client.player == null) {
            return 0;
        }
        var scoreboard = client.world.getScoreboard();
        if (scoreboard == null) {
            return 0;
        }
        var objective = scoreboard.getObjective(objectiveName);
        if (objective == null) {
            return 0;
        }
        var score = scoreboard.getPlayerScore(client.player.getName().getString(), objective);
        return score == null ? 0 : score.getScore();
    }
}