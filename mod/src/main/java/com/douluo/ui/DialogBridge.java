package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.Entity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.network.packet.s2c.play.GameMessageS2CPacket;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.screen.ScreenTexts;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.ClickEvent;
import net.minecraft.text.HoverEvent;
import net.minecraft.text.MutableText;
import net.minecraft.text.Style;
import net.minecraft.text.Text;
import net.minecraft.text.TextColor;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * V1.3.5 对话叙事层（Duelcraft 结构借鉴，Fabric 1.20.1 自研）：
 *  1. 服务端会话：sessionId + revision + epoch；选项命令集中保存，客户端只回传选项下标，
 *     服务端校验会话/下标/一次性选项/防连点后再执行，避免伪造命令与重复触发；
 *  2. 对话内开商店：ShopManager 打开商城时标记 modal，对话无敌延续；关店后客户端可回到
 *     原对话节点（DIALOG_REOPEN_CHANNEL），暂不返回则 DIALOG_MODAL_CLOSE_CHANNEL 收尾；
 *  3. 战后自动后日谈：reward_* 末尾输出 [[DL_POST_WIN:<boss>]] 标记 → 0.5s 后自动弹出
 *     战后对话，30 秒（600 tick）内可再次打开；
 *  4. 失败重试窗口：玩家在 boss_arena 阵亡，复活后 0.5s 弹出失败对话，首选项「再战一次」
 *     调用对应 arena_try_*（priority 900 式的最高优先入口）；
 *  5. 无 NPC 开场独白：新玩家进入主世界 5 秒且 24 格内无敌人时自动触发旁白。
 */
public final class DialogBridge {
    /** v2 对话包协议魔数，避免与旧版“行数”首 int 混淆。 */
    public static final int DIALOG_PROTOCOL_MAGIC = 0x444C4F47;
    /** 对话按钮里用于“只关闭对话”的内部命令（不交给命令系统执行）。 */
    public static final String CMD_CLOSE = "__dialog_close__";

    private static final int HOLD_TICKS = 3;
    private static final int MAX_LINES = 400;
    private static final int DIALOG_TIMEOUT_TICKS = 1200;
    private static final int POST_BATTLE_WINDOW_TICKS = 600;   // 30s
    private static final int REOPEN_WINDOW_TICKS = 600;       // 30s
    private static final int CHOICE_GRACE_TICKS = 8;          // 选项执行后等待新对话/商城的宽限
    private static final int CHOICE_DEBOUNCE_TICKS = 5;       // 防止双击重复选项
    private static final int INTRO_DELAY_TICKS = 100;         // 进世界 5 秒后开场独白
    private static final int INTRO_ENEMY_RADIUS = 24;

    private static final Pattern POST_WIN_MARKER = Pattern.compile("\\[\\[DL_POST_WIN:([a-z0-9_]+)]]");

    private static final class Pending {
        final List<String> jsons = new ArrayList<>();
        final List<Text> texts = new ArrayList<>();
        boolean hasClick = false;
        int lastTick = 0;
    }

    private static final class Session {
        final int id;
        final UUID uuid;
        final List<String> jsons;
        final List<String> commands;
        final boolean[] used;
        final int flags;
        int revision;
        int createdTick;
        int lastChoiceTick = -100;
        int choiceGraceUntil;
        boolean modal;
        int closedTick;

        Session(int id, UUID uuid, List<String> jsons, List<String> commands, int flags, int now) {
            this.id = id;
            this.uuid = uuid;
            this.jsons = jsons;
            this.commands = commands;
            this.used = new boolean[commands.size()];
            this.flags = flags;
            this.createdTick = now;
        }
    }

    private static final class DueBattle {
        final int bossId;
        final String victoryKey;
        int dueTick;

        DueBattle(int bossId, String victoryKey, int dueTick) {
            this.bossId = bossId;
            this.victoryKey = victoryKey;
            this.dueTick = dueTick;
        }
    }

