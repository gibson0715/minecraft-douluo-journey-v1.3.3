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
    private static final String DIM_SCARLET = "douluo:scarlet_altar";
    private static final String DIM_GOD = "douluo:god_realm";

    private static final int ACCENT_TUTORIAL = 0xFF8FD3FF;
    private static final int ACCENT_MAIN = 0xFFFFC857;
    private static final int ACCENT_SEAGOD = 0xFF4FE0D0;
    private static final int ACCENT_SHALU = 0xFFFF6B6B;
    private static final int ACCENT_TANGMEN = 0xFF86E3B4;
    private static final int ACCENT_DONE = 0xFFB8F28A;
    private static final int ACCENT_GOD = 0xFFC77DFF;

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
        int plotStep = Math.max(1, score(sb, p, "dl_plot_step"));
        int plotCap = Math.max(0, score(sb, p, "dl_plot_cap"));
        int godDone = score(sb, p, "dl_god_done");
        int godTrial = Math.max(0, score(sb, p, "dl_god_trial"));
        int godTrialP = Math.max(0, score(sb, p, "dl_god_trial_p"));
        int campWave = Math.max(0, score(sb, p, "dl_story_camp_wave"));
        int shards = Math.max(0, score(sb, p, "dl_story_shards"));
        Set<String> tags = p.getCommandTags();
        String dim = p.getWorld().getRegistryKey().getValue().toString();
        boolean inSeagod = DIM_SEAGOD.equals(dim);
        boolean inShalu = DIM_SHALU.equals(dim);
        boolean inTangmen = DIM_TANGMEN.equals(dim);
        boolean inScarlet = DIM_SCARLET.equals(dim);
        boolean inGod = DIM_GOD.equals(dim);
        boolean domain = tags.contains("dl_killing_domain");
        boolean domainAwakened = tags.contains("dl_killing_domain_awakened");

        // ---- 1) 新手引导 ----
        if (awake != 1) {
            return guide("新手引导 · 武魂觉醒", "到圣魂村中央右键「武魂觉醒师」，选择方向后转动命运转盘觉醒武魂",
                    "圣魂村 · 村中央", DIM_OVERWORLD, "尚未觉醒", -1822, 66, 542, true, ACCENT_TUTORIAL);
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

        // ---- 2.5) V1.4.0 六神试炼进行中（最高优先级；离开神域后也提示回 NPC 继续） ----
        if (godTrial >= 2 && godTrial <= 6) {
            return godTrialGuide(godTrial, godTrialP, inGod);
        }
        if (inGod) {
            return guide("神位传承 · 神域中枢", "五方神考殿已开放，前往对应神殿或返回主世界找神考 NPC 开启试炼",
                    "神域 · 神界中枢", DIM_GOD, "神域已建成 · 一人仅可继承一个神位",
                    0, -20, 0, true, ACCENT_GOD);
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

        // ---- 3.5) 三重瓶颈：卡在主线瓶颈时优先给出突破条件 ----
        if (plotCap > 0 && plotCap < 99 && power >= plotCap) {
            return guide("三重瓶颈 · 等级上限 Lv." + plotCap, bottleneckRequirement(plotCap),
                    "按 C 打开魂师面板查看修为 · 完成条件后自动解封", DIM_OVERWORLD,
                    "主线进度 " + plotStep + "/9 · 当前 Lv." + power + " / 上限 Lv." + plotCap, 0, 0, 0, false, ACCENT_MAIN);
        }
        // ---- 3.6) v49：取得神位后的百级成神指引（99 → 100） ----
        if (godDone >= 1 && power >= 99 && power < 100) {
            return guide("神位之后 · 百级成神", "按 C 打开魂师面板继续修炼，将魂力突破至 Lv.100",
                    "任意安全处 · 按 C 修炼", DIM_OVERWORLD, "当前 Lv." + power + " / 100 · 神位已解锁百级上限",
                    0, 0, 0, false, ACCENT_MAIN);
        }

        // ---- 4) 主线《蚀魂暗线》 ----
        if (story <= 0) {
            return guide("主线 · 序章", "到圣魂村找村长老杰克，开启主线《蚀魂暗线》",
                    "圣魂村 · 村口", DIM_OVERWORLD, "也可到酒馆找血玛丽开启", -1825, 66, 542, true, ACCENT_MAIN);
        }
        if (story >= 1 && story <= 14) {
            return storyGuide(story, tags, campWave, shards, inScarlet);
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
        // ---- 5.0) V1.4.0 主线完结后：六神试炼（修罗 / 天使 / 罗刹 / 食神 / 九彩；海神九考已有独立线） ----
        if (godDone <= 0 && story >= 15) {
            if (power < 90 || rings < 9) {
                return guide("神位传承 · 六神试炼", "按 C 修炼至 Lv.90 并吸收九枚魂环，随后可找六神 NPC 开启神位试炼",
                        "任意安全处 · 按 C 修炼", DIM_OVERWORLD,
                        "当前 Lv." + power + " · 魂环 " + Math.min(9, rings) + "/9", 0, 0, 0, false, ACCENT_GOD);
            }
            return guide("神位传承 · 六神试炼", "找六神 NPC（唐晨/千仞雪/比比东/奥斯卡/宁荣荣/波塞西）进入神域接受对应试炼",
                    "海神岛 · 海神殿（或五位神考 NPC）", DIM_OVERWORLD,
                    "主线已完结 · 魂力 Lv." + power + " · 九环圆满", -3850, 118, 229, true, ACCENT_GOD);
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

    /** v1.3.4 三重瓶颈：每档等级上限对应的突破条件说明。 */
    private static String bottleneckRequirement(int cap) {
        switch (cap) {
            case 10: return "完成序章并吸收第 1 魂环（领悟修炼/附体/首个魂技）";
            case 20: return "入读史莱克学院 · 推进《蚀魂暗线》至第二幕 · 击败胡列娜或邪月 · 吸收第 2 魂环";
            case 30: return "抵达索托城与天斗城 · 推进第三幕《天斗暗潮》 · 击败唐三 · 吸收第 3 魂环";
            case 40: return "抵达星罗城 · 唐门工坊通过墨问试炼 · 吸收第 4 魂环";
            case 50: return "抵达七宝琉璃宗、天斗城与星罗城 · 击败古榕 · 吸收第 5 魂环";
            case 60: return "抵达昊天宗与昊山村 · 推进第四幕/完成抉择之路 · 击败唐昊 · 吸收第 6 魂环";
            case 70: return "抵达极北之地与海神岛 · 海神九考前四考 · 击败波塞西 · 吸收第 7 魂环";
            case 80: return "抵达武魂城与杀戮之都入口 · 通关地狱路 · 击败比比东 · 吸收第 8 魂环";
            case 90: return "完成任一神位 · 《蚀魂暗线》终章完结 · 击败深海魔鲸王 · 吸收第 9 魂环";
            default: return "推进主线、魂环与关键 Boss 战即可解除当前等级上限";
        }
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

    private static QuestGuideData storyGuide(int story, Set<String> tags, int campWave, int shards, boolean inScarlet) {
        switch (story) {
            case 1:
                if (!tags.contains("dl_ch1_done")) {
                    return guide("主线 · 第一章 血信", "在村口老树附近右键调查 3 处痕迹，并击退 3 名蚀魂哨兵",
                            "圣魂村 · 村口老树四周", DIM_OVERWORLD, "右键线索：血迹 / 断箭 / 脚印",
                            -1819, 66, 540, true, ACCENT_MAIN);
                }
                return guide("主线 · 第一章 血信", "回村口老树找信使阿七，接过染血密函",
                        "圣魂村 · 村口老树", DIM_OVERWORLD, "调查完成 · 待接信", -1819, 66, 540, true, ACCENT_MAIN);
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
                if (!tags.contains("dl_story_lake_clues_done")) {
                    return guide("主线 · 第二章 星斗湖调查", "在星斗湖边右键调查 3 处可疑痕迹（灰烬 / 黑布 / 车辙），再回石伯处",
                            "星斗大森林 · 中心湖", DIM_OVERWORLD, "右键线索：湖畔三处痕迹",
                            1966, 71, 424, true, ACCENT_MAIN);
                }
                return guide("主线 · 第二章 湖畔营地", "回星斗湖找守林人石伯，接取三处营地清剿委托",
                        "星斗大森林 · 中心湖", DIM_OVERWORLD, "线索已查明 · 待接委托",
                        1966, 71, 424, true, ACCENT_MAIN);
            case 5: {
                int wave = Math.min(3, Math.max(1, campWave + 1));
                String extra = wave >= 3 ? "（精英蚀魂执事坐镇）" : "";
                return guide("主线 · 第二章 湖畔营地", "清剿第 " + wave + " / 3 处湖畔蚀魂营地" + extra,
                        "星斗湖 · 湖畔营地", DIM_OVERWORLD, "已清剿 " + Math.min(3, campWave) + " / 3 处营地",
                        1966, 71, 424, true, ACCENT_MAIN);
            }
            case 6:
                return guide("主线 · 第二章 湖畔营地", "回星斗湖向守林人石伯复命",
                        "星斗大森林 · 中心湖", DIM_OVERWORLD, "清剿完成 · 待复命", 1966, 71, 424, true, ACCENT_MAIN);
            case 7:
                return guide("主线 · 第三章 天斗暗潮", "到天斗城找禁卫统领秦岳，了解魂师失踪案",
                        "天斗城 · 禁卫统领秦岳", DIM_OVERWORLD, "第三章 · 天斗暗潮", 1353, 72, -1680, true, ACCENT_MAIN);
            case 8:
                if (!tags.contains("dl_story_pharmacy_done")) {
                    return guide("主线 · 第三章 药庐追迹", "在七宝药庐周围右键调查 3 处线索，并击退追踪而来的精英蚀魂执事",
                            "七宝琉璃宗 · 药庐", DIM_OVERWORLD, "右键线索：药瓶 / 残页 / 足迹",
                            598, 84, -1693, true, ACCENT_MAIN);
                }
                if (!tags.contains("dl_story_qinghe_heard")) {
                    return guide("主线 · 第三章 药庐失窃", "回到七宝琉璃宗药庐找侍女青禾，听取药庐失窃真相",
                            "七宝琉璃宗 · 药庐", DIM_OVERWORLD, "精英已退 · 待听证词", 598, 84, -1693, true, ACCENT_MAIN);
                }
                return guide("主线 · 第三章 药庐失窃", "在七宝琉璃宗药庐选择失窃证据的去向",
                        "七宝琉璃宗 · 药庐", DIM_OVERWORLD, "选择将影响后续剧情", 598, 84, -1693, true, ACCENT_MAIN);
            case 9:
                if (!tags.contains("dl_story_archive_done")) {
                    return guide("主线 · 第四章 教皇殿的阴影", "在武魂城档案库周围右键寻找 3 卷蚀魂卷宗，并击退 2 名档案守卫",
                            "武魂城 · 档案官沈墨", DIM_OVERWORLD, "右键线索：蚀魂卷宗·甲 / 乙 / 密令",
                            3572, 72, 1046, true, ACCENT_MAIN);
                }
                return guide("主线 · 第四章 教皇殿的阴影", "将三卷卷宗交给档案官沈墨，核对内容",
                        "武魂城 · 档案官沈墨", DIM_OVERWORLD, "守卫已清除 · 待核对卷宗", 3572, 72, 1046, true, ACCENT_MAIN);
            case 10:
                return guide("主线 · 第四章 真相揭示", "到武魂城教皇殿找扫地老仆陈伯，追问当年真相",
                        "武魂城 · 教皇殿", DIM_OVERWORLD, "第四章 · 真相揭示", 3589, 101, 896, true, ACCENT_MAIN);
            case 11:
                return guide("主线 · 第四章 择路", "在教皇殿陈伯处选择你要走的道路",
                        "武魂城 · 教皇殿", DIM_OVERWORLD, "四条道路 · 选择永久生效", 3589, 101, 896, true, ACCENT_MAIN);
            case 12:
                if (!tags.contains("dl_story_shards_done") && shards < 3) {
                    return guide("主线 · 终章 腥红之核", "在杀戮之都黑市右键摧毁 3 枚魂核碎片，再回影七处",
                            "杀戮之都 · 黑市", DIM_SHALU, "魂核碎片已毁 " + Math.min(3, shards) + " / 3",
                            -244, 40, 257, true, ACCENT_MAIN);
                }
                return guide("主线 · 终章 腥红之核", "到杀戮之都黑市找密探影七，开启独立副本「腥红祭坛」",
                        "杀戮之都 · 黑市", DIM_SHALU, "碎片已毁 · 待开启祭坛", -244, 40, 257, true, ACCENT_MAIN);
            case 13:
                if (inScarlet) {
                    return guide("主线 · 终章 腥红之核", "击败三阶段蚀魂化身·夜溟（2400 血：人形 → 触手 → 狂暴）",
                            "腥红祭坛 · 中央祭坛", DIM_SCARLET, "终章决战 · 三阶段 Boss",
                            0, -20, -7, true, ACCENT_MAIN);
                }
                return guide("主线 · 终章 腥红之核", "回杀戮之都黑市找影七，重新进入「腥红祭坛」讨伐夜溟",
                        "杀戮之都 · 黑市", DIM_SHALU, "祭坛进度保留 · 可经影七重返",
                        -244, 40, 257, true, ACCENT_MAIN);
            case 14:
                if (inScarlet) {
                    return guide("主线 · 终章 最终抉择", "在腥红祭坛决定腥红魂核的最终归属（或打开对话框选择）",
                            "腥红祭坛 · 中央祭坛", DIM_SCARLET, "摧毁 / 吸收 / 封印 / 保留",
                            0, -20, 0, true, ACCENT_MAIN);
                }
                return guide("主线 · 终章 最终抉择", "回杀戮之都黑市找影七（或祭坛入口），决定腥红魂核的最终归属",
                        "杀戮之都 · 黑市", DIM_SHALU, "摧毁 / 吸收 / 封印 / 保留", -244, 40, 257, true, ACCENT_MAIN);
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

    /** V1.4.0 六神试炼（dl_god_trial 2~6）：神域试炼场内按进度指向下一座试炼碑/圣火台/五味台/莲瓣，离场时指向对应 NPC。 */
    private static QuestGuideData godTrialGuide(int trial, int prog, boolean inGod) {
        String key;
        String label;
        String npc;
        int nx, ny, nz;
        String npcDim;
        if (trial == 2) {
            key = "修罗神考"; label = "神域 · 修罗剑冢"; npc = "唐晨（杀戮之都 · 杀神祭坛）";
            nx = 44; ny = 18; nz = -1244; npcDim = DIM_SHALU;
        } else if (trial == 3) {
            key = "天使神考"; label = "神域 · 天使圣殿"; npc = "千仞雪（武魂城 · 供奉殿）";
            nx = 1332; ny = 76; nz = -1788; npcDim = DIM_OVERWORLD;
        } else if (trial == 4) {
            key = "罗刹神考"; label = "神域 · 罗刹魔殿"; npc = "比比东（武魂城 · 教皇殿）";
            nx = 3584; ny = 101; nz = 893; npcDim = DIM_OVERWORLD;
        } else if (trial == 5) {
            key = "食神考"; label = "神域 · 食神宴阁"; npc = "奥斯卡（史莱克城 · 香肠摊）";
            nx = -496; ny = 68; nz = 661; npcDim = DIM_OVERWORLD;
        } else {
            key = "九彩神女考"; label = "神域 · 九彩莲台"; npc = "宁荣荣（史莱克城 · 七宝琉璃阁）";
            nx = -494; ny = 68; nz = 664; npcDim = DIM_OVERWORLD;
        }

        int[][] steps;
        String[] stepNames;
        String bossName;
        int bx, by, bz;
        if (trial == 2) {
            steps = new int[][]{{-55, -19, -15}, {-39, -19, -15}, {-47, -19, -24}};
            stepNames = new String[]{"参悟西侧剑碑", "参悟东侧剑碑", "参悟北侧剑碑"};
            bossName = "击败修罗剑影"; bx = -47; by = -19; bz = -25;
        } else if (trial == 3) {
            steps = new int[][]{{48, -19, -7}, {56, -19, -15}, {48, -19, -23}, {40, -19, -15}};
            stepNames = new String[]{"点亮南方圣火台", "点亮东方圣火台", "点亮北方圣火台", "点亮西方圣火台"};
            bossName = "击败堕天使幻影"; bx = 48; by = -19; bz = -27;
        } else if (trial == 4) {
            steps = new int[][]{{-29, -19, 32}, {-39, -19, 42}, {-19, -19, 42}};
            stepNames = new String[]{"解开第一道魔纹", "解开第二道魔纹", "解开第三道魔纹"};
            bossName = "击败罗刹魔影"; bx = -29; by = -19; bz = 31;
        } else if (trial == 5) {
            steps = new int[][]{{30, -19, 50}, {38, -19, 44}, {35, -19, 35}, {25, -19, 35}, {22, -19, 44}};
            stepNames = new String[]{"呈上第一味台（面包）", "呈上第二味台（熟牛排）", "呈上第三味台（金苹果）", "呈上第四味台（蛋糕）", "呈上第五味台（蜂蜜瓶）"};
            bossName = ""; bx = 30; by = -19; bz = 42;
        } else {
            steps = new int[][]{{0, -19, -48}, {-5, -19, -50}, {-7, -19, -56}, {-6, -19, -61}, {-2, -19, -65},
                    {3, -19, -65}, {7, -19, -61}, {8, -19, -56}, {6, -19, -50}};
            stepNames = new String[]{"踏红瓣", "踏橙瓣", "踏黄瓣", "踏绿瓣", "踏蓝瓣", "踏紫瓣", "踏品红瓣", "踏青瓣", "踏粉瓣"};
            bossName = ""; bx = 0; by = -19; bz = -58;
        }
        int total = steps.length;
        String progText = Math.min(prog, total) + " / " + total;
        if (!inGod) {
            return guide("神位试炼 · " + key + "（进行中）",
                    "前往" + npc + "，点击「继续当前" + key + "试炼」返回" + label,
                    label, npcDim, "已暂停 · 已完成 " + progText, nx, ny, nz, true, ACCENT_GOD);
        }
        if (trial == 5 || trial == 6) {
            if (prog >= total) {
                return guide("神位试炼 · " + key, "试炼已完成，等待神位传承结算",
                        label, DIM_GOD, "全部完成", bx, by, bz, true, ACCENT_GOD);
            }
            int idx = Math.max(0, Math.min(prog, total - 1));
            int[] pt = steps[idx];
            String obj = trial == 5
                    ? "在食神宴阁将面包、熟牛排、金苹果、蛋糕、蜂蜜瓶逐一呈上五味台（剩余 " + (total - prog) + " 味）"
                    : stepNames[idx] + "（按 红→橙→黄→绿→蓝→紫→品红→青→粉 顺序，下一瓣不能跳）";
            return guide("神位试炼 · " + key, obj, label, DIM_GOD,
                    "已唤醒 " + progText + " · 下一目标 " + (idx + 1) + "/" + total, pt[0], -20, pt[2], true, ACCENT_GOD);
        }
        if (prog >= total) {
            return guide("神位试炼 · " + key, "试炼之敌已现身：" + bossName, label, DIM_GOD,
                    "阶段 " + progText + " · 击败试炼首领", bx, by, bz, true, ACCENT_GOD);
        }
        int idx = Math.max(0, Math.min(prog, total - 1));
        int[] pt = steps[idx];
        return guide("神位试炼 · " + key, stepNames[idx] + "（" + (idx + 1) + "/" + total + "）", label, DIM_GOD,
                "已完成 " + progText, pt[0], -20, pt[2], true, ACCENT_GOD);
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
            // V1.4.0：九岛链重排后的实际坐标（旧版坐标来自已废弃的中心岛布局，箭头会指到错误位置）。
            case 1:
                return guide("海神九考 · 第1考 海神之光", "沿重压天梯依次穿过 4 道威压门，登顶海神台",
                        "海神领域 · 第一岛 重压天梯", dim, "海神亲和力 " + affinity + "% · 已过威压门 " + clamp(sgP, 0, 4) + " / 4",
                        20, -5, -149, true, ACCENT_SEAGOD);
            case 2: {
                // 浮标 m1 东 / m2 北 / m3 西 / m4 南，全部触碰后回南码头结算
                int[] mx = {112, 96, 80, 96, 96};
                int[] mz = {-114, -130, -114, -98, -90};
                int i = clamp(sgP, 0, 4);
                String step = i >= 4 ? "四座浮标已齐 · 游回南码头结算" : "触碰第 " + (i + 1) + " 座浮标";
                return guide("海神九考 · 第2考 环形封锁", "从南码头入水，按 东→北→西→南 触碰 4 座浮标后游回南码头（不可伤害魔魂大白鲨）· " + step,
                        "海神领域 · 第二岛 环形水道", dim, "海神亲和力 " + affinity + "% · 已触碰浮标 " + i + " / 4",
                        mx[i], -19, mz[i], true, ACCENT_SEAGOD);
            }
            case 3:
                return guide("海神九考 · 第3考 潮汐炼体", "站上第三岛潮池中央的沉银台，在潮汐重压下坚持 60 秒",
                        "海神领域 · 第三岛 沉银台", dim, "潮汐炼体 " + clamp(sgP, 0, 60) + " / 60 秒",
                        143, -19, -45, true, ACCENT_SEAGOD);
            case 4:
                return guide("海神九考 · 第4考 巅峰鲨鲸之战", "协助魔魂大白鲨，击败三阶段邪魔虎鲸王幻影（6000 血）",
                        "海神领域 · 第四岛 鲨鲸战场", dim, "海神亲和力 " + affinity + "%",
                        143, -19, 40, true, ACCENT_SEAGOD);
            case 5: {
                // 七圣柱守护者按 1→7 顺序刷新，箭头跟随当前这一位
                int[] px = {96, 107, 110, 102, 90, 82, 85};
                int[] pz = {101, 106, 118, 128, 128, 118, 106};
                int i = clamp(sgP, 0, 6);
                String[] names = {"海马斗罗", "海星斗罗", "海女斗罗", "海鬼斗罗", "海矛斗罗", "海幻斗罗", "海龙斗罗"};
                return guide("海神九考 · 第5考 七圣柱守护者", "在第五岛七圣柱广场依次击败七位圣柱守护者 · 当前第 " + (i + 1) + " 位 " + names[i],
                        "海神领域 · 第五岛 七圣柱广场", dim, "已击败 " + clamp(sgP, 0, 7) + " / 7 位",
                        px[i], -19, pz[i], true, ACCENT_SEAGOD);
            }
            case 6:
                return guide("海神九考 · 第6考 坚持一炷香", "在第六岛波塞西投影攻击下坚持 60 秒，潮汐合击时贴近圣柱残影躲避",
                        "海神领域 · 第六岛 一炷香高台", dim, "已坚持 " + clamp(sgP, 0, 60) + " / 60 秒",
                        0, -20, 150, true, ACCENT_SEAGOD);
            case 7:
                return guide("海神九考 · 第7考 拔出海神三叉戟", "先击破三波守坛威压，再到祭坛前右键拔起海神三叉戟",
                        "海神领域 · 第七岛 中央祭坛", dim, "已破威压 " + clamp(sgP, 0, 3) + " / 3 波",
                        -95, -16, 115, true, ACCENT_SEAGOD);
            case 8: {
                // 三盏魂灯依次点亮，点亮后箭头转向魔鲸王幻影
                int[] lx = {-142, -129, -155, -142};
                int[] lz = {31, 54, 54, 46};
                int i = clamp(sgP, 0, 3);
                String[] lamps = {"第一盏魂灯（西南）", "第二盏魂灯（东岸）", "第三盏魂灯（西岸）", "决战：深海魔鲸王·神考幻影（8000 血）"};
                return guide("海神九考 · 第8考 九环·全魂骨·复活陪伴者", "依次点亮三盏海神魂灯，再击败深海魔鲸王·神考幻影 · " + lamps[i],
                        "海神领域 · 第八岛 魂灯水池", dim, "魂灯 " + clamp(sgP, 0, 3) + " / 3 · 海神亲和力 " + affinity + "%",
                        lx[i], -19, lz[i], true, ACCENT_SEAGOD);
            }
            case 9: {
                // 七座心门沿 x 轴每 5 格一座（g1=-157 → g7=-127）
                int i = clamp(sgP, 0, 6);
                String[] gates = {"喜", "怒", "哀", "惧", "爱", "恶", "欲"};
                return guide("海神九考 · 第9考 七情考验", "在第九岛依次穿过 喜→怒→哀→惧→爱→恶→欲 七座心门 · 当前第 " + (i + 1) + " 门「" + gates[i] + "」",
                        "海神领域 · 第九岛 七情心门", dim, "七情进度 " + clamp(sgP, 0, 7) + " / 7",
                        -157 + 5 * i, -20, -45, true, ACCENT_SEAGOD);
            }
            default:
                return guide("海神九考", "继续海神九考",
                        "海神领域", dim, "海神亲和力 " + affinity + "%", 0, -20, 7, true, ACCENT_SEAGOD);
        }
    }

    private static int clamp(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }
}