package com.douluo.ui.client;

import com.douluo.ui.SoulBoneData;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.List;

/**
 * v1.3.0 魂骨界面：由魂师面板（C）左侧「魂骨」按钮打开。
 * 左侧六部位卡片（头/躯干/左臂/右臂/左腿/右腿），右侧显示所选魂骨的属性加成与魂骨技，底部汇总总加成。
 */
public class SoulBoneScreen extends Screen {
    private static final int W = 620;
    private static final int H = 470;
    private static final int CARD_W = 136;
    private static final int CARD_H = 92;
    private static final int CARD_X0 = 16;
    private static final int CARD_Y0 = 52;
    private static final int CARD_GAP_X = 8;
    private static final int CARD_GAP_Y = 10;

    private final CultivatorScreen parent;
    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private int selected = 0;

    public SoulBoneScreen(CultivatorScreen parent) {
        super(Text.literal("魂骨"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / H));
        if (uiScale <= 0.01f) uiScale = 0.01f;
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - H * uiScale) / 2.0f;
        this.addDrawableChild(ButtonWidget.builder(Text.literal("返回魂师面板"), b -> back())
                .dimensions(W - 142, H - 32, 126, 22).build());
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    private void back() {
        if (client != null) client.setScreen(parent);
    }

    private double toLogicalX(double mouseX) {
        return (mouseX - originX) / uiScale;
    }

    private double toLogicalY(double mouseY) {
        return (mouseY - originY) / uiScale;
    }

