package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.command.argument.EntityArgumentType;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;

import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * v37 任务指引状态机：按玩家当前进度（新手 → 主线 → 海神九考 / 杀戮之都 → 自由探索）
 * 计算“当前唯一应该做什么、去哪里”，通过 {@code douluoui:quest} 通道差分下发客户端。
 * 只读计分板与实体 tag，不修改任何玩家数据。
 */
public final class QuestGuideManager {
    private static final String DIM_OVERWORLD = "minecraft:overworld";
    private static final String DIM_SEAGOD = "douluo:seagod_realm";
    private static final String DIM_SHALU = "douluo:slaughter_city";
    private static final String DIM_TANGMEN = "douluo:tangmen_realm";

    private static final int ACCENT_TUTORIAL = 0xFF8FD3FF;
    private static final int ACCENT_MAIN = 0xFFFFC857;
    private static final int ACCENT_SEAGOD = 0xFF4FE0D0;
    private static final int ACCENT_SHALU = 0xFFFF6B6B;
    private static final int ACCENT_TANGMEN = 0xFF86E3B4;
    private static final int ACCENT_DONE = 0xFFB8F28A;

    /** 每名玩家最近一次下发的指引签名，用于避免重复发包。 */
    private static final Map<UUID, String> LAST_GUIDE = new ConcurrentHashMap<>();

    private QuestGuideManager() {
    }

