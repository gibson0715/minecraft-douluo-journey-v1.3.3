package com.douluo.ui;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.WorldSavePath;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * v32 荣耀封号服务端管理器：
 * 1) 当玩家达到 90 级（dl_power >= 90）并吸收第 9 魂环（dl_rings >= 9）后，允许通过魂师面板的封号界面设置封号；
 * 2) 封号按玩家 UUID 保存在存档目录 douluo_honor_titles.json，跨重启保留；
 * 3) 每 20 tick（1 秒）以及封号变更时，把所有在线且带封号玩家的「UUID + 前缀」同步给装有本模组的客户端，
 *    由客户端在玩家头顶渲染炫酷的荣耀称号牌；
 * 4) 所有设定必须经过服务端二次校验（等级、魂环、字数、非法字符）。
 */
public final class HonorTitleManager {
    private static final Logger LOGGER = LoggerFactory.getLogger("douluo-honor");
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final String FILE_NAME = "douluo_honor_titles.json";
    private static final Map<UUID, String> TITLES = new HashMap<>();
    /** v34 性能：记录每名玩家最近一次收到的封号表签名；签名未变时跳过每秒重发。 */
    private static final Map<UUID, String> SENT_SIG = new java.util.concurrent.ConcurrentHashMap<>();
    private static boolean loaded = false;
    private static int syncTick = 0;

    private HonorTitleManager() {
    }

    public static void onServerStarted(MinecraftServer server) {
        loaded = false;
        SENT_SIG.clear();
        ensureLoaded(server);
    }

    public static void onServerStopping(MinecraftServer server) {
        SENT_SIG.clear();
        if (loaded) {
            save(server);
        }
    }

    /** v34：玩家断线时清理差分缓存，重连后必定重新收到一次完整封号表。 */
    public static void forget(UUID uuid) {
        if (uuid != null) {
            SENT_SIG.remove(uuid);
        }
    }

    /** 服务端 tick：每 20 tick 广播一次封号表（保证新进服/重连玩家在 1 秒内看到所有称号）。 */
    public static void tick(MinecraftServer server) {
        ensureLoaded(server);
        syncTick++;
        if (syncTick % 20 == 0) {
            broadcast(server);
        }
    }

    public static boolean isEligible(MinecraftServer server, ServerPlayerEntity player) {
        if (server == null || player == null) {
            return false;
        }
        Scoreboard sb = server.getScoreboard();
        int awakened = readScore(sb, player, "dl_awakened");
        int power = readScore(sb, player, "dl_power");
        int rings = readScore(sb, player, "dl_rings");
        return awakened == 1 && power >= 90 && rings >= 9;
    }

    public static String getTitlePrefix(MinecraftServer server, UUID uuid) {
        ensureLoaded(server);
        return TITLES.getOrDefault(uuid, "");
    }

