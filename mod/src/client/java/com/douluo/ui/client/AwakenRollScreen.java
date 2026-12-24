package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/**
 * v1.3.4 武魂觉醒 · 命运转盘：
 * 在 AwakenScreen 选定方向（发送 /trigger dl_trigger set 1..5）后进入本界面，
 * 服务端在对应方向武魂池随机抽出一门武魂（dl_wuhun）并同步；转盘先高速旋转，
 * 收到结果后减速并让指针停在对应扇区，揭晓结果后可点击「开启魂师生涯」。
 */
public class AwakenRollScreen extends Screen {
    private static final int PANEL_W = 520;
    private static final int PANEL_H = 500;
    private static final int CX = PANEL_W / 2;
    private static final int CY = 212;
    private static final int R_OUT = 152;
    private static final int R_IN = 102;
    private static final int BTN_W = 168;
    private static final int BTN_H = 24;
    private static final int BTN_X = (PANEL_W - BTN_W) / 2;
    private static final int BTN_Y = 446;
    private static final int[] SLICE_COLORS = {
            0xFFE06C75, 0xFF56B6C2, 0xFF7BD88F, 0xFFC678DD, 0xFFFFC857, 0xFF61AFEF
    };

    private final int dir;          // 1..5
    private final int[] pool;
    private final MinecraftClient mcRef = MinecraftClient.getInstance();

    private long startMs = 0L;
    private boolean resultKnown = false;
    private int resultId = -1;
    private int targetIdx = -1;
    private long resultKnownAt = 0L;
    private float wheelAngle = 0f;
    private boolean decelStarted = false;
    private float decelStartAngle = 0f;
    private long decelStartMs = 0L;
    private float finalAngle = 0f;
    private boolean settled = false;
    private long settledMs = 0L;
    private boolean btnHover = false;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;

    public AwakenRollScreen(int dir) {
        super(Text.literal("武魂觉醒 · 命运转盘"));
        this.dir = Math.max(1, Math.min(5, dir));
        this.pool = AwakenScreen.DIR_POOLS[this.dir - 1];
    }

    private static int indexOf(int[] arr, int v) {
        for (int i = 0; i < arr.length; i++) {
            if (arr[i] == v) return i;
        }
        return -1;
    }