    private static final Map<UUID, Pending> PENDING = new HashMap<>();
    private static final Set<UUID> NO_UI_WARNED = new HashSet<>();
    private static final Map<UUID, Integer> DIALOG_DEADLINES = new HashMap<>();
    private static final Map<UUID, Session> ACTIVE_SESSIONS = new HashMap<>();
    private static final Map<UUID, Session> LAST_CLOSED_SESSIONS = new HashMap<>();
    private static final Map<UUID, Integer> DEFEAT_BOSS = new HashMap<>();
    private static final Map<UUID, DueBattle> DEFEAT_DUE = new HashMap<>();
    private static final Map<UUID, DueBattle> VICTORY_DUE = new HashMap<>();
    private static final Map<UUID, Integer> INTRO_DUE = new HashMap<>();
    private static final Map<UUID, Integer> INTRO_RETRY = new HashMap<>();
    private static int NEXT_SESSION_ID = 1;

    private DialogBridge() {
    }

    /** 对话/觉醒界面弹出时给玩家挂无敌标签。 */
    public static void markDialogOpen(ServerPlayerEntity player) {
        markDialogOpen(player, DIALOG_TIMEOUT_TICKS);
    }

    private static void markDialogOpen(ServerPlayerEntity player, int timeoutTicks) {
        if (player == null) {
            return;
        }
        try {
            player.addCommandTag("dl_in_dialog");
            DIALOG_DEADLINES.put(player.getUuid(), player.server.getTicks() + Math.max(20, timeoutTicks));
        } catch (Throwable ignored) {
        }
    }

    /** 客户端按 ESC 关闭对话 / 觉醒结束：解除无敌，并把会话保留 30 秒供 J 再次打开。 */
    public static void closeDialog(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        UUID uuid = player.getUuid();
        try {
            player.getCommandTags().remove("dl_in_dialog");
        } catch (Throwable ignored) {
        }
        DIALOG_DEADLINES.remove(uuid);
        Session s = ACTIVE_SESSIONS.remove(uuid);
        if (s != null) {
            s.modal = false;
            s.choiceGraceUntil = 0;
            s.closedTick = player.server.getTicks();
            LAST_CLOSED_SESSIONS.put(uuid, s);
        }
    }

    /** 非对话来源的模态界面关闭（例如对话内打开商城后直接关店）：彻底结束会话与无敌。 */
    public static void modalClose(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        UUID uuid = player.getUuid();
        ACTIVE_SESSIONS.remove(uuid);
        LAST_CLOSED_SESSIONS.remove(uuid);
        try {
            player.getCommandTags().remove("dl_in_dialog");
        } catch (Throwable ignored) {
        }
        DIALOG_DEADLINES.remove(uuid);
    }

    /** V1.5.0：玩家是否处于战场 / 试炼等战斗场景（这些场景禁止模态界面与对话无敌留存）。 */
    public static boolean inCombatZone(ServerPlayerEntity player) {
        if (player == null) return false;
        String dim = player.getWorld().getRegistryKey().getValue().toString();
        if ("douluo:boss_arena".equals(dim) || "douluo:slaughter_city".equals(dim)
                || "douluo:scarlet_altar".equals(dim) || "douluo:tangmen_realm".equals(dim)) {
            return true;
        }
        var tags = player.getCommandTags();
        return tags.contains("dl_in_arena") || tags.contains("dl_shalu_fighting")
                || ("douluo:seagod_realm".equals(dim) && tags.contains("dl_sg_active"))
                || ("douluo:god_realm".equals(dim) && (tags.contains("dl_gt_asura_boss_spawned")
                || tags.contains("dl_gt_angel_boss_spawned") || tags.contains("dl_gt_rakshasa_boss_spawned")));
    }

    /** 对话选项打开商城 / 觉醒等模态界面：保留当前会话与无敌。 */
    public static void noteModalOpen(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        if (inCombatZone(player)) {
            closeDialog(player);
            return;
        }
        markDialogOpen(player);
        Session s = ACTIVE_SESSIONS.get(player.getUuid());
        if (s != null) {
            s.modal = true;
            s.choiceGraceUntil = 0;
        }
    }

