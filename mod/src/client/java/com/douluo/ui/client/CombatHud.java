package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;

/**
 * V1.4.1 双模式：战斗态（按 G 开启武魂）HUD 与规则。
 * <ul>
 *   <li>战斗态隐藏：原版快捷栏 / 副手槽 / 手持物品名 / 经验条、任务指引、Xaero 小地图（伪装 no_minimap 效果）、世界地图与背包界面（setScreen 拦截）；</li>
 *   <li>原快捷栏位置改画 400×38 两行战斗条：上行魂力槽 / 连携 / 招架 / 回魂状态（{@link CombatInput#meter}），下行战斗按键提示；</li>
 *   <li>血条 / 护盾 / 临时 / 魂力条整体上移 {@link #LIFT} 像素，让出战斗条的位置；</li>
 *   <li>快捷栏选中槽位锁死（滚轮 / 数字键切槽无效），退出战斗态（再按 G / 死亡 / 睡觉）自动解除。</li>
 * </ul>
 */
public final class CombatHud {
    /** 战斗条尺寸（两行，贴在屏幕底部居中，占位原快捷栏 + 经验条）。 */
    public static final int BAR_W = 400, BAR_H = 38;
    /** 战斗条激活期间血条 / 护盾 / 临时 / 魂力条整体上移像素（≥10 才能把生命行完整抬到战斗条顶边之上）。 */
    public static final int LIFT = 14;

    private static int lockedSlot = -1;
    private static boolean effectResolved;
    private static StatusEffect noMinimap;

    private CombatHud() {}

    /** 是否处于战斗态：读取服务端每秒同步的 dl_combat（只随 G / 死亡 / 睡觉变化，切槽、用物品等都不会影响它）。 */
    public static boolean combat() {
        MinecraftClient mc = MinecraftClient.getInstance();
        return mc != null && mc.player != null && mc.world != null && ScoreUtil.get(mc, "dl_combat") == 1;
    }

    /** 战斗态 HUD 是否接管（设置里关闭 HUD 或旁观者时不接管，保持原版界面）。 */
    public static boolean active() {
        MinecraftClient mc = MinecraftClient.getInstance();
        return combat() && SceneOptions.current.hud && !mc.player.isSpectator();
    }

    /** 血条 / 魂力条上移像素；非战斗态为 0。供 mixin 与魂力条绘制读取。 */
    public static int lift() {
        return active() ? LIFT : 0;
    }

    /** Xaero's Minimap 的 no_minimap 状态效果（懒解析；未装 Xaero 时为 null）。 */
    public static StatusEffect noMinimapEffect() {
        if (!effectResolved) {
            effectResolved = true;
            try {
                noMinimap = Registries.STATUS_EFFECT.get(new Identifier("xaerominimap", "no_minimap"));
            } catch (Throwable t) {
                noMinimap = null;
            }
        }
        return noMinimap;
    }

    public static void reset() {
        lockedSlot = -1;
    }

    /** 每客户端 tick：战斗态锁死快捷栏选中槽位（滚轮 / 数字键切槽都会立刻弹回），退出战斗态解除锁定。 */
    public static void tick(MinecraftClient mc) {
        if (mc == null || mc.player == null || !combat()) {
            lockedSlot = -1;
            return;
        }
        var inv = mc.player.getInventory();
        if (lockedSlot < 0 || lockedSlot > 8) {
            lockedSlot = inv.selectedSlot;
            return;
        }
        if (inv.selectedSlot != lockedSlot) inv.selectedSlot = lockedSlot;
    }