    @Override
    public void close() {
        back();
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            back();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            int col = i % 2;
            int row = i / 2;
            int x = CARD_X0 + col * (CARD_W + CARD_GAP_X);
            int y = CARD_Y0 + row * (CARD_H + CARD_GAP_Y);
            if (lx >= x && lx < x + CARD_W && ly >= y && ly < y + CARD_H) {
                selected = i;
                return true;
            }
        }
        return super.mouseClicked(lx, ly, button);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        return super.mouseReleased(toLogicalX(mouseX), toLogicalY(mouseY), button);
    }

    private int score(String obj) {
        return client == null ? 0 : ScoreUtil.get(client, obj);
    }

    private double[] computeTotal() {
        double[] total = new double[8];
        for (int part = 0; part < SoulBoneData.PART_COUNT; part++) {
            int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, score("dl_sb_q" + part)));
            if (q <= 0) continue;
            int attr = Math.floorMod(score("dl_sb_a" + part), SoulBoneData.ATTR_COUNT);
            double[] b = SoulBoneData.bonus(part, q, attr);
            for (int i = 0; i < 8; i++) total[i] += b[i];
        }
        long herb = score("dl_herb_mask") & 0x1FL;
        if ((herb & 1) != 0) total[0] += 1.0;
        if ((herb & 2) != 0) total[1] += 1.0;
        if ((herb & 4) != 0) total[3] += 0.5;
        if ((herb & 8) != 0) total[4] += 0.0015;
        if ((herb & 16) != 0) total[0] += 2.0;
        long tm = score("dl_tm_passive") & 0x7L;
        if ((tm & 1) != 0) total[7] += 1.0;
        if ((tm & 2) != 0) { total[2] += 1.0; total[3] += 0.5; }
        if ((tm & 4) != 0) { total[6] += 0.08; total[4] += 0.001; }
        if (total[6] > 0.35) total[6] = 0.35;
        return total;
    }

    private static List<String> bonusLines(double[] b) {
        List<String> out = new ArrayList<>();
        if (b[0] > 0.001) out.add(String.format("最大生命 +%.1f", b[0]));
        if (b[1] > 0.001) out.add(String.format("护甲 +%.1f", b[1]));
        if (b[2] > 0.001) out.add(String.format("护甲韧性 +%.1f", b[2]));
        if (b[3] > 0.001) out.add(String.format("攻击伤害 +%.2f", b[3]));
        if (b[4] > 0.00001) out.add(String.format("移动速度 +%.1f%%", b[4] / 0.1 * 100.0));
        if (b[5] > 0.001) out.add(String.format("攻击速度 +%.2f", b[5]));
        if (b[6] > 0.001) out.add(String.format("击退抗性 +%.0f%%", b[6] * 100.0));
        if (b[7] > 0.001) out.add(String.format("气运 +%.2f", b[7]));
        return out;
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fill(0, 0, this.width, this.height, 0xAA050A14);
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        context.fill(-3, 3, W + 4, H + 4, 0x66000000);
        drawVerticalGradient(context, 0, 0, W, H, 0xF2182740, 0xF20A101C);
        context.drawBorder(0, 0, W, H, 0xFFD9B45A);
        context.drawBorder(3, 3, W - 6, H - 6, 0x885EA8E0);
        context.fill(5, 5, W - 5, 32, 0xCC152A46);
        context.fill(5, 31, W - 5, 32, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "✦  魂  骨  ·  六部位魂骨面板  ✦", W / 2, 12, 0xFFFFD86B);

        // 左侧六部位卡片
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            int col = i % 2;
            int row = i / 2;
            int x = CARD_X0 + col * (CARD_W + CARD_GAP_X);
            int y = CARD_Y0 + row * (CARD_H + CARD_GAP_Y);
            int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, score("dl_sb_q" + i)));
            int attr = Math.floorMod(score("dl_sb_a" + i), SoulBoneData.ATTR_COUNT);
            boolean sel = i == selected;
            boolean hover = lx >= x && lx < x + CARD_W && ly >= y && ly < y + CARD_H;
            int bg = q > 0 ? (sel ? 0xE02A3E5C : (hover ? 0xD0203550 : 0xCC15263E)) : (sel ? 0xD0253144 : 0xCC141C2A);
            context.fill(x, y, x + CARD_W, y + CARD_H, bg);
            context.drawBorder(x, y, CARD_W, CARD_H, sel ? 0xFFFFD86B : (q > 0 ? SoulBoneData.QUALITY_COLORS[q - 1] : 0xFF46546B));
            if (q > 0) {
                context.fill(x + 1, y + 1, x + 4, y + CARD_H - 1, SoulBoneData.QUALITY_COLORS[q - 1]);
                context.drawTextWithShadow(this.textRenderer, SoulBoneData.PART_NAMES[i], x + 10, y + 8, 0xFFFFFFFF);
                context.drawTextWithShadow(this.textRenderer, SoulBoneData.QUALITY_NAMES[q - 1] + "年份", x + 10, y + 24, SoulBoneData.QUALITY_COLORS[q - 1]);
                context.drawTextWithShadow(this.textRenderer, "属性倾向：" + SoulBoneData.attrName(attr), x + 10, y + 40, 0xFFB9D6F2);
                context.drawTextWithShadow(this.textRenderer, "魂骨技：" + SoulBoneData.skillName(i), x + 10, y + 56, 0xFFE6C46A);
                context.drawTextWithShadow(this.textRenderer, "已吸收", x + 10, y + 74, 0xFF8AE0A8);
            } else {
                context.drawTextWithShadow(this.textRenderer, SoulBoneData.PART_NAMES[i], x + 10, y + 10, 0xFF93A4BD);
                context.drawTextWithShadow(this.textRenderer, "未吸收", x + 10, y + 32, 0xFF7F8EA6);
                context.drawTextWithShadow(this.textRenderer, SoulBoneData.PART_DESCS[i], x + 10, y + 54, 0xFF66758C);
                context.drawTextWithShadow(this.textRenderer, "右键魂骨吸收", x + 10, y + 72, 0xFF5B6B82);
            }
        }

        // 右侧详情
        int px = 312;
        int py = 46;
        int pw = 292;
        int ph = 344;
        context.fill(px, py, px + pw, py + ph, 0xBB101D32);
        context.drawBorder(px, py, pw, ph, 0xFF3D5878);
        int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, score("dl_sb_q" + selected)));
        int attr = Math.floorMod(score("dl_sb_a" + selected), SoulBoneData.ATTR_COUNT);
        context.drawTextWithShadow(this.textRenderer, "◈ " + SoulBoneData.PART_NAMES[selected] + " · 详情", px + 12, py + 10, 0xFFFFD86B);
        context.fill(px + 10, py + 28, px + pw - 10, py + 29, 0x55D9B45A);
        if (q > 0) {
            context.drawTextWithShadow(this.textRenderer, SoulBoneData.QUALITY_NAMES[q - 1] + "·" + SoulBoneData.PART_NAMES[selected] + "·" + SoulBoneData.attrName(attr),
                    px + 12, py + 38, SoulBoneData.QUALITY_COLORS[q - 1]);
            context.drawTextWithShadow(this.textRenderer, SoulBoneData.PART_DESCS[selected], px + 12, py + 56, 0xFF9FB3CC);
            context.drawTextWithShadow(this.textRenderer, "属性倾向：" + SoulBoneData.ATTR_DESCS[attr], px + 12, py + 74, 0xFF9FD4E8);

            context.drawTextWithShadow(this.textRenderer, "【面板加成】", px + 12, py + 100, 0xFFFFD86B);
            List<String> lines = SoulBoneData.describeBonus(selected, q, attr);
            for (int i = 0; i < lines.size() && i < 8; i++) {
                context.drawTextWithShadow(this.textRenderer, "· " + lines.get(i), px + 18, py + 118 + i * 16, 0xFFE3F2FF);
            }

            int sy = py + 118 + Math.min(8, lines.size()) * 16 + 8;
            context.drawTextWithShadow(this.textRenderer, "【魂骨技】" + SoulBoneData.skillName(selected) + "（长按 B 呼出侧栏，滚轮选择后松开释放）", px + 12, sy, 0xFFE6C46A);
            drawWrapped(context, SoulBoneData.skillDesc(selected), px + 18, sy + 18, pw - 34, 0xFFC5D6EA);
        } else {
            context.drawTextWithShadow(this.textRenderer, "该部位尚未吸收魂骨", px + 12, py + 44, 0xFF93A4BD);
            drawWrapped(context, "获取方式：5 枚魂骨碎片右键融合为「魂骨匣」，开启时按概率开出百年~百万年魂骨；唐门工坊可定向锻造千年/万年/十万年魂骨匣；唐门试炼与冰火两仪眼药园守护兽也会掉落魂骨匣。", px + 12, py + 64, pw - 24, 0xFFB9CBE0);
            drawWrapped(context, "吸收规则：同部位只能吸收一块；更高年份魂骨可替换低年份并返还旧魂骨，低年份不能覆盖高年份。", px + 12, py + 130, pw - 24, 0xFF9FB3CC);
            context.drawTextWithShadow(this.textRenderer, "品质由低到高：百年 → 千年 → 万年 → 十万年 → 百万年（百年×6）", px + 12, py + 198, 0xFFFFD86B);
        }
        context.drawTextWithShadow(this.textRenderer, "已吸收：" + equippedCount() + " / 6", px + 12, py + ph - 22, 0xFF9FB3CC);

        // 底部总加成
        int ty = 398;
        context.fill(16, ty, W - 16, ty + 50, 0xBB101D32);
        context.drawBorder(16, ty, W - 32, 50, 0xFF3D5878);
        double[] total = computeTotal();
        List<String> tlines = bonusLines(total);
        context.drawTextWithShadow(this.textRenderer, "【当前总加成（魂骨+仙草+唐门被动）】", 24, ty + 5, 0xFFFFD86B);
        String joined = tlines.isEmpty() ? "暂无加成：吸收魂骨、炼化仙草或研习唐门绝学后生效" : String.join("  |  ", tlines);
        drawWrapped(context, joined, 24, ty + 22, W - 50, 0xFFDDEBFA);

        context.drawTextWithShadow(this.textRenderer, "右键魂骨/魂骨匣/仙草使用 · 长按 B 魂骨技侧栏 · 鬼影迷踪闪避 V（Combat Roll）", 20, H - 26, 0xFF8FA9C6);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private int equippedCount() {
        int n = 0;
        for (int i = 0; i < SoulBoneData.PART_COUNT; i++) {
            if (score("dl_sb_q" + i) > 0) n++;
        }
        return n;
    }

    private void drawWrapped(DrawContext context, String text, int x, int y, int maxWidth, int color) {
        if (text == null || text.isEmpty()) return;
        StringBuilder line = new StringBuilder();
        int cy = y;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            if (c == '\n') {
                context.drawTextWithShadow(this.textRenderer, line.toString(), x, cy, color);
                line.setLength(0);
                cy += 14;
                continue;
            }
            line.append(c);
            if (this.textRenderer.getWidth(line.toString()) > maxWidth) {
                line.deleteCharAt(line.length() - 1);
                context.drawTextWithShadow(this.textRenderer, line.toString(), x, cy, color);
                line.setLength(0);
                line.append(c);
                cy += 14;
            }
        }
        if (line.length() > 0) {
            context.drawTextWithShadow(this.textRenderer, line.toString(), x, cy, color);
        }
    }

    private static void drawVerticalGradient(DrawContext context, int x1, int y1, int x2, int y2, int top, int bottom) {
        context.fillGradient(x1, y1, x2, y2, top, bottom);
    }
}