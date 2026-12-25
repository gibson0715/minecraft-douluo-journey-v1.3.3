package com.douluo.ui;

import io.netty.buffer.Unpooled;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.MarkerEntity;
import net.minecraft.entity.decoration.ArmorStandEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.passive.VillagerEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.world.Difficulty;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.Identifier;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import net.minecraft.world.biome.Biome;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

/**
 * Douluo UI mod - server side.
 * <p>
 * Responsibilities:
 * 1) Protect all named Douluo regions / structures / non-overworld dimensions from player block breaking.
 * 2) Process "dl_break_cast" markers spawned by the datapack skill functions, carving terrain craters
 *    whose size scales with the skill slot tier, strictly only in vanilla overworld wilderness.
 */
public class DouluoUiMod implements ModInitializer {
    public static final Logger LOGGER = LoggerFactory.getLogger("douluoui");
    public static final String PROTECTED_NAMESPACE = "douluo";
    private static final Map<UUID, Long> LAST_WARN_MS = new HashMap<>();
    private static final Map<UUID, Long> MELEE_NEXT_MS = new HashMap<>();
    /** v1.3.4 右键 NPC 交互冷却（防止连点重复触发） */
    private static final Map<UUID, Long> LAST_NPC_MS = new HashMap<>();
    /** v34 性能：缓存每名玩家上次发送的魂师面板数值与 Boss 血条签名，未变化时不再每 5 tick 重发数据包。 */
    private static final Map<UUID, int[]> LAST_STATS = new java.util.concurrent.ConcurrentHashMap<>();
    private static final Map<UUID, String> LAST_BOSS = new java.util.concurrent.ConcurrentHashMap<>();
    /** v50 性能：每名玩家上次下发的 NPC 命中盒列表签名；未变化时不再每秒构造并发送数据包。 */
    private static final Map<UUID, Long> LAST_NPC_BOX_SIG = new java.util.concurrent.ConcurrentHashMap<>();
    /** v12 器武魂重击音效（原版与资源包音效） */
    private static final net.minecraft.sound.SoundEvent SOUND_METAL =
            net.minecraft.sound.SoundEvent.of(new Identifier("douluo", "skill_metal"));
    private static final net.minecraft.sound.SoundEvent SOUND_CAST =
            net.minecraft.sound.SoundEvent.of(new Identifier("douluo", "skill_cast"));

    /** 服务端 -> 客户端同步魂师面板/HUD 数值的自定义通道。 */
    public static final Identifier STATS_CHANNEL = new Identifier("douluoui", "stats");
    /** v1.3.3：服务端 -> 客户端 已受理施法事件（实体 id / 武魂 id / 槽位），驱动 playerAnimator 动作与纯粒子表现。 */
    public static final Identifier CAST_CHANNEL = new Identifier("douluoui", "skill_cast");
    /** v21：服务端 -> 客户端 对话框界面通道（把原聊天栏可点交互替换成 DialogScreen 面板）。 */
    public static final Identifier DIALOG_CHANNEL = new Identifier("douluoui", "dialog");
    /** v26：服务端 -> 客户端 Boss 血条同步通道（最近存活的 dl_boss 实体 id + 名字，-1 表示无）。 */
    public static final Identifier BOSS_CHANNEL = new Identifier("douluoui", "boss");
    /** v27：客户端加入后主动发来的 UI 握手包（通道 douluoui:ui_hello）。 */
    public static final Identifier UI_HELLO_CHANNEL = new Identifier("douluoui", "ui_hello");
    /** v32：客户端 -> 服务端 设置/清除荣耀封号（字符串，空串表示清除）。 */
    public static final Identifier HONOR_SET_CHANNEL = new Identifier("douluoui", "honor_set");
    /** v32：服务端 -> 客户端 在线玩家荣耀封号表（UUID + 前缀），用于头顶称号牌渲染。 */
    public static final Identifier HONOR_SYNC_CHANNEL = new Identifier("douluoui", "honor_sync");
    /** v37：服务端 -> 客户端 当前唯一任务指引（目标 / 地点 / 坐标 / 进度），显示在左上角小地图下方。 */
    public static final Identifier QUEST_CHANNEL = new Identifier("douluoui", "quest");
    /** v1.3.0：客户端 -> 服务端 唐门工坊制作请求（int recipeId）。 */
    public static final Identifier WORKSHOP_CHANNEL = new Identifier("douluoui", "workshop_craft");
    /** v1.3.1：客户端 -> 服务端 释放选定魂骨的魂骨技（int part 0..5；旧版空包则自动选最高品质）。 */
    public static final Identifier SOULBONE_CAST_CHANNEL = new Identifier("douluoui", "soulbone_cast");
    /** v1.3.0 金币栏/魂导器/商城：客户端 -> 服务端 魂导器槽位点击（int action：0 安装 1 打开 2 卸下）。 */
    public static final Identifier TOOL_SLOT_CHANNEL = new Identifier("douluoui", "tool_slot");
    /** v1.3.0：客户端 -> 服务端 魂导器存储界面操作（int action, int index, boolean half）。 */
    public static final Identifier TOOL_ACTION_CHANNEL = new Identifier("douluoui", "tool_action");
    /** v1.3.0：服务端 -> 客户端 魂导器存储同步（int tier, [int capacity, Nbt Items]）。 */
    public static final Identifier TOOL_SYNC_CHANNEL = new Identifier("douluoui", "tool_sync");
    /** v1.3.0：服务端 -> 客户端 打开商城界面（string shopId）。 */
    public static final Identifier SHOP_OPEN_CHANNEL = new Identifier("douluoui", "shop_open");
    /** v1.3.0：客户端 -> 服务端 商城购买（int goodsId, int qty）。 */
    public static final Identifier SHOP_BUY_CHANNEL = new Identifier("douluoui", "shop_buy");
    /** v1.3.4：客户端 -> 服务端 右键 NPC/剧情模型交互（int entityId）。 */
    public static final Identifier NPC_INTERACT_CHANNEL = new Identifier("douluoui", "npc_interact");
    /** v48：服务端 -> 客户端 同步附近 NPC 命中盒（实体 id、kind、AABB、最远交互距离）。 */
    public static final Identifier NPC_BOXES_CHANNEL = new Identifier("douluoui", "npc_boxes");
    /** v1.3.4：客户端 -> 服务端 关闭当前对话/觉醒界面（解除对话无敌）。 */
    public static final Identifier DIALOG_CLOSE_CHANNEL = new Identifier("douluoui", "dialog_close");
    /** V1.3.5：客户端 -> 服务端 对话选项选择（int sessionId, int optionIndex），命令由服务端会话校验执行。 */
    public static final Identifier DIALOG_CHOICE_CHANNEL = new Identifier("douluoui", "dialog_choice");
    /** V1.3.5：客户端 -> 服务端 从商店返回原对话节点 / 按 J 重开上次对话（int sessionId）。 */
    public static final Identifier DIALOG_REOPEN_CHANNEL = new Identifier("douluoui", "dialog_reopen");
    /** V1.3.5：客户端 -> 服务端 非对话来源的模态界面（商城）关闭，彻底结束会话与无敌。 */
    public static final Identifier DIALOG_MODAL_CLOSE_CHANNEL = new Identifier("douluoui", "dialog_modal_close");
    /** v1.3.4：服务端 -> 客户端 直接打开武魂觉醒方向界面（右键圣魂村武魂觉醒师）。 */
    public static final Identifier OPEN_AWAKEN_CHANNEL = new Identifier("douluoui", "open_awaken");
    /** v1.3.4：客户端 -> 服务端 拾取悬浮魂环（int entityId）。 */
    public static final Identifier RING_PICKUP_CHANNEL = new Identifier("douluoui", "ring_pickup");
    /** v1.3.4：服务端 -> 客户端 魂环吸收进度同步（remain, total, tier, year, god）。 */
    public static final Identifier RING_ABSORB_CHANNEL = new Identifier("douluoui", "ring_absorb");
    /** v27：已握手确认装有本模组 UI 的玩家 UUID；之后下发给客户端的所有 UI 包都据此判断，不再只依赖 canSend。 */
    private static final Set<UUID> UI_CLIENTS = java.util.concurrent.ConcurrentHashMap.newKeySet();

