package com.douluo.ui.client;

import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.MutableText;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Style;
import net.minecraft.text.Text;
import net.minecraft.text.TextColor;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * v32 魂技详情弹窗（点击魂师面板每个魂技右侧「详情」打开）：
 * - 魂技典故/介绍（原著有则贴合原著，没有则原创补全，数据来自 SkillLore）；
 * - 完整数值：武魂属性、伤害（逐段+合计+灼烧/雷击）、攻击距离/作用范围、突进/击飞/拉拽等位移控制、
 *   自身加成（等级+秒数+治疗HP+净化）、友方加成、敌方减益、领域、地形破坏范围；
 * - 自适应缩放并自动按内容计算弹窗高度，任何分辨率都不溢出、不重叠。
 */
public class SkillDetailScreen extends Screen {
    private static final int W = 480;
    private int panelH = 320;
    private float uiScale = 1.0f;
    private float originX;
    private float originY;

    private final int wuhun;
    private final int slot;
    private final CultivatorScreen parent;

    private final List<Line> lines = new ArrayList<>();

    private static final int COL_GOLD = 0xFFFFD86B;
    private static final int COL_TEXT = 0xFFEAF6FF;
    private static final int COL_DIM = 0xFF97A9BD;

    private static final class Line {
        final OrderedText text;
        final int color;
        final int y;

        Line(OrderedText text, int color, int y) {
            this.text = text;
            this.color = color;
            this.y = y;
        }
    }

    public SkillDetailScreen(int wuhun, int slot, CultivatorScreen parent) {
        super(Text.literal("魂技详情"));
        this.wuhun = wuhun;
        this.slot = slot;
        this.parent = parent;
    }

