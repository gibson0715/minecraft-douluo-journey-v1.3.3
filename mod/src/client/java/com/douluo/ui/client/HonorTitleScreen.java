package com.douluo.ui.client;

import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;

/**
 * v32 荣耀封号册封界面（从魂师面板左侧「设置封号」按钮打开）：
 * - 达到 90 级并吸收第 9 魂环后可进入；
 * - 输入 1~4 个字的前缀（如「渐渐」），实时预览头顶称号「✦ 渐渐斗罗 ✦」；
 * - 确认后通过自定义封包发给服务端保存并同步给所有玩家，头顶立即显示流光称号牌；
 * - 支持修改与清除封号；全程 UI 操作，不打开聊天栏；
 * - 面板按窗口自适应缩放（与魂师面板一致），任何分辨率下都不会超出屏幕。
 */
public class HonorTitleScreen extends Screen {
    private static final int W = 380;
    private static final int H = 214;

    private final CultivatorScreen parent;
    private TextFieldWidget field;
    private ButtonWidget clearButton;
    private String error = "";
    private float uiScale = 1.0f;
    private float originX;
    private float originY;

    public HonorTitleScreen(CultivatorScreen parent) {
        super(Text.literal("荣耀封号"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        // 自适应缩放：保证 380×214 面板完整落在屏幕内（低分辨率/大 GUI 缩放也不溢出）
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / H));
        if (uiScale <= 0.01f) {
            uiScale = 0.01f;
        }
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - H * uiScale) / 2.0f;

        String current = HonorTitleClient.getSelfPrefix(client);
        field = new TextFieldWidget(this.textRenderer, 64, 76, 252, 20, Text.literal("输入封号前缀"));
        field.setMaxLength(16);
        field.setText(current == null ? "" : current);
        field.setSelectionStart(field.getText().length());
        field.setSelectionEnd(field.getText().length());
        field.setChangedListener(s -> error = "");
        this.addDrawableChild(field);
        this.setInitialFocus(field);

        this.addDrawableChild(ButtonWidget.builder(Text.literal("✦ 确认册封 ✦"), b -> submit())
                .dimensions(64, 148, 120, 20).build());
        clearButton = ButtonWidget.builder(Text.literal("清除封号"), b -> clear())
                .dimensions(196, 148, 120, 20).build();
        clearButton.active = current != null && !current.isEmpty();
        this.addDrawableChild(clearButton);
        this.addDrawableChild(ButtonWidget.builder(Text.literal("返回魂师面板"), b -> backToPanel())
                .dimensions(130, 176, 120, 20).build());
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    private double toLogicalX(double mouseX) {
        return (mouseX - originX) / uiScale;
    }

    private double toLogicalY(double mouseY) {
        return (mouseY - originY) / uiScale;
    }

    private void backToPanel() {
        if (client != null) {
            client.setScreen(parent);
        }
    }

    private void submit() {
        if (client == null) {
            return;
        }
        if (!HonorTitleClient.isEligible(client)) {
            error = "尚未满足条件：需达到 Lv.90 并吸收第 9 魂环";
            return;
        }
        String raw = field.getText();
        String clean = HonorTitleUtil.sanitizePrefix(raw);
        if (clean == null) {
            error = "格式不合法：仅支持 1~4 个汉字/字母/数字，不能含空格或符号";
            return;
        }
        if (clean.isEmpty()) {
            error = "请输入封号前缀，例如「渐渐」→ 渐渐斗罗";
            return;
        }
        HonorTitleClient.requestSet(client, clean);
        if (client.player != null) {
            client.player.playSound(SoundEvents.UI_BUTTON_CLICK.value(), 0.7f, 1.2f);
        }
        backToPanel();
    }

    private void clear() {
        if (client == null) {
            return;
        }
        HonorTitleClient.requestSet(client, "");
        backToPanel();
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_KP_ENTER) {
            submit();
            return true;
        }
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            backToPanel();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void close() {
        backToPanel();
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        return super.mouseClicked(toLogicalX(mouseX), toLogicalY(mouseY), button);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        return super.mouseReleased(toLogicalX(mouseX), toLogicalY(mouseY), button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double deltaX, double deltaY) {
        return super.mouseDragged(toLogicalX(mouseX), toLogicalY(mouseY), button, deltaX / uiScale, deltaY / uiScale);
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

        // 面板背景
        context.fill(-3, 3, W + 4, H + 4, 0x66000000);
        drawVerticalGradient(context, 0, 0, W, H, 0xF21A2B48, 0xF20B1222);
        context.drawBorder(0, 0, W, H, 0xFFD9B45A);
        context.drawBorder(3, 3, W - 6, H - 6, 0x885EA8E0);
        context.fill(5, 5, W - 5, 30, 0xCC152A46);
        context.fill(5, 29, W - 5, 30, 0xFFD9B45A);

        context.drawCenteredTextWithShadow(this.textRenderer, "✦  荣 耀 封 号  册 封  ✦", W / 2, 11, 0xFFFFD86B);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "达到 Lv.90 并吸收第九魂环后，可册封属于自己的荣耀称号",
                W / 2, 38, 0xFFB9CBE0);

        String current = HonorTitleClient.getSelfPrefix(client);
        String currentLine;
        if (current != null && !current.isEmpty()) {
            currentLine = "当前封号：✦ " + HonorTitleUtil.displayTitle(current) + " ✦";
        } else {
            currentLine = "当前封号：尚未册封";
        }
        context.drawCenteredTextWithShadow(this.textRenderer, currentLine, W / 2, 54,
                current != null && !current.isEmpty() ? 0xFFFFE9A8 : 0xFF8FA2B8);

        context.drawTextWithShadow(this.textRenderer, "封号前缀（1~4 个字）：", 64, 66, 0xFF9FD4FF);

        // 实时预览
        String input = field == null ? "" : field.getText();
        String clean = HonorTitleUtil.sanitizePrefix(input);
        if (clean == null) {
            context.drawCenteredTextWithShadow(this.textRenderer,
                    "预览：格式不合法（仅支持 1~4 个汉字/字母/数字）", W / 2, 104, 0xFFFF8A8A);
        } else if (clean.isEmpty()) {
            context.drawCenteredTextWithShadow(this.textRenderer,
                    "预览：输入「渐渐」→ 头顶称号「✦ 渐渐斗罗 ✦」", W / 2, 104, 0xFF8FA2B8);
        } else {
            Text preview = HonorTitleUtil.gradientTitle(HonorTitleUtil.displayTitle(clean), System.currentTimeMillis());
            context.drawCenteredTextWithShadow(this.textRenderer, preview, W / 2, 104, 0xFFFFFFFF);
        }
        context.drawCenteredTextWithShadow(this.textRenderer,
                "支持中英文与数字，不能含空格或特殊符号；封号会自动加上「斗罗」后缀",
                W / 2, 118, 0xFF7F94AA);

        // 错误 / 资格状态
        if (!error.isEmpty()) {
            context.drawCenteredTextWithShadow(this.textRenderer, error, W / 2, 132, 0xFFFF7A7A);
        } else if (HonorTitleClient.isEligible(client)) {
            context.drawCenteredTextWithShadow(this.textRenderer, "✓ 已满足册封条件", W / 2, 132, 0xFF9AD7B5);
        } else {
            context.drawCenteredTextWithShadow(this.textRenderer, "✘ 尚未满足册封条件（Lv.90 + 第 9 魂环）",
                    W / 2, 132, 0xFFFFB86B);
        }

        super.render(context, (int) lx, (int) ly, delta);
        matrices.pop();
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
}