package com.douluo.ui.client;

import com.douluo.ui.CustomItems;
import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.QuestGuideData;
import com.douluo.ui.ShopData;
import com.douluo.ui.SoulBoneData;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.GameMenuScreen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.entity.Entity;
import net.minecraft.util.Hand;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.client.util.InputUtil;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * Client side entry: keybindings, HUD (mana bar + bottom-left status), left skill sidebar and panel hotkey.
 */
public class DouluoUiClient implements ClientModInitializer {
    private static final org.slf4j.Logger LOG = org.slf4j.LoggerFactory.getLogger("douluoui-client");
    public static KeyBinding KEY_PANEL;
    public static KeyBinding KEY_SKILL1;
    public static KeyBinding KEY_SKILL2;
    public static KeyBinding KEY_SKILL3;
    public static KeyBinding KEY_SKILL4;
    public static KeyBinding KEY_SKILL5;
    public static KeyBinding KEY_SKILL6;
    public static KeyBinding KEY_SKILL7;
    public static KeyBinding KEY_SKILL8;
    public static KeyBinding KEY_SKILL9;
    public static KeyBinding KEY_SKILL10;
    public static KeyBinding KEY_WHEEL;
    public static KeyBinding KEY_WUHUN;
    /** v21：重新打开最近一次对话/菜单 UI（按 ESC 误关后可再开） */
    public static KeyBinding KEY_DIALOG;
    /** v37：显示/隐藏左上角任务指引 HUD */
    public static KeyBinding KEY_QUEST;
    /** v1.3.1：长按呼出魂骨技侧栏、滚轮选择部位、松开释放（默认 B，可改键） */
    public static KeyBinding KEY_SOULBONE;
    /** v1.3.3 第三批：在副本维度按 L 打开「离开副本」二次确认界面（默认 L，可改键） */
    public static KeyBinding KEY_LEAVE;
    /** v1.3.4：靠近悬浮魂环按 V 拾取（默认 V，可改键） */
    public static KeyBinding KEY_PICKUP;
    private static boolean leaveHeld = false;
    private static boolean pickupHeld = false;
    /** v1.3.4：魂环吸收进度（服务端同步；remain<=0 表示未在吸收） */
    private static int absorbRemainTicks = 0;
    private static int absorbTotalTicks = 1;
    private static int absorbTier = 0;
    private static int absorbYear = 0;
    private static boolean absorbGod = false;
    private static long lastRingHintCheckMs = 0L;
    private static boolean nearRingHint = false;
    private static boolean dialogHeld = false;
    private static boolean questHeld = false;
    private static boolean soulboneHeld = false;
    private static boolean soulboneOpen = false;
    private static long soulbonePressMs = 0L;
    private static int soulboneSelection = 0;
    private static double soulboneScrollAccum = 0.0;
    private static final int SOULBONE_SLOT_COUNT = SoulBoneData.PART_COUNT;
    /** v21：最近一次由服务端 DialogBridge 发来的整段对话内容，供 J 键重开 */
    public static java.util.List<Text> lastDialogLines = null;
    /** V1.3.5：最近一次对话快照（会话/页/已用选项），供 J 重开与商城返回原节点 */
    public static DialogScreen.Snapshot lastDialogSnapshot = null;
    /** V1.3.5：点击选项时暂存的快照；若随后收到 SHOP_OPEN 且间隔 <2.5s 则视为对话内开商城 */
    private static DialogScreen.Snapshot lastChoiceSnapshot = null;
    private static long lastDialogChoiceAtMs = 0L;
    private static DialogScreen.Snapshot shopReturnSnapshot = null;

