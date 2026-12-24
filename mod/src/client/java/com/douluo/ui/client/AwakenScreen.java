package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;

/**
 * v27 武魂觉醒 · 方向选择界面（真正的 UI 卡片，不再依赖聊天栏可点文字）。
 * 数据包 awaken/menu 的 tellraw 菜单被 DialogBridge 捕获 → DialogScreen 识别为「武魂觉醒」后立刻切换到这里。
 * 五张方向卡：强攻系 / 敏攻系 / 控制系 / 辅助系 / 食物系；点击后发送 /trigger dl_trigger set 1..5，
 * 并直接进入抽奖页面 AwakenRollScreen（服务端在该方向武魂池中随机觉醒）。
 */
public class AwakenScreen extends Screen {
    public static final String[] DIR_NAMES = {"强攻系", "敏攻系", "控制系", "辅助系", "食物系"};
    public static final String[] DIR_TAGS = {
            "正面攻坚 · 爆发压制", "高速突进 · 灵活追击", "束缚削弱 · 掌控战场",
            "治疗增益 · 团队守护", "恢复魂力 · 团队补给"
    };
    public static final String[] DIR_DESC = {
            "以绝对力量正面碾碎对手，伤害与爆发最高。",
            "身法轻灵、来去如风，擅长突进与追击。",
            "缠绕、剧毒、迷踪，掌控战场节奏。",
            "治疗与增幅队友，团队中最可靠的后盾。",
            "以香肠等食物恢复状态，越战越持久。"
    };
    public static final int[][] DIR_POOLS = {
            {1, 2, 3, 5, 6, 10},
            {4, 9, 12, 16},
            {7, 8, 11},
            {13, 14},
            {15}
    };
    private static final int[] ACCENTS = {0xFFE06C75, 0xFF56B6C2, 0xFF7BD88F, 0xFFC678DD, 0xFFFFC857};

    private static final int PANEL_W = 478;
    private static final int PANEL_H = 268;
    private static final int CARD_W = 140;
    private static final int CARD_H = 92;
    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private int hovered = -1;