    @Override
    protected void init() {
        buildContent();
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / panelH));
        if (uiScale <= 0.01f) {
            uiScale = 0.01f;
        }
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - panelH * uiScale) / 2.0f;
    }

    private void buildContent() {
        lines.clear();
        int contentW = W - 44;
        int[] cursor = {54};

        addGroup(Text.literal("【魂技典故】").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(COL_GOLD)).withBold(true)),
                contentW, cursor, 4);
        String lore = SkillLore.lore(wuhun, slot);
        if (lore == null || lore.isEmpty()) {
            lore = "此魂技尚未留下典籍记载，其奥妙需在实战中自行领悟。";
        }
        addWrapped(Text.literal(lore).setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFE6F2FF))),
                contentW, cursor, 0, 0xFFE6F2FF, 6);

        addGroup(Text.literal("【伤害 · 属性 · 距离 · 效果】").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(COL_GOLD)).withBold(true)),
                contentW, cursor, 4);
        String joined = String.join("｜", SkillEffectInfo.lines(wuhun, slot));
        String[] segs = joined.split("｜");
        for (String raw : segs) {
            String seg = raw.trim();
            if (seg.isEmpty()) {
                continue;
            }
            MutableText bullet = Text.literal("▪ ").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFFFD86B)).withBold(true));
            bullet.append(styledSegment(seg));
            addWrapped(bullet, contentW, cursor, 10, COL_TEXT, 1);
        }
        // 地形破坏信息（与 DouluoUiMod 槽位分级一致）
        MutableText brk = Text.literal("▪ ").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFF9AD7B5)).withBold(true));
        brk.append(Text.literal("地形破坏：").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFF9AD7B5)).withBold(true)));
        brk.append(Text.literal(SkillEffectInfo.breakInfo(slot) + "（仅野外自然地形生效；城镇、宗门、Boss 战场等保护区域不受影响）")
                .setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFC9E8D8))));
        addWrapped(brk, contentW, cursor, 10, 0xFFC9E8D8, 2);

        panelH = cursor[0] + 26;
        if (panelH < 220) {
            panelH = 220;
        }
    }

    private void addGroup(Text header, int contentW, int[] cursor, int gapAfter) {
        List<OrderedText> wrapped = this.textRenderer.wrapLines(header, contentW);
        for (OrderedText t : wrapped) {
            lines.add(new Line(t, COL_GOLD, cursor[0]));
            cursor[0] += 12;
        }
        cursor[0] += gapAfter;
    }

    private void addWrapped(Text text, int contentW, int[] cursor, int indent, int defaultColor, int gapAfter) {
        List<OrderedText> wrapped = this.textRenderer.wrapLines(text, contentW - indent);
        for (OrderedText t : wrapped) {
            lines.add(new Line(t, defaultColor, cursor[0]));
            cursor[0] += 11;
        }
        cursor[0] += gapAfter;
    }

    /** 把「伤害 47.5」「自身: 力量IV 18s」「突进7格」等段落做标签/数值分色，提升可读性。 */
    private static MutableText styledSegment(String seg) {
        if (seg.startsWith("属性·")) {
            MutableText t = Text.literal("属性").setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFFFD86B)).withBold(true));
            t.append(Text.literal(" · " + seg.substring(3)).setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFFFE9A8)).withBold(true)));
            return t;
        }
        int split = -1;
        for (int i = 0; i < seg.length(); i++) {
            char c = seg.charAt(i);
            if (c == ' ' || c == ':' || c == '：') {
                split = i;
                break;
            }
        }
        if (split <= 0) {
            return Text.literal(seg).setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFF9AD7B5)).withBold(true));
        }
        String label = seg.substring(0, split);
        String rest = seg.substring(split + 1);
        if (rest.startsWith(" ")) {
            rest = rest.substring(1);
        }
        MutableText t = Text.literal(label).setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFF9FD4FF)).withBold(true));
        if (!rest.isEmpty()) {
            t.append(Text.literal(" " + rest).setStyle(Style.EMPTY.withColor(TextColor.fromRgb(0xFFEAF6FF))));
        }
        return t;
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    private void backToPanel() {
        if (client != null) {
            client.setScreen(parent);
        }
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE || DouluoUiClient.isPanelKey(keyCode)) {
            backToPanel();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void close() {
        backToPanel();
    }

    private boolean inClose(double lx, double ly) {
        return lx >= W - 32 && lx <= W - 8 && ly >= 6 && ly <= 26;
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fill(0, 0, this.width, this.height, 0xB3050A14);
        double lx = (mouseX - originX) / uiScale;
        double ly = (mouseY - originY) / uiScale;
        boolean closeHover = inClose(lx, ly);

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        context.fill(-3, 3, W + 4, panelH + 4, 0x66000000);
        drawVerticalGradient(context, 0, 0, W, panelH, 0xF21A2B48, 0xF20B1222);
        context.drawBorder(0, 0, W, panelH, 0xFFD9B45A);
        context.drawBorder(3, 3, W - 6, panelH - 6, 0x885EA8E0);
        context.fill(5, 5, W - 5, 32, 0xCC152A46);
        context.fill(5, 31, W - 5, 32, 0xFFD9B45A);

        String sname = (wuhun >= 1 && wuhun <= DouluoUiClient.SKILL_NAMES.length)
                ? DouluoUiClient.SKILL_NAMES[wuhun - 1][slot - 1] : "？？？";
        context.drawCenteredTextWithShadow(this.textRenderer, "◈ [" + slot + "] " + sname + " ◈", W / 2, 11, COL_GOLD);
        if (closeHover) {
            context.fill(W - 32, 6, W - 8, 26, 0x55FF6666);
        }
        context.drawTextWithShadow(this.textRenderer, "✕", W - 26, 13, closeHover ? 0xFFFFB0B0 : COL_DIM);

        // 副标题：武魂 / 属性 / 魂力 / 冷却 / 解锁状态
        String wname = (wuhun >= 1 && wuhun < DouluoUiClient.WUHUN_NAMES.length)
                ? DouluoUiClient.WUHUN_NAMES[wuhun] : "未知";
        String attr = SkillEffectInfo.attribute(wuhun);
        int cost = (slot >= 1 && slot < DouluoUiClient.SKILL_COST.length) ? DouluoUiClient.SKILL_COST[slot] : 0;
        int baseTicks = (slot >= 1 && slot < DouluoUiClient.SKILL_CD_TICKS.length) ? DouluoUiClient.SKILL_CD_TICKS[slot] : 0;
        int rings = Math.min(9, Math.max(0, ScoreUtil.get(client, "dl_rings")));
        int needRings = DouluoUiClient.requiredRings(slot);
        boolean unlocked = rings >= needRings;
        String sub = "武魂 " + wname + " · " + attr + "属性 ｜ 魂力 " + cost + " · 冷却 "
                + String.format(Locale.ROOT, "%.1f", baseTicks / 20.0) + "s ｜ " + (unlocked ? "已解锁" : "未解锁（需第 " + needRings + " 魂环）");
        // 若副标题太长则缩小为一行自适应，全角字符按 9px 估算防止溢出
        if (this.textRenderer.getWidth(sub) > W - 44) {
            sub = "武魂 " + wname + " · " + attr + " ｜ 魂力 " + cost + " · 冷却 "
                    + String.format(Locale.ROOT, "%.0f", baseTicks / 20.0) + "s ｜ " + (unlocked ? "已解锁" : "未解锁·需" + needRings + "环");
        }
        context.drawCenteredTextWithShadow(this.textRenderer, sub, W / 2, 36, unlocked ? 0xFFB9D7F5 : 0xFFD7B48A);

        // 正文（行距 11px，严禁重叠；超出部分靠自适应缩放整体容纳）
        for (Line line : lines) {
            context.drawText(this.textRenderer, line.text, 22, line.y, line.color, false);
        }

        // 底部提示
        context.fill(18, panelH - 23, W - 18, panelH - 22, 0x66D9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "数值解析自实际魂技函数，与实战一致 ｜ ESC / 右上角 ✕ 返回魂师面板",
                W / 2, panelH - 16, 0xFF7F94AA);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private static void drawVerticalGradient(DrawContext context, int x, int y, int w, int h, int top, int bottom) {
        int bands = Math.max(1, h / 4);
        for (int i = 0; i < bands; i++) {
            float t = i / (float) Math.max(1, bands - 1);
            int color = lerpColor(top, bottom, t);
            int y0 = y + h * i / bands;
            int y1 = y + h * (i + 1) / bands;
            context.fill(x, y0, x + w, y1, color);
        }
    }

    private static int lerpColor(int a, int b, float t) {
        int aa = (a >>> 24) & 0xFF, ar = (a >>> 16) & 0xFF, ag = (a >>> 8) & 0xFF, ab = a & 0xFF;
        int ba = (b >>> 24) & 0xFF, br = (b >>> 16) & 0xFF, bg = (b >>> 8) & 0xFF, bb = b & 0xFF;
        int ca = (int) (aa + (ba - aa) * t);
        int cr = (int) (ar + (br - ar) * t);
        int cg = (int) (ag + (bg - ag) * t);
        int cb = (int) (ab + (bb - ab) * t);
        return (ca << 24) | (cr << 16) | (cg << 8) | cb;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) {
            double lx = (mouseX - originX) / uiScale;
            double ly = (mouseY - originY) / uiScale;
            if (inClose(lx, ly) || lx < 0 || lx > W || ly < 0 || ly > panelH) {
                backToPanel();
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }
}