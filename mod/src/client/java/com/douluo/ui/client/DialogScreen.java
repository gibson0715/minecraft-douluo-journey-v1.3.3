package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.ClickEvent;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;

import java.util.ArrayList;
import java.util.List;

/**
 * v1.3.4 视觉小说式统一交互界面：
 * 服务端 DialogBridge 把数据包原本 tellraw 的一整段交互（标题 + 说明文字 + 可点按钮）打包发来，
 * 这里用「左侧角色铭牌/立绘位 + 右侧剧情文本 + 底部选项按钮」的视觉小说布局展示。
 * 支持：鼠标点击、数字键 1~9 快捷选择、滚轮滚动、ESC 关闭；关闭时通知服务端解除对话无敌。
 */
public class DialogScreen extends Screen {
    private static final float PANEL_W = 840f;
    private static final float PANEL_H = 460f;
    private static final int HEADER_H = 48;
    private static final int LEFT_W = 228;
    private static final int RIGHT_X = 264;
    private static final int RIGHT_W = 558;
    private static final int PAD_BOTTOM = 22;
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
    private String speaker = "斗罗大陆";
    private String speakerRole = "剧情交互";
    /** v27：识别数据包「武魂觉醒」菜单 → 直接切到专属的卡片式觉醒界面（AwakenScreen）。 */
    private boolean awakenMenu = false;
    /** v49：角色立绘贴图（来自 PortraitLibrary；null 时回退为首字菱形徽记）。 */
    private Identifier portrait;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private float panelH = 460f;
    private float contentH;
    private float viewH;
    private float scroll;
    private float maxScroll;
    private float bodyW;
    private float bodyTopLogical;
    private Item hovered;
    private final long openedAtMs = System.currentTimeMillis();