    private static double mod(double v, double m) {
        double r = v % m;
        return r < 0 ? r + m : r;
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 14f) / PANEL_W, (this.height - 14f) / PANEL_H));
        uiScale = Math.max(0.45f, uiScale);
        originX = Math.round((this.width - PANEL_W * uiScale) / 2.0f);
        originY = Math.round((this.height - PANEL_H * uiScale) / 2.0f);
        if (startMs == 0L) {
            startMs = System.currentTimeMillis();
            wheelAngle = 0f;
        }
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void removed() {
        super.removed();
        DouluoUiClient.sendDialogClose();
    }

    @Override
    public void tick() {
        super.tick();
        long now = System.currentTimeMillis();
        if (startMs == 0L) {
            startMs = now;
        }
        MinecraftClient mc = this.client == null ? mcRef : this.client;
        if (!resultKnown) {
            if (now - startMs > 9000L) {
                resultKnown = true;
                resultId = -1;
                settled = true;
                settledMs = now;
                return;
            }
            int aw = mc == null ? 0 : ScoreUtil.get(mc, "dl_awakened");
            int w = mc == null ? 0 : ScoreUtil.get(mc, "dl_wuhun");
            if (aw == 1 && w >= 1) {
                resultKnown = true;
                resultId = w;
                resultKnownAt = now;
                targetIdx = indexOf(pool, w);
                if (targetIdx < 0) {
                    settled = true;
                    settledMs = now;
                    resultId = -1;
                    return;
                }
            }
        }
        // 匀速旋转（约 760°/s）；收到结果后至少再转 1.25s 才进入减速，避免秒停
        if (!settled) {
            long prev = lastTickMs == 0L ? now : lastTickMs;
            float dt = Math.min(0.08f, (now - prev) / 1000f);
            lastTickMs = now;
            if (!decelStarted) {
                float speed = resultKnown ? 820f : 620f;
                wheelAngle += speed * dt;
                if (resultKnown && now - resultKnownAt >= 1250L) {
                    decelStarted = true;
                    decelStartMs = now;
                    decelStartAngle = wheelAngle;
                    float slice = 360f / pool.length;
                    float base = -90f - targetIdx * slice;
                    float delta = (float) mod(base - wheelAngle, 360.0);
                    finalAngle = wheelAngle + 360f * 2f + delta;
                }
            } else {
                float t = Math.min(1f, (now - decelStartMs) / 2200f);
                float eased = 1f - (float) Math.pow(1f - t, 3.0);
                wheelAngle = decelStartAngle + (finalAngle - decelStartAngle) * eased;
                if (t >= 1f) {
                    settled = true;
                    settledMs = now;
                    wheelAngle = finalAngle;
                }
            }
        }
    }

    private long lastTickMs = 0L;

    private int currentIndex() {
        float slice = 360f / pool.length;
        int idx = (int) Math.floor(mod((-90f - wheelAngle) / slice, pool.length));
        return Math.max(0, Math.min(pool.length - 1, idx));
    }

    private String wuhunName(int id) {
        if (id >= 1 && id < DouluoUiClient.WUHUN_NAMES.length) {
            return DouluoUiClient.WUHUN_NAMES[id];
        }
        return "？？？";
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long now = System.currentTimeMillis();
        context.fill(0, 0, this.width, this.height, 0xC2050A16);
        float lx = (mouseX - originX) / uiScale;
        float ly = (mouseY - originY) / uiScale;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        // 面板
        context.fill(-3, 3, PANEL_W + 4, PANEL_H + 4, 0x66000000);
        AwakenScreen.drawVerticalGradient(context, 0, 0, PANEL_W, PANEL_H, 0xF2182742, 0xF20A1120);
        context.drawBorder(0, 0, PANEL_W, PANEL_H, 0xFFD9B45A);
        context.drawBorder(3, 3, PANEL_W - 6, PANEL_H - 6, 0x885EA8E0);
        context.fill(5, 5, PANEL_W - 5, 31, 0xCC152A46);
        context.fill(5, 30, PANEL_W - 5, 31, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "◈  武 魂 觉 醒 · 命 运 转 盘  ◈", PANEL_W / 2, 11, 0xFFFFD86B);
        int di = dir - 1;
        context.drawCenteredTextWithShadow(this.textRenderer,
                "方向：" + AwakenScreen.DIR_NAMES[di] + " · " + AwakenScreen.DIR_TAGS[di],
                PANEL_W / 2, 38, 0xFFB8CBE0);

        // 外圈底盘
        drawCircle(context, CX, CY, R_OUT + 8, 0xFF0A1424);
        drawCircle(context, CX, CY, R_OUT + 5, 0xFFD9B45A);
        drawCircle(context, CX, CY, R_OUT + 1, 0xFF12233C);
        drawCircle(context, CX, CY, R_OUT, 0xFF162B48);
        drawCircle(context, CX, CY, R_IN - 4, 0xFF0B1628);
        drawCircle(context, CX, CY, R_IN - 7, 0xFF10213A);

        // 扇形彩色环带（指针固定在正上方）
        int n = pool.length;
        float slice = 360f / n;
        int topIdx = currentIndex();
        int segments = 180;
        for (int s = 0; s < segments; s++) {
            double deg = s * (360.0 / segments);
            double rad = Math.toRadians(deg);
            float local = (float) mod(deg - wheelAngle, 360.0);
            int si = Math.max(0, Math.min(n - 1, (int) Math.floor(local / slice)));
            int col = SLICE_COLORS[si % SLICE_COLORS.length];
            if (si == topIdx && !settled) {
                col = brighten(col, 0.25f);
            }
            int px = CX + (int) Math.round(Math.cos(rad) * (R_OUT - 14));
            int py = CY + (int) Math.round(Math.sin(rad) * (R_OUT - 14));
            context.fill(px - 3, py - 3, px + 4, py + 4, col);
        }
        // 扇区分割线
        for (int i = 0; i < n; i++) {
            double deg = wheelAngle + (i - 0.5f) * slice;
            double rad = Math.toRadians(deg);
            for (int r = R_IN + 2; r <= R_OUT - 2; r += 4) {
                int px = CX + (int) Math.round(Math.cos(rad) * r);
                int py = CY + (int) Math.round(Math.sin(rad) * r);
                context.fill(px - 1, py - 1, px + 2, py + 2, 0xFFFFE9A8);
            }
        }

        // 每个扇区上的武魂头像
        for (int i = 0; i < n; i++) {
            double deg = wheelAngle + i * slice;
            double rad = Math.toRadians(deg);
            int id = pool[i];
            int ix = CX + (int) Math.round(Math.cos(rad) * (R_OUT - 14)) - 13;
            int iy = CY + (int) Math.round(Math.sin(rad) * (R_OUT - 14)) - 13;
            context.fill(ix - 2, iy - 2, ix + 28, iy + 28, 0xCC081221);
            context.drawBorder(ix - 2, iy - 2, 30, 30, 0xFFD9B45A);
            Identifier tex = new Identifier("douluo", "textures/gui/wuhun_portrait_" + id + ".png");
            context.drawTexture(tex, ix, iy, 0, 0, 26, 26, 128, 128);
        }

        // 中心轮毂
        drawCircle(context, CX, CY, 58, 0xFFD9B45A);
        drawCircle(context, CX, CY, 55, 0xFF0D1A2E);
        drawCircle(context, CX, CY, 50, 0xFF152B4A);
        context.drawCenteredTextWithShadow(this.textRenderer, settled ? "本 命 武 魂" : "命 运 指 针", CX, CY - 34, 0xFFB8CBE0);
        String hubName = settled && resultId >= 1 ? wuhunName(resultId) : wuhunName(pool[topIdx]);
        context.drawCenteredTextWithShadow(this.textRenderer, "「" + hubName + "」", CX, CY - 8, 0xFFFFE28A);
        context.drawCenteredTextWithShadow(this.textRenderer, AwakenScreen.DIR_NAMES[di], CX, CY + 14, 0xFF9FD4FF);

        // 顶部指针
        context.fill(CX - 2, CY - R_OUT - 24, CX + 3, CY - R_OUT + 2, 0xFF9E7A2E);
        for (int row = 0; row < 15; row++) {
            int half = Math.min(11, row);
            context.fill(CX - half, CY - R_OUT - 16 + row, CX + half + 1, CY - R_OUT - 15 + row,
                    row < 4 ? 0xFFFFF2B0 : 0xFFFFD86B);
        }

        // 结果区
        if (settled) {
            if (resultId >= 1 && resultId < DouluoUiClient.WUHUN_NAMES.length) {
                context.drawCenteredTextWithShadow(this.textRenderer,
                        "★ 恭喜！你的本命武魂是 —— " + DouluoUiClient.WUHUN_NAMES[resultId] + " ★",
                        PANEL_W / 2, 386, 0xFFFFE28A);
                String desc = DouluoUiClient.WUHUN_DESC[resultId];
                var lines = this.textRenderer.wrapLines(Text.literal(desc), PANEL_W - 90);
                if (!lines.isEmpty()) {
                    context.drawCenteredTextWithShadow(this.textRenderer, lines.get(0), PANEL_W / 2, 402, 0xFFEAF6FF);
                }
                if (lines.size() > 1) {
                    context.drawCenteredTextWithShadow(this.textRenderer, lines.get(1), PANEL_W / 2, 415, 0xFFEAF6FF);
                }
                long t = now - settledMs;
                if (t >= 0 && t < 480) {
                    int a = (int) (110 * (1.0 - t / 480.0));
                    context.fill(0, 0, PANEL_W, PANEL_H, (a << 24) | 0x00FFE9C9);
                }
                btnHover = lx >= BTN_X && lx <= BTN_X + BTN_W && ly >= BTN_Y && ly <= BTN_Y + BTN_H;
                context.fill(BTN_X, BTN_Y, BTN_X + BTN_W, BTN_Y + BTN_H, btnHover ? 0xFF2A4E86 : 0xCC16294A);
                context.drawBorder(BTN_X, BTN_Y, BTN_W, BTN_H, btnHover ? 0xFFFFF2B0 : 0xFFD9B45A);
                context.drawCenteredTextWithShadow(this.textRenderer, "开启魂师生涯  →", PANEL_W / 2, BTN_Y + 8, 0xFFFFFFFF);
            } else {
                context.drawCenteredTextWithShadow(this.textRenderer,
                        "觉醒已完成，请按 C 打开魂师面板查看你的武魂", PANEL_W / 2, 404, 0xFFEAF6FF);
                btnHover = false;
            }
        } else {
            btnHover = false;
            context.drawCenteredTextWithShadow(this.textRenderer,
                    "命运转盘正在抉择，请稍候…", PANEL_W / 2, 404, 0xFF97A9BD);
        }

        context.drawCenteredTextWithShadow(this.textRenderer,
                "按 G 召唤武魂 ｜ 按 C 打开魂师面板 ｜ ESC 关闭", PANEL_W / 2, PANEL_H - 13, 0xFF97A9BD);
        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private static void drawCircle(DrawContext context, int cx, int cy, int r, int color) {
        for (int dy = -r; dy <= r; dy += 2) {
            int half = (int) Math.sqrt(Math.max(0, r * r - dy * dy));
            context.fill(cx - half, cy + dy, cx + half + 1, cy + dy + 2, color);
        }
    }

    private static int brighten(int color, float amt) {
        int a = (color >>> 24) & 0xFF;
        int rr = Math.min(255, (int) (((color >>> 16) & 0xFF) + 255 * amt));
        int gg = Math.min(255, (int) (((color >>> 8) & 0xFF) + 255 * amt));
        int bb = Math.min(255, (int) ((color & 0xFF) + 255 * amt));
        return (a << 24) | (rr << 16) | (gg << 8) | bb;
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