    /** 客户端从商店返回原对话节点 / 按 J 重开上次对话：恢复会话与无敌。 */
    public static void reopenDialog(MinecraftServer server, ServerPlayerEntity player, int sessionId) {
        if (player == null || sessionId <= 0) {
            return;
        }
        if (inCombatZone(player)) {
            return;
        }
        UUID uuid = player.getUuid();
        int now = server.getTicks();
        Session active = ACTIVE_SESSIONS.get(uuid);
        if (active != null && active.id == sessionId) {
            active.modal = false;
            active.choiceGraceUntil = 0;
            markDialogOpen(player);
            DouluoUiMod.LOGGER.info("[douluo-dialog] resume player={} session={}", player.getName().getString(), sessionId);
            return;
        }
        Session closed = LAST_CLOSED_SESSIONS.get(uuid);
        if (closed != null && closed.id == sessionId && now - closed.closedTick <= REOPEN_WINDOW_TICKS) {
            LAST_CLOSED_SESSIONS.remove(uuid);
            closed.modal = false;
            closed.choiceGraceUntil = 0;
            ACTIVE_SESSIONS.put(uuid, closed);
            markDialogOpen(player);
            DouluoUiMod.LOGGER.info("[douluo-dialog] reopen player={} session={}", player.getName().getString(), sessionId);
        }
    }

    /**
     * 服务端校验并执行客户端选项：只认 (sessionId, optionIndex)，命令来自服务端会话；
     * 一次性选项、连点防抖、过期会话都在这里兜底。
     */
    public static void handleChoice(MinecraftServer server, ServerPlayerEntity player, int sessionId, int optionIndex) {
        if (server == null || player == null) {
            return;
        }
        UUID uuid = player.getUuid();
        Session s = ACTIVE_SESSIONS.get(uuid);
        int now = server.getTicks();
        if (s == null || s.id != sessionId) {
            DouluoUiMod.LOGGER.info("[douluo-dialog] choice_reject player={} session={} reason=stale_session",
                    player.getName().getString(), sessionId);
            return;
        }
        if (optionIndex < 0 || optionIndex >= s.commands.size()) {
            DouluoUiMod.LOGGER.info("[douluo-dialog] choice_reject player={} session={} option={} reason=bad_index",
                    player.getName().getString(), sessionId, optionIndex);
            return;
        }
        if (s.used[optionIndex]) {
            DouluoUiMod.LOGGER.info("[douluo-dialog] choice_reject player={} session={} option={} reason=duplicate_one_time",
                    player.getName().getString(), sessionId, optionIndex);
            return;
        }
        if (now - s.lastChoiceTick < CHOICE_DEBOUNCE_TICKS) {
            DouluoUiMod.LOGGER.info("[douluo-dialog] choice_reject player={} session={} option={} reason=debounce",
                    player.getName().getString(), sessionId, optionIndex);
            return;
        }
        // Only a pure navigation command can be reopened. Rewards and quest choices remain one-shot.
        s.used[optionIndex] = !s.commands.get(optionIndex).matches("/?douluo_shop (tools|mats|legacy)");
        s.revision++;
        s.lastChoiceTick = now;
        s.modal = false;
        s.choiceGraceUntil = now + CHOICE_GRACE_TICKS;
        String cmd = s.commands.get(optionIndex);
        DouluoUiMod.LOGGER.info("[douluo-dialog] choice player={} session={} rev={} option={} cmd={}",
                player.getName().getString(), sessionId, s.revision, optionIndex, cmd);
        if (CMD_CLOSE.equals(cmd)) {
            closeDialog(player);
            return;
        }
        // 防止上一段交互残留的提示和下一段剧情混在一起
        PENDING.remove(uuid);
        try {
            String raw = cmd.startsWith("/") ? cmd.substring(1) : cmd;
            server.getCommandManager().executeWithPrefix(
                    server.getCommandSource().withWorld(player.getServerWorld()).withEntity(player).withPosition(player.getPos()).withRotation(new net.minecraft.util.math.Vec2f(player.getPitch(),player.getYaw())).withSilent(), raw);
        } catch (Throwable t) {
            DouluoUiMod.LOGGER.warn("[douluo-dialog] choice_exec_fail player={} cmd={} err={}",
                    player.getName().getString(), cmd, t.toString());
        }
    }

