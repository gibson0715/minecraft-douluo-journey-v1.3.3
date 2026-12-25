package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.network.packet.s2c.play.GameMessageS2CPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * v21 「聊天栏交互 → UI 界面」服务端桥接：
 *
 * 数据包所有剧情对话 / NPC 菜单 / 觉醒方向选择 / 商店 / 悬赏 / 帮助 等交互都是
 * `tellraw @s {...clickEvent:"/trigger ..."}` 的可点击聊天行（连同说明文字一起，整段同一 tick 内发出）。
 * 这里在 ServerPlayerEntity.sendMessage 入口（见 ServerPlayerEntityMixin）截住这类消息：
 *   - 先缓冲 3 tick，等同一次交互的全部文字到齐；
 *   - 若这段里含有可点按钮 → 打包成 dialog 包发给客户端，由 DialogScreen 弹出面板显示（原版聊天不再刷屏）；
 *   - 若只是普通提示（没有按钮）→ 原样补发到聊天栏，不改变原有提示行为。
 * 未安装本模组的客户端（canSend=false）完全不拦截，仍走原版聊天栏。
 */
public final class DialogBridge {
    /** 缓冲静默多少 tick 后认为一次交互文字已发完（同一 tick 内 tellraw 通常连续执行）。 */
    private static final int HOLD_TICKS = 3;
    /** v22：玩法说明「作弊指令大全」整册 200+ 行需一次性下发，上限由 80 提升到 400。 */
    private static final int MAX_LINES = 400;

    private static final class Pending {
        final List<String> jsons = new ArrayList<>();
        final List<Text> texts = new ArrayList<>();
        boolean hasClick = false;
        int lastTick = 0;
    }

    private static final Map<UUID, Pending> PENDING = new HashMap<>();
    /** v48：未握手 UI 客户端的玩家只警告一次，方便从日志直接判断 DialogScreen 为什么没弹。 */
    private static final java.util.Set<UUID> NO_UI_WARNED = new java.util.HashSet<>();
    /** v1.3.4：当前处于对话/觉醒 UI 的玩家 → 自动解除无敌的服务端 tick 上限（防断线/异常残留）。 */
    private static final Map<UUID, Integer> DIALOG_DEADLINES = new HashMap<>();
    private static final int DIALOG_TIMEOUT_TICKS = 1200;

    private DialogBridge() {
    }

    /** v1.3.4：对话/觉醒界面弹出时给玩家挂无敌标签。 */
    public static void markDialogOpen(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        try {
            player.addCommandTag("dl_in_dialog");
            DIALOG_DEADLINES.put(player.getUuid(), player.server.getTicks() + DIALOG_TIMEOUT_TICKS);
        } catch (Throwable ignored) {
        }
    }

    /** v1.3.4：界面关闭时解除无敌标签。 */
    public static void closeDialog(ServerPlayerEntity player) {
        if (player == null) {
            return;
        }
        try {
            player.getCommandTags().remove("dl_in_dialog");
        } catch (Throwable ignored) {
        }
        DIALOG_DEADLINES.remove(player.getUuid());
    }

    /**
     * 屏蔽 /trigger 指令自带的聊天反馈（如“已将 [dl_trigger] 设为 50”）。
     * 技能释放、对话按钮等都通过 /trigger 驱动数据包，原版反馈会刷屏遮挡视线；
     * 真正的技能结果提示由数据包 actionbar/tellraw 负责，这里只丢弃这条系统回执。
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
            // 原版 TriggerCommand 传入的是 ScoreboardObjective.toHoverableText()，即带方括号的「[dl_trigger]」
            String holder = first instanceof Text t ? t.getString() : String.valueOf(first);
            return "dl_trigger".equals(holder) || "[dl_trigger]".equals(holder);
        } catch (Throwable t) {
            return false;
        }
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
            if (!DouluoUiMod.hasUiClient(player)) {
                if (NO_UI_WARNED.add(player.getUuid())) {
                    DouluoUiMod.LOGGER.warn("[douluo-dialog] player={} 尚未完成 UI 握手，tellraw 暂按原版聊天发送", player.getName().getString());
                }
                return false; // 客户端没装模组：保持原版聊天栏交互
            }
            String json = Text.Serializer.toJson(message);
            boolean click = json.contains("\"clickEvent\"");
            // 数据包 tellraw 一律带 "italic":false（原版玩家聊天 / 多数系统消息不带）
            if (!click && !json.contains("\"italic\":false")) {
                return false;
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

    /** 每 tick 由 DouluoUiMod 调用：静默满 HOLD_TICKS 后把一整段交互发给客户端。 */
    public static void tick(MinecraftServer server) {
        // 超时自动解除对话无敌（防客户端崩溃/断线残留）
        if (!DIALOG_DEADLINES.isEmpty()) {
            int nowTick = server.getTicks();
            Iterator<Map.Entry<UUID, Integer>> dit = DIALOG_DEADLINES.entrySet().iterator();
            while (dit.hasNext()) {
                Map.Entry<UUID, Integer> de = dit.next();
                if (nowTick >= de.getValue()) {
                    ServerPlayerEntity dp = server.getPlayerManager().getPlayer(de.getKey());
                    if (dp != null) {
                        dp.getCommandTags().remove("dl_in_dialog");
                    }
                    dit.remove();
                }
            }
        }
        if (PENDING.isEmpty()) {
            return;
        }
        int now = server.getTicks();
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
                if (p.hasClick) {
                    PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
                    buf.writeInt(p.jsons.size());
                    for (String s : p.jsons) {
                        buf.writeString(s, 262144);
                    }
                    DouluoUiMod.LOGGER.info("[douluo-dialog] open UI player={} lines={}", pl.getName().getString(), p.jsons.size());
                    ServerPlayNetworking.send(pl, DouluoUiMod.DIALOG_CHANNEL, buf);
                    markDialogOpen(pl);
                } else {
                    // 纯文字提示（无按钮）：按原格式补发到聊天栏
                    for (Text t : p.texts) {
                        pl.networkHandler.sendPacket(new GameMessageS2CPacket(t, false));
                    }
                }
            } catch (Throwable ignored) {
            }
        }
    }

    /** 玩家离线时清理缓冲。 */
    public static void clear(UUID uuid) {
        PENDING.remove(uuid);
        DIALOG_DEADLINES.remove(uuid);
    }
}