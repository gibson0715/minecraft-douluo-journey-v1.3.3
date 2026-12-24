package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.ClickEvent;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Text;
import net.minecraft.util.math.MathHelper;

import java.util.ArrayList;
import java.util.List;

/**
 * v21 「聊天栏交互 → UI 界面」通用对话框：
 * 服务端 DialogBridge 把数据包原本 tellraw 的一整段交互（标题 + 说明文字 + 可点按钮）打包发来，
 * 这里用统一风格的面板展示：可滚动说明区 + 高亮按钮（整行可点），点击按钮即发送原来的 /trigger 或 /function 指令。
 * 支持：鼠标点击、数字键 1~9 快捷选择、滚轮上下滚动、ESC 关闭。
 */
public class DialogScreen extends Screen {
    private static final float PANEL_W = 520f;
    private static final int HEADER_H = 30;
    private static final int PAD_X = 18;
    private static final int PAD_BOTTOM = 16;
    private static final int LINE_H = 11;

    private static final int COL_GOLD = 0xFFFFD86B;
    private static final int COL_TEXT = 0xFFEAF6FF;
    private static final int COL_DIM = 0xFF97A9BD;

    private static final class Item {
        Text text;
        boolean click;
        String command;
        final List<OrderedText> wrapped = new ArrayList<>();
        float top;
        float height;
    }

    private final List<Item> items = new ArrayList<>();
    private final List<Item> buttons = new ArrayList<>();
    private String title = "提示";
    /** v27：识别数据包「武魂觉醒」菜单 → 直接切到专属的卡片式觉醒界面（AwakenScreen）。 */
    private boolean awakenMenu = false;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private float panelH = 120f;
    private float contentH;
    private float viewH;
    private float scroll;
    private float maxScroll;
    private float bodyW;
    private float bodyTopLogical = HEADER_H + 8;
    private Item hovered;

    public DialogScreen(List<Text> lines) {
        super(Text.literal("斗罗大陆"));
        List<Text> copy = new ArrayList<>();
        for (Text t : lines) {
            if (t == null || t.getString().trim().isEmpty()) {
                continue;
            }
            copy.add(t);
        }
        // 首行形如 "===== 标题 =====" 的抽出来做面板标题
        if (!copy.isEmpty()) {
            String s = copy.get(0).getString().trim();
            int a = 0;
            while (a < s.length() && s.charAt(a) == '=') {
                a++;
            }
            int b = s.length();
            while (b > a && (s.charAt(b - 1) == '=' || s.charAt(b - 1) == ' ')) {
                b--;
            }
            if (a >= 3 && b > a) {
                String t = s.substring(a, b).trim();
                if (!t.isEmpty()) {
                    title = t;
                }
                copy.remove(0);
            }
        }
        for (Text t : copy) {
            addLine(t);
        }
        // v27：数据包 awaken/menu 发出的菜单（标题「武魂觉醒」，按钮 /trigger dl_trigger set 1..5）
        if (title.contains("武魂觉醒")) {
            awakenMenu = true;
        } else {
            for (Item it : items) {
                if (it.click && parseAwakenDir(it.command) >= 1) {
                    awakenMenu = true;
                    break;
                }
            }
        }
    }

    /** 解析「/trigger dl_trigger set N」里的方向编号（1..5），不是该指令返回 -1。 */
    private static int parseAwakenDir(String cmd) {
        if (cmd == null) {
            return -1;
        }
        String c = cmd.trim();
        if (c.startsWith("/")) {
            c = c.substring(1);
        }
        c = c.replace("  ", " ").trim();
        if (!c.startsWith("trigger dl_trigger set ")) {
            return -1;
        }
        try {
            int n = Integer.parseInt(c.substring("trigger dl_trigger set ".length()).trim());
            return (n >= 1 && n <= 5) ? n : -1;
        } catch (Exception e) {
            return -1;
        }
    }

    /**
     * v22：同一行 tellraw 里带多个可点按钮时（如「[打开魂师面板][补领任务书][补领觉醒石]」、
     * 魂师面板与商店的多个选项），拆成各自独立的按钮行，避免只有第一个按钮生效。
     * 整行只有一个按钮时保持原样（按钮文字连同说明一起显示，如「[强攻系] 正面攻坚…」）。
     */
    private void addLine(Text t) {
        if (countClicks(t) <= 1) {
            items.add(makeItem(t));
            return;
        }
        List<Item> parts = new ArrayList<>();
        StringBuilder plain = new StringBuilder();
        // 根节点自带的文字（不含 siblings）若本身可点，单独成为一个按钮
        if (hasOwnClick(t)) {
            String own = ownText(t);
            if (!own.isEmpty()) {
                parts.add(makeItem(ownTextNode(t)));
            }
        } else {
            plain.append(ownText(t));
        }
        for (Text s : t.getSiblings()) {
            if (findClick(s) != null) {
                if (plain.length() > 0) {
                    parts.add(makeItem(Text.literal(plain.toString())));
                    plain.setLength(0);
                }
                parts.add(makeItem(s));
            } else {
                plain.append(s.getString());
            }
        }
        if (plain.length() > 0) {
            parts.add(makeItem(Text.literal(plain.toString())));
        }
        for (Item it : parts) {
            if (it.text.getString().trim().isEmpty()) {
                continue;
            }
            items.add(it);
        }
    }