    /** 玩家在 boss_arena 阵亡：记录 Boss 并解除其战场标签（队友仍在场时不会重置战场）。 */
    public static void onPlayerDeath(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        try {
            String dim = player.getServerWorld().getRegistryKey().getValue().toString();
            if (!"douluo:boss_arena".equals(dim)) {
                return;
            }
            int bossId = readArenaBossId(player);
            if (BossEpilogues.byId(bossId) == null) {
                return;
            }
            DEFEAT_BOSS.put(player.getUuid(), bossId);
            player.getCommandTags().remove("dl_in_arena");
            player.getCommandTags().remove("dl_in_dialog");
            DIALOG_DEADLINES.remove(player.getUuid());
            ACTIVE_SESSIONS.remove(player.getUuid());
            VICTORY_DUE.remove(player.getUuid());
            DouluoUiMod.LOGGER.info("[douluo-dialog] arena_death player={} boss={}",
                    player.getName().getString(), bossId);
        } catch (Throwable ignored) {
        }
    }

    /** 玩家阵亡复活：0.5 秒后弹出失败对话（含「★ 再战一次」）。 */
    public static void onPlayerRespawn(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        Integer bossId = DEFEAT_BOSS.remove(player.getUuid());
        if (bossId == null) {
            return;
        }
        DEFEAT_DUE.put(player.getUuid(), new DueBattle(bossId, null, player.server.getTicks() + 10));
    }

    /** 玩家进服：排入 5 秒后的开场独白检查。 */
    public static void onPlayerJoin(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        INTRO_DUE.put(player.getUuid(), player.server.getTicks() + INTRO_DELAY_TICKS);
        INTRO_RETRY.remove(player.getUuid());
    }

    /**
     * 屏蔽 /trigger 指令自带的聊天反馈（如“已将 [dl_trigger] 设为 50”）。
     */
    public static boolean isSilentTriggerFeedback(ServerPlayerEntity player, Text message) {
        if (player == null || message == null || !DouluoUiMod.hasUiClient(player)) {
            return false;
        }
        try {
            if (!(message.getContent() instanceof net.minecraft.text.TranslatableTextContent tc)) {
                return false;
            }
            String key = tc.getKey();
            if (key == null || !key.startsWith("commands.trigger.")) {
                return false;
            }
            Object[] args = tc.getArgs();
            if (args == null || args.length == 0 || args[0] == null) {
                return false;
            }
            Object first = args[0];
            String holder = first instanceof Text t ? t.getString() : String.valueOf(first);
            return "dl_trigger".equals(holder) || "[dl_trigger]".equals(holder);
        } catch (Throwable t) {
            return false;
        }
    }