    /**
     * 处理设置/清除封号请求（来自客户端封号界面或调试命令）。
     * raw 为空字符串表示清除封号；返回是否成功。
     */
    public static boolean handleSet(MinecraftServer server, ServerPlayerEntity player, String raw) {
        if (server == null || player == null) {
            return false;
        }
        ensureLoaded(server);
        String name = player.getGameProfile().getName();
        if (!isEligible(server, player)) {
            sendAction(player, "§c封号尚未解锁：需达到 Lv.90 并吸收第 9 魂环");
            LOGGER.info("[HonorTitle] {} rejected (not eligible: power={}, rings={})",
                    name, readScore(server.getScoreboard(), player, "dl_power"),
                    readScore(server.getScoreboard(), player, "dl_rings"));
            return false;
        }
        String prefix = HonorTitleUtil.sanitizePrefix(raw);
        if (prefix == null) {
            sendAction(player, "§c封号格式不正确：请输入 1~4 个汉字或字母数字，不能含空格或特殊符号");
            LOGGER.info("[HonorTitle] {} rejected (invalid input '{}')", name, raw);
            return false;
        }
        if (prefix.isEmpty()) {
            String old = TITLES.remove(player.getUuid());
            save(server);
            broadcast(server);
            sendAction(player, "§e已清除荣耀封号");
            LOGGER.info("[HonorTitle] {} cleared title (old='{}')", name, old == null ? "" : old);
            return true;
        }
        TITLES.put(player.getUuid(), prefix);
        save(server);
        broadcast(server);
        String display = HonorTitleUtil.displayTitle(prefix);
        sendAction(player, "§6【荣耀封号】从今日起，世人尊称你为 §e✦ " + display + " ✦§6！");
        try {
            player.getWorld().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.ENTITY_PLAYER_LEVELUP, SoundCategory.PLAYERS, 0.9f, 1.15f);
            player.getWorld().playSound(null, player.getX(), player.getY(), player.getZ(),
                    SoundEvents.BLOCK_BEACON_ACTIVATE, SoundCategory.PLAYERS, 0.7f, 1.2f);
        } catch (Throwable ignored) {
        }
        LOGGER.info("[HonorTitle] {} accepted title '{}斗罗'", name, prefix);
        return true;
    }

    private static void sendAction(ServerPlayerEntity player, String msg) {
        try {
            player.sendMessageToClient(Text.literal(msg), true);
        } catch (Throwable ignored) {
        }
    }

    private static int readScore(Scoreboard sb, ServerPlayerEntity player, String objectiveName) {
        ScoreboardObjective objective = sb.getObjective(objectiveName);
        if (objective == null) {
            return 0;
        }
        ScoreboardPlayerScore score = sb.getPlayerScore(player.getName().getString(), objective);
        return score == null ? 0 : score.getScore();
    }

    /** 向所有在线且安装了本模组 UI 的客户端广播“在线带封号玩家”列表。 */
    public static void broadcast(MinecraftServer server) {
        if (server == null) {
            return;
        }
        ensureLoaded(server);
        List<ServerPlayerEntity> online = server.getPlayerManager().getPlayerList();
        List<ServerPlayerEntity> titled = new ArrayList<>();
        for (ServerPlayerEntity p : online) {
            String t = TITLES.get(p.getUuid());
            int gid = GodManager.godId(server.getScoreboard(), p);
            if ((t != null && !t.isEmpty()) || gid > 0) {
                titled.add(p);
            }
        }
        titled.sort((a, b) -> a.getUuid().compareTo(b.getUuid()));
        // V1.3.1：G 变身（兽武魂附体）会给玩家施加隐形来隐藏原版人物模型、改由武魂模型显示；
        // 客户端据此列表区分“变身隐形”和真正的隐身药水，变身期间仍绘制头顶封号。
        List<ServerPlayerEntity> transformed = new ArrayList<>();
        for (ServerPlayerEntity p : titled) {
            if (p.getCommandTags().contains("dl_wuhun_on") && !p.getCommandTags().contains("dl_weapon_on")) {
                transformed.add(p);
            }
        }
        transformed.sort((a, b) -> a.getUuid().compareTo(b.getUuid()));
        StringBuilder sigBuilder = new StringBuilder();
        for (ServerPlayerEntity p : titled) {
            sigBuilder.append(p.getUuid()).append('=').append(TITLES.getOrDefault(p.getUuid(), "")).append(';');
        }
        sigBuilder.append("|T:");
        for (ServerPlayerEntity p : transformed) {
            sigBuilder.append(p.getUuid()).append(',');
        }
        sigBuilder.append("|G:");
        for (ServerPlayerEntity p : titled) {
            int gid = GodManager.godId(server.getScoreboard(), p);
            if (gid > 0) {
                sigBuilder.append(p.getUuid()).append('=').append(gid).append(';');
            }
        }
        String sig = sigBuilder.toString();
        for (ServerPlayerEntity target : online) {
            if (!DouluoUiMod.hasUiClient(target)) {
                continue;
            }
            UUID tu = target.getUuid();
            if (sig.equals(SENT_SIG.get(tu))) {
                continue;
            }
            try {
                PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
                buf.writeInt(titled.size());
                for (ServerPlayerEntity p : titled) {
                    buf.writeUuid(p.getUuid());
                    buf.writeString(TITLES.getOrDefault(p.getUuid(), ""), 32);
                }
                buf.writeInt(transformed.size());
                for (ServerPlayerEntity p : transformed) {
                    buf.writeUuid(p.getUuid());
                }
                java.util.List<ServerPlayerEntity> gods = new ArrayList<>();
                for (ServerPlayerEntity p : titled) {
                    if (GodManager.godId(server.getScoreboard(), p) > 0) {
                        gods.add(p);
                    }
                }
                buf.writeInt(gods.size());
                for (ServerPlayerEntity p : gods) {
                    buf.writeUuid(p.getUuid());
                    buf.writeString(GodManager.godName(server.getScoreboard(), p), 16);
                }
                ServerPlayNetworking.send(target, DouluoUiMod.HONOR_SYNC_CHANNEL, buf);
                SENT_SIG.put(tu, sig);
            } catch (Throwable ignored) {
            }
        }
    }

    private static Path storageFile(MinecraftServer server) {
        return server.getSavePath(WorldSavePath.ROOT).resolve(FILE_NAME);
    }

    private static void ensureLoaded(MinecraftServer server) {
        if (loaded || server == null) {
            return;
        }
        loaded = true;
        TITLES.clear();
        Path file = storageFile(server);
        if (!Files.exists(file)) {
            LOGGER.info("[HonorTitle] loaded 0 titles (no file yet)");
            return;
        }
        try {
            String text = Files.readString(file, StandardCharsets.UTF_8);
            JsonElement root = JsonParser.parseString(text);
            if (root != null && root.isJsonObject()) {
                JsonObject obj = root.getAsJsonObject();
                for (Map.Entry<String, JsonElement> e : obj.entrySet()) {
                    try {
                        UUID uuid = UUID.fromString(e.getKey());
                        String val = e.getValue().getAsString();
                        String prefix = HonorTitleUtil.sanitizePrefix(val);
                        if (prefix != null && !prefix.isEmpty()) {
                            TITLES.put(uuid, prefix);
                        }
                    } catch (Throwable ignored) {
                    }
                }
            }
            LOGGER.info("[HonorTitle] loaded {} titles from {}", TITLES.size(), file);
        } catch (Throwable t) {
            LOGGER.warn("[HonorTitle] failed to load titles: {}", t.toString());
        }
    }

    private static void save(MinecraftServer server) {
        if (server == null) {
            return;
        }
        try {
            Path file = storageFile(server);
            Path parent = file.getParent();
            if (parent != null) {
                Files.createDirectories(parent);
            }
            JsonObject obj = new JsonObject();
            for (Map.Entry<UUID, String> e : TITLES.entrySet()) {
                obj.addProperty(e.getKey().toString(), e.getValue());
            }
            Path tmp = file.resolveSibling(FILE_NAME + ".tmp");
            Files.writeString(tmp, GSON.toJson(obj), StandardCharsets.UTF_8);
            try {
                Files.move(tmp, file, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
            } catch (Throwable atomicFail) {
                Files.move(tmp, file, StandardCopyOption.REPLACE_EXISTING);
            }
        } catch (Throwable t) {
            LOGGER.warn("[HonorTitle] failed to save titles: {}", t.toString());
        }
    }
}