    /** v1.3.4：通知服务端关闭对话状态（解除对话无敌）。 */
    public static void sendDialogClose() {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.getNetworkHandler() == null) {
                return;
            }
            PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
            ClientPlayNetworking.send(DouluoUiMod.DIALOG_CLOSE_CHANNEL, buf);
        } catch (Throwable ignored) {
        }
    }

    /** V1.3.5：发送对话选项（服务端按会话校验并执行对应命令）。 */
    public static void sendDialogChoice(int sessionId, int optionIndex) {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.getNetworkHandler() == null) {
                return;
            }
            PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
            buf.writeInt(sessionId);
            buf.writeInt(optionIndex);
            ClientPlayNetworking.send(DouluoUiMod.DIALOG_CHOICE_CHANNEL, buf);
        } catch (Throwable ignored) {
        }
    }

    /** V1.3.5：从商城返回原对话 / 按 J 重开上次对话：恢复服务端会话与无敌。 */
    public static void sendDialogReopen(int sessionId) {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.getNetworkHandler() == null || sessionId <= 0) {
                return;
            }
            PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
            buf.writeInt(sessionId);
            ClientPlayNetworking.send(DouluoUiMod.DIALOG_REOPEN_CHANNEL, buf);
        } catch (Throwable ignored) {
        }
    }

    /** V1.3.5：非对话来源的模态界面（商城）关闭，彻底结束会话与无敌。 */
    public static void sendDialogModalClose() {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.getNetworkHandler() == null) {
                return;
            }
            ClientPlayNetworking.send(DouluoUiMod.DIALOG_MODAL_CLOSE_CHANNEL,
                    new PacketByteBuf(io.netty.buffer.Unpooled.buffer()));
        } catch (Throwable ignored) {
        }
    }

    /** DialogScreen 点击选项时登记快照；商城打开时用于判断是否为“对话内开商城”。 */
    public static void onDialogChoiceActivated(DialogScreen.Snapshot snapshot) {
        lastDialogSnapshot = snapshot;
        lastChoiceSnapshot = snapshot;
        lastDialogChoiceAtMs = System.currentTimeMillis();
    }

    /** DialogScreen 被玩家正常关闭（ESC/选项前进到纯文本）时更新最近快照并发送关闭包。 */
    public static void onDialogScreenClosed(DialogScreen ds) {
        DialogScreen.Snapshot snap = ds.makeSnapshot();
        lastDialogSnapshot = snap;
        lastDialogLines = snap.lines;
        lastChoiceSnapshot = null;
        shopReturnSnapshot = null;
        sendDialogClose();
    }

    /** SHOP_OPEN 到达时调用：若刚刚点过对话选项，则把该快照记为关店后要返回的节点。 */
    public static void prepareShopOpenFromChoice() {
        long now = System.currentTimeMillis();
        if (lastChoiceSnapshot != null && now - lastDialogChoiceAtMs <= 2500L) {
            shopReturnSnapshot = lastChoiceSnapshot;
        } else {
            shopReturnSnapshot = null;
        }
        lastChoiceSnapshot = null;
    }

    /** ShopScreen 关闭时取回调快照；为 null 表示本次商城不是从对话节点打开的。 */
    public static DialogScreen.Snapshot consumeShopReturnSnapshot() {
        DialogScreen.Snapshot snap = shopReturnSnapshot;
        shopReturnSnapshot = null;
        return snap;
    }

    /** v1.3.4：请求服务端拾取悬浮魂环（entityId<0 表示就近拾取，V 键用；右键用命中的实体 id）。 */
    public static void sendRingPickup(int entityId) {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.getNetworkHandler() == null || mc.player == null) {
                return;
            }
            PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
            buf.writeVarInt(entityId);
            ClientPlayNetworking.send(DouluoUiMod.RING_PICKUP_CHANNEL, buf);
        } catch (Throwable ignored) {
        }
    }

    /** v1.3.4：准星右键拾取悬浮魂环（优先命中实体；否则在视线前方 6 格锥形范围内找最近的魂环命中体）。 */
    public static boolean tryPickupOnUse(Entity direct) {
        try {
            MinecraftClient mc = MinecraftClient.getInstance();
            if (mc == null || mc.player == null || mc.world == null) {
                return false;
            }
            if (direct instanceof net.minecraft.entity.decoration.InteractionEntity ie) {
                // v1.3.4 热修：海神三叉戟点击体等 NPC 交互实体不能被当成魂环拾取
                // v48：客户端实体没有服务端命令标签，改用同步过来的 NPC 命中盒 id 判断
                if (isNpcEntity(ie) || isSyncedNpcId(ie.getId())) {
                    return false;
                }
                sendRingPickup(ie.getId());
                return true;
            }
            if (direct != null && (direct instanceof net.minecraft.entity.LivingEntity || isNpcEntity(direct)
                    || isSyncedNpcId(direct.getId()))) {
                return false;
            }
            // 手持待吸收的魂环物品时不抢右键（交给 SoulRingAbsorbManager 开始盘膝吸收）
            net.minecraft.item.ItemStack main = mc.player.getMainHandStack();
            if (!main.isEmpty() && main.isOf(net.minecraft.item.Items.SNOWBALL)) {
                int cmd = CustomItems.cmdOf(main);
                if (cmd >= 2101 && cmd <= 2105) {
                    return false;
                }
            }
            Vec3d eye = mc.player.getEyePos();
            Vec3d look = mc.player.getRotationVec(1.0f).normalize();
            // v1.3.4 修订：视线正对 NPC 时优先让 NPC 交互接管，避免附近悬浮魂环把右键抢走
            if (findAimedNpc(direct) != null) {
                return false;
            }
            Box box = mc.player.getBoundingBox().expand(6.0, 4.0, 6.0);
            net.minecraft.entity.decoration.InteractionEntity best = null;
            double bestScore = Double.MAX_VALUE;
            for (net.minecraft.entity.decoration.InteractionEntity ie : mc.world.getEntitiesByClass(
                    net.minecraft.entity.decoration.InteractionEntity.class, box,
                    e -> e != null && !e.isRemoved() && !isNpcEntity(e))) {
                Vec3d to = ie.getPos().add(0.0, 0.2, 0.0).subtract(eye);
                double dist = to.length();
                if (dist > 6.0 || dist < 0.05) continue;
                double dot = look.dotProduct(to.normalize());
                if (dot < 0.35) continue; // 约 70° 锥形，必须大致看着魂环
                double score = (1.0 - dot) * 10.0 + dist;
                if (score < bestScore) {
                    bestScore = score;
                    best = ie;
                }
            }
            if (best != null) {
                sendRingPickup(best.getId());
                return true;
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

    /** v1.3.4：实体是否为可右键交互的 NPC 相关实体（含全部 dl_npc_* 势力村民与魂环/三叉戟交互体）。 */
    public static boolean isNpcEntity(Entity e) {
        if (e == null) {
            return false;
        }
        try {
            var tags = e.getCommandTags();
            return tags.contains("dl_story_npc") || tags.contains("dl_story_model") || tags.contains("dl_story_name")
                    || tags.contains("dl_npc") || tags.contains("dl_npc_shenghun_guide")
                    || tags.contains("dl_sg_trident_click")
                    || tags.contains("dl_story_clue");
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.3.4 修订：可作为交互根节点的实体——剧情 marker、线索物品、势力村民、海神三叉戟点击体。 */
    private static boolean isNpcRoot(Entity e) {
        if (e == null || e.isRemoved()) {
            return false;
        }
        try {
            var tags = e.getCommandTags();
            return tags.contains("dl_story_npc") || tags.contains("dl_story_clue")
                    || tags.contains("dl_npc") || tags.contains("dl_sg_trident_click");
        } catch (Throwable t) {
            return false;
        }
    }

    /** 从标签提取剧情 NPC 后缀（与 DouluoUiMod.storyClickSuffix 保持一致）。 */
    private static String storySuffixOf(Set<String> tags) {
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

    /** v48：服务端同步过来的 NPC 命中盒（客户端实体没有命令标签，不能自己按 tag 找）。 */
    public static final class NpcBox {
        public final int entityId;
        public final int kind;
        public final Box box;
        public final double maxReach;

        NpcBox(int entityId, int kind, Box box, double maxReach) {
            this.entityId = entityId;
            this.kind = kind;
            this.box = box;
            this.maxReach = maxReach;
        }
    }

    private static volatile List<NpcBox> NPC_BOXES = java.util.Collections.emptyList();

    private static boolean isSyncedNpcId(int entityId) {
        for (NpcBox nb : NPC_BOXES) {
            if (nb.entityId == entityId) {
                return true;
            }
        }
        return false;
    }

    /**
     * v48 修订：使用服务端每秒同步的 NPC 命中盒做准星判定。
     *
     * v47 的教训：Minecraft 的命令标签（Tags）只在服务端存在，客户端实体的 getCommandTags() 永远为空，
     * 所以 v47 客户端 findAimedNpc 永远选不到人，真正触发交互的只有服务端 UseItem/UseBlock 兜底；
     * 空手右键空气时客户端连包都不发，于是手感时灵时不灵。现在服务端算好盒子（server/collectNpcHits）
     * 同步给客户端，客户端像原版瞄准村民一样直接用准星选盒子，不需要读任何标签。
     */
    private static Entity findAimedNpc(Entity direct) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.player == null || mc.world == null) {
            return null;
        }
        List<NpcBox> boxes = NPC_BOXES;
        if (direct != null && !direct.isRemoved()) {
            // 原版准星已经直接选中某个同步候选（村民/交互实体）→ 立即采用，最接近原版手感
            for (NpcBox nb : boxes) {
                if (nb.entityId == direct.getId()) {
                    return direct;
                }
            }
        }
        if (boxes.isEmpty()) {
            return null;
        }
        Vec3d eye = mc.player.getEyePos();
        Vec3d look = mc.player.getRotationVec(1.0f).normalize();
        Entity best = null;
        double bestT = Double.MAX_VALUE;
        // 1) 精确命中：准星射线穿过碰撞盒，取最近
        for (NpcBox nb : boxes) {
            Entity e = mc.world.getEntityById(nb.entityId);
            if (e == null || e.isRemoved()) {
                continue;
            }
            double t = rayBoxDistance(eye, look, nb.box);
            if (t < 0.0 || t > nb.maxReach) {
                continue;
            }
            if (t < bestT) {
                bestT = t;
                best = e;
            }
        }
        if (best != null) {
            return best;
        }
        // 2) 宽松吸附：与服务器 serverAimAssistScore 相同阈值，差一点点没压到盒子边缘也算选中
        double bestScore = Double.MAX_VALUE;
        for (NpcBox nb : boxes) {
            Entity e = mc.world.getEntityById(nb.entityId);
            if (e == null || e.isRemoved()) {
                continue;
            }
            double sc = aimAssistScore(eye, look, nb);
            if (sc >= 0.0 && sc < bestScore) {
                bestScore = sc;
                best = e;
            }
        }
        return best;
    }

    private static double aimAssistScore(Vec3d eye, Vec3d look, NpcBox nb) {
        double slack;
        switch (nb.kind) {
            case 3: slack = 2.4; break;
            case 0: slack = 0.26; break;
            case 2: slack = 0.50; break;
            case 4: slack = 0.35; break;
            default: slack = 0.42; break;
        }
        Box b = nb.box;
        double cx = (b.minX + b.maxX) * 0.5;
        double cz = (b.minZ + b.maxZ) * 0.5;
        double ylo = b.minY + 0.2;
        double yhi = b.maxY - 0.2;
        if (yhi < ylo) yhi = ylo;
        double best = -1.0;
        for (int i = 0; i < 6; i++) {
            double yy = ylo + (yhi - ylo) * i / 5.0;
            Vec3d to = new Vec3d(cx - eye.x, yy - eye.y, cz - eye.z);
            double t = to.dotProduct(look);
            if (t <= 0.15 || t > nb.maxReach) continue;
            double perp = to.subtract(look.multiply(t)).length();
            if (perp <= slack) {
                double sc = perp + t * 0.02;
                if (best < 0 || sc < best) best = sc;
            }
        }
        return best;
    }

    /** 在名牌列表里找指定名牌标签，返回其顶部高度（名字文字底部 y + 0.65）。 */
    private static double labelTop(List<Entity> labels, String exactTag, double fallback) {
        double top = fallback;
        for (Entity l : labels) {
            try {
                if (l.getCommandTags().contains(exactTag)) {
                    top = Math.max(top, l.getY() + 0.65);
                }
            } catch (Throwable ignored) {
            }
        }
        return top;
    }

    /** 射线与 AABB 求交（slab 法）：返回进入盒子的距离 t（起点在盒内返回 0），不相交返回 -1。 */
    private static double rayBoxDistance(Vec3d o, Vec3d d, Box b) {
        double tmin = 0.0;
        double tmax = Double.MAX_VALUE;
        double[] os = {o.x, o.y, o.z};
        double[] ds = {d.x, d.y, d.z};
        double[] mn = {b.minX, b.minY, b.minZ};
        double[] mx = {b.maxX, b.maxY, b.maxZ};
        for (int i = 0; i < 3; i++) {
            if (Math.abs(ds[i]) < 1.0e-7) {
                if (os[i] < mn[i] || os[i] > mx[i]) {
                    return -1.0;
                }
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

    /** v46 旧实现（竖直交互列 + 垂距打分），保留仅用于对照，已不再被调用。 */
    private static Entity findAimedNpcLegacy(Entity direct) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.player == null || mc.world == null) {
            return null;
        }
        // 原版射线已经选中了实体：是 NPC 根节点就直接用它（如觉醒师/势力村民/三叉戟点击体）
        if (direct != null && !direct.isRemoved()) {
            try {
                var dt = direct.getCommandTags();
                if (dt.contains("dl_story_npc") || dt.contains("dl_story_clue")
                        || dt.contains("dl_npc") || dt.contains("dl_sg_trident_click")) {
                    return direct;
                }
            } catch (Throwable ignored) {
            }
        }
        Vec3d eye = mc.player.getEyePos();
        Vec3d look = mc.player.getRotationVec(1.0f).normalize();
        Box search = mc.player.getBoundingBox().expand(28.0, 30.0, 28.0);
        List<Entity> entities = mc.world.getOtherEntities(mc.player, search,
                e -> isNpcRoot(e) || isNpcEntity(e));
        if (entities.isEmpty()) {
            return null;
        }
        List<Entity> roots = new ArrayList<>();
        List<Entity> labels = new ArrayList<>();
        for (Entity e : entities) {
            try {
                if (isNpcRoot(e)) {
                    roots.add(e);
                } else if (e.getCommandTags().contains("dl_story_name")) {
                    labels.add(e);
                }
            } catch (Throwable ignored) {
            }
        }
        // 准星被非 NPC 实体（如巨型 Boss 岩浆怪、灵魂兽载体）挡住时，只允许巨型剧情 NPC 的模型躯体交互
        boolean blockedByOther = direct != null && !isNpcEntity(direct);
        Entity best = null;
        double bestScore = Double.MAX_VALUE;
        for (Entity e : roots) {
            Set<String> tags;
            try {
                tags = e.getCommandTags();
            } catch (Throwable t) {
                continue;
            }
            boolean clue = tags.contains("dl_story_clue");
            boolean storyMarker = tags.contains("dl_story_npc");
            boolean trident = tags.contains("dl_sg_trident_click");
            Vec3d base = e.getPos();
            double hd = Math.hypot(base.x - eye.x, base.z - eye.z);
            double yLo, yHi, maxHd, radius;
            boolean tall = false;
            if (clue) {
                yLo = base.y + 0.2;
                yHi = base.y + 1.2;
                maxHd = 5.0;
                radius = 0.85;
            } else if (storyMarker) {
                String suffix = storySuffixOf(tags);
                double nameTop = base.y + 2.3;
                if (suffix != null) {
                    for (Entity l : labels) {
                        try {
                            if (l.getCommandTags().contains("dl_story_name_" + suffix)) {
                                nameTop = Math.max(nameTop, l.getY() + 0.7);
                            }
                        } catch (Throwable ignored) {
                        }
                    }
                }
                tall = nameTop - base.y > 6.0;
                yLo = base.y + (tall ? 1.0 : 0.5);
                yHi = tall ? Math.min(nameTop, base.y + 20.0) : Math.max(base.y + 2.3, nameTop);
                maxHd = tall ? 25.0 : 7.0;
                radius = 1.05;
            } else if (trident) {
                yLo = base.y;
                yHi = base.y + 1.5;
                maxHd = 6.0;
                radius = 1.1;
            } else {
                // 势力村民（dl_npc*），包含 shenghun_guide 与其他旧城商人
                yLo = base.y + 0.35;
                yHi = base.y + 2.2;
                maxHd = 6.5;
                radius = 0.95;
            }
            if (blockedByOther && !tall) {
                continue;
            }
            if (hd > maxHd) {
                continue;
            }
            if (eye.y < base.y - 8.0 || eye.y > yHi + 10.0) {
                continue;
            }
            double minPerp = Double.MAX_VALUE;
            double hitT = Double.MAX_VALUE;
            int samples = tall ? 14 : 5;
            for (int i = 0; i < samples; i++) {
                double yy = yLo + (yHi - yLo) * i / (double) (samples - 1);
                Vec3d to = new Vec3d(base.x, yy, base.z).subtract(eye);
                double t = to.dotProduct(look);
                if (t <= 0.15) {
                    continue;
                }
                double perp = to.subtract(look.multiply(t)).length();
                if (perp < minPerp) {
                    minPerp = perp;
                    hitT = t;
                }
            }
            if (minPerp == Double.MAX_VALUE) {
                continue;
            }
            double allow = tall ? (1.5 + hitT * 0.09) : radius;
            boolean veryClose = !clue && hd <= 2.0 && eye.y >= base.y - 3.0 && eye.y <= yHi + 3.0;
            if (veryClose) {
                allow = Math.max(allow, 1.8);
            }
            if (minPerp > allow) {
                continue;
            }
            // 以“准星距离 NPC 竖列轴的垂直偏移”为主（谁被瞄得最准就是谁），沿视线距离只做同轴遮挡时的次序修正；
            // 旧权重 hitT 占绝对主导，站位更近但只是擦边的 NPC 会抢走正前方的目标（圣魂村 4 NPC + 3 线索实测错选 89 次）。
            // 线索物品额外 +0.5 让位给紧贴它的 NPC；离线复算 563 个可达瞄准场景正确率 98.4%（仅剩物理遮挡边界）。
            double score = hitT * 0.15 + minPerp + (clue ? 0.5 : 0.0);
            if (score < bestScore) {
                bestScore = score;
                best = e;
            }
        }
        return best;
    }

    /**
     * v1.3.4 修订：右键交互 NPC / 剧情模型 / 势力村民（无需聊天栏）。
     * 由 findAimedNpc 统一选出准星命中的 NPC 根节点，向服务端发 npc_interact 包，
     * 服务端按根节点标签与交互距离校验后触发对应 UI（剧情对话 / 商城 / 觉醒 / 线索）。
     */
    public static boolean tryInteractNpc(Entity direct) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.player == null || mc.world == null || mc.interactionManager == null
                || mc.currentScreen != null) {
            return false;
        }
        Entity hit;
        try {
            hit = findAimedNpc(direct);
        } catch (Throwable t) {
            return false;
        }
        if (hit == null) {
            return false;
        }
        try {
            PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
            buf.writeVarInt(hit.getId());
            ClientPlayNetworking.send(DouluoUiMod.NPC_INTERACT_CHANNEL, buf);
            mc.player.swingHand(Hand.MAIN_HAND);
            LOG.info("[douluo-client] npc_interact entity={} type={}", hit.getId(), hit.getType());
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    public static final String[] WUHUN_NAMES = {
            "未觉醒", "昊天锤", "蓝电霸王龙", "邪火凤凰", "白虎", "七杀剑", "六翼天使", "蓝银皇",
            "碧磷蛇皇", "幽冥灵猫", "奇茸通天菊", "死亡蛛皇", "鬼魅", "七宝琉璃塔", "九心海棠", "香肠", "柔骨兔"
    };

    public static final String[] REALM_NAMES = {
            "魂士", "魂师", "大魂师", "魂尊", "魂宗", "魂王", "魂帝", "魂圣", "魂斗罗", "封号斗罗", "神级"
    };

    /** v29：16 武魂 × 10 个魂技（1~4 为原有魂技，5~10 依次为原著后续魂技与原创补全）。 */
    public static final String[][] SKILL_NAMES = {
            {"泰坦之锤", "昊天护体", "乱披风锤法", "大须弥锤·炸环", "震地波", "昊天九绝", "器魂真身·昊天真身", "大须弥锤·碎星", "昊天九绝·破天", "神技·一锤定乾坤"},
            {"雷霆龙爪", "雷霆万钧", "龙之怒", "蓝电霸王龙真身", "雷霆龙首", "雷龙吐息", "雷翼风暴", "蓝电神雷劫", "雷龙灭世", "神技·九天雷罚"},
            {"凤凰火线", "凤凰啸天击", "浴火重生", "邪火凤凰真身", "凤凰流星雨", "凤凰穿云击", "凤翼天翔", "十首火凤凰", "凤凰领域", "神技·浴火涅槃·焚天"},
            {"白虎烈光波", "白虎护身障", "白虎金刚变", "白虎流星雨", "白虎魔神变", "白虎破灭杀", "白虎真身", "白虎领域", "白虎裂天啸", "神技·白虎镇天吼"},
            {"七杀剑斩", "剑气纵横", "七杀剑意", "七杀剑阵", "威震四方", "万剑归宗", "七杀真身", "移山填海", "神魔两斩", "神技·人剑合一·七杀领域"},
            {"圣光斩", "天使之翼", "圣光普照", "六翼天使真身", "神圣之剑", "天使咆哮", "天使虚像", "天使领域", "六翼审判", "神技·天使神装·圣裁"},
            {"蓝银缠绕", "蓝银囚笼", "蓝银霸王枪", "蓝银皇真身", "蓝银突刺阵", "蓝银邪魔镜之灭", "蓝银虎鲸魔之摄", "蓝银天青龙之魂", "蓝银青龙缠之韧", "神技·蓝银领域·森罗万象"},
            {"毒牙噬咬", "碧磷毒雾", "蛇皇威慑", "碧磷蛇皇真身", "蛇蟒天罡盾", "碧磷迷阵", "碧磷紫毒·蛇皇毒潮", "时光凝固", "碧磷神光", "神技·毒雾领域·万毒归墟"},
            {"幽冥突刺", "幽冥百爪", "幽冥裂空斩", "幽冥灵猫真身", "幽冥影分身", "幽冥影相连", "幽冥附体", "幽冥千影·鬼步", "幽冥九命绝杀", "神技·幽冥白虎·裂空"},
            {"奇茸飞针", "通天护体", "金蕊花阵", "奇茸通天菊真身", "寒英之聚", "金蕊泛流霞", "流光万丈", "菊花残满地伤", "两极静止领域", "神技·万华天裁"},
            {"蛛丝束缚", "死亡毒刺", "死亡领域", "死亡蛛皇真身", "死亡毒雾", "死亡猎杀", "嗜血蛛刺", "蛛皇分身", "不死之身", "神技·罗刹魔镰·修罗审判"},
            {"鬼影爪", "魅影迷踪", "怨灵冲击", "鬼魅真身", "巨变鬼手", "鬼门关", "黑影地潭手", "魑魅魍魉", "地狱魍魉", "神技·黑狱鬼甲·万鬼朝宗"},
            {"力量增幅", "速度增幅", "防御增幅", "七宝琉璃真身", "攻击增幅·五曰攻", "属性增幅·六曰增", "九宝真身", "九宝神光护体", "九宝无敌神光", "神技·七宝领域·七宝神辉"},
            {"海棠花雨", "九心回春", "海棠净化", "九心海棠真身", "海棠守护", "镜花水月", "落英缤纷·花雨葬", "九心轮回·涅槃花海", "九心领域·万花朝圣", "神技·九心海棠·长生渡"},
            {"恢复大香肠", "解毒大香肠", "亢奋大香肠", "极品香肠盛宴", "急速飞行蘑菇肠", "超越极限墨绿肠", "复制镜像肠", "坚挺金苍蝇", "多一半钻石肠", "神技·食神盛宴·水晶毛虫肠"},
            {"腰弓", "魅惑", "八段摔", "柔骨真身", "瞬移", "无敌金身", "柔骨锁", "虚无·爆杀八段摔", "九天之月", "神技·金丝魔网·月华天牢"}
    };

    public static final String[] WUHUN_DESC = {
            "尚未觉醒武魂", "天下第一强攻武魂，一锤破万法。", "上三宗蓝电霸王龙家族传承武魂，龙威伴雷霆而降。",
            "百鸟之王凤凰的邪火变异，焚尽万物亦可浴火重生。", "星罗皇室传承武魂，攻守兼备的百兽之王。",
            "剑斗罗尘心之武魂，七杀剑出，天下无双。", "武魂殿至尊传承武魂，神圣之光普照寰宇。",
            "蓝银草中的皇者，生生不息，缠绕囚困。", "毒斗罗独孤博的碧磷蛇皇，碧磷毒雾无孔不入。",
            "朱竹清的敏攻武魂，如幽冥鬼影般来去无踪。", "菊斗罗月关的仙品武魂，金蕊飞针，刚柔并济。",
            "教皇比比东的第一武魂，蛛网、毒刺与死亡领域。", "鬼斗罗鬼魅的武魂，来无形去无踪，防不胜防。",
            "七宝琉璃宗传承武魂，天下第一辅助系武魂。", "天下第一治愈系武魂，九心海棠，花开九心。",
            "食物系武魂，奥斯卡的恢复香肠、解毒香肠与亢奋香肠。", "小舞的柔骨兔武魂，柔若无骨，迅捷灵动。"
    };

    /** 武魂召唤方式在面板中的类型说明（v15：G 键一键召唤/变身，不再有武魂印记）。 */
    public static final String[] WEAPON_KIND = {
            "", "器武魂 · G 召唤手持武器", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂",
            "器武魂 · G 召唤手持武器", "兽武魂 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂",
            "兽武魂 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂", "兽武魂 · G 变身武魂",
            "辅助系 · G 变身武魂", "辅助系 · G 变身武魂", "辅助系 · G 变身武魂", "兽武魂 · G 变身武魂"
    };

    /** Mana cost for skill slot 1..10, mirrors dl_data.py SKILL_MANA_COST. */
    public static final int[] SKILL_COST = {0, 8, 12, 18, 30, 36, 44, 52, 62, 78, 100};
    /** Base cooldown (ticks) for skill slot 1..10, mirrors dl_data.py SKILL_CD. */
    public static final int[] SKILL_CD_TICKS = {0, 40, 80, 120, 200, 280, 340, 400, 480, 600, 800};

    private static boolean wheelHeld = false;
    private static boolean wheelOpen = false;
    private static long wheelPressMs = 0L;
    private static int wheelSelection = 1;
    private static double wheelScrollAccum = 0.0;
    /** v29：10 个魂技栏位全部开放（1~9 需对应魂环，第 10 槽为九环圆满解锁的神技）。 */
    private static final int WHEEL_SLOT_COUNT = 10;
    private static final int ACTIVE_SKILL_SLOTS = 10;
    private static final int[] SIDEBAR_ACCENTS = {
            0xFFE06C75, 0xFFFFA657, 0xFF56B6C2, 0xFFC678DD, 0xFFE5C07B, 0xFF61AFEF,
            0xFF98C379, 0xFF56B6C2, 0xFFB56AE0, 0xFFFFD866
    };
    private static long lastPanelCloseMs = 0L;
    private static int lastHotbarSlot = -1;
    private static boolean panelHeld = false;
    private static boolean wuhunHeld = false;
    private static final boolean[] skillHeld = new boolean[10];

    // v38 性能：HUD 计分板数值缓存（每 120ms 刷新一次，不再每帧读 11 个计分板项并拼接字符串）
    private static long statusCacheAt = 0L;
    private static int stPower, stRealm, stWuhun, stAwakened, stRings;
    private static int stMana, stManaMax, stXtg, stExp, stExpNeed, stCap;
    private static int stGold, stTool;
    // v50 性能：HUD 文案与文字宽度随数值一起每 120ms 重建一次，渲染帧内不再拼接字符串 / 逐帧测宽
    private static String stManaText = "", stLine1 = "", stLine2 = "", stGoldText = "", stToolText = null;
    private static int stW1, stW2, stGoldW, stToolW;

    /** 某个魂技槽位解锁所需的魂环数（10 槽为九环圆满神技，其余等于槽位号）。 */
    public static int requiredRings(int slot) {
        return slot >= 10 ? 9 : slot;
    }

    @Override
    public void onInitializeClient() {
        KEY_PANEL = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.panel", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_C, "key.categories.douluoui"));
        KEY_SKILL1 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill1", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_1, "key.categories.douluoui"));
        KEY_SKILL2 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill2", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_2, "key.categories.douluoui"));
        KEY_SKILL3 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill3", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_3, "key.categories.douluoui"));
        KEY_SKILL4 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill4", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_4, "key.categories.douluoui"));
        KEY_SKILL5 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill5", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_5, "key.categories.douluoui"));
        KEY_SKILL6 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill6", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_6, "key.categories.douluoui"));
        KEY_SKILL7 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill7", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_7, "key.categories.douluoui"));
        KEY_SKILL8 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill8", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_8, "key.categories.douluoui"));
        KEY_SKILL9 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill9", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_9, "key.categories.douluoui"));
        KEY_SKILL10 = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.skill10", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_0, "key.categories.douluoui"));
        KEY_WHEEL = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.wheel", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_R, "key.categories.douluoui"));
        KEY_WUHUN = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.wuhun", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_G, "key.categories.douluoui"));
        KEY_DIALOG = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.dialog", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_J, "key.categories.douluoui"));
        KEY_QUEST = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.quest", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_K, "key.categories.douluoui"));
        KEY_SOULBONE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.soulbone", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_B, "key.categories.douluoui"));
        KEY_LEAVE = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.leave", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_L, "key.categories.douluoui"));
        KEY_PICKUP = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.douluoui.pickup", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_V, "key.categories.douluoui"));

        ClientTickEvents.END_CLIENT_TICK.register(this::onEndTick);
        HudRenderCallback.EVENT.register(DouluoUiClient::renderOverlays);
        // v22：怪物/Boss 头顶血条 + 玩家伤害飘字
        MobOverlayRenderer.init();
        // v50：客户端帧耗时 / GC 看门狗（切维度记录 + 卡顿帧 [douluo-perf] 日志）
        PerfWatchdog.init();

        // 接收服务端同步的魂师数值（面板 / HUD / 魂技轮盘显示用）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.STATS_CHANNEL,
                (client, handler, buf, responseSender) -> ScoreUtil.applySync(buf));
        // v1.3.3：服务端已受理施法 -> 播放 ACT-03 动作（playerAnimator，缺失时静默跳过）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.CAST_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    int eid = buf.readVarInt();
                    int wid = buf.readVarInt();
                    int slot = buf.readVarInt();
                    client.execute(() -> SkillAnimPlayer.play(client, eid, wid, slot));
                });
        // v48：接收服务端每秒同步的附近 NPC 命中盒（客户端不能读实体命令标签，必须由服务端下发）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.NPC_BOXES_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    try {
                        int n = buf.readVarInt();
                        List<NpcBox> list = new ArrayList<>(Math.max(0, Math.min(n, 256)));
                        for (int i = 0; i < n; i++) {
                            int eid = buf.readVarInt();
                            int kind = buf.readVarInt();
                            double x0 = buf.readDouble();
                            double y0 = buf.readDouble();
                            double z0 = buf.readDouble();
                            double x1 = buf.readDouble();
                            double y1 = buf.readDouble();
                            double z1 = buf.readDouble();
                            double reach = buf.readDouble();
                            list.add(new NpcBox(eid, kind, new Box(x0, y0, z0, x1, y1, z1), reach));
                        }
                        boolean wasEmpty = NPC_BOXES.isEmpty();
                        NPC_BOXES = list;
                        if (wasEmpty && !list.isEmpty()) {
                            LOG.info("[douluo-client] 收到 NPC 命中盒 {} 个（右键交互已就绪）", list.size());
                        }
                    } catch (Throwable ignored) {
                    }
                });
        // v21：接收服务端打包的“原聊天栏交互”整段内容，弹出 DialogScreen UI 面板
        // V1.3.5：协议 v2（魔数 + sessionId + flags + revision + 行数 + JSON 行），并兼容旧版首 int 行数格式
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.DIALOG_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int sessionId;
                    final int flags;
                    final int n;
                    java.util.List<Text> lines = new java.util.ArrayList<>();
                    try {
                        int first = buf.readInt();
                        if (first == com.douluo.ui.DialogBridge.DIALOG_PROTOCOL_MAGIC) {
                            sessionId = buf.readInt();
                            flags = buf.readInt();
                            buf.readInt(); // revision（保留字段，供调试/日志）
                            n = buf.readInt();
                        } else {
                            sessionId = 0;
                            flags = 0;
                            n = first;
                        }
                        for (int i = 0; i < n && buf.isReadable(); i++) {
                            try {
                                lines.add(Text.Serializer.fromJson(buf.readString(262144)));
                            } catch (Throwable ignored) {
                            }
                        }
                    } catch (Throwable t) {
                        return;
                    }
                    if (lines.isEmpty()) {
                        return;
                    }
                    lastDialogLines = lines;
                    lastDialogSnapshot = new DialogScreen.Snapshot(sessionId, flags, 0, lines, java.util.Collections.emptySet());
                    lastChoiceSnapshot = null;
                    client.execute(() -> {
                        if (client.player != null && !lines.isEmpty()) {
                            if (client.currentScreen instanceof DialogScreen old) {
                                old.markSuperseded();
                            }
                            DialogScreen ds = new DialogScreen(lines, sessionId, flags);
                            // v27：数据包的「武魂觉醒」菜单 → 直接打开专属的卡片式觉醒界面
                            client.setScreen(ds.isAwakenMenu() ? new AwakenScreen() : ds);
                        }
                    });
                });
        // v1.3.4：右键武魂觉醒师 → 服务端直接打开觉醒界面（不再需要觉醒石 / 聊天栏菜单）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.OPEN_AWAKEN_CHANNEL,
                (client, handler, buf, responseSender) -> client.execute(() -> {
                    if (client.player != null) {
                        if (client.currentScreen instanceof DialogScreen old) {
                            old.markSuperseded();
                        }
                        client.setScreen(new AwakenScreen());
                    }
                }));
        // v1.3.4：服务端同步魂环吸收进度（盘膝入定剩余 tick / 总 tick / 档位 / 年份 / 是否神赐）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.RING_ABSORB_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int remain;
                    final int total;
                    final int tier;
                    final int year;
                    final boolean god;
                    try {
                        remain = buf.readInt();
                        total = buf.readInt();
                        tier = buf.readInt();
                        year = buf.readInt();
                        god = buf.readBoolean();
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> {
                        absorbRemainTicks = Math.max(0, remain);
                        absorbTotalTicks = Math.max(1, total);
                        absorbTier = tier;
                        absorbYear = year;
                        absorbGod = god;
                    });
                });
        // v26：接收服务端同步的“最近存活 Boss”（顶部固定 Boss 血条的实体 id + 名字）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.BOSS_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int bossId = buf.readInt();
                    final String bossName = buf.readString(96);
                    client.execute(() -> MobOverlayRenderer.setBoss(bossId, bossName));
                });
        // v32：接收服务端广播的全体玩家荣耀封号表（每 1 秒或变更时同步），用于头顶称号渲染 / 自身面板
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.HONOR_SYNC_CHANNEL,
                (client, handler, buf, responseSender) -> HonorTitleClient.applySync(buf));
        // v37：接收服务端同步的“当前唯一任务指引”（左上角小地图下方 HUD）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.QUEST_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final QuestGuideData guide;
                    try {
                        guide = QuestGuideData.read(buf);
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> QuestGuideHud.set(guide));
                });
        // v1.3.0：接收魂导器存储快照（档位 / 容量 / 物品列表）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.TOOL_SYNC_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int tier;
                    final int cap;
                    final net.minecraft.item.ItemStack[] slots;
                    try {
                        tier = buf.readInt();
                        if (tier > 0) {
                            cap = buf.readInt();
                            net.minecraft.nbt.NbtCompound root = buf.readNbt();
                            slots = new net.minecraft.item.ItemStack[Math.max(0, cap)];
                            for (int i = 0; i < slots.length; i++) slots[i] = net.minecraft.item.ItemStack.EMPTY;
                            if (root != null && root.contains("Items", 9)) {
                                net.minecraft.nbt.NbtList list = root.getList("Items", 10);
                                for (int i = 0; i < Math.min(slots.length, list.size()); i++) {
                                    try {
                                        net.minecraft.nbt.NbtCompound sc = list.getCompound(i);
                                        if (sc.contains("id")) {
                                            net.minecraft.item.ItemStack st = net.minecraft.item.ItemStack.fromNbt(sc);
                                            slots[i] = st == null ? net.minecraft.item.ItemStack.EMPTY : st;
                                        }
                                    } catch (Throwable ignored) {
                                    }
                                }
                            }
                        } else {
                            cap = 0;
                            slots = new net.minecraft.item.ItemStack[0];
                        }
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> {
                        SoulToolClientData.apply(tier, cap, slots);
                        if (tier <= 0) {
                            if (client.currentScreen instanceof SoulToolScreen) client.setScreen(null);
                        } else if (SoulToolClientData.wantOpen) {
                            SoulToolClientData.wantOpen = false;
                            client.setScreen(new SoulToolScreen());
                        } else if (client.currentScreen instanceof SoulToolScreen sts) {
                            sts.refreshFromData();
                        }
                    });
                });
        // v1.3.0：服务端通知打开商城界面（对话按钮 /douluo_shop mats|tools）
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.SHOP_OPEN_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final String shopId;
                    try {
                        shopId = buf.readString(32);
                    } catch (Throwable t) {
                        return;
                    }
                    client.execute(() -> {
                        if (client.currentScreen instanceof DialogScreen old) {
                            old.markSuperseded();
                        }
                        prepareShopOpenFromChoice();
                        client.setScreen(new ShopScreen(shopId));
                    });
                });
        // v1.3.0：旧版 16 位原版村民商人（交易以金魂币物品结算）→ 自动改为打开新商城的「旧城商队兑换」页，
        // 商品与价格沿用旧交易（使用金币栏余额扣款），避免金币栏改革后原版交易界面无法付款。
        ScreenEvents.AFTER_INIT.register((client, screen, scaledWidth, scaledHeight) -> {
            if (screen instanceof net.minecraft.client.gui.screen.ingame.MerchantScreen) {
                client.execute(() -> {
                    if (client.currentScreen == screen) {
                        // 先按原版流程关闭村民交易容器（发送关闭包并还原玩家容器），再切到商城界面
                        screen.close();
                        client.setScreen(new ShopScreen(ShopData.SHOP_LEGACY));
                    }
                });
            }
            // v1.3.3 第三批：ESC 暂停菜单左上角增加可点击的「离开副本」按钮（仅副本维度）
            // 注意：Screen#addDrawableChild 为 protected，GameMenuScreen 不是本类子类，需通过反射调用
            if (screen instanceof GameMenuScreen gms && isInDungeonDimension(client)) {
                try {
                    ButtonWidget leaveBtn = ButtonWidget.builder(Text.literal("离开副本 [L]"),
                            b -> client.setScreen(new LeaveDungeonScreen()))
                            .dimensions(8, 8, 96, 20).build();
                    java.lang.reflect.Method addChild = net.minecraft.client.gui.screen.Screen.class
                            .getDeclaredMethod("addDrawableChild", net.minecraft.client.gui.Element.class);
                    addChild.setAccessible(true);
                    addChild.invoke(gms, leaveBtn);
                } catch (Throwable ignored) {
                }
            }
        });
        // v27：进服握手 —— 主动告诉服务端“本客户端装有 UI 模组”，
        // 服务端记录 UUID 后，对话框（DialogScreen / AwakenScreen）、觉醒抽奖、Boss 血条等下发不再依赖 canSend
        ClientPlayConnectionEvents.JOIN.register((handler, sender, client) -> {
            NPC_BOXES = java.util.Collections.emptyList();
            try {
                client.execute(() -> {
                    try {
                        net.minecraft.network.PacketByteBuf buf =
                                new net.minecraft.network.PacketByteBuf(io.netty.buffer.Unpooled.buffer());
                        buf.writeString("douluo-ui/1.10.0", 64);
                        ClientPlayNetworking.send(DouluoUiMod.UI_HELLO_CHANNEL, buf);
                    } catch (Throwable ignored) {
                    }
                });
            } catch (Throwable ignored) {
            }
        });
        ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            ScoreUtil.clearSync();
            NPC_BOXES = java.util.Collections.emptyList();
            statusCacheAt = 0L;
            lastDialogLines = null;
            lastDialogSnapshot = null;
            lastChoiceSnapshot = null;
            shopReturnSnapshot = null;
            MobOverlayRenderer.clearBoss();
            BossBgmManager.stop(client);
            HonorTitleClient.clear();
            QuestGuideHud.clear();
            SoulToolClientData.clear();
        });
    }

    /** 直接读取 GLFW 按键状态，避免自定义按键绑定在部分环境下 wasPressed 不触发。 */
    private static boolean isBindingDown(MinecraftClient client, KeyBinding binding) {
        if (client == null || client.getWindow() == null || binding == null) {
            return false;
        }
        InputUtil.Key key = InputUtil.fromTranslationKey(binding.getBoundKeyTranslationKey());
        long handle = client.getWindow().getHandle();
        if (key.getCategory() == InputUtil.Type.KEYSYM) {
            return InputUtil.isKeyPressed(handle, key.getCode());
        }
        if (key.getCategory() == InputUtil.Type.MOUSE) {
            return GLFW.glfwGetMouseButton(handle, key.getCode()) == GLFW.GLFW_PRESS;
        }
        return false;
    }

    private void onEndTick(MinecraftClient client) {
        if (client == null || client.getWindow() == null) {
            resetWheel();
            resetSoulBoneWheel();
            panelHeld = false;
            wuhunHeld = false;
            dialogHeld = false;
            questHeld = false;
            soulboneHeld = false;
            leaveHeld = false;
            java.util.Arrays.fill(skillHeld, false);
            return;
        }

        // 每 tick 直接轮询物理按键（C / 1-9 与 0 / R），不依赖 KeyBinding.wasPressed()。
        BossBgmManager.tick(client);
        boolean panelDown = isBindingDown(client, KEY_PANEL);
        boolean[] skillDown = {
                isBindingDown(client, KEY_SKILL1),
                isBindingDown(client, KEY_SKILL2),
                isBindingDown(client, KEY_SKILL3),
                isBindingDown(client, KEY_SKILL4),
                isBindingDown(client, KEY_SKILL5),
                isBindingDown(client, KEY_SKILL6),
                isBindingDown(client, KEY_SKILL7),
                isBindingDown(client, KEY_SKILL8),
                isBindingDown(client, KEY_SKILL9),
                isBindingDown(client, KEY_SKILL10)
        };
        boolean wheelDown = isBindingDown(client, KEY_WHEEL);
        boolean wuhunDown = isBindingDown(client, KEY_WUHUN);
        boolean dialogDown = isBindingDown(client, KEY_DIALOG);
        boolean questDown = isBindingDown(client, KEY_QUEST);
        boolean soulboneDown = isBindingDown(client, KEY_SOULBONE);
        boolean leaveDown = isBindingDown(client, KEY_LEAVE);
        boolean pickupDown = isBindingDown(client, KEY_PICKUP);

        if (client.player == null || client.world == null) {
            resetWheel();
            resetSoulBoneWheel();
            wheelHeld = wheelDown;
            panelHeld = panelDown;
            wuhunHeld = wuhunDown;
            dialogHeld = dialogDown;
            questHeld = questDown;
            soulboneHeld = soulboneDown;
            leaveHeld = leaveDown;
            pickupHeld = pickupDown;
            absorbRemainTicks = 0;
            System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
            lastHotbarSlot = -1;
            return;
        }

        boolean screenOpen = client.currentScreen != null;
        if (screenOpen) {
            resetWheel();
            resetSoulBoneWheel();
            wheelHeld = wheelDown;
            panelHeld = panelDown;
            wuhunHeld = wuhunDown;
            dialogHeld = dialogDown;
            questHeld = questDown;
            soulboneHeld = soulboneDown;
            leaveHeld = leaveDown;
            pickupHeld = pickupDown;
            System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
            lastHotbarSlot = client.player.getInventory().selectedSlot;
            return;
        }

        // v1.3.4：按 V 拾取附近悬浮魂环（服务端校验距离/归属/上限）
        if (pickupDown && !pickupHeld) {
            sendRingPickup(-1);
        }
        pickupHeld = pickupDown;

        // v1.3.3 第三批：副本维度按 L 打开「离开副本」二次确认界面
        if (leaveDown && !leaveHeld && isInDungeonDimension(client)) {
            client.setScreen(new LeaveDungeonScreen());
        }
        leaveHeld = leaveDown;

        // v21 J 键：重新打开最近一次对话/菜单 UI（ESC 关掉后 30 秒内可重开并恢复无敌）
        if (dialogDown && !dialogHeld && lastDialogSnapshot != null && !lastDialogSnapshot.lines.isEmpty()
                && System.currentTimeMillis() - lastDialogSnapshot.createdAtMs <= 30000L) {
            DialogScreen ds = new DialogScreen(lastDialogSnapshot);
            client.setScreen(ds);
            sendDialogReopen(lastDialogSnapshot.sessionId);
        }
        dialogHeld = dialogDown;

        // v37 K 键：显示/隐藏左上角任务指引 HUD
        if (questDown && !questHeld) {
            QuestGuideHud.toggle(client);
        }
        questHeld = questDown;

        long now = System.currentTimeMillis();
        if (panelDown && !panelHeld && now - lastPanelCloseMs > 200L) {
            client.setScreen(new CultivatorScreen());
        }
        panelHeld = panelDown;

        // v15 G 键：一键召唤/收回武魂并自动开启魂环（非器武魂变为武魂本体，器武魂化为手持武器）
        if (wuhunDown && !wuhunHeld) {
            sendTrigger(31);
        }
        wuhunHeld = wuhunDown;

        boolean[] prevSkillHeld = skillHeld.clone();
        int curSlot = client.player.getInventory().selectedSlot;

        // v1.3.1 魂骨技侧栏：长按 B（≥60ms）呼出 6 部位侧栏，滚轮上下循环选择（或 1~6 直选），
        // 松开 B 释放选中部位的魂骨技；平时完全隐藏，不再单击直接释放造成重复触发。
        if (soulboneDown && !soulboneHeld) {
            soulboneHeld = true;
            soulboneOpen = false;
            soulboneSelection = defaultSoulBoneSelection(client);
            soulboneScrollAccum = 0.0;
            soulbonePressMs = now;
            if (wheelOpen || wheelHeld) {
                cancelWheel();
            }
        }
        if (soulboneHeld && soulboneDown) {
            if (!soulboneOpen && now - soulbonePressMs >= 60L) {
                soulboneOpen = true;
                soulboneScrollAccum = 0.0;
                if (wheelOpen || wheelHeld) {
                    cancelWheel();
                }
            }
            if (soulboneOpen) {
                for (int i = 0; i < SOULBONE_SLOT_COUNT; i++) {
                    if (skillDown[i] && !prevSkillHeld[i]) {
                        soulboneSelection = i;
                    }
                }
            }
        }
        if (soulboneHeld && !soulboneDown) {
            if (soulboneOpen) {
                int part = Math.max(0, Math.min(SOULBONE_SLOT_COUNT - 1, soulboneSelection));
                PacketByteBuf buf = new PacketByteBuf(io.netty.buffer.Unpooled.buffer());
                buf.writeInt(part);
                ClientPlayNetworking.send(DouluoUiMod.SOULBONE_CAST_CHANNEL, buf);
            }
            resetSoulBoneWheel();
        }

        // v14 魂技侧边栏：长按 R 60ms 在屏幕左侧呼出紧凑竖向 10 栏侧栏；
        // 保持按住 R 时用鼠标滚轮上下滚动选择，松开 R 释放选中的魂技；平时完全隐藏。
        if (wheelDown && !wheelHeld) {
            wheelHeld = true;
            wheelOpen = false;
            wheelSelection = 1;
            wheelScrollAccum = 0.0;
            wheelPressMs = now;
            if (soulboneOpen || soulboneHeld) {
                cancelSoulBoneWheel();
            }
        }
        if (wheelHeld && wheelDown) {
            if (!wheelOpen && now - wheelPressMs >= 60L) {
                wheelOpen = true;
                wheelScrollAccum = 0.0;
                if (soulboneOpen || soulboneHeld) {
                    cancelSoulBoneWheel();
                }
            }
            if (wheelOpen) {
                // 数字键 1~9 与 0 可直接指定对应栏位（边沿触发），滚轮为上下循环选择
                for (int i = 0; i < ACTIVE_SKILL_SLOTS; i++) {
                    if (skillDown[i] && !prevSkillHeld[i]) {
                        wheelSelection = i + 1;
                    }
                }
            }
        }
        if (wheelHeld && !wheelDown) {
            if (wheelOpen) {
                if (wheelSelection >= 1 && wheelSelection <= ACTIVE_SKILL_SLOTS) {
                    int need = requiredRings(wheelSelection);
                    if (ScoreUtil.get(client, "dl_rings") >= need) {
                        castSkill(wheelSelection);
                    } else if (wheelSelection == 10) {
                        client.player.sendMessage(Text.literal("§c需九环圆满后才可解锁第10魂技·神技"), true);
                    } else {
                        client.player.sendMessage(Text.literal("§c尚未吸收第" + need + "魂环，无法释放该魂技"), true);
                    }
                }
            }
            resetWheel();
        }

        // 数字键 1-9 与 0 释放第 1~10 魂技（魂技/魂骨侧栏打开时仅用于直选，不释放魂技、不切快捷栏）
        boolean skillKeyEdge = false;
        for (int i = 0; i < ACTIVE_SKILL_SLOTS; i++) {
            if (skillDown[i] && !prevSkillHeld[i]) {
                if (!wheelOpen && !soulboneOpen) {
                    castSkill(i + 1);
                }
                skillKeyEdge = true;
            }
        }
        System.arraycopy(skillDown, 0, skillHeld, 0, ACTIVE_SKILL_SLOTS);
        if ((skillKeyEdge || wheelOpen || soulboneOpen)
                && lastHotbarSlot >= 0 && curSlot != lastHotbarSlot && curSlot >= 0 && curSlot <= 8) {
            client.player.getInventory().selectedSlot = lastHotbarSlot;
        }
        lastHotbarSlot = client.player.getInventory().selectedSlot;
    }

    private static int defaultSoulBoneSelection(MinecraftClient client) {
        int bestPart = 0;
        int bestQ = 0;
        for (int part = 0; part < SOULBONE_SLOT_COUNT; part++) {
            int q = ScoreUtil.get(client, "dl_sb_q" + part);
            if (q > bestQ) {
                bestQ = q;
                bestPart = part;
            }
        }
        return bestPart;
    }

    /** 由 MouseScrollMixin 在侧栏打开时调用：滚轮上滚选中上一栏、下滚选中下一栏，循环切换。 */
    public static void onMouseScroll(double vertical) {
        if (vertical == 0.0) {
            return;
        }
        double delta = Math.max(-3.0, Math.min(3.0, vertical));
        if (wheelOpen) {
            wheelScrollAccum += delta;
            while (wheelScrollAccum >= 1.0) {
                wheelSelection = wheelSelection <= 1 ? WHEEL_SLOT_COUNT : wheelSelection - 1;
                wheelScrollAccum -= 1.0;
            }
            while (wheelScrollAccum <= -1.0) {
                wheelSelection = wheelSelection >= WHEEL_SLOT_COUNT ? 1 : wheelSelection + 1;
                wheelScrollAccum += 1.0;
            }
            return;
        }
        if (soulboneOpen) {
            soulboneScrollAccum += delta;
            while (soulboneScrollAccum >= 1.0) {
                soulboneSelection = soulboneSelection <= 0 ? SOULBONE_SLOT_COUNT - 1 : soulboneSelection - 1;
                soulboneScrollAccum -= 1.0;
            }
            while (soulboneScrollAccum <= -1.0) {
                soulboneSelection = soulboneSelection >= SOULBONE_SLOT_COUNT - 1 ? 0 : soulboneSelection + 1;
                soulboneScrollAccum += 1.0;
            }
        }
    }

    private static void resetWheel() {
        wheelHeld = false;
        wheelOpen = false;
        wheelSelection = 1;
        wheelScrollAccum = 0.0;
    }

    /** 关闭 R 侧栏但保留按键按住状态，避免两轮盘互切时松键误解发。 */
    private static void cancelWheel() {
        wheelOpen = false;
        wheelSelection = 1;
        wheelScrollAccum = 0.0;
    }

    private static void resetSoulBoneWheel() {
        soulboneHeld = false;
        soulboneOpen = false;
        soulboneSelection = 0;
        soulboneScrollAccum = 0.0;
    }

    /** 关闭魂骨侧栏但保留 B 按住状态，松键时不释放。 */
    private static void cancelSoulBoneWheel() {
        soulboneOpen = false;
        soulboneScrollAccum = 0.0;
    }

    public static boolean isWheelOpen() {
        return wheelOpen;
    }

    /** v1.3.1 魂骨技侧栏是否打开（供 MouseScrollMixin 捕获滚轮）。 */
    public static boolean isSoulBoneWheelOpen() {
        return soulboneOpen;
    }

    public static void markPanelClosed() {
        lastPanelCloseMs = System.currentTimeMillis();
    }

    public static boolean isPanelKey(int keyCode) {
        if (KEY_PANEL == null) {
            return false;
        }
        return InputUtil.fromTranslationKey(KEY_PANEL.getBoundKeyTranslationKey()).getCode() == keyCode;
    }

    /** Maps a raw GLFW key code to the configured skill slot (1..10), or 0 if not a skill key. */
    public static int skillSlotForKey(int keyCode) {
        KeyBinding[] keys = {KEY_SKILL1, KEY_SKILL2, KEY_SKILL3, KEY_SKILL4, KEY_SKILL5,
                KEY_SKILL6, KEY_SKILL7, KEY_SKILL8, KEY_SKILL9, KEY_SKILL10};
        for (int i = 0; i < keys.length; i++) {
            if (keys[i] != null
                    && InputUtil.fromTranslationKey(keys[i].getBoundKeyTranslationKey()).getCode() == keyCode) {
                return i + 1;
            }
        }
        return 0;
    }

    /** Sends a /trigger command to the datapack without opening chat. */
    public static void sendTrigger(int value) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.player.networkHandler == null) {
            return;
        }
        client.player.networkHandler.sendChatCommand("trigger dl_trigger set " + value);
    }

    public static void castSkill(int slot) {
        if (slot < 1 || slot > ACTIVE_SKILL_SLOTS) {
            return;
        }
        // v29：1~4 槽仍为 41~44；5~10 槽对应数据包 dl_trigger 45~50
        sendTrigger(40 + slot);
    }

    // ====================================================================== 副本维度判定 / 退出按钮

    /** 当前所在维度是否为需要显示「离开副本」按钮的副本维度。 */
    public static boolean isInDungeonDimension(MinecraftClient client) {
        if (client == null || client.world == null) {
            return false;
        }
        String id = client.world.getRegistryKey().getValue().toString();
        return "douluo:boss_arena".equals(id) || "douluo:seagod_realm".equals(id)
                || "douluo:tangmen_realm".equals(id) || "douluo:slaughter_city".equals(id)
                || "douluo:scarlet_altar".equals(id);
    }

    public static String dungeonDisplayName(MinecraftClient client) {
        if (client == null || client.world == null) {
            return "副本";
        }
        String id = client.world.getRegistryKey().getValue().toString();
        switch (id) {
            case "douluo:boss_arena":
                return "Boss 战场";
            case "douluo:seagod_realm":
                return "海神领域";
            case "douluo:tangmen_realm":
                return "唐门秘境";
            case "douluo:slaughter_city":
                return "杀戮之都";
            case "douluo:scarlet_altar":
                return "腥红祭坛";
            default:
                return "副本";
        }
    }

    public static String dungeonExitHint(MinecraftClient client) {
        if (client == null || client.world == null) {
            return "";
        }
        String id = client.world.getRegistryKey().getValue().toString();
        switch (id) {
            case "douluo:boss_arena":
                return "Boss 战场中途退出将视为放弃本次挑战（不发放奖励）。";
            case "douluo:seagod_realm":
                return "海神九考进度会保留，可随时回海神岛再次进入。";
            case "douluo:tangmen_realm":
                return "将返回天斗城工坊街，唐门秘境进度保留。";
            case "douluo:slaughter_city":
                return "将返回入口小镇，百胜进度与奖励保留。";
            case "douluo:scarlet_altar":
                return "终章进度会保留，可随时回黑市找密探·影七再次进入。";
            default:
                return "";
        }
    }

    // ====================================================================== HUD / overlays

    private static void renderOverlays(DrawContext context, float tickDelta) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.player == null || client.world == null) {
            return;
        }
        if (client.options == null || client.options.hudHidden) {
            return;
        }
        if (client.currentScreen != null) {
            return;
        }
        int sw = context.getScaledWindowWidth();
        int sh = context.getScaledWindowHeight();
        drawStatusHud(context, client, sw, sh);
        drawAbsorbHud(context, client, sw, sh);
        if (isInDungeonDimension(client)) {
            drawDungeonExitButton(context, client, sw, sh);
        }
        // v37：左上角小地图下方的任务指引（目标 / 地点 / 坐标距离方向）
        // 长按 R 魂技侧栏 / 长按 B 魂骨技侧栏位于同一区域时临时让位，避免任务指引遮挡列表
        if (!wheelOpen && !soulboneOpen) {
            QuestGuideHud.render(context, client, sw, sh);
        }
        if (wheelOpen) {
            drawSkillSidebar(context, client, sw, sh);
        }
        if (soulboneOpen) {
            drawSoulBoneSidebar(context, client, sw, sh);
        }
    }

    /** v1.3.3 第三批：副本维度屏幕右侧常驻「离开副本」按钮（按 L 或 ESC 菜单中点击打开确认界面）。 */
    private static void drawDungeonExitButton(DrawContext context, MinecraftClient client, int sw, int sh) {
        int bw = 76;
        int bh = 27;
        int bx = sw - bw - 6;
        int by = Math.max(34, Math.min(sh - 90, sh / 2 - bh / 2));
        context.fill(bx, by, bx + bw, by + bh, 0xCC0B1220);
        context.drawBorder(bx, by, bw, bh, 0xFFFFD86B);
        context.fill(bx + 1, by + 1, bx + 3, by + bh - 1, 0xFFFFD86B);
        int tw = client.textRenderer.getWidth("离开副本");
        context.drawTextWithShadow(client.textRenderer, "离开副本", bx + (bw - tw) / 2 + 1, by + 5, 0xFFFFE6A3);
        drawScaledText(context, client, "[L] 确认", bx + bw / 2 - 15, by + 15, 0.68f, 0xFFBFE2FF);
    }

    private static void drawStatusHud(DrawContext context, MinecraftClient client, int sw, int sh) {
        long nowMs = System.currentTimeMillis();
        if (statusCacheAt == 0L || nowMs - statusCacheAt >= 120L) {
            stPower = ScoreUtil.get(client, "dl_power");
            stRealm = ScoreUtil.get(client, "dl_realm");
            stWuhun = ScoreUtil.get(client, "dl_wuhun");
            stAwakened = ScoreUtil.get(client, "dl_awakened");
            stRings = ScoreUtil.get(client, "dl_rings");
            stMana = ScoreUtil.get(client, "dl_mana");
            stManaMax = ScoreUtil.get(client, "dl_mana_max");
            stXtg = ScoreUtil.get(client, "dl_xtg");
            stExp = ScoreUtil.get(client, "dl_exp");
            stExpNeed = ScoreUtil.get(client, "dl_exp_need");
            stCap = ScoreUtil.get(client, "dl_cap");
            stGold = ScoreUtil.get(client, "dl_gold");
            stTool = ScoreUtil.get(client, "dl_tool");
            // v50：文案 + 宽度一起缓存（每 120ms 一次），渲染帧内零字符串拼接 / 零逐帧测宽
            int cap0 = stCap <= 0 ? 10 : stCap;
            String realmName0 = (stRealm >= 0 && stRealm < REALM_NAMES.length) ? REALM_NAMES[stRealm] : "魂士";
            String wuhunName0 = (stAwakened == 1 && stWuhun >= 1 && stWuhun < WUHUN_NAMES.length)
                    ? WUHUN_NAMES[stWuhun] : "未觉醒";
            stManaText = "魂力 " + stMana + " / " + Math.max(0, stManaMax);
            if (stAwakened == 1) {
                stLine1 = "Lv." + stPower + "/" + cap0 + " " + realmName0 + " · "
                        + Math.min(9, Math.max(0, stRings)) + "环";
                stLine2 = "武魂 " + wuhunName0 + " · 修为 " + stExp + "/" + Math.max(1, stExpNeed)
                        + (stXtg == 1 ? " · 玄天功" : "");
            } else {
                stLine1 = "尚未觉醒武魂";
                stLine2 = "右键觉醒师";
            }
            stGoldText = "金魂币 " + stGold;
            if (stTool >= 1 && stTool <= com.douluo.ui.SoulToolData.TIERS) {
                stToolText = "魂导器 " + com.douluo.ui.SoulToolData.nameOfTier(stTool)
                        + " +" + com.douluo.ui.SoulToolData.capacityOfTier(stTool) + "格";
            } else {
                stToolText = null;
            }
            stW1 = client.textRenderer.getWidth(stLine1);
            stW2 = client.textRenderer.getWidth(stLine2);
            stGoldW = client.textRenderer.getWidth(stGoldText);
            stToolW = stToolText == null ? 0 : client.textRenderer.getWidth(stToolText);
            statusCacheAt = nowMs;
        }
        int mana = stMana, manaMax = stManaMax;

        // ---- Mana (魂力) bar above the hearts ----
        int barW = 100;
        int barH = 5;
        int barX = sw / 2 - barW / 2;
        int barY = sh - 53;
        int denom = Math.max(1, manaMax);
        float ratio = Math.max(0.0f, Math.min(1.0f, mana / (float) denom));
        context.fill(barX - 1, barY - 1, barX + barW + 1, barY + barH + 1, 0xCC0B1220);
        context.drawBorder(barX - 1, barY - 1, barW + 2, barH + 2, 0xFF9CC4EE);
        int fillW = (int) Math.floor(barW * ratio);
        int fillColor = ratio > 0.3f ? 0xFF39A7FF : 0xFFFF8A3D;
        if (fillW > 0) {
            context.fill(barX, barY, barX + fillW, barY + barH, fillColor);
        }
        context.drawCenteredTextWithShadow(client.textRenderer, stManaText, sw / 2, barY - 11, 0xFFD6ECFF);

        // ---- Bottom-left: compact soul master level / realm and martial soul name ----
        int logicalW = Math.max(stW1, stW2) + 10;
        int logicalH = 25;
        float scale = 0.7f;
        int boxScreenW = Math.round(logicalW * scale);
        int boxScreenH = Math.round(logicalH * scale);
        int drawX = 4;
        int drawY = sh - boxScreenH - 3;
        // 若左下角空间不足，抬高到快捷栏上方，避免遮挡物品栏
        int hotbarLeft = sw / 2 - 91;
        if (drawX + boxScreenW > hotbarLeft) {
            drawY = Math.max(4, sh - 58);
        }
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(drawX, drawY, 0.0f);
        matrices.scale(scale, scale, 1.0f);
        context.fill(0, 0, logicalW, logicalH, 0x990B1220);
        context.drawBorder(0, 0, logicalW, logicalH, 0x805EA8E0);
        context.drawTextWithShadow(client.textRenderer, stLine1, 4, 2, 0xFFFFD86B);
        context.drawTextWithShadow(client.textRenderer, stLine2, 4, 13, 0xFFEAF6FF);
        matrices.pop();

        // ---- Top-right: 金币栏（金魂币不占背包格子） + 已安装魂导器 ----
        int gw = stGoldW;
        int gx = sw - gw - 16;
        int gy = 6;
        context.fill(gx - 8, gy - 3, gx + gw + 8, gy + 11, 0x990B1220);
        context.drawBorder(gx - 8, gy - 3, gw + 16, 14, 0xFFD9B45A);
        context.drawTextWithShadow(client.textRenderer, stGoldText, gx, gy, 0xFFFFD86B);
        if (stToolText != null) {
            int tw = stToolW;
            int tx = sw - tw - 12;
            context.fill(tx - 6, gy + 14, tx + tw + 6, gy + 26, 0x880B1220);
            context.drawTextWithShadow(client.textRenderer, stToolText, tx, gy + 16, 0xFF9FD4E8);
        }
    }

    /** v1.3.4：魂环盘膝吸收进度 HUD + 附近可拾取魂环提示（独立于魂技侧栏，不与其重叠）。 */
    private static void drawAbsorbHud(DrawContext context, MinecraftClient client, int sw, int sh) {
        if (absorbRemainTicks > 0) {
            int remain = Math.max(0, absorbRemainTicks);
            int total = Math.max(1, absorbTotalTicks);
            float prog = Math.max(0.0f, Math.min(1.0f, 1.0f - remain / (float) total));
            int pw = 176;
            int ph = 36;
            int px = (sw - pw) / 2;
            int py = Math.max(44, sh / 2 - 96);
            context.fill(px - 2, py - 2, px + pw + 2, py + ph + 2, 0xCC060B12);
            context.drawBorder(px - 2, py - 2, pw + 4, ph + 4, absorbGod ? 0xFFFFD86B : 0xFF6EC8FF);
            String tierName = absorbGod ? "神赐魂环" : (absorbTier >= 1 && absorbTier <= 5 ? com.douluo.ui.RingMeta.TIER_NAMES[absorbTier] + "魂环" : "魂环");
            String yearText = (!absorbGod && absorbYear > 0) ? " · " + com.douluo.ui.RingMeta.fmtYear(absorbYear) + "年" : "";
            String title = "盘膝入定 · " + tierName + yearText;
            context.drawTextWithShadow(client.textRenderer, title, px + 4, py + 3, absorbGod ? 0xFFFFE08A : 0xFFD6ECFF);
            String secText = String.format(Locale.ROOT, "%.1fs", remain / 20.0f);
            int secW = client.textRenderer.getWidth(secText);
            context.drawTextWithShadow(client.textRenderer, secText, px + pw - secW - 4, py + 3, 0xFFFFD86B);
            int bx = px + 4;
            int by = py + 17;
            int bw = pw - 8;
            int bh = 6;
            context.fill(bx - 1, by - 1, bx + bw + 1, by + bh + 1, 0xFF0B1220);
            context.drawBorder(bx - 1, by - 1, bw + 2, bh + 2, 0xFF3B556E);
            int fw = (int) Math.floor(bw * prog);
            if (fw > 0) {
                context.fill(bx, by, bx + fw, by + bh, absorbGod ? 0xFFFFC84A : 0xFF4FC3F7);
                context.fill(bx, by, bx + Math.max(1, fw / 3), by + 1, 0x88FFFFFF);
            }
            drawScaledText(context, client, "不可移动/攻击 · 受击将打断吸收（魂环不消耗）", px + 4, py + 26, 0.72f, 0xFF9CA3AF);
            return;
        }
        // 拾取提示：附近存在悬浮魂环（InteractionEntity 命中体）；v1.3.4 性能：每 250ms 才查询一次世界实体
        try {
            if (client.player == null || client.world == null) return;
            long nowMs = System.currentTimeMillis();
            if (nowMs - lastRingHintCheckMs >= 250L) {
                lastRingHintCheckMs = nowMs;
                Box box = client.player.getBoundingBox().expand(6.0, 4.0, 6.0);
                boolean near = false;
                for (net.minecraft.entity.decoration.InteractionEntity ie : client.world.getEntitiesByClass(
                        net.minecraft.entity.decoration.InteractionEntity.class, box,
                        e -> e != null && !e.isRemoved() && e.squaredDistanceTo(client.player) <= 5.5 * 5.5)) {
                    near = true;
                    break;
                }
                nearRingHint = near;
            }
            if (!nearRingHint) return;
            String hint = "[V] 拾取魂环 · 或将准星对准魂环右键";
            int tw = client.textRenderer.getWidth(hint);
            int hx = (sw - tw) / 2;
            int hy = sh - 78;
            context.fill(hx - 6, hy - 3, hx + tw + 6, hy + 11, 0xAA060B12);
            context.drawBorder(hx - 6, hy - 3, tw + 12, 14, 0xAA6EC8FF);
            context.drawTextWithShadow(client.textRenderer, hint, hx, hy, 0xFFD6ECFF);
        } catch (Throwable ignored) {
        }
    }

    private static void drawScaledText(DrawContext context, MinecraftClient client, String text, int x, int y,
                                       float scale, int color) {
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(x, y, 0.0f);
        matrices.scale(scale, scale, 1.0f);
        context.drawTextWithShadow(client.textRenderer, text, 0, 0, color);
        matrices.pop();
    }

    /**
     * v29 魂技左侧边栏：紧凑竖排 10 张卡片（1~9 需对应魂环，第 10 槽为九环圆满解锁的神技），
     * 滚轮上下滚动切换高亮栏位，数字键 1~9/0 也可直选。
     */
    private static void drawSkillSidebar(DrawContext context, MinecraftClient client, int sw, int sh) {
        int rings = ScoreUtil.get(client, "dl_rings");
        int wuhun = ScoreUtil.get(client, "dl_wuhun");
        int x = 4;
        int width = Math.max(96, Math.min(122, sw / 5));
        int headerH = 13;
        int footerH = 11;
        int gap = 2;
        int avail = sh - 30;
        int rowH = Math.max(16, Math.min(25, (avail - headerH - footerH - (WHEEL_SLOT_COUNT - 1) * gap) / WHEEL_SLOT_COUNT));
        int totalH = headerH + WHEEL_SLOT_COUNT * rowH + (WHEEL_SLOT_COUNT - 1) * gap + footerH;
        int startY = Math.max(4, (sh - 24 - totalH) / 2);

        // 半透明底板，让侧栏在复杂场景里也清晰可读
        context.fill(x - 2, startY - 2, x + width + 2, startY + totalH + 2, 0x66060B12);

        // 顶栏
        context.fill(x, startY, x + width, startY + headerH, 0xCC0E1826);
        context.drawBorder(x, startY, width, headerH, 0xFFD9B45A);
        drawScaledText(context, client, "魂技侧栏 · 滚轮选择", x + 4, startY + 3, 0.68f, 0xFFFFE6A3);

        for (int slot = 1; slot <= WHEEL_SLOT_COUNT; slot++) {
            int y = startY + headerH + (slot - 1) * (rowH + gap);
            drawSidebarOption(context, client, slot, x, y, width, rowH, wuhun, rings, wheelSelection == slot);
        }

        // 底栏操作提示
        int fy = startY + headerH + WHEEL_SLOT_COUNT * rowH + (WHEEL_SLOT_COUNT - 1) * gap;
        context.fill(x, fy, x + width, fy + footerH, 0xCC0E1826);
        context.drawBorder(x, fy, width, footerH, 0xFF3B556E);
        drawScaledText(context, client, "松开 R 释放 · 1~9/0 直选", x + 4, fy + 2, 0.64f, 0xFFBFE2FF);
    }

    private static void drawSidebarOption(DrawContext context, MinecraftClient client, int slot, int x, int y,
                                          int w, int h, int wuhun, int rings, boolean selected) {
        boolean activeSlot = slot >= 1 && slot <= ACTIVE_SKILL_SLOTS;
        boolean unlocked = activeSlot && rings >= requiredRings(slot);
        int accent = activeSlot ? SIDEBAR_ACCENTS[slot - 1] : 0xFF4B5563;
        int bg;
        int border;
        int titleColor;
        int infoColor;
        if (selected) {
            bg = 0xF01C3D66;
            border = 0xFFFFD86B;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFD6ECFF;
        } else if (unlocked) {
            bg = 0xCC0E1826;
            border = accent;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFBFE2FF;
        } else if (activeSlot) {
            bg = 0x99202630;
            border = 0x885B6472;
            titleColor = 0xFF9CA3AF;
            infoColor = 0xFF7C8594;
        } else {
            bg = 0x88101A24;
            border = 0x663B4655;
            titleColor = 0xFF7A8494;
            infoColor = 0xFF5B6678;
        }
        context.fill(x, y, x + w, y + h, bg);
        if (selected) {
            context.fill(x, y, x + 3, y + h, 0xFFFFD86B);
        }
        context.drawBorder(x, y, w, h, border);

        // 左侧图标位（方可梦式小方块）：显示栏位序号，颜色对应魂环品质
        int badge = Math.min(16, h - 3);
        int bx = x + 5;
        int by = y + (h - badge) / 2;
        int badgeColor = unlocked ? accent : (activeSlot ? 0xFF556070 : 0xFF3A4350);
        context.fill(bx, by, bx + badge, by + badge, badgeColor);
        if (selected) {
            context.drawBorder(bx, by, badge, badge, 0xFFFFFFFF);
        }
        String num = String.valueOf(slot);
        int numW = client.textRenderer.getWidth(num);
        context.drawTextWithShadow(client.textRenderer, num,
                bx + (badge - numW) / 2, by + Math.max(0, (badge - 8) / 2),
                selected ? 0xFF08111C : 0xFFF8FAFC);

        String name;
        if (wuhun >= 1 && wuhun <= SKILL_NAMES.length && slot >= 1 && slot <= SKILL_NAMES[wuhun - 1].length) {
            // SKILL_NAMES 以武魂 id 1 为第 0 行；wuhun 是 1-based，必须减 1 取行，否则会错位成下一个武魂的魂技
            name = SKILL_NAMES[wuhun - 1][slot - 1];
        } else {
            name = "？？？";
        }

        int textX = bx + badge + 5;
        int cdTicks = unlocked ? Math.max(0, ScoreUtil.get(client, "dl_cd_skill" + slot)) : 0;
        int baseTicks = (slot < SKILL_CD_TICKS.length) ? SKILL_CD_TICKS[slot] : 0;
        if (h < 21) {
            // 屏幕较矮时压成单行紧凑卡片：左侧技能名 + 右侧剩余冷却秒数（技能名过长时自动缩放，避免压到右侧秒数或溢出卡片）
            boolean showRem = unlocked && cdTicks > 0;
            int nameAvail = w - (textX - x) - 5 - (showRem ? 36 : 0);
            float nameScale = Math.min(1.0f, nameAvail / (float) Math.max(1, client.textRenderer.getWidth(name)));
            if (nameScale < 0.92f) {
                drawScaledText(context, client, name, textX, y + (h - 8) / 2 + 1, Math.max(0.5f, nameScale), titleColor);
            } else {
                context.drawTextWithShadow(client.textRenderer, name, textX, y + (h - 8) / 2, titleColor);
            }
            if (showRem) {
                String rem = String.format(Locale.ROOT, "%.1fs", cdTicks / 20.0);
                float remScale = 0.58f;
                int remW = (int) Math.ceil(client.textRenderer.getWidth(rem) * remScale);
                drawScaledText(context, client, rem, Math.max(textX, x + w - 5 - remW),
                        y + (h - 8) / 2 + 1, remScale, 0xFFFFC56B);
            }
        } else {
            context.drawTextWithShadow(client.textRenderer, name, textX, y + 2, titleColor);
            String info;
            if (!unlocked) {
                info = slot == 10 ? "未解锁 · 需九环圆满" : "未解锁 · 需第" + requiredRings(slot) + "魂环";
            } else {
                info = "耗" + SKILL_COST[slot] + " 冷" + String.format(Locale.ROOT, "%.0f", baseTicks / 20.0) + "s"
                        + (cdTicks > 0 ? " 剩" + String.format(Locale.ROOT, "%.1f", cdTicks / 20.0) + "s" : " 就绪");
            }
            // 按可用宽度自适应缩放，保证文字不超出侧边栏卡片范围
            int availW = Math.max(20, x + w - 5 - textX);
            float infoScale = Math.min(0.64f,
                    availW / (float) Math.max(1, client.textRenderer.getWidth(info)));
            drawScaledText(context, client, info, textX, y + 11, infoScale, infoColor);
        }

        // v1.3.3 第三批：冷却进度条（严格限制在卡片左右内边距以内，不超出侧边栏）
        if (unlocked) {
            int barX = x + 4;
            int barW = w - 8;
            int barY = y + h - (h >= 21 ? 4 : 3);
            int barH = 2;
            context.fill(barX, barY, barX + barW, barY + barH, 0xFF223041);
            int fillW;
            int fillColor;
            if (cdTicks > 0) {
                float frac = baseTicks > 0 ? Math.min(1.0f, cdTicks / (float) baseTicks) : 1.0f;
                fillW = Math.max(1, Math.round(barW * frac));
                fillColor = 0xFFFFB454;
            } else {
                fillW = barW;
                fillColor = 0xFF4ADE80;
            }
            context.fill(barX, barY, barX + fillW, barY + barH, fillColor);
        }
    }

    /**
     * v1.3.1 魂骨技左侧栏：长按 B 呼出，紧凑竖排 6 个部位（头/躯干/左臂/右臂/左腿/右腿），
     * 显示已吸收魂骨的年份品质与魂骨技名，滚轮上下循环选择，松开 B 释放选中部位。
     */
    private static void drawSoulBoneSidebar(DrawContext context, MinecraftClient client, int sw, int sh) {
        int x = 4;
        int width = Math.max(150, Math.min(190, sw / 4));
        int headerH = 13;
        int footerH = 11;
        int gap = 2;
        int avail = sh - 30;
        int rowH = Math.max(22, Math.min(34, (avail - headerH - footerH - (SOULBONE_SLOT_COUNT - 1) * gap) / SOULBONE_SLOT_COUNT));
        int totalH = headerH + SOULBONE_SLOT_COUNT * rowH + (SOULBONE_SLOT_COUNT - 1) * gap + footerH;
        int startY = Math.max(4, (sh - 24 - totalH) / 2);

        context.fill(x - 2, startY - 2, x + width + 2, startY + totalH + 2, 0x66060B12);

        context.fill(x, startY, x + width, startY + headerH, 0xCC0E1826);
        context.drawBorder(x, startY, width, headerH, 0xFFD9B45A);
        drawScaledText(context, client, "魂骨技侧栏 · 滚轮选择", x + 4, startY + 3, 0.68f, 0xFFFFE6A3);

        for (int part = 0; part < SOULBONE_SLOT_COUNT; part++) {
            int y = startY + headerH + part * (rowH + gap);
            int q = ScoreUtil.get(client, "dl_sb_q" + part);
            drawSoulBoneOption(context, client, part, q, x, y, width, rowH, soulboneSelection == part);
        }

        int fy = startY + headerH + SOULBONE_SLOT_COUNT * rowH + (SOULBONE_SLOT_COUNT - 1) * gap;
        context.fill(x, fy, x + width, fy + footerH, 0xCC0E1826);
        context.drawBorder(x, fy, width, footerH, 0xFF3B556E);
        drawScaledText(context, client, "松开 B 释放 · 滚轮选择", x + 4, fy + 2, 0.64f, 0xFFBFE2FF);
    }

    private static void drawSoulBoneOption(DrawContext context, MinecraftClient client, int part, int quality,
                                           int x, int y, int w, int h, boolean selected) {
        boolean owned = quality >= 1 && quality <= SoulBoneData.QUALITY_TIERS;
        int accent = owned ? SoulBoneData.QUALITY_COLORS[quality - 1] : 0xFF4B5563;
        int bg;
        int border;
        int titleColor;
        int infoColor;
        if (selected) {
            bg = 0xF01C3D66;
            border = 0xFFFFD86B;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFD6ECFF;
        } else if (owned) {
            bg = 0xCC0E1826;
            border = accent;
            titleColor = 0xFFFFFFFF;
            infoColor = 0xFFBFE2FF;
        } else {
            bg = 0x99202630;
            border = 0x885B6472;
            titleColor = 0xFF9CA3AF;
            infoColor = 0xFF7C8594;
        }
        context.fill(x, y, x + w, y + h, bg);
        if (selected) {
            context.fill(x, y, x + 3, y + h, 0xFFFFD86B);
        }
        context.drawBorder(x, y, w, h, border);

        int badge = Math.min(18, h - 4);
        int bx = x + 6;
        int by = y + (h - badge) / 2;
        context.fill(bx, by, bx + badge, by + badge, owned ? accent : 0xFF3A4350);
        if (selected) {
            context.drawBorder(bx, by, badge, badge, 0xFFFFFFFF);
        }
        String num = String.valueOf(part + 1);
        int numW = client.textRenderer.getWidth(num);
        context.drawTextWithShadow(client.textRenderer, num,
                bx + (badge - numW) / 2, by + Math.max(0, (badge - 8) / 2),
                owned ? 0xFF08111C : 0xFFC7D2DE);

        String title;
        String info;
        if (owned) {
            title = SoulBoneData.PART_NAMES[part] + " · " + SoulBoneData.skillName(part);
            info = SoulBoneData.QUALITY_NAMES[quality - 1] + "魂骨 · 冷却 8 秒";
        } else {
            title = SoulBoneData.PART_NAMES[part] + " · 未吸收";
            info = "该部位尚无魂骨";
        }
        int textX = bx + badge + 5;
        if (h < 26) {
            context.drawTextWithShadow(client.textRenderer, title, textX, y + (h - 8) / 2, titleColor);
        } else {
            context.drawTextWithShadow(client.textRenderer, title, textX, y + 4, titleColor);
            drawScaledText(context, client, info, textX, y + 16, 0.64f, infoColor);
        }
    }
}