    /** 原版指令回执（/tp、/give、函数执行回执等 commands.* 或 chat.type.* 包装文本）必须留在聊天栏，不能被数据包对话捕获成单行弹窗。 */
    public static boolean isCommandFeedback(Text message) {
        if (message == null) return false;
        try {
            if (message.getContent() instanceof net.minecraft.text.TranslatableTextContent tc) {
                String key = tc.getKey();
                if (key != null && (key.startsWith("commands.") || key.startsWith("chat.type."))) {
                    return true;
                }
                Object[] args = tc.getArgs();
                if (args != null) {
                    for (Object arg : args) {
                        if (arg instanceof Text nested && isCommandFeedback(nested)) return true;
                    }
                }
            }
            for (Text sibling : message.getSiblings()) {
                if (isCommandFeedback(sibling)) return true;
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

    /**
     * 由 ServerPlayerEntityMixin 在 sendMessage(Text, false) 头部调用。
     * 返回 true = 已接管（取消原版聊天显示）；false = 放行。
     */
    public static boolean capture(ServerPlayerEntity player, Text message) {
        if (player == null || message == null) {
            return false;
        }
        try {
            // 传送等指令回执的 JSON 也带 italic:false；若不排除会被误判成数据包对话弹窗。
            if (isCommandFeedback(message)) {
                return false;
            }
            if (!DouluoUiMod.hasUiClient(player)) {
                if (NO_UI_WARNED.add(player.getUuid())) {
                    DouluoUiMod.LOGGER.warn("[douluo-dialog] player={} 尚未完成 UI 握手，tellraw 暂按原版聊天发送", player.getName().getString());
                }
                return false;
            }
            String json = Text.Serializer.toJson(message);
            boolean click = json.contains("\"clickEvent\"");
            if (!click && !json.contains("\"italic\":false")) {
                return false;
            }
            // 2C：数据包用 [[DLN]] 前缀标记“轻提示”，直接走 NoticeHud，不进聊天栏也不开弹窗。
            String plain = message.getString();
            if (plain.startsWith("[[DLN]]")) {
                int rgb = 0xEFE3C2;
                var st = message.getStyle();
                if (st != null && st.getColor() != null) rgb = st.getColor().getRgb();
                CombatEvents.notice(player, plain.substring(7).trim(), rgb);
                return true;
            }
            Pending p = PENDING.computeIfAbsent(player.getUuid(), k -> new Pending());
            p.jsons.add(json);
            p.texts.add(message);
            p.hasClick |= click;
            if (p.jsons.size() > MAX_LINES) {
                p.jsons.remove(0);
                p.texts.remove(0);
            }
            p.lastTick = player.server.getTicks();
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** 每 tick 由 DouluoUiMod 调用：推进无敌超时、商店宽限、战后/失败对话、开场独白与 tellraw 聚合。 */
    public static void tick(MinecraftServer server) {
        int now = server.getTicks();

        // 1) 超时自动解除对话无敌（防客户端崩溃/断线残留）
        if (!DIALOG_DEADLINES.isEmpty()) {
            Iterator<Map.Entry<UUID, Integer>> dit = DIALOG_DEADLINES.entrySet().iterator();
            while (dit.hasNext()) {
                Map.Entry<UUID, Integer> de = dit.next();
                if (now >= de.getValue()) {
                    ServerPlayerEntity dp = server.getPlayerManager().getPlayer(de.getKey());
                    if (dp != null) {
                        dp.getCommandTags().remove("dl_in_dialog");
                    }
                    Session s = ACTIVE_SESSIONS.get(de.getKey());
                    if (s == null || !s.modal) {
                        ACTIVE_SESSIONS.remove(de.getKey());
                    }
                    dit.remove();
                }
            }
        }

        // 2) 最近关闭会话的 30 秒重开窗口
        if (!LAST_CLOSED_SESSIONS.isEmpty()) {
            LAST_CLOSED_SESSIONS.entrySet().removeIf(e -> now - e.getValue().closedTick > REOPEN_WINDOW_TICKS);
        }

        // 3) 选项执行后的宽限检查：没有新对话/商店 → 解除无敌并结束会话
        if (!ACTIVE_SESSIONS.isEmpty()) {
            Iterator<Map.Entry<UUID, Session>> it = ACTIVE_SESSIONS.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<UUID, Session> en = it.next();
                Session s = en.getValue();
                if (s.choiceGraceUntil > 0 && now >= s.choiceGraceUntil) {
                    if (!s.modal) {
                        ServerPlayerEntity sp = server.getPlayerManager().getPlayer(en.getKey());
                        if (sp != null) {
                            sp.getCommandTags().remove("dl_in_dialog");
                        }
                        DIALOG_DEADLINES.remove(en.getKey());
                        it.remove();
                    } else {
                        s.choiceGraceUntil = 0;
                    }
                }
            }
        }

        // 4) 战场阵亡：复活 0.5 秒后弹出失败重试对话
        if (!DEFEAT_DUE.isEmpty()) {
            Iterator<Map.Entry<UUID, DueBattle>> it = DEFEAT_DUE.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<UUID, DueBattle> en = it.next();
                if (now < en.getValue().dueTick) {
                    continue;
                }
                it.remove();
                ServerPlayerEntity pl = server.getPlayerManager().getPlayer(en.getKey());
                BossEpilogues.BossInfo info = BossEpilogues.byId(en.getValue().bossId);
                if (pl == null || pl.isDead() || info == null) {
                    continue;
                }
                sendDefeatDialog(pl, info);
            }
        }

        // 5) Boss 胜利标记：0.5 秒后自动弹出战后后日谈
        if (!VICTORY_DUE.isEmpty()) {
            Iterator<Map.Entry<UUID, DueBattle>> it = VICTORY_DUE.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<UUID, DueBattle> en = it.next();
                if (now < en.getValue().dueTick) {
                    continue;
                }
                it.remove();
                ServerPlayerEntity pl = server.getPlayerManager().getPlayer(en.getKey());
                BossEpilogues.BossInfo info = BossEpilogues.byKey(en.getValue().victoryKey);
                if (pl == null || info == null) {
                    continue;
                }
                sendVictoryDialog(pl, info);
            }
        }

        // 6) 新玩家进世界 5 秒开场独白（24 格内无敌人时触发一次）
        if (!INTRO_DUE.isEmpty()) {
            Iterator<Map.Entry<UUID, Integer>> it = INTRO_DUE.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<UUID, Integer> en = it.next();
                if (now < en.getValue()) {
                    continue;
                }
                it.remove();
                ServerPlayerEntity pl = server.getPlayerManager().getPlayer(en.getKey());
                if (pl == null || pl.isDead()) {
                    continue;
                }
                try {
                    ServerWorld sw = pl.getServerWorld();
                    if (sw.getRegistryKey() != World.OVERWORLD) {
                        continue;
                    }
                    if (!PENDING.isEmpty() && PENDING.containsKey(pl.getUuid())) {
                        continue;
                    }
                    if (ACTIVE_SESSIONS.containsKey(pl.getUuid())) {
                        continue;
                    }
                    int awakened = readPlayerScore(sw.getScoreboard(), pl, "dl_awakened");
                    if (awakened > 0) {
                        continue;
                    }
                    if (hasHostileNear(sw, pl, INTRO_ENEMY_RADIUS)) {
                        int retries = INTRO_RETRY.getOrDefault(pl.getUuid(), 0);
                        if (retries < 4) {
                            INTRO_RETRY.put(pl.getUuid(), retries + 1);
                            INTRO_DUE.put(pl.getUuid(), now + 40);
                        }
                        continue;
                    }
                    sendIntroMonologue(pl);
                } catch (Throwable ignored) {
                }
            }
        }

        // 7) 聚合数据包 tellraw → 对话 / 纯文字提示 / 战后标记
        if (!PENDING.isEmpty()) {
            Iterator<Map.Entry<UUID, Pending>> it = PENDING.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<UUID, Pending> en = it.next();
                Pending p = en.getValue();
                ServerPlayerEntity pl = server.getPlayerManager().getPlayer(en.getKey());
                if (pl == null) {
                    it.remove();
                    continue;
                }
                if (now - p.lastTick < HOLD_TICKS) {
                    continue;
                }
                it.remove();
                try {
                    processPending(server, pl, p, now);
                } catch (Throwable t) {
                    DouluoUiMod.LOGGER.warn("[douluo-dialog] process_fail player={} err={}", pl.getName().getString(), t.toString());
                }
            }
        }
    }

