package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/**
 * v27 武魂觉醒 · 抽奖页面：
 * 在 AwakenScreen 选定方向（发送 /trigger dl_trigger set 1..5）后立刻进入本界面，
 * 服务端在对应的方向武魂池中随机抽出一门武魂（dl_wuhun）并同步到客户端；
 * 这里先高速轮播该池内的武魂立绘，收到结果后逐步减速、定格在中奖武魂上，并弹出结果与「开启魂师生涯」按钮。
 */
public class AwakenRollScreen extends Screen {
    private static final int PANEL_W = 430;
    private static final int PANEL_H = 252;
    private static final int CARD = 120;
    private static final int BTN_W = 148;
    private static final int BTN_H = 20;
    private static final int BTN_X = (PANEL_W - BTN_W) / 2;
    private static final int BTN_Y = 212;

    private final int dir;          // 1..5
    private final int[] pool;
    private final java.util.Random rnd = new java.util.Random();

    private int cursor = 0;
    private long startMs = 0L;
    private long lastStepMs = 0L;
    private boolean resultKnown = false;
    private int resultId = -1;
    private int remainingSteps = 0;
    private int totalSteps = 1;
    private int stepInterval = 55;
    private boolean settled = false;
    private long settledMs = 0L;
    private boolean btnHover = false;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;

    public AwakenRollScreen(int dir) {
        super(Text.literal("武魂觉醒 · 抽奖"));
        this.dir = Math.max(1, Math.min(5, dir));
        this.pool = AwakenScreen.DIR_POOLS[this.dir - 1];
    }