    private Item makeItem(Text t) {
        Item it = new Item();
        it.text = t;
        ClickEvent ce = findClick(t);
        if (ce != null) {
            it.click = true;
            it.command = ce.getValue();
        }
        return it;
    }

    private static boolean hasOwnClick(Text t) {
        return t != null && t.getStyle() != null && t.getStyle().getClickEvent() != null;
    }

    private static int countClicks(Text t) {
        if (t == null) {
            return 0;
        }
        int n = hasOwnClick(t) ? 1 : 0;
        for (Text s : t.getSiblings()) {
            n += countClicks(s);
        }
        return n;
    }

    /** 取节点自身文字（不含 siblings）。 */
    private static String ownText(Text t) {
        return t.copyContentOnly().getString();
    }

    /** 复制节点自身（去掉 siblings，保留样式与 clickEvent）。 */
    private static Text ownTextNode(Text t) {
        net.minecraft.text.MutableText m = t.copyContentOnly();
        m.setStyle(t.getStyle());
        return m;
    }

    private static ClickEvent findClick(Text t) {
        if (t == null) {
            return null;
        }
        if (t.getStyle() != null && t.getStyle().getClickEvent() != null) {
            return t.getStyle().getClickEvent();
        }
        for (Text s : t.getSiblings()) {
            ClickEvent c = findClick(s);
            if (c != null) {
                return c;
            }
        }
        return null;
    }