    private static void processPending(MinecraftServer server, ServerPlayerEntity pl, Pending p, int now) {
        // 先摘除战后标记；纯文字提示照常补发到聊天栏
        String victoryKey = null;
        for (int i = p.jsons.size() - 1; i >= 0; i--) {
            Matcher m = POST_WIN_MARKER.matcher(p.texts.get(i).getString());
            if (m.find()) {
                victoryKey = m.group(1);
                p.jsons.remove(i);
                p.texts.remove(i);
                p.hasClick = false;
                for (String j : p.jsons) {
                    if (j.contains("\"clickEvent\"")) {
                        p.hasClick = true;
                        break;
                    }
                }
            }
        }
        if (victoryKey != null) {
            VICTORY_DUE.put(pl.getUuid(), new DueBattle(-1, victoryKey, now + 26));
            DouluoUiMod.LOGGER.info("[douluo-dialog] post_win_scheduled player={} boss={}",
                    pl.getName().getString(), victoryKey);
        }
        if (p.jsons.isEmpty()) {
            return;
        }
        if (!p.hasClick) {
            for (Text t : p.texts) {
                String plain = t.getString();
                if (plain.startsWith("[[DLN]]")) {
                    int rgb = 0xEFE3C2;
                    var st = t.getStyle();
                    if (st != null && st.getColor() != null) rgb = st.getColor().getRgb();
                    CombatEvents.notice(pl, plain.substring(7).trim(), rgb);
                } else {
                    pl.networkHandler.sendPacket(new GameMessageS2CPacket(t, false));
                }
            }
            return;
        }
        List<String> commands = extractCommands(p.jsons);
        openSession(pl, p.jsons, commands, 0, DIALOG_TIMEOUT_TICKS);
    }

