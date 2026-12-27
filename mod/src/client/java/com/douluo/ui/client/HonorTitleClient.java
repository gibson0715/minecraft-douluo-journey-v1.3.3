package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.HonorTitleUtil;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.network.PacketByteBuf;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * v32 客户端荣耀封号缓存与网络请求：
 * - 服务端每秒（以及封号变更时）广播在线玩家封号表；
 * - 客户端用 UUID -> 前缀 的只读快照供头顶称号牌与魂师面板读取；
 * - 提交封号走自定义封包（不走聊天栏命令）。
 */
public final class HonorTitleClient {
    private HonorTitleClient() {
    }

    private static volatile Map<UUID, String> TITLES = Collections.emptyMap();
    /** V1.3.1：当前以兽武魂附体（G）隐藏了原版人物模型的在线玩家；其头顶封号仍需渲染。 */
    private static volatile java.util.Set<UUID> TRANSFORMED = Collections.emptySet();
    /** V1.3.1：神位名称（如「海神」），显示在封号前并染成金色。 */
    private static volatile Map<UUID, String> GODS = Collections.emptyMap();

    /** 在网络线程读取封包并整体替换不可变快照（避免并发读写出错）。 */
    public static void applySync(PacketByteBuf buf) {
        try {
            int n = buf.readInt();
            if (n < 0 || n > 4096) {
                TITLES = Collections.emptyMap();
                TRANSFORMED = Collections.emptySet();
                GODS = Collections.emptyMap();
                return;
            }
            Map<UUID, String> map = new HashMap<>();
            for (int i = 0; i < n; i++) {
                UUID uuid = buf.readUuid();
                String prefix = buf.readString(32);
                String clean = HonorTitleUtil.sanitizePrefix(prefix);
                if (clean != null) {
                    map.put(uuid, clean);
                }
            }
            java.util.Set<UUID> transformed = new java.util.HashSet<>();
            if (buf.isReadable()) {
                int tn = buf.readInt();
                if (tn >= 0 && tn <= 4096) {
                    for (int i = 0; i < tn; i++) {
                        transformed.add(buf.readUuid());
                    }
                }
            }
            Map<UUID, String> gods = new HashMap<>();
            if (buf.isReadable()) {
                int gn = buf.readInt();
                if (gn >= 0 && gn <= 4096) {
                    for (int i = 0; i < gn; i++) {
                        UUID uuid = buf.readUuid();
                        String g = buf.readString(16);
                        if (!g.isEmpty()) {
                            gods.put(uuid, g);
                        }
                    }
                }
            }
            TITLES = Collections.unmodifiableMap(map);
            TRANSFORMED = Collections.unmodifiableSet(transformed);
            GODS = Collections.unmodifiableMap(gods);
        } catch (Throwable ignored) {
            TITLES = Collections.emptyMap();
            TRANSFORMED = Collections.emptySet();
            GODS = Collections.emptyMap();
        }
    }

    public static void clear() {
        TITLES = Collections.emptyMap();
        TRANSFORMED = Collections.emptySet();
        GODS = Collections.emptyMap();
    }

    public static String getGod(UUID uuid) {
        return uuid == null ? null : GODS.get(uuid);
    }

    /** 该玩家当前是否处于 G 武魂附体（仅因变身而隐藏原版人物模型）。 */
    public static boolean isTransformed(UUID uuid) {
        return uuid != null && TRANSFORMED.contains(uuid);
    }

    public static boolean hasTitle(UUID uuid) {
        if (uuid==null) return false;
        String prefix=TITLES.get(uuid);
        return (prefix!=null && !prefix.isBlank()) || GODS.containsKey(uuid);
    }

    /** The plate already paints the god title. Keep an identical prefix in the editor only. */
    public static String getPrefix(UUID uuid) {
        if (uuid==null) return null;
        String prefix=TITLES.get(uuid);
        return prefix!=null && prefix.equals(GODS.get(uuid)) ? "" : prefix;
    }

    public static String getSelfPrefix(MinecraftClient client) {
        if (client == null || client.player == null) {
            return null;
        }
        return TITLES.get(client.player.getUuid());
    }

    /** 与服务端一致的资格判断（用于面板按钮是否可点；最终以服务端校验为准）。 */
    public static boolean isEligible(MinecraftClient client) {
        if (client == null) {
            return false;
        }
        return ScoreUtil.get(client, "dl_awakened") == 1
                && ScoreUtil.get(client, "dl_power") >= 90
                && ScoreUtil.get(client, "dl_rings") >= 9;
    }

    /** 通过自定义封包请求设置/清除封号（空字符串表示清除）。 */
    public static void requestSet(MinecraftClient client, String raw) {
        if (client == null || client.player == null || client.player.networkHandler == null) {
            return;
        }
        try {
            String clean = HonorTitleUtil.sanitizePrefix(raw);
            if (clean == null) {
                return;
            }
            PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
            buf.writeString(clean, 32);
            ClientPlayNetworking.send(DouluoUiMod.HONOR_SET_CHANNEL, buf);
        } catch (Throwable ignored) {
        }
    }
}