    public DialogScreen(List<Text> lines) {
        super(Text.literal("斗罗大陆"));
        List<Text> copy = new ArrayList<>();
        for (Text t : lines) {
            if (t == null || t.getString().trim().isEmpty()) {
                continue;
            }
            copy.add(t);
        }
        // 首行形如 "===== 标题 =====" 的抽出来做标题 / 说话人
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
        parseSpeaker(title);
        portrait = PortraitLibrary.resolve(title, speaker);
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

    private void parseSpeaker(String t) {
        if (t == null || t.isEmpty()) {
            return;
        }
        int i = t.lastIndexOf('·');
        if (i > 0 && i < t.length() - 1) {
            speakerRole = t.substring(0, i).trim();
            speaker = t.substring(i + 1).trim();
        } else {
            speaker = t.trim();
            speakerRole = "剧情交互";
        }
        if (speaker.length() > 9) {
            speaker = speaker.substring(0, 9);
        }
    }

    private char sealChar() {
        String s = speaker == null ? "" : speaker.trim();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (Character.isLetterOrDigit(c) || c >= 0x4E00) {
                return c;
            }
        }
        return '魂';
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
     * 同一行 tellraw 里带多个可点按钮时拆成各自独立的按钮行，避免只有第一个按钮生效。
     */
    private void addLine(Text t) {
        if (countClicks(t) <= 1) {
            items.add(makeItem(t));
            return;
        }
        List<Item> parts = new ArrayList<>();
        StringBuilder plain = new StringBuilder();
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

    private static String ownText(Text t) {
        return t.copyContentOnly().getString();
    }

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
        bodyW = RIGHT_W - 16;
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / PANEL_W, (this.height - 12f) / 360f));
        uiScale = Math.max(0.45f, uiScale);
        buttons.clear();
        for (Item it : items) {
            it.wrapped.clear();
            int w = Math.max(60, (int) (it.click ? bodyW - 38 : bodyW - 8));
            it.wrapped.addAll(this.textRenderer.wrapLines(it.text, w));
            if (it.wrapped.isEmpty()) {
                it.wrapped.add(Text.empty().asOrderedText());
            }
        }
        bodyTopLogical = HEADER_H + 8;
        relayout();
        scroll = 0;
        hovered = null;
    }

    private void relayout() {
        float maxBodyH = Math.max(40f, (this.height - 12f) / uiScale - bodyTopLogical - PAD_BOTTOM);
        float y = 0f;
        buttons.clear();
        for (Item it : items) {
            int n = Math.max(1, it.wrapped.size());
            it.height = it.click ? (n * LINE_H + 17) : (n * LINE_H + 5);
            it.top = y;
            y += it.height;
            if (it.click) {
                buttons.add(it);
            }
        }
        contentH = y;
        viewH = Math.min(contentH, maxBodyH);
        panelH = Math.max(360f, Math.min(PANEL_H, bodyTopLogical + viewH + PAD_BOTTOM));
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
    public void removed() {
        super.removed();
        DouluoUiClient.sendDialogClose();
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        // ---------- 视觉小说式背景：暗色渐变 + 光晕带 ----------
        drawVerticalGradient(context, 0, 0, this.width, this.height, 0xF2080E1C, 0xF2050812);
        long now = System.currentTimeMillis();
        float pulse = 0.5f + 0.5f * (float) Math.sin((now - openedAtMs) / 900.0);
        int glow = 0x10 + (int) (pulse * 0x10);
        context.fill(0, 0, this.width, 110, (glow << 24) | 0x2A4F86);
        context.fill(0, this.height - 120, this.width, this.height, (glow << 24) | 0x1A2F5A);

        float lx = (mouseX - originX) / uiScale;
        float ly = (mouseY - originY) / uiScale;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        int pw = Math.round(PANEL_W);
        int ph = Math.round(panelH);

        // ---------- 面板外框 ----------
        context.fill(-4, 4, pw + 5, ph + 5, 0x88000000);
        drawVerticalGradient(context, 0, 0, pw, ph, 0xF1162744, 0xF2081020);
        context.drawBorder(0, 0, pw, ph, 0xFFD9B45A);
        context.drawBorder(3, 3, pw - 6, ph - 6, 0x775EA8E0);
        drawCorner(context, 0, 0, 1, 1);
        drawCorner(context, pw, 0, -1, 1);
        drawCorner(context, 0, ph, 1, -1);
        drawCorner(context, pw, ph, -1, -1);
        // 左侧与右侧分隔
        context.fill(LEFT_W + 16, 14, LEFT_W + 17, ph - 14, 0x55D9B45A);

        // ---------- 左侧：角色/章节立绘卡 ----------
        int cardX = 16;
        int cardY = 16;
        int cardW = LEFT_W;
        int cardH = ph - 32;
        drawVerticalGradient(context, cardX, cardY, cardW, cardH, 0xE8223D66, 0xE80D1830);
        context.drawBorder(cardX, cardY, cardW, cardH, 0xFFB78B3C);
        context.drawBorder(cardX + 3, cardY + 3, cardW - 6, cardH - 6, 0x445EA8E0);

        int sealCx = cardX + cardW / 2;
        String sp = clip(speaker, this.textRenderer, cardW - 24);
        String role = clip(speakerRole, this.textRenderer, cardW - 24);
        if (portrait != null) {
            // v49：角色立绘（Boss 图库 / 武魂图库 / 网上检索动画截图裁切，440×368 → 220×184）
            int imgX = cardX + 4;
            int imgY = cardY + 4;
            int imgW = cardW - 8;
            int imgH = 184;
            context.fill(imgX - 1, imgY - 1, imgX + imgW + 1, imgY + imgH + 1, 0xFF091120);
            context.drawTexture(portrait, imgX, imgY, imgW, imgH, 0f, 0f, 440, 368, 440, 368);
            context.drawBorder(imgX - 1, imgY - 1, imgW + 2, imgH + 2, 0xFFD9B45A);
            context.fill(imgX, imgY + imgH - 16, imgX + imgW, imgY + imgH, 0x88081020);
            context.drawCenteredTextWithShadow(this.textRenderer, "◆ 对 话 ◆", sealCx, imgY + imgH - 11, 0xFFFFE9A8);
            // 角色名 / 身份
            context.drawCenteredTextWithShadow(this.textRenderer, sp, sealCx, cardY + 197, COL_GOLD);
            context.drawCenteredTextWithShadow(this.textRenderer, role, sealCx, cardY + 213, 0xFF9FD4FF);
            context.fill(cardX + 24, cardY + 229, cardX + cardW - 24, cardY + 230, 0x66D9B45A);
            context.drawCenteredTextWithShadow(this.textRenderer, "◈ 剧情交互 ◈", sealCx, cardY + 238, 0xFF8FB7E8);
            context.drawCenteredTextWithShadow(this.textRenderer, "右键交互 · 剧情进行中", sealCx, cardY + cardH - 22, 0xFF7189A8);
        } else {
            int sealCy = cardY + 96;
            int sealR = 56;
            drawDiamond(context, sealCx, sealCy, sealR + 9, 0x33FFE29A);
            drawDiamond(context, sealCx, sealCy, sealR + 4, 0xBBFFD86B);
            drawDiamond(context, sealCx, sealCy, sealR, 0xFF162D52);
            // 中心大字（角色名首字）
            String seal = String.valueOf(sealChar());
            var m2 = context.getMatrices();
            m2.push();
            m2.translate(sealCx - 24, sealCy - 30, 0f);
            m2.scale(4.0f, 4.0f, 1.0f);
            context.drawTextWithShadow(this.textRenderer, seal, 0, 0, 0xFFFFE9A8);
            m2.pop();

            // 角色名 / 身份
            context.drawCenteredTextWithShadow(this.textRenderer, sp, sealCx, cardY + 184, COL_GOLD);
            context.drawCenteredTextWithShadow(this.textRenderer, role, sealCx, cardY + 200, 0xFF9FD4FF);
            context.fill(cardX + 24, cardY + 218, cardX + cardW - 24, cardY + 219, 0x66D9B45A);
            context.drawCenteredTextWithShadow(this.textRenderer, "◆ 对 话 ◆", sealCx, cardY + 229, 0xFF8FB7E8);
            // 底部装饰文字
            context.drawCenteredTextWithShadow(this.textRenderer, "右键交互 · 剧情进行中", sealCx, cardY + cardH - 26, 0xFF7189A8);
        }

        // ---------- 右侧：标题栏 ----------
        int rx = RIGHT_X;
        int rw = RIGHT_W;
        context.drawTextWithShadow(this.textRenderer, "◈  " + clip(title, this.textRenderer, rw - 90), rx, 18, COL_GOLD);
        context.drawTextWithShadow(this.textRenderer, "ESC 离开", rx + rw - 58, 18, COL_DIM);
        context.fill(rx, 36, rx + rw, 37, 0x66D9B45A);

        // ---------- 右侧内容区（可滚动，裁剪） ----------
        int clipLeft = Math.round(originX + (rx - 2) * uiScale);
        int clipRight = Math.round(originX + (rx + rw + 2) * uiScale);
        int clipTop = Math.round(originY + (bodyTopLogical - 2) * uiScale);
        int clipBottom = Math.round(originY + (bodyTopLogical + viewH + 2) * uiScale);
        context.enableScissor(clipLeft, clipTop, clipRight, clipBottom);

        hovered = null;
        int choiceIdx = 0;
        for (Item it : items) {
            float topY = bodyTopLogical + it.top - scroll;
            if (topY + it.height < bodyTopLogical - 2 || topY > bodyTopLogical + viewH + 2) {
                if (it.click) {
                    choiceIdx++;
                }
                continue;
            }
            if (it.click) {
                choiceIdx++;
                int bx = rx;
                int bw = Math.round(bodyW);
                int by = Math.round(topY);
                int bh = Math.round(it.height);
                boolean inView = ly >= bodyTopLogical && ly <= bodyTopLogical + viewH;
                boolean hov = inView && lx >= bx && lx <= bx + bw && ly >= topY && ly <= topY + it.height;
                if (hov) {
                    hovered = it;
                }
                context.fill(bx, by, bx + bw, by + bh, hov ? 0xFF2C4D7E : 0xD0182E52);
                context.drawBorder(bx, by, bw, bh, hov ? 0xFFFFE29A : 0xFFD9B45A);
                context.fill(bx, by, bx + 4, by + bh, hov ? 0xFFFFE29A : 0xFFD9B45A);
                // 选项编号徽记
                context.fill(bx + 10, by + 5, bx + 28, by + bh - 5, 0xCC0D1B33);
                context.drawCenteredTextWithShadow(this.textRenderer, String.valueOf(Math.min(9, choiceIdx)),
                        bx + 19, by + bh / 2 - 4, hov ? 0xFFFFE9A8 : 0xFFB9D4F4);
                float ty = topY + 8.5f;
                for (OrderedText ot : it.wrapped) {
                    context.drawText(this.textRenderer, ot, bx + 34, Math.round(ty), COL_TEXT, false);
                    ty += LINE_H;
                }
            } else {
                float ty = topY + 2f;
                for (OrderedText ot : it.wrapped) {
                    context.drawText(this.textRenderer, ot, rx + 4, Math.round(ty), COL_TEXT, false);
                    ty += LINE_H;
                }
            }
        }
        context.disableScissor();

        // ---------- 滚动条 ----------
        if (maxScroll > 0.5f) {
            int sx = rx + rw - 5;
            int trackTop = Math.round(bodyTopLogical);
            int trackH = Math.round(viewH);
            context.fill(sx, trackTop, sx + 3, trackTop + trackH, 0x66000000);
            int thumbH = Math.max(16, (int) (trackH * viewH / Math.max(1f, contentH)));
            int thumbY = trackTop + (int) ((trackH - thumbH) * (scroll / maxScroll));
            context.fill(sx, thumbY, sx + 3, thumbY + thumbH, 0xFFD9B45A);
        }

        // ---------- 底部提示 ----------
        String hint;
        if (buttons.isEmpty()) {
            hint = "按 ESC 离开对话";
        } else {
            hint = "点击选项，或按 1~" + Math.min(9, buttons.size()) + " 选择 ｜ 滚轮翻页 ｜ ESC 离开"
                    + (maxScroll > 0.5f ? " ｜ 还有更多内容" : "");
        }
        context.drawCenteredTextWithShadow(this.textRenderer, hint, rx + rw / 2, ph - 13, COL_DIM);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private static String clip(String s, net.minecraft.client.font.TextRenderer tr, int maxW) {
        if (s == null) {
            return "";
        }
        if (tr.getWidth(s) <= maxW) {
            return s;
        }
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            if (tr.getWidth(b.toString() + s.charAt(i) + "…") > maxW) {
                break;
            }
            b.append(s.charAt(i));
        }
        return b + "…";
    }

    private static void drawDiamond(DrawContext context, int cx, int cy, int r, int color) {
        for (int dy = -r; dy <= r; dy++) {
            int half = r - Math.abs(dy);
            context.fill(cx - half, cy + dy, cx + half + 1, cy + dy + 1, color);
        }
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
        // v27：在觉醒方向菜单里点了某个方向 → 立刻打开抽奖界面（转盘 → 减速定格 → 揭晓结果）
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