    private static void sendSessionPacket(ServerPlayerEntity pl, Session s) {
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(DIALOG_PROTOCOL_MAGIC);
        buf.writeInt(s.id);
        buf.writeInt(s.flags);
        buf.writeInt(s.revision);
        buf.writeInt(s.jsons.size());
        for (String json : s.jsons) {
            buf.writeString(json, 262144);
        }
        ServerPlayNetworking.send(pl, DouluoUiMod.DIALOG_CHANNEL, buf);
    }

    private static void openSession(ServerPlayerEntity pl, List<String> jsons, List<String> commands,
                                    int flags, int timeoutTicks) {
        int now = pl.server.getTicks();
        int id = NEXT_SESSION_ID++;
        Session s = new Session(id, pl.getUuid(), new ArrayList<>(jsons), new ArrayList<>(commands), flags, now);
        ACTIVE_SESSIONS.put(pl.getUuid(), s);
        LAST_CLOSED_SESSIONS.remove(pl.getUuid());
        DouluoUiMod.LOGGER.info("[douluo-dialog] open UI player={} lines={} session={} options={}",
                pl.getName().getString(), jsons.size(), id, commands.size());
        sendSessionPacket(pl, s);
        markDialogOpen(pl, timeoutTicks);
    }

    /** 与客户端完全一致的 DFS 顺序收集 RUN_COMMAND 选项。 */
    private static List<String> extractCommands(List<String> jsons) {
        List<String> out = new ArrayList<>();
        for (String json : jsons) {
            try {
                Text text = Text.Serializer.fromJson(json);
                collectCommands(text, out);
            } catch (Throwable ignored) {
            }
        }
        return out;
    }

    private static void collectCommands(Text text, List<String> out) {
        if (text == null) {
            return;
        }
        ClickEvent own = text.getStyle() == null ? null : text.getStyle().getClickEvent();
        if (own != null && own.getAction() == ClickEvent.Action.RUN_COMMAND) {
            out.add(own.getValue());
            return;
        }
        for (Text sibling : text.getSiblings()) {
            collectCommands(sibling, out);
        }
    }