    /** v27：该玩家是否能接收本模组的 UI 包（握手成功 或 Fabric canSend 任一为真）。 */
    public static boolean hasUiClient(ServerPlayerEntity player) {
        if (player == null) {
            return false;
        }
        // 仅自动化探针使用：让无网络连接的假玩家也可被 DialogBridge 捕获，用于验证 tellraw→DialogScreen 链路
        if (Boolean.getBoolean("douluo.test.forceUiClient")) {
            return true;
        }
        if (UI_CLIENTS.contains(player.getUuid())) {
            return true;
        }
        try {
            return ServerPlayNetworking.canSend(player, STATS_CHANNEL);
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.3.4：处理客户端右键 NPC / 剧情模型 / 势力村民的交互请求（服务端校验距离、标签、冷却）。 */
    private static void handleNpcInteract(MinecraftServer server, ServerPlayerEntity player, int entityId) {
        if (server == null || player == null) {
            return;
        }
        try {
            long now = System.currentTimeMillis();
            Long last = LAST_NPC_MS.get(player.getUuid());
            if (last != null && now - last < 250L) {
                return;
            }
            ServerWorld sw = player.getServerWorld();
            Entity entity = sw.getEntityById(entityId);
            if (entity == null || entity.isRemoved()) {
                return;
            }
            Set<String> tags = entity.getCommandTags();
            boolean guide = tags.contains("dl_npc_shenghun_guide");
            boolean trident = tags.contains("dl_sg_trident_click");
            boolean clue = tags.contains("dl_story_clue");
            boolean story = tags.contains("dl_story_npc") || tags.contains("dl_story_model") || tags.contains("dl_story_name");
            boolean npcVillager = tags.contains("dl_npc");
            if (!guide && !trident && !clue && !story && !npcVillager) {
                LOGGER.info("[douluo-npc] ignore entity={} type={} tags={} (not interactable)",
                        entityId, entity.getType(), tags);
                return;
            }
            LAST_NPC_MS.put(player.getUuid(), now);

            String suffix = null;
            if (story) {
                // v1.3.4 修订：服务端按 NPC 根 marker + 竖直交互列校验距离，不再一刀切 9 格。
                // 大明/二明模型高约 21 格、玩家在 12~22 格外面向巨猿右键时应正常对话/挑战；
                // 普通剧情 NPC 仍限制 9 格，巨型 NPC 放宽到 26 格并复核视线方向。
                suffix = storyClickSuffix(tags);
                final String sfx = suffix;
                Vec3d base = entity.getPos();
                if (!tags.contains("dl_story_npc") && sfx != null) {
                    List<MarkerEntity> markers = sw.getEntitiesByType(EntityType.MARKER,
                            new Box(base.add(-40.0, -40.0, -40.0), base.add(40.0, 40.0, 40.0)),
                            m -> m.getCommandTags().contains("dl_story_" + sfx));
                    if (!markers.isEmpty()) {
                        base = markers.get(0).getPos();
                    }
                }
                double topY = base.y + 2.2;
                if (sfx != null) {
                    List<net.minecraft.entity.decoration.DisplayEntity.TextDisplayEntity> names = sw.getEntitiesByType(
                            EntityType.TEXT_DISPLAY,
                            new Box(base.add(-40.0, -40.0, -40.0), base.add(40.0, 40.0, 40.0)),
                            t -> t.getCommandTags().contains("dl_story_name_" + sfx));
                    for (net.minecraft.entity.decoration.DisplayEntity.TextDisplayEntity t : names) {
                        topY = Math.max(topY, t.getY() + 1.0);
                    }
                }
                boolean tall = topY - base.y > 6.0;
                double maxHd = tall ? 28.0 : 9.0;
                double hd = Math.hypot(player.getX() - base.x, player.getZ() - base.z);
                if (hd > maxHd) {
                    return;
                }
                if (player.getY() < base.y - 8.0 || player.getY() > topY + 8.0) {
                    return;
                }
                if (tall) {
                    Vec3d eye = player.getEyePos();
                    Vec3d look = player.getRotationVec(1.0f).normalize();
                    Vec3d aim = new Vec3d(base.x,
                            Math.max(base.y + 2.0, Math.min(eye.y, topY - 1.0)), base.z);
                    Vec3d to = aim.subtract(eye);
                    if (to.lengthSquared() > 0.01 && look.dotProduct(to.normalize()) < 0.15) {
                        return;
                    }
                }
            } else {
                if (entity.squaredDistanceTo(player) > 9.0 * 9.0) {
                    return;
                }
            }

            if (guide) {
                LOGGER.info("[douluo-npc] player={} entity={} tags={} -> branch=guide", player.getName().getString(), entityId, tags);
                int awakened = GrowthManager.readScore(server.getScoreboard(), player, "dl_awakened");
                if (awakened >= 1) {
                    player.sendMessageToClient(Text.literal("§e你已经觉醒武魂了，按 C 可打开魂师面板查看。"), true);
                    return;
                }
                DialogBridge.markDialogOpen(player);
                DialogBridge.noteModalOpen(player);
                try {
                    ServerPlayNetworking.send(player, OPEN_AWAKEN_CHANNEL, new PacketByteBuf(Unpooled.buffer()));
                } catch (Throwable ignored) {
                }
                return;
            }
            if (npcVillager && !story && !clue && !trident) {
                // v1.3.4 修订：所有 dl_npc_* 势力村民统一由右键交互包打开图形商城「旧城兑换」页，
                // 不再依赖原版交易界面（避免被其他模组/版本差异拦截，也修正除觉醒师外全部无响应的问题）。
                LOGGER.info("[douluo-npc] player={} entity={} tags={} -> branch=villager-shop", player.getName().getString(), entityId, tags);
                ShopManager.openShop(server, player, ShopData.SHOP_LEGACY);
                return;
            }
            if (trident) {
                LOGGER.info("[douluo-npc] player={} entity={} tags={} -> branch=trident", player.getName().getString(), entityId, tags);
                try {
                    server.getCommandManager().executeWithPrefix(
                            server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent(),
                            "function douluo:gameplay/seagod/trial7_pull");
                } catch (Throwable ignored) {
                }
                return;
            }
            if (clue) {
                LOGGER.info("[douluo-npc] player={} entity={} tags={} -> branch=clue", player.getName().getString(), entityId, tags);
                try {
                    server.getCommandManager().executeWithPrefix(
                            server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent(),
                            "function douluo:gameplay/storyline/clue_interact");
                } catch (Throwable ignored) {
                }
                return;
            }
            if (story) {
                LOGGER.info("[douluo-npc] player={} entity={} tags={} suffix={} -> branch=story", player.getName().getString(), entityId, tags, suffix);
                // v1.3.4 热修：右键谁就打开谁的对话，不再按玩家位置重扫最近 marker（唐晨脚下 marker 与人物重叠时旧扫描会失败/串人）
                if (suffix != null) {
                    String clickTag = "dl_click_" + suffix;
                    player.addCommandTag(clickTag);
                    try {
                        server.getCommandManager().executeWithPrefix(
                                server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent(),
                                "function douluo:gameplay/interact/use_story_clicked");
                    } finally {
                        player.getCommandTags().remove(clickTag);
                    }
                } else {
                    server.getCommandManager().executeWithPrefix(
                            server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent(),
                            "function douluo:gameplay/interact/use_story");
                }
            }
        } catch (Throwable ignored) {
        }
    }

    /** 从 NPC / 展示模型的标签提取剧情 NPC 后缀（如 dl_story_tang_chen / dl_story_model_tang_chen → tang_chen）。 */
    private static String storyClickSuffix(Set<String> tags) {
        if (tags == null || tags.isEmpty()) {
            return null;
        }
        for (String t : tags) {
            if (t.startsWith("dl_story_model_") && t.length() > "dl_story_model_".length()) {
                return t.substring("dl_story_model_".length());
            }
        }
        for (String t : tags) {
            if (t.startsWith("dl_story_name_") && t.length() > "dl_story_name_".length()) {
                return t.substring("dl_story_name_".length());
            }
        }
        for (String t : tags) {
            if (t.startsWith("dl_story_") && !t.equals("dl_story_npc") && !t.equals("dl_story_model")
                    && !t.equals("dl_story_name") && !t.equals("dl_story_clue") && t.length() > "dl_story_".length()) {
                return t.substring("dl_story_".length());
            }
        }
        return null;
    }

    /** v48：同步给客户端的 NPC 命中盒条目。kind：0 线索 / 1 普通剧情 NPC / 2 势力村民 / 3 巨型 Boss / 4 海神三叉戟。 */
    public static final class NpcHit {
        public final Entity entity;
        public final int kind;
        public final Box box;
        public final double maxReach;

        NpcHit(Entity entity, int kind, Box box, double maxReach) {
            this.entity = entity;
            this.kind = kind;
            this.box = box;
            this.maxReach = maxReach;
        }
    }

    /**
     * v48：统一计算玩家附近的 NPC 交互碰撞盒。
     *
     * 关键教训：Minecraft 只把命令标签（/tag、Tags NBT）保存在服务端，客户端实体上的
     * getCommandTags() 永远为空！所以 v47 及更早版本的客户端“按标签找 NPC”全部失效，只能依赖服务端
     * UseItem/UseBlock 兜底（空手右键空气时客户端连包都不发，于是表现为时灵时不灵）。
     * 现在改由服务端算好盒子每秒同步给客户端，客户端不需要读任何标签就能像原版瞄准村民一样选中目标。
     */
    public static List<NpcHit> collectNpcHits(ServerPlayerEntity player) {
        List<NpcHit> out = new ArrayList<>();
        if (player == null || player.isRemoved()) {
            return out;
        }
        ServerWorld sw = player.getServerWorld();
        if (sw == null) {
            return out;
        }
        Box search = player.getBoundingBox().expand(36.0, 30.0, 36.0);
        List<Entity> entities = sw.getOtherEntities(player, search, e -> {
            if (e == null || e.isRemoved()) return false;
            Set<String> tg = e.getCommandTags();
            return isInteractRootTag(tg) || tg.contains("dl_story_name");
        });
        if (entities.isEmpty()) {
            return out;
        }
        List<Entity> labels = new ArrayList<>();
        List<Entity> roots = new ArrayList<>();
        for (Entity e : entities) {
            Set<String> tg = e.getCommandTags();
            if (isInteractRootTag(tg)) {
                roots.add(e);
            } else if (tg.contains("dl_story_name")) {
                labels.add(e);
            }
        }
        for (Entity e : roots) {
            Set<String> tags = e.getCommandTags();
            boolean clue = tags.contains("dl_story_clue");
            boolean storyMarker = tags.contains("dl_story_npc");
            boolean trident = tags.contains("dl_sg_trident_click");
            Vec3d base = e.getPos();
            double halfW;
            double y0 = base.y;
            double y1;
            double maxReach;
            int kind;
            if (clue) {
                String clueTag = null;
                for (String t : tags) {
                    if (t.startsWith("dl_clue_") && !t.equals("dl_story_clue")) {
                        clueTag = t;
                        break;
                    }
                }
                double top = base.y + 1.0;
                if (clueTag != null) {
                    for (Entity l : labels) {
                        if (l.getCommandTags().contains("dl_label_" + clueTag)) {
                            top = Math.max(top, l.getY() + 0.65);
                        }
                    }
                }
                kind = 0;
                halfW = 0.38;
                y1 = top;
                maxReach = 6.5;
            } else if (storyMarker) {
                String suffix = storyClickSuffix(tags);
                double nameTop = base.y + 2.1;
                if (suffix != null) {
                    for (Entity l : labels) {
                        if (l.getCommandTags().contains("dl_story_name_" + suffix)) {
                            nameTop = Math.max(nameTop, l.getY() + 0.65);
                        }
                    }
                }
                if (nameTop - base.y > 6.0) {
                    kind = 3;
                    halfW = 10.0;
                    y1 = Math.max(nameTop + 0.6, base.y + 20.0);
                    maxReach = 27.0;
                } else {
                    kind = 1;
                    halfW = 0.55;
                    y0 = base.y - 0.2;
                    y1 = nameTop + 0.15;
                    maxReach = 8.5;
                }
            } else if (trident) {
                kind = 4;
                halfW = 0.60;
                y1 = base.y + 1.6;
                maxReach = 7.0;
            } else {
                kind = 2;
                halfW = 0.45;
                y1 = base.y + 2.6;
                maxReach = 7.5;
            }
            Box box = new Box(base.x - halfW, y0, base.z - halfW,
                    base.x + halfW, y1, base.z + halfW);
            double hd = Math.hypot(base.x - player.getX(), base.z - player.getZ());
            if (hd > maxReach + 4.0) {
                continue;
            }
            if (player.getY() < box.minY - 10.0 || player.getY() > box.maxY + 10.0) {
                continue;
            }
            out.add(new NpcHit(e, kind, box, maxReach));
        }
        return out;
    }

    /** v48：每秒把附近 NPC 命中盒同步给客户端（客户端实体没有命令标签，必须由服务端提供）。 */
    private static void syncNpcBoxes(MinecraftServer server) {
        try {
            for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
                if (pl == null || pl.isRemoved() || !hasUiClient(pl)) {
                    continue;
                }
                List<NpcHit> hits = collectNpcHits(pl);
                // v50：命中盒列表签名差分 —— 站立不动/未切换目标时列表完全一致，跳过组包与发包（每秒节省 1 包/人）
                long sig = 1469598103934665603L;
                for (int hi = 0; hi < hits.size(); hi++) {
                    NpcHit h = hits.get(hi);
                    sig = (sig ^ h.entity.getId()) * 1099511628211L;
                    sig = (sig ^ h.kind) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.minX)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.minY)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.minZ)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.maxX)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.maxY)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.box.maxZ)) * 1099511628211L;
                    sig = (sig ^ Double.doubleToLongBits(h.maxReach)) * 1099511628211L;
                }
                sig = (sig ^ hits.size()) * 1099511628211L;
                Long prevSig = LAST_NPC_BOX_SIG.get(pl.getUuid());
                if (prevSig != null && prevSig.longValue() == sig) {
                    continue;
                }
                LAST_NPC_BOX_SIG.put(pl.getUuid(), sig);
                PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
                buf.writeVarInt(hits.size());
                for (NpcHit h : hits) {
                    buf.writeVarInt(h.entity.getId());
                    buf.writeVarInt(h.kind);
                    buf.writeDouble(h.box.minX);
                    buf.writeDouble(h.box.minY);
                    buf.writeDouble(h.box.minZ);
                    buf.writeDouble(h.box.maxX);
                    buf.writeDouble(h.box.maxY);
                    buf.writeDouble(h.box.maxZ);
                    buf.writeDouble(h.maxReach);
                }
                ServerPlayNetworking.send(pl, NPC_BOXES_CHANNEL, buf);
            }
        } catch (Throwable ignored) {
        }
    }

    /** 给一个命中盒做“宽松吸附”判定：返回 0..1 的吻合度（越小越准），不命中返回 -1。 */
    private static double serverAimAssistScore(Vec3d eye, Vec3d look, NpcHit h) {
        double slack;
        switch (h.kind) {
            case 3: slack = 2.4; break;   // 巨型 Boss
            case 0: slack = 0.26; break;  // 线索：不能抢旁边 NPC
            case 2: slack = 0.50; break;  // 村民
            case 4: slack = 0.35; break;  // 三叉戟
            default: slack = 0.42; break; // 普通 NPC
        }
        double cx = (h.box.minX + h.box.maxX) * 0.5;
        double cz = (h.box.minZ + h.box.maxZ) * 0.5;
        double ylo = h.box.minY + 0.2;
        double yhi = h.box.maxY - 0.2;
        if (yhi < ylo) yhi = ylo;
        double best = -1.0;
        for (int i = 0; i < 6; i++) {
            double yy = ylo + (yhi - ylo) * i / 5.0;
            Vec3d to = new Vec3d(cx - eye.x, yy - eye.y, cz - eye.z);
            double t = to.dotProduct(look);
            if (t <= 0.15 || t > h.maxReach) continue;
            double perp = to.subtract(look.multiply(t)).length();
            if (perp <= slack) {
                double sc = perp + t * 0.02;
                if (best < 0 || sc < best) best = sc;
            }
        }
        return best;
    }

    /**
     * v48：服务端权威兜底交互。客户端正常会发 npc_interact（依据服务端同步的命中盒）；
     * 若客户端包没到，只要玩家右键时产生了 UseItem/UseBlock 包，服务端用同款盒子再判定一次。
     */
    private static boolean tryServerNpcInteract(ServerPlayerEntity player) {
        try {
            if (player == null || player.isRemoved() || player.isSpectator()) {
                return false;
            }
            Vec3d eye = player.getEyePos();
            Vec3d look = player.getRotationVec(1.0f).normalize();
            List<NpcHit> hits = collectNpcHits(player);
            if (hits.isEmpty()) {
                return false;
            }
            Entity best = null;
            double bestT = Double.MAX_VALUE;
            // 1) 精确命中：准星射线直接穿过碰撞盒，取最近的
            for (NpcHit h : hits) {
                double t = serverRayBoxDistance(eye, look, h.box);
                if (t < 0.0 || t > h.maxReach) {
                    continue;
                }
                if (t < bestT) {
                    bestT = t;
                    best = h.entity;
                }
            }
            // 2) 宽松吸附：差一点点没压到盒子边缘也算命中（像原版靠近村民右键的手感）
            if (best == null) {
                double bestScore = Double.MAX_VALUE;
                double bestT2 = 0.0;
                for (NpcHit h : hits) {
                    double sc = serverAimAssistScore(eye, look, h);
                    if (sc >= 0.0 && sc < bestScore) {
                        bestScore = sc;
                        best = h.entity;
                        bestT2 = sc;
                    }
                }
                bestT = bestT2;
            }
            if (best == null) {
                return false;
            }
            Long last = LAST_NPC_MS.get(player.getUuid());
            if (last != null && System.currentTimeMillis() - last < 250L) {
                return true;
            }
            LOGGER.info("[douluo-npc] server fallback select entity={} type={} tags={} t={}",
                    best.getId(), best.getType(), best.getCommandTags(), String.format("%.2f", bestT));
            handleNpcInteract(player.getServer(), player, best.getId());
            return true;
        } catch (Throwable t) {
            LOGGER.warn("[douluo-npc] server fallback failed", t);
            return false;
        }
    }

    private static boolean isInteractRootTag(Set<String> tags) {
        return tags.contains("dl_story_npc") || tags.contains("dl_story_clue")
                || tags.contains("dl_npc") || tags.contains("dl_sg_trident_click");
    }

    private static double serverRayBoxDistance(Vec3d o, Vec3d d, Box b) {
        double tmin = 0.0;
        double tmax = Double.MAX_VALUE;
        double[] os = {o.x, o.y, o.z};
        double[] ds = {d.x, d.y, d.z};
        double[] mn = {b.minX, b.minY, b.minZ};
        double[] mx = {b.maxX, b.maxY, b.maxZ};
        for (int i = 0; i < 3; i++) {
            if (Math.abs(ds[i]) < 1.0e-7) {
                if (os[i] < mn[i] || os[i] > mx[i]) return -1.0;
                continue;
            }
            double t1 = (mn[i] - os[i]) / ds[i];
            double t2 = (mx[i] - os[i]) / ds[i];
            if (t1 > t2) {
                double tmp = t1;
                t1 = t2;
                t2 = tmp;
            }
            if (t1 > tmin) tmin = t1;
            if (t2 < tmax) tmax = t2;
            if (tmin > tmax) return -1.0;
        }
        return tmin;
    }

    /** 同步字段顺序，必须与客户端 ScoreUtil.STAT_NAMES 完全一致。 */
    private static final String[] STAT_NAMES = {
            "dl_power", "dl_realm", "dl_wuhun", "dl_awakened", "dl_rings",
            "dl_mana", "dl_mana_max", "dl_xtg", "dl_cd_meditate",
            "dl_cd_skill1", "dl_cd_skill2", "dl_cd_skill3", "dl_cd_skill4",
            "dl_exp", "dl_exp_need", "dl_cap",
            // v27 魂环年份 / 来源魂兽 / 魂环加成（与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_ring_bonus",
            "dl_ringyr1", "dl_ringyr2", "dl_ringyr3", "dl_ringyr4", "dl_ringyr5",
            "dl_ringyr6", "dl_ringyr7", "dl_ringyr8", "dl_ringyr9",
            "dl_ringsp1", "dl_ringsp2", "dl_ringsp3", "dl_ringsp4", "dl_ringsp5",
            "dl_ringsp6", "dl_ringsp7", "dl_ringsp8", "dl_ringsp9",
            // v1.3.0 魂骨六部位品质/属性、生活职业、仙草与唐门被动、唐门剧情/采集冷却（与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_sb_q0", "dl_sb_q1", "dl_sb_q2", "dl_sb_q3", "dl_sb_q4", "dl_sb_q5",
            "dl_sb_a0", "dl_sb_a1", "dl_sb_a2", "dl_sb_a3", "dl_sb_a4", "dl_sb_a5",
            "dl_forge_lv", "dl_forge_exp", "dl_alch_lv", "dl_alch_exp",
            "dl_herb_mask", "dl_tm_passive", "dl_tm_story", "dl_tm_harvest",
            // v1.3.0 金币栏余额与魂导器档位（与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_gold", "dl_tool",
            // v1.3.3 战力（C 面板显示）与 5~10 魂技冷却（与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_combat_power",
            "dl_cd_skill5", "dl_cd_skill6", "dl_cd_skill7", "dl_cd_skill8", "dl_cd_skill9", "dl_cd_skill10",
            // v1.3.4 三重瓶颈主线进度（与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_plot_step", "dl_plot_cap",
            // v49：神位完成标记（客户端判定百级上限用，与客户端 ScoreUtil.STAT_NAMES 同序）
            "dl_god_done"
    };

    @Override
    public void onInitialize() {
        // v13 魂兽生态管理器（自然生成 / 替换原版生物 / douluo_beast 命令）
        SoulBeastManager.init();
        // v1.3.4 热修：旧存档重复 NPC 与自然杂物在区块加载时直接去重/清理，解决回到圣魂村等城镇只有几帧
        LagGuardManager.init();
        // v37：任务指引状态机与只读调试命令 /douluo_guide
        QuestGuideManager.init();
        // V1.3.3 第三批：海神神装自定义盔甲四件套（douluo:seagod_*）
        SeagodArmor.init();

        // v26：击杀魂兽额外掉落经验（按年限 10 → 120）
        ServerLivingEntityEvents.AFTER_DEATH.register((entity, source) -> SoulBeastManager.onDeath(entity, source));
        // V1.3.5：Boss 战场阵亡 → 复活后 0.5 秒弹出失败重试对话；进服 → 5 秒无敌人开场独白
        ServerLivingEntityEvents.AFTER_DEATH.register((entity, source) -> {
            if (entity instanceof ServerPlayerEntity sp) {
                DialogBridge.onPlayerDeath(sp);
            }
        });
        ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> DialogBridge.onPlayerRespawn(newPlayer));
        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> DialogBridge.onPlayerJoin(handler.player));
        // v1.3.4：对话/觉醒界面打开期间玩家无敌；魂环吸收 P2 风险模式：受击会中断吸收但仍受伤害
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> {
            if (entity instanceof ServerPlayerEntity sp) {
                if (sp.getCommandTags().contains("dl_in_dialog")) {
                    return false;
                }
                if (SoulRingAbsorbManager.isAbsorbing(sp)) {
                    SoulRingAbsorbManager.interrupt(sp, "受击");
                    return true;
                }
            }
            // 魂环吸收期间玩家无法攻击其他实体
            if (source != null && source.getAttacker() instanceof ServerPlayerEntity attacker
                    && SoulRingAbsorbManager.isAbsorbing(attacker)) {
                return false;
            }
            return true;
        });

        // v13 Boss 战场维度：禁止放置/改动方块（破坏判定已由 isProtected 拦截）
        UseBlockCallback.EVENT.register((player, world, hand, hitResult) -> {
            if (world.isClient || hand != Hand.MAIN_HAND || !(world instanceof ServerWorld sw)) {
                return ActionResult.PASS;
            }
            if (player instanceof ServerPlayerEntity sp && SoulRingAbsorbManager.isAbsorbing(sp)) {
                return ActionResult.FAIL;
            }
            // v47：右键方块时若准星其实落在 NPC/线索碰撞盒上，交给 NPC 交互并取消方块操作
            if (player instanceof ServerPlayerEntity sp && tryServerNpcInteract(sp)) {
                return ActionResult.FAIL;
            }
            if ("douluo:boss_arena".equals(sw.getRegistryKey().getValue().toString())) {
                if (player instanceof ServerPlayerEntity sp) {
                    sp.sendMessageToClient(Text.literal("§cBoss 战场受法则保护：挑战期间不可破坏或放置方块"), true);
                }
                return ActionResult.FAIL;
            }
            return ActionResult.PASS;
        });

        // v15 器武魂手持武器：右键拦截，防止召唤出的武魂武器被当成雪球投掷消耗
        // v1.3.0 魂骨/魂骨匣/仙草/秘籍/暗器/秘境令：模组直接接管右键（两端都返回 success 阻止投掷雪球）
        UseItemCallback.EVENT.register((player, world, hand) -> {
            ItemStack held = player.getStackInHand(hand);
            // v47：右键空气/物品时同样做服务端 NPC 兜底（即使客户端没发 npc_interact，也不会漏交互）
            if (!world.isClient && hand == Hand.MAIN_HAND && player instanceof ServerPlayerEntity sp
                    && !SoulRingAbsorbManager.isAbsorbing(sp) && tryServerNpcInteract(sp)) {
                return TypedActionResult.fail(held);
            }
            if (WuhunManager.isWuhunWeapon(held)) {
                return TypedActionResult.fail(held);
            }
            if (hand == Hand.MAIN_HAND) {
                // v1.3.4：魂环吸收期间禁止使用任何物品（除聊天框外）
                if (player instanceof ServerPlayerEntity sp && SoulRingAbsorbManager.isAbsorbing(sp)) {
                    return TypedActionResult.fail(held);
                }
                int cmd = CustomItems.cmdOf(held);
                // v1.3.4：背包魂环（CMD 2101..2105）右键 → 进入盘膝入定吸收流程
                if (cmd >= 2101 && cmd <= 2105) {
                    if (world.isClient) {
                        return TypedActionResult.success(held);
                    }
                    if (player instanceof ServerPlayerEntity sp && sp.getServer() != null) {
                        sp.getServer().execute(() -> {
                            try {
                                SoulRingAbsorbManager.tryStart(sp, held);
                            } catch (Throwable ignored) {
                            }
                        });
                    }
                    return TypedActionResult.success(held);
                }
                if (CustomItems.isModHandled(cmd)) {
                    if (world.isClient) {
                        return TypedActionResult.success(held);
                    }
                    if (player instanceof ServerPlayerEntity sp) {
                        try {
                            TangmenManager.handleUse(sp, held);
                        } catch (Throwable t) {
                            sp.sendMessage(Text.literal("§c物品使用失败：" + t.getClass().getSimpleName()), true);
                        }
                    }
                    return TypedActionResult.success(held);
                }
            }
            return TypedActionResult.pass(held);
        });

        // v1.3.0 唐门工坊制作请求
        ServerPlayNetworking.registerGlobalReceiver(WORKSHOP_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int recipeId = -1;
            try {
                if (buf.isReadable()) {
                    recipeId = buf.readInt();
                }
            } catch (Throwable ignored) {
            }
            final int id = recipeId;
            if (player != null && id >= 0) {
                server.execute(() -> {
                    try {
                        ProfessionManager.craft(server, player, id);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v1.3.1 魂骨技侧栏：长按 B 呼出、滚轮选择部位后松开释放，附带选中的部位编号（0..5）
        ServerPlayNetworking.registerGlobalReceiver(SOULBONE_CAST_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int selectedPart = -1;
            try {
                if (buf != null && buf.isReadable()) {
                    selectedPart = buf.readInt();
                }
            } catch (Throwable ignored) {
            }
            final int part = selectedPart;
            if (player != null) {
                server.execute(() -> {
                    try {
                        SoulBoneManager.castSelected(server, player, part);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v1.3.0 背包界面魂导器槽位点击
        ServerPlayNetworking.registerGlobalReceiver(TOOL_SLOT_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int action = 0;
            try {
                if (buf.isReadable()) action = buf.readInt();
            } catch (Throwable ignored) {
            }
            final int act = action;
            if (player != null) {
                server.execute(() -> {
                    try {
                        SoulToolManager.handleSlotPacket(server, player, act);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v1.3.0 魂导器存储界面操作
        ServerPlayNetworking.registerGlobalReceiver(TOOL_ACTION_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int action = -1;
            int index = -1;
            boolean half = false;
            try {
                if (buf.isReadable()) action = buf.readInt();
                if (buf.isReadable()) index = buf.readInt();
                if (buf.isReadable()) half = buf.readBoolean();
            } catch (Throwable ignored) {
            }
            final int a = action;
            final int idx = index;
            final boolean h = half;
            if (player != null) {
                server.execute(() -> {
                    try {
                        SoulToolManager.handleActionPacket(server, player, a, idx, h);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v1.3.0 商城购买
        ServerPlayNetworking.registerGlobalReceiver(SHOP_BUY_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int goodsId = -1;
            int qty = 1;
            try {
                if (buf.isReadable()) goodsId = buf.readInt();
                if (buf.isReadable()) qty = buf.readInt();
            } catch (Throwable ignored) {
            }
            final int gid = goodsId;
            final int q = qty;
            if (player != null && gid > 0) {
                server.execute(() -> {
                    try {
                        ShopManager.handleBuy(server, player, gid, q);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v1.3.0 商城命令：/douluo_shop mats | tools
        net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluo_shop")
                        .executes(ctx -> {
                            ServerPlayerEntity sp = ctx.getSource().getPlayer();
                            if (sp != null) ShopManager.openShop(ctx.getSource().getServer(), sp, ShopData.SHOP_MATS);
                            return 1;
                        })
                        .then(net.minecraft.server.command.CommandManager.literal("mats").executes(ctx -> {
                            ServerPlayerEntity sp = ctx.getSource().getPlayer();
                            if (sp != null) ShopManager.openShop(ctx.getSource().getServer(), sp, ShopData.SHOP_MATS);
                            return 1;
                        }))
                        .then(net.minecraft.server.command.CommandManager.literal("tools").executes(ctx -> {
                            ServerPlayerEntity sp = ctx.getSource().getPlayer();
                            if (sp != null) ShopManager.openShop(ctx.getSource().getServer(), sp, ShopData.SHOP_TOOLS);
                            return 1;
                        }))));
        if (Boolean.getBoolean("douluo.v1302.debug")) {
            net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) -> {
                dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluobuy")
                        .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                .then(net.minecraft.server.command.CommandManager.argument("goods", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1))
                                        .then(net.minecraft.server.command.CommandManager.argument("qty", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1, ShopData.MAX_QTY))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int g = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "goods");
                                                    int q = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "qty");
                                                    return ShopManager.handleBuy(ctx.getSource().getServer(), target, g, q) ? 1 : 0;
                                                })))));
                dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluogold")
                        .then(net.minecraft.server.command.CommandManager.literal("add")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .then(net.minecraft.server.command.CommandManager.argument("amount", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1, 100000000))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int n = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "amount");
                                                    CurrencyManager.addGold(ctx.getSource().getServer(), target, n);
                                                    return 1;
                                                }))))
                        .then(net.minecraft.server.command.CommandManager.literal("set")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .then(net.minecraft.server.command.CommandManager.argument("amount", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0, 100000000))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int n = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "amount");
                                                    SoulBoneManager.setScore(ctx.getSource().getServer(), target, CurrencyManager.SCORE_GOLD, n);
                                                    return 1;
                                                })))));
                dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluotool")
                        .then(net.minecraft.server.command.CommandManager.literal("install")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .then(net.minecraft.server.command.CommandManager.argument("tier", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1, SoulToolData.TIERS))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int tier = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "tier");
                                                    SoulToolManager.debugInstall(ctx.getSource().getServer(), target, tier);
                                                    return 1;
                                                }))))
                        .then(net.minecraft.server.command.CommandManager.literal("uninstall")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .executes(ctx -> {
                                            ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                            SoulToolManager.uninstall(ctx.getSource().getServer(), target);
                                            return 1;
                                        })))
                        .then(net.minecraft.server.command.CommandManager.literal("deposit")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .then(net.minecraft.server.command.CommandManager.argument("slot", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0, 40))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int slot = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "slot");
                                                    return SoulToolManager.deposit(ctx.getSource().getServer(), target, slot, false) ? 1 : 0;
                                                })
                                                .then(net.minecraft.server.command.CommandManager.literal("half").executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int slot = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "slot");
                                                    return SoulToolManager.deposit(ctx.getSource().getServer(), target, slot, true) ? 1 : 0;
                                                })))))
                        .then(net.minecraft.server.command.CommandManager.literal("withdraw")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .then(net.minecraft.server.command.CommandManager.argument("slot", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0, 200))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int slot = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "slot");
                                                    return SoulToolManager.withdraw(ctx.getSource().getServer(), target, slot, false) ? 1 : 0;
                                                })
                                                .then(net.minecraft.server.command.CommandManager.literal("half").executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int slot = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "slot");
                                                    return SoulToolManager.withdraw(ctx.getSource().getServer(), target, slot, true) ? 1 : 0;
                                                })))))
                        .then(net.minecraft.server.command.CommandManager.literal("takeall")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .executes(ctx -> {
                                            ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                            return SoulToolManager.withdrawAll(ctx.getSource().getServer(), target) > 0 ? 1 : 0;
                                        })))
                        .then(net.minecraft.server.command.CommandManager.literal("info")
                                .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                        .executes(ctx -> {
                                            ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                            ctx.getSource().sendFeedback(() -> Text.literal("[魂导器] "
                                                    + SoulToolManager.debugInfo(ctx.getSource().getServer(), target)), false);
                                            return 1;
                                        }))));
            });
        }

        // v15 退服/停服时归还被临时替换的主手物品，防止吞物品
        ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> {
            try {
                WuhunManager.restore(handler.player);
            } catch (Exception ignored) {
            }
            try {
                SoulToolManager.onDisconnect(handler.player);
            } catch (Exception ignored) {
            }
            try {
                SoulRingAbsorbManager.onDisconnect(handler.player);
            } catch (Throwable ignored) {
            }
            try {
                UI_CLIENTS.remove(handler.player.getUuid());
                LAST_STATS.remove(handler.player.getUuid());
                LAST_BOSS.remove(handler.player.getUuid());
                LAST_NPC_BOX_SIG.remove(handler.player.getUuid());
                LAST_NPC_MS.remove(handler.player.getUuid());
                DialogBridge.clear(handler.player.getUuid());
                QuestGuideManager.forget(handler.player.getUuid());
                HonorTitleManager.forget(handler.player.getUuid());
                SoulBoneManager.clear(handler.player.getUuid());
                TangmenManager.clear(handler.player.getUuid());
            } catch (Exception ignored) {
            }
        });

        // v27：客户端 UI 握手（客户端一进服就会发 ui_hello；收到即记下 UUID，之后的 UI 包不再受 canSend 影响）
        ServerPlayNetworking.registerGlobalReceiver(UI_HELLO_CHANNEL, (server, player, handler, buf, responseSender) -> {
            try {
                if (buf.isReadable()) {
                    buf.readString(64);
                }
            } catch (Throwable ignored) {
            }
            try {
                if (player != null) {
                    UI_CLIENTS.add(player.getUuid());
                    // v50：重新握手时强制下一次全量下发 NPC 命中盒
                    LAST_NPC_BOX_SIG.remove(player.getUuid());
                }
            } catch (Throwable ignored) {
            }
        });

        // v1.3.4：客户端右键 NPC / 剧情模型交互
        ServerPlayNetworking.registerGlobalReceiver(NPC_INTERACT_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int entityId = -1;
            try {
                if (buf != null && buf.isReadable()) {
                    entityId = buf.readVarInt();
                }
            } catch (Throwable ignored) {
            }
            final int eid = entityId;
            if (player != null && eid >= 0) {
                server.execute(() -> handleNpcInteract(server, player, eid));
            }
        });

        // v1.3.4：客户端关闭对话/觉醒界面 → 解除对话无敌
        ServerPlayNetworking.registerGlobalReceiver(DIALOG_CLOSE_CHANNEL, (server, player, handler, buf, responseSender) -> {
            if (player != null) {
                server.execute(() -> DialogBridge.closeDialog(player));
            }
        });
        // V1.3.5：对话选项（服务端会话校验 + 一次性选项防连点）
        ServerPlayNetworking.registerGlobalReceiver(DIALOG_CHOICE_CHANNEL, (server, player, handler, buf, responseSender) -> {
            if (player == null || buf == null) {
                return;
            }
            final int sessionId;
            final int optionIndex;
            try {
                sessionId = buf.readInt();
                optionIndex = buf.readInt();
            } catch (Throwable t) {
                return;
            }
            server.execute(() -> DialogBridge.handleChoice(server, player, sessionId, optionIndex));
        });
        // V1.3.5：从商城返回原对话节点 / 按 J 重开上次对话
        ServerPlayNetworking.registerGlobalReceiver(DIALOG_REOPEN_CHANNEL, (server, player, handler, buf, responseSender) -> {
            if (player == null || buf == null) {
                return;
            }
            final int sessionId;
            try {
                sessionId = buf.readInt();
            } catch (Throwable t) {
                return;
            }
            server.execute(() -> DialogBridge.reopenDialog(server, player, sessionId));
        });
        // V1.3.5：非对话来源的模态界面关闭 → 彻底收尾
        ServerPlayNetworking.registerGlobalReceiver(DIALOG_MODAL_CLOSE_CHANNEL, (server, player, handler, buf, responseSender) -> {
            if (player != null) {
                server.execute(() -> DialogBridge.modalClose(player));
            }
        });

        // v1.3.4：客户端靠近按 V / 准星右键悬浮魂环 → 服务端校验归属、距离、背包并拾取
        ServerPlayNetworking.registerGlobalReceiver(RING_PICKUP_CHANNEL, (server, player, handler, buf, responseSender) -> {
            int entityId = -1;
            try {
                if (buf != null && buf.isReadable()) {
                    entityId = buf.readVarInt();
                }
            } catch (Throwable ignored) {
            }
            if (player != null && buf != null) {
                final int eid = entityId;
                server.execute(() -> {
                    try {
                        RingDropManager.tryPickup(player, eid);
                    } catch (Throwable ignored) {
                    }
                });
            }
        });

        // v32：接收客户端封号界面提交的封号（服务端二次校验等级/魂环/格式后保存并广播）
        ServerPlayNetworking.registerGlobalReceiver(HONOR_SET_CHANNEL, (server, player, handler, buf, responseSender) -> {
            String raw = "";
            try {
                if (buf.isReadable()) {
                    raw = buf.readString(32);
                }
            } catch (Throwable ignored) {
            }
            final String value = raw;
            if (player != null) {
                server.execute(() -> HonorTitleManager.handleSet(server, player, value));
            }
        });

        // 1) Region protection for player mining / breaking blocks
        PlayerBlockBreakEvents.BEFORE.register((world, player, pos, state, blockEntity) -> {
            if (!(world instanceof ServerWorld serverWorld)) {
                return true;
            }
            if (player instanceof ServerPlayerEntity absorbing && SoulRingAbsorbManager.isAbsorbing(absorbing)) {
                return false;
            }
            if (!isProtected(serverWorld, pos)) {
                return true;
            }
            if (player instanceof ServerPlayerEntity serverPlayer) {
                long now = System.currentTimeMillis();
                Long last = LAST_WARN_MS.get(serverPlayer.getUuid());
                if (last == null || now - last > 1500L) {
                    LAST_WARN_MS.put(serverPlayer.getUuid(), now);
                    serverPlayer.sendMessageToClient(
                            Text.literal("§c区域保护：此处的地形与建筑不可破坏（只有离开区域进入野外才可破坏）"),
                            true);
                }
            }
            return false;
        });

        // 2) 器武魂近战：手持昊天锤 / 七杀剑武魂印记左键轻击，潜行+左键重击；伤害随魂力成长
        AttackEntityCallback.EVENT.register((player, world, hand, entity, hitResult) -> {
            if (world.isClient || hand != Hand.MAIN_HAND || !(player instanceof ServerPlayerEntity sp)) {
                return ActionResult.PASS;
            }
            ItemStack stack = sp.getMainHandStack();
            int markCmd = readMarkCmd(stack);
            if (markCmd < 1001 || markCmd > 1016) {
                return ActionResult.PASS;
            }
            int wid = markCmd - 1000;
            // 仅器武魂（1 昊天锤、5 七杀剑）作为手持武器；其余武魂保持右键武魂机制
            if (wid != 1 && wid != 5) {
                return ActionResult.PASS;
            }
            if (!(entity instanceof LivingEntity target) || !isValidMeleeTarget(target)) {
                return ActionResult.PASS;
            }
            MinecraftServer server = sp.getServer();
            if (server == null) {
                return ActionResult.PASS;
            }
            Scoreboard sb = server.getScoreboard();
            int awakened = GrowthManager.readScore(sb, sp, "dl_awakened");
            int ownWuhun = GrowthManager.readScore(sb, sp, "dl_wuhun");
            if (awakened != 1 || ownWuhun != wid) {
                return ActionResult.PASS;
            }
            long now = System.currentTimeMillis();
            // v12：左键轻击（快）；潜行+左键重击（慢、伤害更高、附带范围震荡、击退与更强动作/音效）
            boolean heavy = sp.isSneaking();
            long cooldownMs = heavy ? (wid == 1 ? 1250L : 900L) : (wid == 1 ? 620L : 330L);
            Long next = MELEE_NEXT_MS.get(sp.getUuid());
            if (next != null && now < next) {
                return ActionResult.CONSUME;
            }
            MELEE_NEXT_MS.put(sp.getUuid(), now + cooldownMs);

            int power = Math.max(0, GrowthManager.readScore(sb, sp, "dl_power"));
            double base = wid == 1 ? 6.5 : 5.2;
            double raw = base + power * (wid == 1 ? 0.42 : 0.36);
            if (heavy) {
                double heavyScale = (wid == 1 ? 1.95 : 1.80) * (1.0 + Math.min(0.35, power * 0.004));
                raw *= heavyScale;
            }
            float damage = (float) raw;
            // v1.3.3 武魂真身：15 秒内轻击 / 重击统一 ×1.20
            if (sp.getCommandTags().contains("dl_zhen_on")) {
                damage *= 1.20f;
            }
            boolean ok = target.damage(world.getDamageSources().playerAttack(sp), damage);
            if (ok) {
                Vec3d dir = target.getPos().subtract(sp.getPos());
                Vec3d flat = new Vec3d(dir.x, 0, dir.z);
                if (flat.lengthSquared() > 1e-4) {
                    flat = flat.normalize();
                }
                if (heavy) {
                    // 重击主动作：服务端广播挥手，让周围玩家也看到完整攻击动作
                    sp.swingHand(Hand.MAIN_HAND);
                    if (wid == 1) {
                        // 昊天锤重击：巨力抡砸，强击退 + 重度震荡减速
                        target.addVelocity(flat.x * 1.20, 0.55, flat.z * 1.20);
                        target.velocityModified = true;
                        target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 60, 1));
                    } else {
                        // 七杀剑重击：蓄势横斩，中幅击退 + 短暂迟滞
                        target.addVelocity(flat.x * 0.60, 0.24, flat.z * 0.60);
                        target.velocityModified = true;
                        target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 40, 0));
                    }
                    // 重击范围震荡：对目标周围 2.4 格内其他敌人造成 55% 溅射伤害与击退
                    List<LivingEntity> splash = world.getEntitiesByClass(LivingEntity.class,
                            target.getBoundingBox().expand(2.4, 1.3, 2.4),
                            e -> e != target && isValidMeleeTarget(e));
                    for (LivingEntity other : splash) {
                        boolean hit = other.damage(world.getDamageSources().playerAttack(sp), damage * 0.55f);
                        if (hit) {
                            Vec3d od = other.getPos().subtract(sp.getPos());
                            Vec3d of = new Vec3d(od.x, 0, od.z);
                            if (of.lengthSquared() > 1e-4) {
                                of = of.normalize();
                            }
                            other.addVelocity(of.x * (wid == 1 ? 0.85 : 0.48), wid == 1 ? 0.32 : 0.16,
                                    of.z * (wid == 1 ? 0.85 : 0.48));
                            other.velocityModified = true;
                        }
                    }
                    SkillFxManager.onMeleeHeavy(sp, wid, target, power);
                    world.playSound(null, target.getX(), target.getY() + target.getHeight() * 0.5, target.getZ(),
                            wid == 1 ? SOUND_METAL : SOUND_CAST,
                            net.minecraft.sound.SoundCategory.PLAYERS, 1.0f, wid == 1 ? 0.92f : 0.80f);
                    world.playSound(null, target.getX(), target.getY() + target.getHeight() * 0.5, target.getZ(),
                            net.minecraft.sound.SoundEvents.ENTITY_GENERIC_EXPLODE,
                            net.minecraft.sound.SoundCategory.PLAYERS, 0.55f, 1.55f);
                } else {
                    if (wid == 1) {
                        // 昊天锤轻击：短促击退 + 短暂减速震荡
                        target.addVelocity(flat.x * 0.75, 0.32, flat.z * 0.75);
                        target.velocityModified = true;
                        target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 30, 0));
                    } else {
                        // 七杀剑轻击：利落剑气，额外小幅击退
                        target.addVelocity(flat.x * 0.25, 0.1, flat.z * 0.25);
                        target.velocityModified = true;
                    }
                    SkillFxManager.onMeleeHit(sp, wid, target);
                    world.playSound(null, target.getX(), target.getY() + target.getHeight() * 0.5, target.getZ(),
                            wid == 1 ? net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_STRONG
                                    : net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP,
                            net.minecraft.sound.SoundCategory.PLAYERS, 0.60f, wid == 1 ? 0.92f : 1.15f);
                }
            }
            return ActionResult.CONSUME;
        });

        // V1.3.5：无头探针测试命令（仅 -Ddouluo.test.forceUiClient=true 时注册，正式游戏不可用）
        if (Boolean.getBoolean("douluo.test.forceUiClient")) {
            net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) -> {
                dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluo_dialog_test")
                        .then(net.minecraft.server.command.CommandManager.argument("player", net.minecraft.command.argument.EntityArgumentType.player())
                                .then(net.minecraft.server.command.CommandManager.literal("info").executes(ctx -> {
                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                    ctx.getSource().sendFeedback(() -> Text.literal("[dialog-test] " + DialogBridge.debugInfo(target)), false);
                                    return 1;
                                }))
                                .then(net.minecraft.server.command.CommandManager.literal("choice")
                                        .then(net.minecraft.server.command.CommandManager.argument("index", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int index = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "index");
                                                    DialogBridge.handleChoice(ctx.getSource().getServer(), target, DialogBridge.activeSessionId(target), index);
                                                    return 1;
                                                })))
                                .then(net.minecraft.server.command.CommandManager.literal("choice_session")
                                        .then(net.minecraft.server.command.CommandManager.argument("session", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0))
                                                .then(net.minecraft.server.command.CommandManager.argument("index", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0))
                                                        .executes(ctx -> {
                                                            ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                            int session = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "session");
                                                            int index = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "index");
                                                            DialogBridge.handleChoice(ctx.getSource().getServer(), target, session, index);
                                                            return 1;
                                                        }))))
                                .then(net.minecraft.server.command.CommandManager.literal("reopen")
                                        .then(net.minecraft.server.command.CommandManager.argument("session", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0))
                                                .executes(ctx -> {
                                                    ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                    int session = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "session");
                                                    DialogBridge.reopenDialog(ctx.getSource().getServer(), target, session);
                                                    return 1;
                                                })))
                                .then(net.minecraft.server.command.CommandManager.literal("modal_open").executes(ctx -> {
                                    DialogBridge.noteModalOpen(net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player"));
                                    return 1;
                                }))
                                .then(net.minecraft.server.command.CommandManager.literal("modal_close").executes(ctx -> {
                                    DialogBridge.modalClose(net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player"));
                                    return 1;
                                }))
                                .then(net.minecraft.server.command.CommandManager.literal("close").executes(ctx -> {
                                    DialogBridge.closeDialog(net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player"));
                                    return 1;
                                }))
                                .then(net.minecraft.server.command.CommandManager.literal("fake_death").executes(ctx -> {
                                    DialogBridge.onPlayerDeath(net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player"));
                                    return 1;
                                }))
                                .then(net.minecraft.server.command.CommandManager.literal("fake_respawn").executes(ctx -> {
                                    DialogBridge.onPlayerRespawn(net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player"));
                                    return 1;
                                }))));
            });
        }

        // 3) 服务端循环：区域保护破坏标记 + 属性成长/飞行 + 实体特效 + 数值同步
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            // v27：推进“毒属性”自定义毒伤（蛛类魂兽对原版中毒免疫，需每秒补魔法毒伤）
            try {
                RingMeta.tickPoison(server);
            } catch (Throwable ignored) {
            }
            // v16：魂兽/Boss 全是 Monster 类实体，和平难度会被原版立刻清空；这里独立于其他模块兜底维持普通难度
            try {
                ServerWorld ow = server.getOverworld();
                if (ow != null && ow.getDifficulty() == Difficulty.PEACEFUL) {
                    server.setDifficulty(Difficulty.NORMAL, true);
                }
            } catch (Exception ignored) {
            }
            // v19 性能：dl_break_cast 突破标记扫描改为每 5 tick 一次，且只扫“在线玩家周围 96 格盒子”
            // （原来每 tick 对 5 个世界各做一次全量 MARKER 扫描，是 v18 卡顿的帮凶之一）
            if (server.getTicks() % 5 == 0) {
                for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
                    if (!(pl.getWorld() instanceof ServerWorld world)) {
                        continue;
                    }
                    List<MarkerEntity> markers;
                    try {
                        markers = world.getEntitiesByClass(MarkerEntity.class,
                                pl.getBoundingBox().expand(96.0, 48.0, 96.0),
                                marker -> marker.getCommandTags().contains("dl_break_cast"));
                    } catch (Exception ex) {
                        continue;
                    }
                    for (MarkerEntity marker : markers) {
                        try {
                            if (!marker.isRemoved()) {
                                processBreakMarker(world, marker);
                            }
                        } catch (Exception ignored) {
                        } finally {
                            marker.discard();
                        }
                    }
                }
            }
            try {
                GrowthManager.tick(server);
                SoulBoneManager.tick(server);   // v1.3.0：魂骨/仙草/唐门被动属性汇总与旧魂骨迁移
                CombatPowerManager.tick(server); // v1.3.2：战力系统（每秒写入 dl_combat_power）
                ProfessionManager.tick(server); // v1.3.0：生活职业默认 1 级初始化
                CurrencyManager.tick(server);   // v1.3.0：金魂币金币栏（旧金魂币物品自动入账）
            try {
                SoulToolManager.tick(server); // v1.3.0：魂导器数据批量落盘（每 20 tick）
            } catch (Throwable ignored) {
            }
                SkillFxManager.tick(server);
                SoulBeastManager.tick(server);
                WuhunManager.tick(server);
                SoulRingManager.tick(server); // v20：武魂开启期间常驻显示魂环（按 dl_ring1..9 的年限配色）
                RingDropManager.tick(server);  // v1.3.4：悬浮魂环掉落（旋转/闪烁/5 分钟消失/上限 40/恢复）
                SoulRingAbsorbManager.tick(server); // v1.3.4：盘膝吸收魂环计时/特效/神赐魂环
                DialogBridge.tick(server);    // v21：把“聊天栏可点交互”整段打包成 UI 对话框发给客户端
            } catch (Exception ignored) {
                // 单个 tick 的视觉/属性异常不影响服务端主循环
            }
            try {
                // v17：Boss 专属动作 / 魂技演出引擎（独立 try，异常不影响上面的基础模块）
                BossSkillManager.tick(server);
            } catch (Exception ignored) {
            }
            if (server.getTicks() % 5 == 0) {
                syncStats(server);
                // v48：每秒向客户端同步附近 NPC 命中盒（客户端实体没有命令标签，不能自己判断）
                if (server.getTicks() % 20 == 0) {
                    syncNpcBoxes(server);
                }
                // v26 性能：Boss 血条同步降为每 10 tick 一次（0.5s），且只检索 MobEntity，减少 128 格盒检索开销
                if (server.getTicks() % 10 == 0) {
                    try {
                        syncBoss(server);
                    } catch (Exception ignored) {
                    }
                    try {
                        // v37：任务指引差分同步（状态变化才下发）
                        QuestGuideManager.tick(server);
                    } catch (Throwable ignored) {
                    }
                }
            }
            // v32：荣耀封号表同步（每 20 tick 广播一次；封号变更时立即广播）
            try {
                HonorTitleManager.tick(server);
                GodManager.tick(server);
            } catch (Throwable ignored) {
            }
        });

        ServerLifecycleEvents.SERVER_STARTED.register(server -> {
            try {
                HonorTitleManager.onServerStarted(server);
            } catch (Throwable ignored) {
            }
            try {
                SoulToolManager.onServerStarted(server);
            } catch (Throwable ignored) {
            }
            try {
                SkillFxManager.clearAll(server);
            } catch (Exception ignored) {
            }
            try {
                BossSkillManager.clearAll(server);
            } catch (Exception ignored) {
            }
            try {
                SoulRingManager.clearAll(server);
            } catch (Exception ignored) {
            }
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(server -> {
            LAST_STATS.clear();
            LAST_BOSS.clear();
            QuestGuideManager.clearAll();
            try {
                SoulToolManager.onServerStopping(server);
            } catch (Throwable ignored) {
            }
            try {
                HonorTitleManager.onServerStopping(server);
            } catch (Throwable ignored) {
            }
            try {
                for (ServerPlayerEntity p : server.getPlayerManager().getPlayerList()) {
                    WuhunManager.restore(p);
                }
            } catch (Exception ignored) {
            }
            try {
                SkillFxManager.clearAll(server);
            } catch (Exception ignored) {
            }
            try {
                BossSkillManager.clearAll(server);
            } catch (Exception ignored) {
            }
            try {
                SoulRingManager.clearAll(server);
            } catch (Exception ignored) {
            }
            try {
                SoulRingAbsorbManager.clearAll(server);
            } catch (Throwable ignored) {
            }
            try {
                RingDropManager.clearAll();
            } catch (Throwable ignored) {
            }
        });

        // v32：仅在服务端调试（-Ddouluo.title.debug=true）时注册的封号测试命令，方便探针验证存档/资格校验。
        if (Boolean.getBoolean("douluo.title.debug")) {
            net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                    dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluotitle")
                            .then(net.minecraft.server.command.CommandManager.literal("set")
                                    .then(net.minecraft.server.command.CommandManager.argument("player",
                                                    net.minecraft.command.argument.EntityArgumentType.player())
                                            .then(net.minecraft.server.command.CommandManager.argument("title",
                                                            com.mojang.brigadier.arguments.StringArgumentType.greedyString())
                                                    .executes(ctx -> {
                                                        ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                        String title = com.mojang.brigadier.arguments.StringArgumentType.getString(ctx, "title");
                                                        return HonorTitleManager.handleSet(ctx.getSource().getServer(), target, title) ? 1 : 0;
                                                    }))))
                            .then(net.minecraft.server.command.CommandManager.literal("clear")
                                    .then(net.minecraft.server.command.CommandManager.argument("player",
                                                    net.minecraft.command.argument.EntityArgumentType.player())
                                            .executes(ctx -> {
                                                ServerPlayerEntity target = net.minecraft.command.argument.EntityArgumentType.getPlayer(ctx, "player");
                                                return HonorTitleManager.handleSet(ctx.getSource().getServer(), target, "") ? 1 : 0;
                                            })))));
        }

        // v1.3.4：仅在服务端探针调试（-Ddouluo.ring.debug=true）时注册的魂环掉落/拾取/吸收测试命令（生产环境不注册）
        if (Boolean.getBoolean("douluo.ring.debug")) {
            net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                    dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluoring")
                            .then(net.minecraft.server.command.CommandManager.literal("drop")
                                    .then(net.minecraft.server.command.CommandManager.argument("year", com.mojang.brigadier.arguments.IntegerArgumentType.integer(1))
                                            .then(net.minecraft.server.command.CommandManager.argument("sp", com.mojang.brigadier.arguments.IntegerArgumentType.integer(0))
                                                    .executes(ctx -> {
                                                        ServerPlayerEntity p = ctx.getSource().getPlayerOrThrow();
                                                        int year = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "year");
                                                        int sp = com.mojang.brigadier.arguments.IntegerArgumentType.getInteger(ctx, "sp");
                                                        RingDropManager.spawnAt(p.getServerWorld(), new net.minecraft.util.math.Vec3d(p.getX(), p.getY(), p.getZ()),
                                                                year, sp, RingMeta.tierOfYear(year), p);
                                                        return 1;
                                                    }))))
                            .then(net.minecraft.server.command.CommandManager.literal("pickup")
                                    .executes(ctx -> RingDropManager.tryPickup(ctx.getSource().getPlayerOrThrow(), -1) ? 1 : 0))
                            .then(net.minecraft.server.command.CommandManager.literal("interrupt")
                                    .executes(ctx -> {
                                        ServerPlayerEntity p = ctx.getSource().getPlayerOrThrow();
                                        if (!SoulRingAbsorbManager.isAbsorbing(p)) return 0;
                                        SoulRingAbsorbManager.interrupt(p, "probe");
                                        return 1;
                                    }))
                            .then(net.minecraft.server.command.CommandManager.literal("absorb")
                                    .executes(ctx -> {
                                        ServerPlayerEntity p = ctx.getSource().getPlayerOrThrow();
                                        for (int i = 0; i < p.getInventory().size(); i++) {
                                            ItemStack st = p.getInventory().getStack(i);
                                            if (st != null && !st.isEmpty() && st.isOf(net.minecraft.item.Items.SNOWBALL)) {
                                                int cmd = CustomItems.cmdOf(st);
                                                if (cmd >= 2101 && cmd <= 2105) {
                                                    return SoulRingAbsorbManager.tryStart(p, st) ? 1 : 0;
                                                }
                                            }
                                        }
                                        return 0;
                                    }))));
        }
    }

    /** 器武魂近战可攻击目标过滤：排除玩家、盔甲架、村民与斗罗 NPC。 */
    private static boolean isValidMeleeTarget(LivingEntity target) {
        return !target.isSpectator()
                && !(target instanceof PlayerEntity)
                && !(target instanceof ArmorStandEntity)
                && !(target instanceof VillagerEntity)
                && !target.getCommandTags().contains("dl_npc");
    }

    private static int readMarkCmd(ItemStack stack) {
        if (stack == null || stack.isEmpty() || !stack.hasNbt()) {
            return 0;
        }
        return stack.getNbt() != null && stack.getNbt().contains("CustomModelData")
                ? stack.getNbt().getInt("CustomModelData") : 0;
    }

    /** 把每名在线玩家的魂师数值打包发给安装了本模组的客户端（dummy 计分板默认不会同步给客户端）。 */
    private static void syncStats(MinecraftServer server) {
        Scoreboard scoreboard = server.getScoreboard();
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!hasUiClient(player)) {
                continue;
            }
            int[] values = new int[STAT_NAMES.length];
            for (int i = 0; i < STAT_NAMES.length; i++) {
                values[i] = readScore(scoreboard, player, STAT_NAMES[i]);
            }
            int[] prev = LAST_STATS.get(player.getUuid());
            if (prev != null && Arrays.equals(prev, values)) {
                continue;
            }
            PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
            for (int v : values) {
                buf.writeInt(v);
            }
            ServerPlayNetworking.send(player, STATS_CHANNEL, buf);
            LAST_STATS.put(player.getUuid(), values);
        }
    }

    /** v26：把玩家附近最近存活的 Boss 载体（带 dl_boss 标签的 LivingEntity）id 与名字下发给客户端顶部血条。 */
    private static void syncBoss(MinecraftServer server) {
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!hasUiClient(player)) {
                continue;
            }
            if (!(player.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            net.minecraft.entity.mob.MobEntity best = null;
            double bestSq = 128.0 * 128.0;
            List<net.minecraft.entity.mob.MobEntity> cands = world.getEntitiesByClass(net.minecraft.entity.mob.MobEntity.class,
                    player.getBoundingBox().expand(128.0, 64.0, 128.0),
                    e -> e.isAlive() && !e.isRemoved() && e.getCommandTags().contains("dl_boss"));
            for (net.minecraft.entity.mob.MobEntity e : cands) {
                double d = e.squaredDistanceTo(player);
                if (d < bestSq) {
                    bestSq = d;
                    best = e;
                }
            }
            int bestId = best == null ? -1 : best.getId();
            String bestName = best == null ? "" : best.getDisplayName().getString();
            String sig = bestId + "\u0000" + bestName;
            if (sig.equals(LAST_BOSS.get(player.getUuid()))) {
                continue;
            }
            PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
            buf.writeInt(bestId);
            buf.writeString(bestName, 96);
            ServerPlayNetworking.send(player, BOSS_CHANNEL, buf);
            LAST_BOSS.put(player.getUuid(), sig);
        }
    }

    private static int readScore(Scoreboard scoreboard, ServerPlayerEntity player, String objectiveName) {
        ScoreboardObjective objective = scoreboard.getObjective(objectiveName);
        if (objective == null) {
            return 0;
        }
        ScoreboardPlayerScore score = scoreboard.getPlayerScore(player.getName().getString(), objective);
        return score == null ? 0 : score.getScore();
    }

    /**
     * Protected = every non-overworld dimension, plus every overworld biome in the "douluo" namespace
     * (all cities, villages, academies, forests, lakes, islands and special region biomes).
     * Vanilla overworld biomes outside these regions are wilderness and destructible.
     */
    public static boolean isProtected(ServerWorld world, BlockPos pos) {
        if (!world.getRegistryKey().equals(World.OVERWORLD)) {
            return true;
        }
        Optional<RegistryKey<Biome>> biomeKey = world.getBiome(pos).getKey();
        if (biomeKey.isEmpty()) {
            return true;
        }
        return PROTECTED_NAMESPACE.equals(biomeKey.get().getValue().getNamespace());
    }

    private static void processBreakMarker(ServerWorld world, MarkerEntity marker) {
        Set<String> tags = marker.getCommandTags();
        int slot = 0;
        for (int i = 1; i <= 10; i++) {
            if (tags.contains("dl_break_slot" + i)) {
                slot = i;
                break;
            }
        }
        if (slot == 0) {
            return;
        }
        if (!world.getRegistryKey().equals(World.OVERWORLD)) {
            return;
        }
        BlockPos center = marker.getBlockPos();
        if (isProtected(world, center)) {
            return;
        }

        // Skill tier -> crater radius / depth (higher tier = stronger destruction)
        float radius;
        int depth;
        switch (slot) {
            case 1 -> {
                radius = 2.0f;
                depth = 1;
            }
            case 2 -> {
                radius = 2.8f;
                depth = 2;
            }
            case 3 -> {
                radius = 3.6f;
                depth = 2;
            }
            case 4 -> {
                radius = 5.0f;
                depth = 3;
            }
            // v29：第 5~10 槽扩展魂技，威力与破坏范围逐级提升
            case 5 -> {
                radius = 5.6f;
                depth = 3;
            }
            case 6 -> {
                radius = 6.2f;
                depth = 3;
            }
            case 7 -> {
                radius = 6.8f;
                depth = 4;
            }
            case 8 -> {
                radius = 7.4f;
                depth = 4;
            }
            case 9 -> {
                radius = 8.0f;
                depth = 5;
            }
            default -> {
                radius = 8.8f;
                depth = 5;
            }
        }

        int topY = (int) Math.floor(marker.getY() - 0.05);
        int baseX = center.getX();
        int baseZ = center.getZ();
        int r = (int) Math.ceil(radius);
        double radiusSq = radius * radius;
        // 远处（6~11 格）的破坏标记可能悬在高坡/树冠上方，下探深度随槽位放宽
        int scanLimit = 16 + slot * 4;

        BlockPos.Mutable cursor = new BlockPos.Mutable();
        for (int dx = -r; dx <= r; dx++) {
            for (int dz = -r; dz <= r; dz++) {
                double distSq = (double) dx * dx + (double) dz * dz;
                if (distSq > radiusSq) {
                    continue;
                }
                double falloff = Math.sqrt(Math.max(0.0, 1.0 - distSq / radiusSq));
                int steps = (int) Math.floor(depth * falloff + 0.35);
                if (steps <= 0) {
                    continue;
                }
                // Find the impact surface below the aimed marker (skip up to 16 blocks of air/fluid).
                int surfaceY = topY;
                boolean foundSurface = false;
                for (int scan = 0; scan < scanLimit; scan++) {
                    cursor.set(baseX + dx, surfaceY, baseZ + dz);
                    if (isProtected(world, cursor)) {
                        break;
                    }
                    BlockState scanState = world.getBlockState(cursor);
                    if (isNaturalTerrain(scanState)) {
                        foundSurface = true;
                        break;
                    }
                    if (!scanState.isAir() && scanState.getFluidState().isEmpty()) {
                        // Hit a man-made or non-terrain block first: leave this column untouched.
                        break;
                    }
                    surfaceY--;
                }
                if (!foundSurface) {
                    continue;
                }
                for (int s = 0; s < steps; s++) {
                    cursor.set(baseX + dx, surfaceY - s, baseZ + dz);
                    if (isProtected(world, cursor)) {
                        continue;
                    }
                    BlockState state = world.getBlockState(cursor);
                    if (!isNaturalTerrain(state)) {
                        continue;
                    }
                    // No drops: skills reshape wilderness terrain without becoming an ore/item farm.
                    world.breakBlock(cursor, false);
                }
            }
        }
    }

    private static boolean isNaturalTerrain(BlockState state) {
        Block block = state.getBlock();
        if (block == Blocks.AIR || block == Blocks.CAVE_AIR || block == Blocks.VOID_AIR
                || block == Blocks.WATER || block == Blocks.LAVA) {
            return false;
        }
        return state.isIn(BlockTags.DIRT)
                || state.isIn(BlockTags.BASE_STONE_OVERWORLD)
                || state.isIn(BlockTags.STONE_ORE_REPLACEABLES)
                || state.isIn(BlockTags.DEEPSLATE_ORE_REPLACEABLES)
                || state.isIn(BlockTags.SAND)
                || state.isIn(BlockTags.LOGS)
                || state.isIn(BlockTags.LEAVES)
                || state.isIn(BlockTags.ICE)
                || state.isIn(BlockTags.SNOW)
                || state.isIn(BlockTags.SMALL_FLOWERS)
                || state.isIn(BlockTags.TALL_FLOWERS)
                || block == Blocks.GRAVEL
                || block == Blocks.CLAY
                || block == Blocks.TERRACOTTA
                || block == Blocks.MUD
                || block == Blocks.SOUL_SAND
                || block == Blocks.SOUL_SOIL
                || block == Blocks.MOSS_BLOCK
                || block == Blocks.DRIPSTONE_BLOCK
                || block == Blocks.POINTED_DRIPSTONE
                || block == Blocks.CALCITE
                || block == Blocks.SNOW_BLOCK
                || block == Blocks.POWDER_SNOW
                || block == Blocks.PACKED_ICE
                || block == Blocks.BLUE_ICE
                || block == Blocks.MYCELIUM
                || block == Blocks.BROWN_MUSHROOM_BLOCK
                || block == Blocks.RED_MUSHROOM_BLOCK;
    }
}