    /** 原快捷栏位置的双行战斗条（由 DouluoUiClient.renderOverlays 在无界面时调用）。 */
    public static void hud(DrawContext dc) {
        if (!active()) return;
        MinecraftClient mc = MinecraftClient.getInstance();
        int sw = dc.getScaledWindowWidth(), sh = dc.getScaledWindowHeight();
        int bw = Math.min(BAR_W, sw - 8), bh = BAR_H;
        int bx = (sw - bw) / 2, by = sh - bh - 2;
        // 底板：深蓝黑 + 金色描边 + 顶部高光，与魂师面板同一套配色
        dc.fill(bx, by, bx + bw, by + bh, 0xE60A101A);
        dc.drawBorder(bx, by, bw, bh, 0xCCD9B45A);
        dc.fill(bx + 1, by + 1, bx + bw - 1, by + 2, 0x40D9B45A);
        // 上行：魂力槽 / 连携 / 招架 / 回魂状态
        CombatInput.meter(dc, bx + 6, by + 4, bw - 12);
        // 分隔线
        int mid = by + 18;
        dc.fill(bx + 6, mid, bx + bw - 6, mid + 1, 0x66D9B45A);
        // 下行：战斗按键提示（键帽 + 名称，放不下就按序截断）
        int x = bx + 7, right = bx + bw - 7, capY = by + 22;
        int rings = ScoreUtil.get(mc, "dl_rings");
        x = chip(dc, mc, x, capY, right, keyName(mc.options.attackKey, "左键"), "普攻");
        x = chip(dc, mc, x, capY, right, CombatInput.label(CombatInput.block, "左Alt"), "弹刀");
        if (CombatInput.dodge != null) {
            x = chip(dc, mc, x, capY, right, CombatInput.label(CombatInput.dodge, "V"), "闪避");
        }
        String skills = skillKeyText(mc, rings);
        if (skills != null) x = chip(dc, mc, x, capY, right, skills, "魂技");
        x = chip(dc, mc, x, capY, right, keyName(DouluoUiClient.KEY_SOULBONE, "B"), "魂骨技");
        x = chip(dc, mc, x, capY, right, keyName(DouluoUiClient.KEY_WHEEL, "R"), "魂技栏");
        x = chip(dc, mc, x, capY, right, CombatInput.label(CombatInput.focus, "I"), "锁定");
        chip(dc, mc, x, capY, right, keyName(DouluoUiClient.KEY_WUHUN, "G"), "收武魂");
    }

    /** 已解锁魂技的统一键帽文案：连续 1..n 显示「1~n」，不连续时用「/」列出已解锁键位；全未解锁返回 null。 */
    private static String skillKeyText(MinecraftClient mc, int rings) {
        int count = 0, maxSlot = 0;
        boolean contiguous = true, any = false;
        StringBuilder joined = new StringBuilder();
        for (int slot = 1; slot <= 10; slot++) {
            if (!DouluoUiClient.skillUnlocked(mc, slot, rings)) continue;
            any = true;
            count++;
            maxSlot = slot;
            if (slot != count) contiguous = false;
            if (joined.length() > 0) joined.append('/');
            joined.append(slot == 10 ? '0' : (char) ('0' + slot));
        }
        if (!any) return null;
        if (contiguous) return count == 1 ? String.valueOf(maxSlot) : "1~" + maxSlot;
        return joined.toString();
    }

    private static String keyName(KeyBinding key, String fallback) {
        return CombatInput.label(key, fallback);
    }

    /**
     * 画一枚键帽 + 名称；超出右边界则不画并返回 -1（调用方按序后续都放不下）。
     */
    private static int chip(DrawContext dc, MinecraftClient mc, int x, int y, int right, String key, String name) {
        if (x < 0) return -1;
        final float s = 0.72f;
        var font = mc.textRenderer;
        int kw = (int) Math.ceil(font.getWidth(key) * s);
        int nw = (int) Math.ceil(font.getWidth(name) * s);
        int capW = kw + 6, capH = 11, nameGap = 3, gap = 7;
        if (x + capW + nameGap + nw > right) return -1;
        // 键帽
        dc.fill(x, y, x + capW, y + capH, 0xFF172331);
        dc.drawBorder(x, y, capW, capH, 0xFF7C93AD);
        dc.fill(x + 1, y + 1, x + capW - 1, y + 2, 0x337C93AD);
        CombatInput.small(dc, key, x + capW / 2, y + 2, s, 0xFFFFFF, true);
        // 名称
        CombatInput.small(dc, name, x + capW + nameGap, y + 2, s, 0xE6EDF5, false);
        return x + capW + nameGap + nw + gap;
    }
}