    private static Text header(String title) {
        return Text.literal("===== " + title + " =====")
                .setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFD9B45A)).withBold(true).withItalic(false));
    }

    private static Text body(String line) {
        return Text.literal(line)
                .setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFE6ECF5)).withItalic(false));
    }

    private static Text option(String label, String command, boolean highlight) {
        String text = label.startsWith("★") || label.startsWith("[") ? label : label;
        return Text.literal(text).setStyle(Style.EMPTY
                .withColor(TextColor.fromRgb(highlight ? 0xFFFFD166 : 0xFF8FD3FF))
                .withBold(highlight)
                .withItalic(false)
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, command))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Text.literal("点击选择"))));
    }

    private static void sendVictoryDialog(ServerPlayerEntity pl, BossEpilogues.BossInfo info) {
        List<String> jsons = new ArrayList<>();
        List<String> commands = new ArrayList<>();
        jsons.add(Text.Serializer.toJson(header(info.title)));
        for (String line : BossEpilogues.victoryBody(info)) {
            jsons.add(Text.Serializer.toJson(body(line)));
        }
        jsons.add(Text.Serializer.toJson(option(BossEpilogues.victoryOptionLabel(), CMD_CLOSE, true)));
        commands.add(CMD_CLOSE);
        openSession(pl, jsons, commands, 1, POST_BATTLE_WINDOW_TICKS);
    }

    private static void sendDefeatDialog(ServerPlayerEntity pl, BossEpilogues.BossInfo info) {
        List<String> jsons = new ArrayList<>();
        List<String> commands = new ArrayList<>();
        jsons.add(Text.Serializer.toJson(header("战场回响 · " + info.name)));
        for (String line : BossEpilogues.defeatBody(info)) {
            jsons.add(Text.Serializer.toJson(body(line)));
        }
        String retry = info.retryCommand();
        jsons.add(Text.Serializer.toJson(option(BossEpilogues.retryOptionLabel(), retry, true)));
        commands.add(retry);
        jsons.add(Text.Serializer.toJson(option(BossEpilogues.restOptionLabel(), CMD_CLOSE, false)));
        commands.add(CMD_CLOSE);
        openSession(pl, jsons, commands, 2, POST_BATTLE_WINDOW_TICKS);
    }

    private static void sendIntroMonologue(ServerPlayerEntity pl) {
        List<String> jsons = new ArrayList<>();
        List<String> commands = new ArrayList<>();
        jsons.add(Text.Serializer.toJson(header("旁白 · 圣魂村")));
        jsons.add(Text.Serializer.toJson(body("（晨雾在圣魂村的屋檐间缓缓散开，远处传来铁匠铺断续的锤声。）")));
        jsons.add(Text.Serializer.toJson(body("（胸口那枚尚未觉醒的武魂隐隐发热——今天，或许该去村中找觉醒师谈谈了。）")));
        jsons.add(Text.Serializer.toJson(option("环顾四周，迈出第一步", CMD_CLOSE, false)));
        commands.add(CMD_CLOSE);
        openSession(pl, jsons, commands, 3, DIALOG_TIMEOUT_TICKS);
    }

    private static int readPlayerScore(Scoreboard sb, ServerPlayerEntity player, String objectiveName) {
        ScoreboardObjective obj = sb.getObjective(objectiveName);
        if (obj == null) {
            return 0;
        }
        ScoreboardPlayerScore sc = sb.getPlayerScore(player.getName().getString(), obj);
        return sc == null ? 0 : sc.getScore();
    }

    private static int readArenaBossId(ServerPlayerEntity player) {
        try {
            Scoreboard sb = player.server.getScoreboard();
            ScoreboardObjective obj = sb.getObjective("dl_arena_boss");
            if (obj == null) {
                return 0;
            }
            ScoreboardPlayerScore sc = sb.getPlayerScore("#arena", obj);
            return sc == null ? 0 : sc.getScore();
        } catch (Throwable ignored) {
            return 0;
        }
    }

    private static boolean hasHostileNear(ServerWorld world, ServerPlayerEntity player, int radius) {
        Box box = new Box(player.getPos().add(-radius, -radius / 2.0, -radius),
                player.getPos().add(radius, radius / 2.0, radius));
        List<Entity> list = world.getOtherEntities(player, box, e -> e instanceof HostileEntity && e.isAlive());
        return !list.isEmpty();
    }

    /** 仅自动化探针使用：取当前激活会话 id（无会话返回 0）。 */
    public static int activeSessionId(ServerPlayerEntity player) {
        Session s = player == null ? null : ACTIVE_SESSIONS.get(player.getUuid());
        return s == null ? 0 : s.id;
    }

    /** 仅自动化探针使用：返回当前会话调试信息，便于验证会话/一次性选项/无敌状态。 */
    public static String debugInfo(ServerPlayerEntity player) {
        if (player == null) {
            return "null";
        }
        UUID uuid = player.getUuid();
        Session a = ACTIVE_SESSIONS.get(uuid);
        Session c = LAST_CLOSED_SESSIONS.get(uuid);
        StringBuilder sb = new StringBuilder();
        sb.append("invincible=").append(player.getCommandTags().contains("dl_in_dialog"));
        sb.append(" active=").append(a == null ? 0 : a.id);
        if (a != null) {
            sb.append(" options=").append(a.commands.size());
            sb.append(" rev=").append(a.revision);
            sb.append(" modal=").append(a.modal);
            sb.append(" next=").append(a.commands.size());
            sb.append(" used=");
            for (boolean b : a.used) {
                sb.append(b ? '1' : '0');
            }
        }
        sb.append(" closed=").append(c == null ? 0 : c.id);
        sb.append(" victory_due=").append(VICTORY_DUE.containsKey(uuid));
        sb.append(" defeat_due=").append(DEFEAT_DUE.containsKey(uuid));
        return sb.toString();
    }

    /** 玩家离线时清理缓冲与状态。 */
    public static void clear(UUID uuid) {
        PENDING.remove(uuid);
        DIALOG_DEADLINES.remove(uuid);
        ACTIVE_SESSIONS.remove(uuid);
        LAST_CLOSED_SESSIONS.remove(uuid);
        DEFEAT_BOSS.remove(uuid);
        DEFEAT_DUE.remove(uuid);
        VICTORY_DUE.remove(uuid);
        INTRO_DUE.remove(uuid);
        INTRO_RETRY.remove(uuid);
    }
}