    public AwakenScreen() {
        super(Text.literal("武魂觉醒"));
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 14f) / PANEL_W, (this.height - 14f) / PANEL_H));
        uiScale = Math.max(0.5f, uiScale);
        originX = Math.round((this.width - PANEL_W * uiScale) / 2.0f);
        originY = Math.round((this.height - PANEL_H * uiScale) / 2.0f);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void removed() {
        super.removed();
        if (this.client == null || !(this.client.currentScreen instanceof AwakenRollScreen)) {
            DouluoUiClient.sendDialogClose();
        }
    }

    private static int cardX(int i) {
        if (i < 3) {
            return 21 + i * (CARD_W + 8);
        }
        int j = i - 3;
        // 第二排 2 张卡整体居中：(478 - (2*140+8)) / 2 = 95
        return (PANEL_W - (2 * CARD_W + 8)) / 2 + j * (CARD_W + 8);
    }

    private static int cardY(int i) {
        return i < 3 ? 52 : 158;
    }

    private void choose(int idx) {
        int dir = idx + 1;
        try {
            if (this.client != null && this.client.player != null) {
                this.client.player.networkHandler.sendChatCommand("trigger dl_trigger set " + dir);
            }
        } catch (Throwable ignored) {
        }
        if (this.client != null) {
            this.client.setScreen(new AwakenRollScreen(dir));
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fill(0, 0, this.width, this.height, 0xB8060C18);
        float lx = (mouseX - originX) / uiScale;
        float ly = (mouseY - originY) / uiScale;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        // 面板底与边框（与魂师面板同一套金蓝风格）
        context.fill(-3, 3, PANEL_W + 4, PANEL_H + 4, 0x66000000);
        drawVerticalGradient(context, 0, 0, PANEL_W, PANEL_H, 0xF2182742, 0xF20A1120);
        context.drawBorder(0, 0, PANEL_W, PANEL_H, 0xFFD9B45A);
        context.drawBorder(3, 3, PANEL_W - 6, PANEL_H - 6, 0x885EA8E0);
        context.fill(5, 5, PANEL_W - 5, 31, 0xCC152A46);
        context.fill(5, 30, PANEL_W - 5, 31, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "◈  武 魂 觉 醒 · 选 择 你 的 道 路  ◈", PANEL_W / 2, 11, 0xFFFFD86B);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "武魂终生不可更改 —— 方向决定武魂池，具体武魂由命运抽奖决定", PANEL_W / 2, 38, 0xFFB8CBE0);

        hovered = -1;
        for (int i = 0; i < 5; i++) {
            int x = cardX(i);
            int y = cardY(i);
            boolean hov = lx >= x && lx <= x + CARD_W && ly >= y && ly <= y + CARD_H;
            if (hov) {
                hovered = i;
            }
            int accent = ACCENTS[i];
            context.fill(x, y, x + CARD_W, y + CARD_H, hov ? 0xFF1E3A63 : 0xCC12233C);
            context.drawBorder(x, y, CARD_W, CARD_H, hov ? 0xFFFFE28A : accent);
            context.fill(x, y, x + 4, y + CARD_H, accent);
            // 标题
            context.drawTextWithShadow(this.textRenderer, DIR_NAMES[i], x + 12, y + 9, hov ? 0xFFFFFFFF : accent);
            // 标签
            context.drawTextWithShadow(this.textRenderer, DIR_TAGS[i], x + 12, y + 23, 0xFFB8CBE0);
            // 描述（自动换行到卡片宽度）
            var lines = this.textRenderer.wrapLines(Text.literal(DIR_DESC[i]), CARD_W - 22);
            int dy = y + 38;
            for (var l : lines) {
                if (dy > y + CARD_H - 20) break;
                context.drawText(this.textRenderer, l, x + 12, dy, 0xFFEAF6FF, false);
                dy += 10;
            }
            // 武魂池
            StringBuilder sb = new StringBuilder("武魂池：");
            int[] pool = DIR_POOLS[i];
            for (int k = 0; k < pool.length; k++) {
                if (k > 0) sb.append(" / ");
                sb.append(DouluoUiClient.WUHUN_NAMES[pool[k]]);
                if (sb.length() > 34 && k < pool.length - 1) {
                    sb.append("…");
                    break;
                }
            }
            context.drawTextWithShadow(this.textRenderer, sb.toString(), x + 12, y + CARD_H - 14, 0xFF9FB4C8);
        }

        context.drawCenteredTextWithShadow(this.textRenderer,
                "点击方向卡片开始转动武魂转盘 ｜ ESC 关闭 ｜ 也可右键圣魂村「武魂觉醒师」再次打开", PANEL_W / 2, PANEL_H - 13, 0xFF97A9BD);
        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && hovered >= 0) {
            choose(hovered);
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode >= org.lwjgl.glfw.GLFW.GLFW_KEY_1 && keyCode <= org.lwjgl.glfw.GLFW.GLFW_KEY_5) {
            choose(keyCode - org.lwjgl.glfw.GLFW.GLFW_KEY_1);
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    static void drawVerticalGradient(DrawContext context, int x, int y, int w, int h, int top, int bottom) {
        int bands = Math.max(1, h / 4);
        for (int i = 0; i < bands; i++) {
            float t = i / (float) Math.max(1, bands - 1);
            int color = lerpColor(top, bottom, t);
            int y0 = y + h * i / bands;
            int y1 = y + h * (i + 1) / bands;
            context.fill(x, y0, x + w, y1, color);
        }
    }

    static int lerpColor(int a, int b, float t) {
        int aa = (a >>> 24) & 0xFF, ar = (a >>> 16) & 0xFF, ag = (a >>> 8) & 0xFF, ab = a & 0xFF;
        int ba = (b >>> 24) & 0xFF, br = (b >>> 16) & 0xFF, bg = (b >>> 8) & 0xFF, bb = b & 0xFF;
        int ca = (int) (aa + (ba - aa) * t);
        int cr = (int) (ar + (br - ar) * t);
        int cg = (int) (ag + (bg - ag) * t);
        int cb = (int) (ab + (bb - ab) * t);
        return (ca << 24) | (cr << 16) | (cg << 8) | cb;
    }
}