    private static int indexOf(int[] arr, int v) {
        for (int i = 0; i < arr.length; i++) {
            if (arr[i] == v) return i;
        }
        return -1;
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 14f) / PANEL_W, (this.height - 14f) / PANEL_H));
        uiScale = Math.max(0.5f, uiScale);
        originX = Math.round((this.width - PANEL_W * uiScale) / 2.0f);
        originY = Math.round((this.height - PANEL_H * uiScale) / 2.0f);
        if (startMs == 0L) {
            startMs = System.currentTimeMillis();
            lastStepMs = startMs;
            cursor = rnd.nextInt(pool.length);
        }
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void tick() {
        super.tick();
        long now = System.currentTimeMillis();
        if (startMs == 0L) {
            startMs = now;
            lastStepMs = now;
        }
        MinecraftClient mc = this.client;
        if (!resultKnown) {
            int aw = mc == null ? 0 : ScoreUtil.get(mc, "dl_awakened");
            int w = mc == null ? 0 : ScoreUtil.get(mc, "dl_wuhun");
            if (aw == 1 && w >= 1) {
                int target = indexOf(pool, w);
                resultId = w;
                resultKnown = true;
                if (target < 0) {
                    // 极端情况（服务端给了池外的武魂）：直接展示结果
                    settled = true;
                    settledMs = now;
                    return;
                }
                int dist = (target - cursor + pool.length) % pool.length;
                if (dist == 0) dist = pool.length;
                totalSteps = 6 + dist;  // 收到结果后再转 6 步减速落地
                remainingSteps = totalSteps;
                lastStepMs = now;
                return;
            }
            if (now - startMs > 9000L) {
                // 同步超时的兜底：不谎报结果，提示玩家去面板查看
                resultKnown = true;
                resultId = -1;
                settled = true;
                settledMs = now;
                return;
            }
            if (now - lastStepMs >= 55L) {
                lastStepMs = now;
                cursor = (cursor + 1) % pool.length;
            }
            return;
        }
        if (settled) {
            return;
        }
        // 收到结果 → 逐步减速，最后定格在中奖武魂
        stepInterval = 55 + (totalSteps - remainingSteps) * 14;
        if (now - lastStepMs >= stepInterval) {
            lastStepMs = now;
            cursor = (cursor + 1) % pool.length;
            remainingSteps--;
            if (remainingSteps <= 0) {
                settled = true;
                settledMs = now;
                int t = indexOf(pool, resultId);
                if (t >= 0) cursor = t;
            }
        }
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long now = System.currentTimeMillis();
        context.fill(0, 0, this.width, this.height, 0xB8060C18);
        float lx = (mouseX - originX) / uiScale;
        float ly = (mouseY - originY) / uiScale;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        context.fill(-3, 3, PANEL_W + 4, PANEL_H + 4, 0x66000000);
        AwakenScreen.drawVerticalGradient(context, 0, 0, PANEL_W, PANEL_H, 0xF2182742, 0xF20A1120);
        context.drawBorder(0, 0, PANEL_W, PANEL_H, 0xFFD9B45A);
        context.drawBorder(3, 3, PANEL_W - 6, PANEL_H - 6, 0x885EA8E0);
        context.fill(5, 5, PANEL_W - 5, 31, 0xCC152A46);
        context.fill(5, 30, PANEL_W - 5, 31, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "◈  武魂觉醒 · 命运抽奖  ◈", PANEL_W / 2, 11, 0xFFFFD86B);

        int di = dir - 1;
        context.drawCenteredTextWithShadow(this.textRenderer,
                "方向：" + AwakenScreen.DIR_NAMES[di] + " · " + AwakenScreen.DIR_TAGS[di],
                PANEL_W / 2, 38, 0xFFB8CBE0);

        int curId = pool[Math.max(0, Math.min(pool.length - 1, cursor))];
        int cardX = (PANEL_W - CARD) / 2;
        int cardY = 52;
        // 卡片底与辉光边框（抽奖中闪烁，落定后金色加粗）
        int glow;
        if (settled && resultId >= 0) {
            glow = 0xFFFFE28A;
        } else {
            glow = ((now / 70L) % 2L == 0L) ? 0xFFFFE28A : 0xFF7FB6FF;
        }
        context.fill(cardX - 3, cardY - 3, cardX + CARD + 3, cardY + CARD + 3, 0xCC0D1A2E);
        context.drawBorder(cardX - 3, cardY - 3, CARD + 6, CARD + 6, glow);
        context.drawBorder(cardX - 1, cardY - 1, CARD + 2, CARD + 2, 0xFF16294A);
        if (curId >= 1 && curId < DouluoUiClient.WUHUN_NAMES.length) {
            Identifier tex = new Identifier("douluo", "textures/gui/wuhun_portrait_" + curId + ".png");
            context.drawTexture(tex, cardX + 4, cardY + 4, 0, 0, CARD - 8, CARD - 8, 128, 128);
        }
        // 当前滚动到的武魂名
        String curName = (curId >= 1 && curId < DouluoUiClient.WUHUN_NAMES.length)
                ? DouluoUiClient.WUHUN_NAMES[curId] : "？？？";
        context.drawCenteredTextWithShadow(this.textRenderer,
                settled && resultId >= 0 ? "「 " + curName + " 」" : curName,
                PANEL_W / 2, 176, settled && resultId >= 0 ? 0xFFFFD86B : 0xFFEAF6FF);

        if (settled) {
            if (resultId >= 1 && resultId < DouluoUiClient.WUHUN_NAMES.length) {
                context.drawCenteredTextWithShadow(this.textRenderer,
                        "★ 恭喜！你的本命武魂是 —— " + DouluoUiClient.WUHUN_NAMES[resultId] + " ★",
                        PANEL_W / 2, 189, 0xFFFFE28A);
                String desc = DouluoUiClient.WUHUN_DESC[resultId];
                var lines = this.textRenderer.wrapLines(Text.literal(desc), PANEL_W - 70);
                int dy = 201;
                for (int i = 0; i < Math.min(1, lines.size()); i++) {
                    context.drawCenteredTextWithShadow(this.textRenderer, lines.get(i), PANEL_W / 2, dy, 0xFFEAF6FF);
                }
                // 结果揭晓的闪光
                long t = now - settledMs;
                if (t >= 0 && t < 450) {
                    int a = (int) (120 * (1.0 - t / 450.0));
                    context.fill(0, 0, PANEL_W, PANEL_H, (a << 24) | 0x00FFE9C9);
                }
                btnHover = lx >= BTN_X && lx <= BTN_X + BTN_W && ly >= BTN_Y && ly <= BTN_Y + BTN_H;
                context.fill(BTN_X, BTN_Y, BTN_X + BTN_W, BTN_Y + BTN_H, btnHover ? 0xFF2A4E86 : 0xCC16294A);
                context.drawBorder(BTN_X, BTN_Y, BTN_W, BTN_H, btnHover ? 0xFFFFF2B0 : 0xFFD9B45A);
                context.drawCenteredTextWithShadow(this.textRenderer, "开启魂师生涯  →", PANEL_W / 2, BTN_Y + 6, 0xFFFFFFFF);
            } else {
                context.drawCenteredTextWithShadow(this.textRenderer,
                        "觉醒已完成，请按 C 打开魂师面板查看你的武魂", PANEL_W / 2, 192, 0xFFEAF6FF);
                btnHover = false;
            }
        } else {
            btnHover = false;
            context.drawCenteredTextWithShadow(this.textRenderer,
                    "命运正在抉择，请稍候…", PANEL_W / 2, 200, 0xFF97A9BD);
        }

        context.drawCenteredTextWithShadow(this.textRenderer,
                "按 G 召唤武魂 ｜ 按 C 打开魂师面板 ｜ ESC 关闭", PANEL_W / 2, PANEL_H - 13, 0xFF97A9BD);
        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && settled) {
            this.close();
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }
}