    public static void init() {
        // 只读调试命令：/douluo_guide [player]，向管理员/服务端探针显示玩家当前的指引文本。
        // 玩家本人不需要它——HUD 会自动常驻显示。
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(CommandManager.literal("douluo_guide")
                        .requires(src -> src.hasPermissionLevel(2))
                        .executes(ctx -> inspect(ctx.getSource(), null))
                        .then(CommandManager.argument("player", EntityArgumentType.player())
                                .executes(ctx -> inspect(ctx.getSource(), EntityArgumentType.getPlayer(ctx, "player"))))));
    }

    private static int inspect(ServerCommandSource source, ServerPlayerEntity requested) {
        ServerPlayerEntity player;
        try {
            player = requested != null ? requested : source.getPlayerOrThrow();
        } catch (Exception e) {
            source.sendError(Text.literal("请指定玩家：/douluo_guide <player>"));
            return 0;
        }
        QuestGuideData g = compute(player, player.getServer().getScoreboard());
        String line = "[" + g.title + "] 目标：" + g.objective
                + " | 地点：" + g.location
                + (g.hasTarget ? " | 坐标：" + g.x + "," + g.y + "," + g.z + " | 维度：" + g.dimension : " | 无坐标目标")
                + (g.progress.isEmpty() ? "" : " | 进度：" + g.progress);
        source.sendFeedback(() -> Text.literal("[任务指引] " + player.getName().getString() + " → " + line), false);
        return 1;
    }

    /** 每 10 tick 调用一次（由 DouluoUiMod 主循环调用）。 */
    public static void tick(MinecraftServer server) {
        if (server == null || server.getTicks() % 10 != 0) {
            return;
        }
        try {
            Scoreboard sb = server.getScoreboard();
            for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
                if (!DouluoUiMod.hasUiClient(player)) {
                    continue;
                }
                QuestGuideData g = compute(player, sb);
                String sig = g.signature();
                if (sig.equals(LAST_GUIDE.get(player.getUuid()))) {
                    continue;
                }
                PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
                g.write(buf);
                ServerPlayNetworking.send(player, DouluoUiMod.QUEST_CHANNEL, buf);
                LAST_GUIDE.put(player.getUuid(), sig);
            }
        } catch (Throwable ignored) {
            // 单个 tick 的指引异常不影响服务端主循环
        }
    }

    public static void forget(UUID uuid) {
        if (uuid != null) {
            LAST_GUIDE.remove(uuid);
        }
    }

    public static void clearAll() {
        LAST_GUIDE.clear();
    }

    private static int score(Scoreboard sb, ServerPlayerEntity p, String objectiveName) {
        ScoreboardObjective objective = sb.getObjective(objectiveName);
        if (objective == null) {
            return 0;
        }
        ScoreboardPlayerScore score = sb.getPlayerScore(p.getName().getString(), objective);
        return score == null ? 0 : score.getScore();
    }

    private static QuestGuideData guide(String title, String objective, String location, String dimension,
                                        String progress, int x, int y, int z, boolean hasTarget, int accent) {
        return new QuestGuideData(title, objective, location, dimension, progress, x, y, z, hasTarget, accent);
    }

    /** 状态机：按 新手 → 主线 → 海神九考 → 杀戮之都 → 自由探索 的优先级，返回当前唯一指引。 */
    public static QuestGuideData compute(ServerPlayerEntity p, Scoreboard sb) {
        int awake = score(sb, p, "dl_awakened");
        int power = score(sb, p, "dl_power");
        int rings = Math.max(0, score(sb, p, "dl_rings"));
        int bone = Math.max(0, score(sb, p, "dl_bone"));
        int story = score(sb, p, "dl_story");
        int seagod = score(sb, p, "dl_seagod");
        int affinity = score(sb, p, "dl_seagod_affinity");
        int sgP = score(sb, p, "dl_seagod_p");
        int sgT = score(sb, p, "dl_seagod_t");
        int killWins = Math.max(0, score(sb, p, "dl_shalu_kills"));
        int tmStory = score(sb, p, "dl_tm_story");
        int tmFight = score(sb, p, "dl_tm_fight");
        int tmHarvest = Math.max(0, score(sb, p, "dl_tm_harvest"));
        Set<String> tags = p.getCommandTags();
        String dim = p.getWorld().getRegistryKey().getValue().toString();
        boolean inSeagod = DIM_SEAGOD.equals(dim);
        boolean inShalu = DIM_SHALU.equals(dim);
        boolean inTangmen = DIM_TANGMEN.equals(dim);
        boolean domain = tags.contains("dl_killing_domain");
        boolean domainAwakened = tags.contains("dl_killing_domain_awakened");

        // ---- 1) 新手引导 ----
        if (awake != 1) {
            return guide("新手引导 · 武魂觉醒", "右键使用背包中的「武魂觉醒石」，选择方向并觉醒武魂",
                    "任意地点 · 背包物品", DIM_OVERWORLD, "尚未觉醒", 0, 0, 0, false, ACCENT_TUTORIAL);
        }
        if (rings <= 0 && power < 10) {
            return guide("新手引导 · 修炼", "按 C 打开魂师面板，修炼至 10 级",
                    "任意安全处 · 按 C 修炼", DIM_OVERWORLD, "当前 Lv." + power + " / 10", 0, 0, 0, false, ACCENT_TUTORIAL);
        }
        if (rings <= 0) {
            return guide("新手引导 · 第一魂环", "在星斗大森林外围击杀低阶魂兽并吸收第一魂环",
                    "星斗大森林外围 · 星斗小镇", DIM_OVERWORLD, "魂力 Lv." + power + " · 尚未吸收魂环",
                    712, 67, -56, true, ACCENT_TUTORIAL);
        }

        // ---- 2) 唐门工坊支线进行中 / 身处唐门秘境（V1.3.0） ----
        if (inTangmen || (tmStory >= 1 && tmStory <= 4)) {
            return tangmenGuide(tmStory, tmFight, tmHarvest, inTangmen);
        }

        // ---- 3) 海神九考进行中（最高优先级，无论身处哪个维度） ----
        if (seagod >= 1 && seagod <= 9) {
            return seagodGuide(seagod, power, rings, bone, affinity, sgP, sgT, inSeagod, tags);
        }

        // ---- 3) 杀戮之都支线（身处杀戮之都且主线不在终章时优先提示；觉醒完成后让位） ----
        if (inShalu && story != 12 && story != 13 && story != 14) {
            QuestGuideData shalu = shaluGuide(domain, domainAwakened, killWins);
            if (shalu != null) {
                return shalu;
            }
        }

        // ---- 4) 主线《蚀魂暗线》 ----
        if (story <= 0) {
            return guide("主线 · 序章", "到圣魂村找村长老杰克，开启主线《蚀魂暗线》",
                    "圣魂村 · 村口", DIM_OVERWORLD, "也可到酒馆找血玛丽开启", -1825, 66, 542, true, ACCENT_MAIN);
        }
        if (story >= 1 && story <= 14) {
            return storyGuide(story, tags);
        }

        // ---- 5) 终局内容：海神九考 → 杀戮之都百胜 → 杀神领域 → 自由探索 ----
        if (seagod <= 0) {
            if (power < 70) {
                return guide("神位传承 · 海神九考", "先按 C 修炼至 70 级，再前往海神岛接受海神九考",
                        "任意安全处 · 按 C 修炼", DIM_OVERWORLD, "当前 Lv." + power + " / 70", 0, 0, 0, false, ACCENT_SEAGOD);
            }
            return guide("神位传承 · 海神九考", "到海神岛海神殿找大祭司波塞西，接受海神九考",
                    "海神岛 · 海神殿", DIM_OVERWORLD, "魂力 Lv." + power + " · 已达开启条件",
                    -3850, 118, 229, true, ACCENT_SEAGOD);
        }
        if (!domain) {
            return guide("支线 · 杀戮之都百胜", "到杀戮之都入口小镇酒馆找血玛丽，进入杀戮之都并累计 100 胜",
                    "杀戮之都入口 · 血玛丽酒馆", DIM_OVERWORLD, "胜场 " + Math.min(100, killWins) + " / 100",
                    1138, 88, -3007, true, ACCENT_SHALU);
        }
        if (!domainAwakened) {
            return guide("支线 · 杀神领域觉醒", "到杀神祭坛挑战杀戮之王唐晨，觉醒杀神领域",
                    "杀戮之都 · 杀神祭坛", DIM_SHALU, "已获杀神领域 · 待觉醒", 0, 18, -1250, true, ACCENT_SHALU);
        }
        if (tmStory < 5) {
            return guide("唐门工坊 · 初访", "到天斗城工坊街找铁匠协会会长楼高，接下唐门遗址委托",
                    "天斗城 · 工坊街（禁卫统领秦岳东侧）", DIM_OVERWORLD, "解锁锻造 / 炼药 / 暗器 / 仙草",
                    1345, 72, -1673, true, ACCENT_TANGMEN);
        }
        return guide("旅程 · 自由探索", "主线、海神神位、杀神领域与唐门工坊均已达成，可自由探索斗罗大陆",
                "斗罗大陆 · 13 位 Boss、魂兽核心区与唐门秘境", DIM_OVERWORLD, "全部主线目标已完成",
                0, 0, 0, false, ACCENT_DONE);
    }

    /** V1.3.0 唐门工坊支线指引：楼高委托 → 唐门试炼 → 药园独孤博 → 药园守护兽 → 自由采集/锻造。 */
    private static QuestGuideData tangmenGuide(int tmStory, int tmFight, int tmHarvest, boolean inTangmen) {
        if (tmStory <= 0) {
            return guide("唐门工坊 · 初访", "到天斗城工坊街找铁匠协会会长楼高，打听唐门遗址",
                    "天斗城 · 工坊街", DIM_OVERWORLD, "按 C → 工坊 / 魂骨 查看新系统（接委托后开启）",
                    1345, 72, -1673, true, ACCENT_TANGMEN);
        }
        if (tmStory == 1) {
            if (inTangmen) {
                return guide("唐门工坊 · 唐门试炼", "与唐门遗址正门内的守碑人墨问对话，接受唐门试炼",
                        "唐门秘境 · 唐门遗址", DIM_TANGMEN, "剧情阶段 1 / 5 · 守碑人待命", 0, -16, 18, true, ACCENT_TANGMEN);
            }
            return guide("唐门工坊 · 前往秘境", "右键使用背包中的「唐门·秘境令」，传送至唐门遗址",
                    "背包 · 唐门·秘境令", DIM_OVERWORLD, "剧情阶段 1 / 5 · 找守碑人墨问", 0, 0, 0, false, ACCENT_TANGMEN);
        }
        if (tmStory == 2) {
            return guide("唐门工坊 · 唐门试炼", "在唐门试炼场击败守关者·机关傀「墨问」（19500 血）",
                    "唐门秘境 · 唐门试炼场", DIM_TANGMEN, "剧情阶段 2 / 5 · 若不在场内，与守碑人对话重新进入",
                    -56, -16, -56, true, ACCENT_TANGMEN);
        }
        if (tmStory == 3) {
            return guide("唐门工坊 · 冰火两仪眼", "到冰火两仪眼药园找毒斗罗独孤博对话",
                    "唐门秘境 · 冰火两仪眼药园", DIM_TANGMEN, "剧情阶段 3 / 5 · 可从守碑人处传送，或出遗址东门前往",
                    67, -16, 56, true, ACCENT_TANGMEN);
        }
        if (tmStory == 4) {
            return guide("唐门工坊 · 药园守护兽", "在药园击败冰火毒蛟·药园守护兽（24650 血）",
                    "唐门秘境 · 冰火两仪眼药园（泉眼北侧）", DIM_TANGMEN, "剧情阶段 4 / 5 · 小心毒雾与冰火爆发",
                    56, -16, 44, true, ACCENT_TANGMEN);
        }
        String extra = tmHarvest > 0 ? "药园采集冷却 " + tmHarvest + " 秒" : "药园可采集 · 按 C 打开工坊 / 魂骨";
        return guide("唐门工坊 · 自由经营", "按 C → 工坊锻造/炼药，按 C → 魂骨查看属性；长按 B 呼出魂骨技侧栏",
                "任意地点 · C 面板（魂骨 / 唐门工坊）", DIM_TANGMEN, extra, 0, 0, 0, false, ACCENT_TANGMEN);
    }

    private static QuestGuideData storyGuide(int story, Set<String> tags) {
        switch (story) {
            case 1:
                return guide("主线 · 第一章 血信", "到圣魂村村口老树下找信使阿七，接过染血密函",
                        "圣魂村 · 村口老树", DIM_OVERWORLD, "第一章 · 血信", -1819, 66, 540, true, ACCENT_MAIN);
            case 2:
                if (!tags.contains("dl_story_letter_shown")) {
                    return guide("主线 · 第二章 暗鳞名单", "带着染血密函到诺丁城找守夜人霍安解读",
                            "诺丁城 · 守夜人霍安", DIM_OVERWORLD, "密函待解读", -2085, 68, 253, true, ACCENT_MAIN);
                }
                return guide("主线 · 第二章 暗鳞名单", "在诺丁城霍安处选择密函抄本的去向",
                        "诺丁城 · 守夜人霍安", DIM_OVERWORLD, "选择将影响后续剧情", -2085, 68, 253, true, ACCENT_MAIN);
            case 3:
                return guide("主线 · 第二章 星湖异动", "到星斗小镇找采药姑娘阿萝，打听湖畔异动",
                        "星斗大森林 · 星斗小镇", DIM_OVERWORLD, "第二章 · 星湖异动", 714, 67, -56, true, ACCENT_MAIN);
            case 4:
                return guide("主线 · 第二章 湖畔营地", "到星斗湖找守林人石伯，接取清剿委托",
                        "星斗大森林 · 中心湖", DIM_OVERWORLD, "第二章 · 湖畔营地", 1966, 71, 424, true, ACCENT_MAIN);
            case 5:
                return guide("主线 · 第二章 湖畔营地", "与石伯对话后清剿 3 名蚀魂卫",
                        "星斗湖 · 湖畔营地", DIM_OVERWORLD, "清剿目标：3 名蚀魂卫", 1966, 71, 424, true, ACCENT_MAIN);
            case 6:
                return guide("主线 · 第二章 湖畔营地", "回星斗湖向守林人石伯复命",
                        "星斗大森林 · 中心湖", DIM_OVERWORLD, "清剿完成 · 待复命", 1966, 71, 424, true, ACCENT_MAIN);
            case 7:
                return guide("主线 · 第三章 天斗暗潮", "到天斗城找禁卫统领秦岳，了解魂师失踪案",
                        "天斗城 · 禁卫统领秦岳", DIM_OVERWORLD, "第三章 · 天斗暗潮", 1353, 72, -1680, true, ACCENT_MAIN);
            case 8:
                if (!tags.contains("dl_story_qinghe_heard")) {
                    return guide("主线 · 第三章 药庐失窃", "到七宝琉璃宗药庐找侍女青禾，了解药庐失窃案",
                            "七宝琉璃宗 · 药庐", DIM_OVERWORLD, "第三章 · 药庐失窃", 598, 84, -1693, true, ACCENT_MAIN);
                }
                return guide("主线 · 第三章 药庐失窃", "在七宝琉璃宗药庐选择失窃证据的去向",
                        "七宝琉璃宗 · 药庐", DIM_OVERWORLD, "选择将影响后续剧情", 598, 84, -1693, true, ACCENT_MAIN);
            case 9:
                return guide("主线 · 第四章 教皇殿的阴影", "到武魂城找档案官沈墨，核对尘封卷宗",
                        "武魂城 · 档案官沈墨", DIM_OVERWORLD, "第四章 · 教皇殿的阴影", 3572, 72, 1046, true, ACCENT_MAIN);
            case 10:
                return guide("主线 · 第四章 真相揭示", "到武魂城教皇殿找扫地老仆陈伯，追问当年真相",
                        "武魂城 · 教皇殿", DIM_OVERWORLD, "第四章 · 真相揭示", 3589, 101, 896, true, ACCENT_MAIN);
            case 11:
                return guide("主线 · 第四章 择路", "在教皇殿陈伯处选择你要走的道路",
                        "武魂城 · 教皇殿", DIM_OVERWORLD, "四条道路 · 选择永久生效", 3589, 101, 896, true, ACCENT_MAIN);
            case 12:
                return guide("主线 · 终章 腥红之核", "到杀戮之都黑市找密探影七",
                        "杀戮之都 · 黑市", DIM_SHALU, "终章 · 腥红之核", -244, 40, 257, true, ACCENT_MAIN);
            case 13:
                return guide("主线 · 终章 腥红之核", "击败蚀魂化身·夜溟（500 血）",
                        "杀戮之都 · 黑市深处", DIM_SHALU, "终章决战 · 击败夜溟", -244, 40, 257, true, ACCENT_MAIN);
            case 14:
                return guide("主线 · 终章 最终抉择", "与影七对话，决定腥红魂核的最终归属",
                        "杀戮之都 · 黑市", DIM_SHALU, "摧毁 / 吸收 / 封印", -244, 40, 257, true, ACCENT_MAIN);
            default:
                return guide("主线 · 蚀魂暗线", "跟随任务继续推进主线",
                        "斗罗大陆", DIM_OVERWORLD, "当前阶段 " + story, 0, 0, 0, false, ACCENT_MAIN);
        }
    }

    /** 杀戮之都支线指引；杀神领域已觉醒时返回 null，让位给主线/其他阶段。 */
    private static QuestGuideData shaluGuide(boolean domain, boolean domainAwakened, int killWins) {
        if (!domain) {
            return guide("支线 · 杀戮之都百胜", "找地狱杀戮场司仪挑战，累计 100 胜",
                    "杀戮之都 · 地狱杀戮场", DIM_SHALU, "胜场 " + Math.min(100, killWins) + " / 100",
                    0, 40, 36, true, ACCENT_SHALU);
        }
        if (!domainAwakened) {
            return guide("支线 · 杀神领域觉醒", "前往杀神祭坛，挑战杀戮之王唐晨",
                    "杀戮之都 · 杀神祭坛", DIM_SHALU, "已获杀神领域 · 待觉醒", 0, 18, -1250, true, ACCENT_SHALU);
        }
        return null;
    }

    private static QuestGuideData seagodGuide(int seagod, int power, int rings, int bone, int affinity,
                                              int sgP, int sgT, boolean inSeagod, Set<String> tags) {
        String dim = DIM_SEAGOD;
        // 第八考前置换：原作中需要九环、全魂骨与复活陪伴者，未达标时先提示补齐。
        if (seagod == 8 && rings < 9) {
            String objective;
            String progress;
            String location;
            int tx = -1252;
            int ty = 66;
            int tz = -232;
            boolean hasTarget = true;
            if (rings == 8 && power < 90) {
                objective = "先按 C 修炼至 90 级，再吸收第九魂环";
                location = "任意安全处 · 按 C 修炼";
                progress = "九环前置：Lv." + power + " / 90 · " + rings + " / 9 环";
                tx = 0;
                ty = 0;
                tz = 0;
                hasTarget = false;
            } else {
                objective = "吸收魂环至九环（可到猎魂森林核心区猎取万年魂环）";
                location = "猎魂森林核心区";
                progress = "九环前置：当前 " + rings + " / 9 环";
            }
            return guide("海神九考 · 第8考 九环·全魂骨·复活陪伴者", objective, location, DIM_OVERWORLD,
                    progress, tx, ty, tz, hasTarget, ACCENT_SEAGOD);
        }
        if (seagod == 8 && bone < 1) {
            return guide("海神九考 · 第8考 九环·全魂骨·复活陪伴者",
                    "收集 5 枚魂骨碎片，右键锻造并融合魂骨（至少 1 块）",
                    "背包 · 魂骨锻造与融合", DIM_OVERWORLD, "九环已备 · 魂骨 0 / 1",
                    0, 0, 0, false, ACCENT_SEAGOD);
        }
        if (!inSeagod) {
            return guide("海神九考 · 第 " + seagod + " / 9 考",
                    "回海神岛海神殿找大祭司波塞西，继续第 " + seagod + " 考",
                    "海神岛 · 海神殿", DIM_OVERWORLD, "海神亲和力 " + affinity + "% · 当前第 " + seagod + " 考",
                    -3850, 118, 229, true, ACCENT_SEAGOD);
        }
        switch (seagod) {
            case 1:
                return guide("海神九考 · 第1考 海神之光", "沿重压天梯登上顶端平台，通过海神之光",
                        "海神领域 · 重压天梯", dim, "海神亲和力 " + affinity + "%", 5, 13, 18, true, ACCENT_SEAGOD);
            case 2:
                return guide("海神九考 · 第2考 环形封锁", "穿越环形水道，抵达终点平台（不可伤害魔魂大白鲨）",
                        "海神领域 · 环形水道", dim, "海神亲和力 " + affinity + "%", -30, -19, 3, true, ACCENT_SEAGOD);
            case 3:
                return guide("海神九考 · 第3考 潮汐炼体", "站在沉银柱平台 6 格内，累计坚持 60 秒",
                        "海神领域 · 沉银柱", dim, "潮汐炼体 " + clamp(sgP, 0, 60) + " / 60 秒",
                        0, -19, -36, true, ACCENT_SEAGOD);
            case 4:
                return guide("海神九考 · 第4考 巅峰鲨鲸之战", "协助魔魂大白鲨，击败邪魔虎鲸王幻影（6000 血）",
                        "海神领域 · 鲨鲸战场", dim, "海神亲和力 " + affinity + "%", 36, -19, -4, true, ACCENT_SEAGOD);
            case 5:
                return guide("海神九考 · 第5考 七圣柱守护者", "依次击败七位圣柱守护者",
                        "海神领域 · 七圣柱广场", dim, "已击败 " + clamp(sgP, 0, 7) + " / 7 位",
                        0, -20, -11, true, ACCENT_SEAGOD);
            case 6:
                return guide("海神九考 · 第6考 坚持一炷香", "在波塞西投影的攻击下坚持 60 秒",
                        "海神领域 · 一炷香高台", dim, "已坚持 " + clamp(sgT, 0, 60) + " / 60 秒",
                        -36, -19, -24, true, ACCENT_SEAGOD);
            case 7:
                return guide("海神九考 · 第7考 拔出海神三叉戟", "靠近中央祭坛，点击聊天按钮拔出海神三叉戟",
                        "海神领域 · 中央祭坛", dim, "海神亲和力 " + affinity + "%", 0, -20, 7, true, ACCENT_SEAGOD);
            case 8:
                return guide("海神九考 · 第8考 九环·全魂骨·复活陪伴者", "前往水池码头，击败深海魔鲸王·神考幻影（8000 血）",
                        "海神领域 · 第八考水池", dim, "九环与魂骨已备 · 海神亲和力 " + affinity + "%",
                        0, -19, 36, true, ACCENT_SEAGOD);
            case 9:
                return guide("海神九考 · 第9考 七情考验", "渡过七情考验，完成海神神位传承",
                        "海神领域 · 七情祭坛", dim, "七情进度 " + clamp(sgP, 0, 7) + " / 7",
                        0, -20, 7, true, ACCENT_SEAGOD);
            default:
                return guide("海神九考", "继续海神九考",
                        "海神领域", dim, "海神亲和力 " + affinity + "%", 0, -20, 7, true, ACCENT_SEAGOD);
        }
    }

    private static int clamp(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }
}