    @Override
    protected void init() {
        bodyW = PANEL_W - 2 * PAD_X;
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / PANEL_W, (this.height - 12f) / 240f));
        uiScale = Math.max(0.5f, uiScale);
        buttons.clear();
        for (Item it : items) {
            it.wrapped.clear();
            int w = Math.max(60, (int) (it.click ? bodyW - 30 : bodyW - 8));
            it.wrapped.addAll(this.textRenderer.wrapLines(it.text, w));
            if (it.wrapped.isEmpty()) {
                it.wrapped.add(Text.empty().asOrderedText());
            }
        }
        relayout();
        scroll = 0;
        hovered = null;
    }

    private void relayout() {
        float maxBodyH = Math.max(40f, (this.height - 12f) / uiScale - HEADER_H - 8 - PAD_BOTTOM);
        float y = 0f;
        buttons.clear();
        for (Item it : items) {
            int n = Math.max(1, it.wrapped.size());
            it.height = it.click ? (n * LINE_H + 15) : (n * LINE_H + 4);
            it.top = y;
            y += it.height;
            if (it.click) {
                buttons.add(it);
            }
        }
        contentH = y;
        viewH = Math.min(contentH, maxBodyH);
        panelH = HEADER_H + 8 + viewH + PAD_BOTTOM;
        originX = Math.round((this.width - PANEL_W * uiScale) / 2.0f);
        originY = Math.round((this.height - panelH * uiScale) / 2.0f);
        maxScroll = Math.max(0f, contentH - viewH);
        scroll = MathHelper.clamp(scroll, 0f, maxScroll);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fill(0, 0, this.width, this.height, 0x99050A14);

        float lx = (mouseX - originX) / uiScale;
        float ly = (mouseY - originY) / uiScale;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        int pw = Math.round(PANEL_W);
        int ph = Math.round(panelH);

        // ---------- 面板底、边框、标题栏 ----------
        context.fill(-3, 3, pw + 4, ph + 4, 0x66000000);
        drawVerticalGradient(context, 0, 0, pw, ph, 0xF2182742, 0xF20B1222);
        context.drawBorder(0, 0, pw, ph, 0xFFD9B45A);
        context.drawBorder(3, 3, pw - 6, ph - 6, 0x885EA8E0);
        context.fill(5, 5, pw - 5, HEADER_H - 1, 0xCC152A46);
        context.fill(5, HEADER_H - 1, pw - 5, HEADER_H, 0xFFD9B45A);
        drawCorner(context, 0, 0, 1, 1);
        drawCorner(context, pw, 0, -1, 1);
        drawCorner(context, 0, ph, 1, -1);
        drawCorner(context, pw, ph, -1, -1);
        context.drawCenteredTextWithShadow(this.textRenderer, "◈  " + title + "  ◈", pw / 2, 9, COL_GOLD);
        context.drawTextWithShadow(this.textRenderer, "ESC 关闭", pw - 58, 10, COL_DIM);

        // ---------- 内容区（可滚动，剪裁到内容视口） ----------
        int clipLeft = Math.round(originX + 2);
        int clipRight = Math.round(originX + (PANEL_W - 2) * uiScale);
        int clipTop = Math.round(originY + bodyTopLogical * uiScale);
        int clipBottom = Math.round(originY + (bodyTopLogical + viewH) * uiScale);
        context.enableScissor(clipLeft, clipTop, clipRight, clipBottom);

        hovered = null;
        for (Item it : items) {
            float topY = bodyTopLogical + it.top - scroll;
            if (topY + it.height < bodyTopLogical - 1 || topY > bodyTopLogical + viewH + 1) {
                continue;
            }
            if (it.click) {
                int bx = PAD_X;
                int bw = Math.round(bodyW);
                int by = Math.round(topY);
                int bh = Math.round(it.height);
                boolean inView = ly >= bodyTopLogical && ly <= bodyTopLogical + viewH;
                boolean hov = inView && lx >= bx && lx <= bx + bw && ly >= topY && ly <= topY + it.height;
                if (hov) {
                    hovered = it;
                }
                context.fill(bx, by, bx + bw, by + bh, hov ? 0xFF23406E : 0xCC16294A);
                context.drawBorder(bx, by, bw, bh, hov ? 0xFFFFE28A : 0xFFD9B45A);
                context.fill(bx, by, bx + 3, by + bh, hov ? 0xFFFFE28A : 0xFFD9B45A);
                float ty = topY + 7.5f;
                for (OrderedText ot : it.wrapped) {
                    context.drawText(this.textRenderer, ot, bx + 14, Math.round(ty), COL_TEXT, false);
                    ty += LINE_H;
                }
            } else {
                float ty = topY + 2f;
                for (OrderedText ot : it.wrapped) {
                    context.drawText(this.textRenderer, ot, PAD_X + 3, Math.round(ty), COL_TEXT, false);
                    ty += LINE_H;
                }
            }
        }
        context.disableScissor();

        // ---------- 滚动条 ----------
        if (maxScroll > 0.5f) {
            int sx = pw - 9;
            int trackTop = Math.round(bodyTopLogical);
            int trackH = Math.round(viewH);
            context.fill(sx, trackTop, sx + 3, trackTop + trackH, 0x66000000);
            int thumbH = Math.max(16, (int) (trackH * viewH / Math.max(1f, contentH)));
            int thumbY = trackTop + (int) ((trackH - thumbH) * (scroll / maxScroll));
            context.fill(sx, thumbY, sx + 3, thumbY + thumbH, 0xFFD9B45A);
        }

        // ---------- 底部操作提示 ----------
        String hint;
        if (buttons.isEmpty()) {
            hint = "按 ESC 关闭";
        } else {
            hint = "点击按钮，或按数字键 1~" + Math.min(9, buttons.size()) + " 快捷选择 ｜ ESC 关闭 ｜ J 重开"
                    + (maxScroll > 0.5f ? " ｜ 滚轮滚动" : "");
        }
        context.drawCenteredTextWithShadow(this.textRenderer, hint, pw / 2, ph - 11, COL_DIM);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    /** v27：本对话框是否为数据包的「武魂觉醒」方向选择菜单。 */
    public boolean isAwakenMenu() {
        return awakenMenu;
    }

    private void activate(Item it) {
        if (it == null || it.command == null) {
            return;
        }
        int dir = parseAwakenDir(it.command);
        try {
            if (this.client != null && this.client.player != null) {
                String c = it.command.startsWith("/") ? it.command.substring(1) : it.command;
                this.client.player.networkHandler.sendChatCommand(c);
            }
        } catch (Throwable ignored) {
        }
        this.close();
        // v27：在觉醒方向菜单里点了某个方向 → 立刻打开抽奖界面（轮播 → 减速定格 → 揭晓结果）
        if (this.client != null && (awakenMenu || dir >= 1)) {
            if (dir >= 1) {
                this.client.setScreen(new AwakenRollScreen(dir));
            } else {
                this.client.setScreen(new AwakenScreen());
            }
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0 && hovered != null) {
            activate(hovered);
            return true;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double amount) {
        if (maxScroll > 0.5f) {
            scroll = MathHelper.clamp((float) (scroll - amount * 24.0), 0f, maxScroll);
            return true;
        }
        return super.mouseScrolled(mouseX, mouseY, amount);
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            this.close();
            return true;
        }
        if (keyCode >= org.lwjgl.glfw.GLFW.GLFW_KEY_1 && keyCode <= org.lwjgl.glfw.GLFW.GLFW_KEY_9) {
            int idx = keyCode - org.lwjgl.glfw.GLFW.GLFW_KEY_1;
            if (idx < buttons.size()) {
                activate(buttons.get(idx));
                return true;
            }
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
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

    private static void drawCorner(DrawContext context, int x, int y, int dx, int dy) {
        int len = 14;
        context.fill(Math.min(x, x + dx * len), y, Math.max(x, x + dx * len), y + 2, 0xFFD9B45A);
        context.fill(x, Math.min(y, y + dy * len), x + 2, Math.max(y, y + dy * len), 0xFFD9B45A);
    }
}