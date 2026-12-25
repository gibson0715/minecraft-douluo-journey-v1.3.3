package com.douluo.ui.client;

import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.CharacterVisitor;
import net.minecraft.text.ClickEvent;
import net.minecraft.text.MutableText;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Style;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * V1.3.5 视觉小说对话界面（Duelcraft 结构借鉴 + 需求规格）：
 *  - 世界不暂停、镜头保持游戏内视角，不绘制全屏遮罩；
 *  - 屏幕顶部/底部各一条 8% 高的纯黑边；
 *  - 左下磨砂玻璃面板显示说话人与正文，正文 45 字/秒逐字显示（F / Ctrl 快进）；
 *  - 正文显示完后 0.05s 开始，右侧 200–300px 宽的选项按钮每隔 0.08s 依次滑入；
 *  - 支持多页多说话人（===== 标题 ===== 分段）、H 历史、A 自动、F 快进、1–9 数字键、ESC 离开；
 *  - 角色立绘保留在左下玻璃面板上方的小画框内；没有立绘时自动省略；
 *  - 选项点击走服务端会话校验（sessionId + optionIndex），一次性选项由服务端去重；
 *  - 对话内打开商城后关闭商城，可恢复原对话页与已选状态并回到原节点。
 */
public class DialogScreen extends Screen {
    public static final float CHARS_PER_SECOND = 45f;
    public static final long OPTION_START_DELAY_MS = 50L;
    public static final long OPTION_STAGGER_MS = 80L;
    public static final long OPTION_SLIDE_MS = 170L;
    private static final long AUTO_ADVANCE_MS = 800L;
    private static final float FAST_MULTIPLIER = 4.0f;
    private static final int LINE_H = 11;
    private static final int OPTION_GAP = 6;
    private static final int BODY_PAD = 14;

    private static final int COL_TEXT = 0xFFE8EEF7;
    private static final int COL_SPEAKER = 0xFFFFD98A;
    private static final int COL_SUB = 0xFF8FB8E8;
    private static final int COL_HINT = 0xFF8CA0BC;
    private static final int COL_GOLD = 0xFFD9B45A;

    /** 恢复/重开对话用快照：商城返回原节点、按 J 重开上次对话。 */
    public static final class Snapshot {
        public final int sessionId;
        public final int flags;
        public final int pageIndex;
        public final List<Text> lines;
        public final Set<Integer> usedOptions;
        public final long createdAtMs;

        public Snapshot(int sessionId, int flags, int pageIndex, List<Text> lines, Set<Integer> usedOptions) {
            this.sessionId = sessionId;
            this.flags = flags;
            this.pageIndex = Math.max(0, pageIndex);
            this.lines = Collections.unmodifiableList(new ArrayList<>(lines));
            this.usedOptions = new HashSet<>(usedOptions);
            this.createdAtMs = System.currentTimeMillis();
        }
    }

    private static final class Entry {
        boolean option;
        Text text;
        String command;
        String label;
        int globalIndex = -1;
        boolean highlight;
    }

    private static final class Block {
        final String title;
        final List<Entry> entries = new ArrayList<>();

        Block(String title) {
            this.title = title == null ? "" : title;
        }
    }

    private static final class Glyph {
        String s;
        int x;
        int color;
        boolean bold;
        int ordinal;
    }

    private static final class VisLine {
        final List<Glyph> glyphs = new ArrayList<>();
    }

    private static final class Page {
        String title = "";
        Identifier portrait;
        final List<VisLine> lines = new ArrayList<>();
        final List<Option> options = new ArrayList<>();
        int glyphCount;
    }

    private static final class Option {
        int globalIndex;
        String label;
        String command;
        Text text;
        boolean highlight;
        boolean used;
        List<OrderedText> wrapped = Collections.emptyList();
        int height = 24;
    }

    private final List<Text> sourceLines;
    private final int sessionId;
    private final int flags;
    private final Snapshot restore;
    private final Set<Integer> usedOptions = new HashSet<>();
    private final Set<Integer> visitedPages = new LinkedHashSet<>();
    private final List<Page> pages = new ArrayList<>();
    private boolean awakenMenu;

    // 布局（由 init 计算）
    private int barH;
    private int panelX, panelY, panelW, panelH;
    private int bodyX, bodyY, bodyH;
    private int bodyWrapW;
    private int optX, optY, optW, optH;
    private int portraitX, portraitY, portraitW, portraitH;
    private boolean portraitVisible;

    // 页面/打字机/选项动画状态
    private int pageIndex;
    private long pageStartedAtMs;
    private boolean textComplete;
    private long textDoneAtMs;
    private int optionScroll;
    private boolean autoMode;
    private boolean fastMode;
    private boolean historyOpen;
    private int historyScroll;
    private int historyMaxScroll;
    private List<OrderedText> historyLines = new ArrayList<>();
    private List<Integer> historyColors = new ArrayList<>();
    private boolean suppressClosePacket;
    private boolean initializedOnce;

    public DialogScreen(List<Text> lines) {
        this(lines, 0, 0, null);
    }

    public DialogScreen(List<Text> lines, int sessionId, int flags) {
        this(lines, sessionId, flags, null);
    }

    public DialogScreen(Snapshot snapshot) {
        this(snapshot.lines, snapshot.sessionId, snapshot.flags, snapshot);
    }

    private DialogScreen(List<Text> lines, int sessionId, int flags, Snapshot restore) {
        super(Text.literal("对话"));
        this.sourceLines = lines == null ? new ArrayList<>() : new ArrayList<>(lines);
        this.sessionId = sessionId;
        this.flags = flags;
        this.restore = restore;
        if (restore != null) {
            this.usedOptions.addAll(restore.usedOptions);
        }
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    public boolean isAwakenMenu() {
        return awakenMenu;
    }

    public int getSessionId() {
        return sessionId;
    }

    /** 供 DouluoUiClient 在切换新界面前调用：旧界面被服务端新对话覆盖，不再发送 close 包。 */
    public void markSuperseded() {
        suppressClosePacket = true;
    }

    public Snapshot makeSnapshot() {
        return new Snapshot(sessionId, flags, pageIndex, sourceLines, usedOptions);
    }

    private Page current() {
        if (pages.isEmpty()) {
            return null;
        }
        return pages.get(MathHelper.clamp(pageIndex, 0, pages.size() - 1));
    }

    @Override
    protected void init() {
        computeLayout();
        buildPages();
        if (pages.isEmpty()) {
            pages.add(new Page());
        }
        long now = System.currentTimeMillis();
        if (!initializedOnce) {
            initializedOnce = true;
            pageIndex = restore != null ? MathHelper.clamp(restore.pageIndex, 0, pages.size() - 1) : 0;
            if (restore != null) {
                textComplete = true;
                textDoneAtMs = now - 100000L;
                pageStartedAtMs = now - 100000L;
            } else {
                textComplete = false;
                textDoneAtMs = 0L;
                pageStartedAtMs = now;
            }
            visitedPages.add(pageIndex);
        } else {
            pageIndex = MathHelper.clamp(pageIndex, 0, pages.size() - 1);
            if (pages.get(pageIndex).glyphCount == 0) {
                textComplete = true;
                if (textDoneAtMs == 0L) {
                    textDoneAtMs = now;
                }
            }
        }
        // 恢复快照里已用过的选项
        for (Page p : pages) {
            for (Option o : p.options) {
                if (usedOptions.contains(o.globalIndex)) {
                    o.used = true;
                }
            }
        }
        clampOptionScroll();
    }

    private void computeLayout() {
        barH = Math.max(1, Math.round(this.height * 0.08f));
        int marginX = MathHelper.clamp(Math.round(this.width * 0.03f), 10, 40);
        int wantOptW = MathHelper.clamp(Math.round(this.width * 0.29f), 200, 300);
        // 极窄窗口下保证左侧面板至少还有 200px
        if (this.width - wantOptW - marginX * 3 < 200) {
            wantOptW = Math.max(160, this.width - marginX * 3 - 200);
        }
        optW = MathHelper.clamp(wantOptW, 160, 300);
        int wantPanelW = Math.min(Math.round(this.width * 0.58f), this.width - optW - marginX * 3);
        panelW = MathHelper.clamp(wantPanelW, 180, 760);
        int availH = Math.max(90, this.height - barH * 2 - 18);
        panelH = Math.min(MathHelper.clamp(Math.round(this.height * 0.30f), 118, 196), availH);
        panelX = marginX;
        panelY = this.height - barH - Math.max(8, Math.round(this.height * 0.02f)) - panelH;

        bodyX = panelX + BODY_PAD;
        bodyY = panelY + BODY_PAD + 20;
        bodyH = Math.max(LINE_H * 2, panelH - BODY_PAD * 2 - 20 - 14);
        bodyWrapW = Math.max(80, panelW - BODY_PAD * 2 - 4);

        optX = this.width - marginX - optW;
        optY = barH + Math.round(this.height * 0.10f);
        optH = Math.max(60, this.height - barH - Math.round(this.height * 0.10f) - optY);

        int pw = Math.min(132, Math.max(90, Math.round(panelW * 0.23f)));
        int ph = Math.round(pw * 368f / 440f);
        int px = panelX + 6;
        int py = panelY - ph - 8;
        portraitVisible = py >= barH + 4;
        portraitX = px;
        portraitY = py;
        portraitW = pw;
        portraitH = ph;
    }

    private static boolean isHeader(String raw) {
        return raw != null && raw.length() >= 11 && raw.startsWith("=====") && raw.endsWith("=====");
    }

    private static String headerTitle(String raw) {
        return raw.substring(5, raw.length() - 5).trim();
    }

    private void buildPages() {
        pages.clear();
        List<Block> blocks = new ArrayList<>();
        Block curBlock = null;
        int[] optionCounter = {0};
        for (Text t : sourceLines) {
            if (t == null) {
                continue;
            }
            String raw = t.getString().trim();
            if (isHeader(raw)) {
                String title = headerTitle(raw);
                if (!title.isEmpty()) {
                    curBlock = new Block(title);
                    blocks.add(curBlock);
                }
                continue;
            }
            if (raw.isEmpty()) {
                continue;
            }
            if (curBlock == null) {
                curBlock = new Block("提示");
                blocks.add(curBlock);
            }
            parseLine(t, curBlock, optionCounter);
        }
        awakenMenu = false;
        for (Block b : blocks) {
            if (b.title.contains("武魂觉醒")) {
                awakenMenu = true;
            }
            for (Entry e : b.entries) {
                if (e.option && parseAwakenDir(e.command) >= 1) {
                    awakenMenu = true;
                }
            }
        }
        if (blocks.isEmpty()) {
            return;
        }
        int maxBodyLines = Math.max(2, bodyH / LINE_H);
        int optTextW = Math.max(60, optW - 38);
        for (Block block : blocks) {
            Page cur = newPage(block.title);
            int usedLines = 0;
            for (Entry entry : block.entries) {
                if (entry.option) {
                    Option o = new Option();
                    o.globalIndex = entry.globalIndex;
                    o.label = entry.label;
                    o.command = entry.command;
                    o.text = entry.text;
                    o.highlight = entry.highlight;
                    o.used = usedOptions.contains(o.globalIndex);
                    o.wrapped = this.textRenderer.wrapLines(entry.text, optTextW);
                    if (o.wrapped.isEmpty()) {
                        o.wrapped = Collections.singletonList(OrderedText.styledForwardsVisitedString(o.label, Style.EMPTY));
                    }
                    o.height = Math.max(1, o.wrapped.size()) * LINE_H + 9;
                    cur.options.add(o);
                    continue;
                }
                List<OrderedText> wrapped = this.textRenderer.wrapLines(entry.text, bodyWrapW);
                if (wrapped.isEmpty()) {
                    wrapped = Collections.singletonList(OrderedText.EMPTY);
                }
                for (OrderedText ot : wrapped) {
                    if (usedLines + 1 > maxBodyLines && (!cur.lines.isEmpty() || !cur.options.isEmpty())) {
                        pages.add(cur);
                        cur = newPage(block.title);
                        usedLines = 0;
                    }
                    VisLine vl = makeVisLine(ot, cur);
                    cur.lines.add(vl);
                    usedLines++;
                }
            }
            if (!cur.lines.isEmpty() || !cur.options.isEmpty() || pages.isEmpty()
                    || pages.get(pages.size() - 1) != cur) {
                pages.add(cur);
            }
        }
        // 去掉因分段产生的完全空白页（保留只有选项的菜单页）
        pages.removeIf(p -> p.lines.isEmpty() && p.options.isEmpty() && pages.size() > 1);
    }

    private Page newPage(String title) {
        Page p = new Page();
        p.title = title == null ? "" : title;
        p.portrait = PortraitLibrary.resolve(p.title, p.title);
        return p;
    }

    private VisLine makeVisLine(OrderedText ot, Page page) {
        VisLine vl = new VisLine();
        final int[] cursorX = {0};
        if (ot != null) {
            ot.accept((CharacterVisitor) (index, style, codePoint) -> {
                Glyph g = new Glyph();
                g.s = new String(Character.toChars(codePoint));
                g.x = cursorX[0];
                cursorX[0] += this.textRenderer.getWidth(g.s);
                int color = COL_TEXT;
                if (style != null && style.getColor() != null) {
                    color = 0xFF000000 | style.getColor().getRgb();
                }
                g.color = color;
                g.bold = style != null && style.isBold();
                g.ordinal = page.glyphCount++;
                vl.glyphs.add(g);
                return true;
            });
        }
        return vl;
    }

    private void parseLine(Text root, Block block, int[] optionCounter) {
        List<Entry> fragments = new ArrayList<>();
        flatten(root, fragments, optionCounter);
        MutableText pending = null;
        for (Entry frag : fragments) {
            if (frag.option) {
                if (pending != null) {
                    addTextEntry(block, pending);
                    pending = null;
                }
                block.entries.add(frag);
            } else {
                if (pending == null) {
                    pending = frag.text.copy();
                } else {
                    pending.append(frag.text);
                }
            }
        }
        if (pending != null) {
            addTextEntry(block, pending);
        }
    }

    private void addTextEntry(Block block, MutableText text) {
        if (text == null || text.getString().trim().isEmpty()) {
            return;
        }
        Entry e = new Entry();
        e.option = false;
        e.text = text;
        block.entries.add(e);
    }

    /**
     * 深度优先展开 Text 树：与 DialogBridge.extractCommands 完全相同的顺序，
     * 根节点自带 RUN_COMMAND 时整棵子树视为一个按钮；否则先收集自身文本再递归 siblings。
     */
    private void flatten(Text node, List<Entry> out, int[] optionCounter) {
        if (node == null) {
            return;
        }
        Style style = node.getStyle();
        ClickEvent click = style == null ? null : style.getClickEvent();
        if (click != null && click.getAction() == ClickEvent.Action.RUN_COMMAND) {
            Entry e = new Entry();
            e.option = true;
            e.text = node.copy();
            e.command = click.getValue();
            e.label = node.getString().trim();
            e.globalIndex = optionCounter[0]++;
            e.highlight = looksImportant(e.label, node);
            out.add(e);
            return;
        }
        MutableText own = node.copyContentOnly();
        if (!own.getString().isEmpty()) {
            Entry e = new Entry();
            e.option = false;
            e.text = own;
            out.add(e);
        }
        for (Text sibling : node.getSiblings()) {
            flatten(sibling, out, optionCounter);
        }
    }

    private static boolean looksImportant(String label, Text node) {
        if (label == null) {
            return false;
        }
        if (label.startsWith("★") || label.startsWith("⚔") || label.startsWith("👑")) {
            return true;
        }
        if (label.contains("主线") || label.contains("挑战") || label.contains("继承") || label.contains("领取")
                || label.contains("再战") || label.contains("开启") || label.contains("神位")) {
            return true;
        }
        try {
            Style st = node.getStyle();
            if (st != null && st.getColor() != null) {
                int rgb = st.getColor().getRgb();
                int r = (rgb >> 16) & 0xFF, g = (rgb >> 8) & 0xFF, b = rgb & 0xFF;
                return r >= 210 && g >= 140 && b <= 140; // 金黄 / 橙红高亮
            }
        } catch (Throwable ignored) {
        }
        return false;
    }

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

    // ---------- 页面推进 ----------

    private void startPage(int index) {
        long now = System.currentTimeMillis();
        pageIndex = MathHelper.clamp(index, 0, pages.size() - 1);
        pageStartedAtMs = now;
        textComplete = false;
        textDoneAtMs = 0L;
        optionScroll = 0;
        visitedPages.add(pageIndex);
        Page p = pages.get(pageIndex);
        if (p.glyphCount <= 0) {
            completeText(now);
        }
    }

    private void completeText(long now) {
        if (textComplete) {
            return;
        }
        textComplete = true;
        textDoneAtMs = now;
    }

    private void advance() {
        if (pages.isEmpty()) {
            closeFromUser();
            return;
        }
        long now = System.currentTimeMillis();
        Page cur = current();
        if (!textComplete) {
            completeText(now);
            return;
        }
        if (pageIndex < pages.size() - 1) {
            startPage(pageIndex + 1);
            return;
        }
        if (cur != null && !cur.options.isEmpty()) {
            return; // 有选项的末页等待玩家选择，不因误触空格直接关闭
        }
        closeFromUser();
    }

    private void closeFromUser() {
        suppressClosePacket = false;
        this.close();
    }

    private Option hoveredOption(int mouseX, int mouseY) {
        Page cur = current();
        if (cur == null || cur.options.isEmpty() || !textComplete || historyOpen) {
            return null;
        }
        long now = System.currentTimeMillis();
        int baseY = optionBaseY(cur);
        int y = baseY;
        for (int i = 0; i < cur.options.size(); i++) {
            Option o = cur.options.get(i);
            if (now < optionRevealMs(i) + OPTION_SLIDE_MS) {
                y += o.height + OPTION_GAP;
                continue;
            }
            if (mouseX >= optX && mouseX < optX + optW && mouseY >= y && mouseY < y + o.height) {
                return o;
            }
            y += o.height + OPTION_GAP;
        }
        return null;
    }

    private long optionRevealMs(int index) {
        return textDoneAtMs + OPTION_START_DELAY_MS + index * OPTION_STAGGER_MS;
    }

    private int optionBaseY(Page cur) {
        int total = 0;
        for (int i = 0; i < cur.options.size(); i++) {
            total += cur.options.get(i).height;
            if (i < cur.options.size() - 1) {
                total += OPTION_GAP;
            }
        }
        return optY + Math.max(0, (optH - total) / 2) - optionScroll;
    }

    private int maxOptionScroll(Page cur) {
        int total = 0;
        for (int i = 0; i < cur.options.size(); i++) {
            total += cur.options.get(i).height;
            if (i < cur.options.size() - 1) {
                total += OPTION_GAP;
            }
        }
        return Math.max(0, total - optH);
    }

    private void clampOptionScroll() {
        Page cur = current();
        if (cur == null) {
            optionScroll = 0;
            return;
        }
        optionScroll = MathHelper.clamp(optionScroll, 0, maxOptionScroll(cur));
    }

    private void activateOption(Option opt) {
        if (opt == null || opt.used || !textComplete || historyOpen) {
            return;
        }
        long now = System.currentTimeMillis();
        Page cur = current();
        int idx = cur == null ? -1 : cur.options.indexOf(opt);
        if (idx < 0 || now < optionRevealMs(idx) + OPTION_SLIDE_MS) {
            return;
        }
        opt.used = true;
        usedOptions.add(opt.globalIndex);
        Snapshot snap = makeSnapshot();
        DouluoUiClient.onDialogChoiceActivated(snap);
        int dir = parseAwakenDir(opt.command);
        suppressClosePacket = true;
        if (sessionId > 0) {
            DouluoUiClient.sendDialogChoice(sessionId, opt.globalIndex);
        } else {
            // 兼容旧协议/单人测试：直接发送命令
            try {
                if (this.client != null && this.client.player != null) {
                    String c = opt.command.startsWith("/") ? opt.command.substring(1) : opt.command;
                    this.client.player.networkHandler.sendChatCommand(c);
                }
            } catch (Throwable ignored) {
            }
        }
        if (this.client != null && (awakenMenu || dir >= 1)) {
            if (dir >= 1) {
                this.client.setScreen(new AwakenRollScreen(dir));
            } else {
                this.client.setScreen(new AwakenScreen());
            }
        } else {
            this.close();
        }
    }

    // ---------- 生命周期 ----------

    @Override
    public void removed() {
        super.removed();
        if (!suppressClosePacket) {
            DouluoUiClient.onDialogScreenClosed(this);
        }
    }

    @Override
    public void tick() {
        super.tick();
        Page cur = current();
        if (cur == null) {
            return;
        }
        long now = System.currentTimeMillis();
        if (!textComplete) {
            float speed = CHARS_PER_SECOND * ((fastMode || Screen.hasControlDown()) ? FAST_MULTIPLIER : 1f);
            if ((now - pageStartedAtMs) * speed >= cur.glyphCount * 1000f) {
                completeText(now);
            }
            return;
        }
        if (historyOpen) {
            return;
        }
        if (autoMode && cur.options.isEmpty()) {
            long wait = AUTO_ADVANCE_MS + (pageIndex >= pages.size() - 1 ? 450L : 0L);
            if (now - textDoneAtMs >= wait) {
                if (pageIndex < pages.size() - 1) {
                    startPage(pageIndex + 1);
                } else {
                    closeFromUser();
                }
            }
        }
    }

    // ---------- 输入 ----------

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (historyOpen) {
            if (keyCode == GLFW.GLFW_KEY_H || keyCode == GLFW.GLFW_KEY_ESCAPE) {
                historyOpen = false;
                return true;
            }
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_H) {
            toggleHistory();
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_A) {
            autoMode = !autoMode;
            if (autoMode && textComplete) {
                textDoneAtMs = System.currentTimeMillis();
            }
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_F) {
            fastMode = !fastMode;
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_ESCAPE) {
            closeFromUser();
            return true;
        }
        if (keyCode >= GLFW.GLFW_KEY_1 && keyCode <= GLFW.GLFW_KEY_9) {
            int idx = keyCode - GLFW.GLFW_KEY_1;
            Page cur = current();
            if (cur != null && idx < cur.options.size() && textComplete) {
                long now = System.currentTimeMillis();
                if (now >= optionRevealMs(idx) + OPTION_SLIDE_MS) {
                    activateOption(cur.options.get(idx));
                }
            }
            return true;
        }
        if (keyCode == GLFW.GLFW_KEY_SPACE || keyCode == GLFW.GLFW_KEY_ENTER
                || keyCode == GLFW.GLFW_KEY_KP_ENTER || keyCode == GLFW.GLFW_KEY_RIGHT) {
            advance();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button != 0) {
            return super.mouseClicked(mouseX, mouseY, button);
        }
        if (historyOpen) {
            historyOpen = false;
            return true;
        }
        Option hovered = hoveredOption((int) mouseX, (int) mouseY);
        if (hovered != null) {
            activateOption(hovered);
            return true;
        }
        advance();
        return true;
    }

    @Override
    public boolean mouseScrolled(double mouseX, double mouseY, double amount) {
        if (historyOpen) {
            historyScroll = MathHelper.clamp(historyScroll - (int) Math.round(amount * 28), 0, Math.max(0, historyMaxScroll));
            return true;
        }
        Page cur = current();
        if (cur != null) {
            int max = maxOptionScroll(cur);
            if (max > 0 && mouseX >= optX - 8) {
                optionScroll = MathHelper.clamp(optionScroll - (int) Math.round(amount * 24), 0, max);
                return true;
            }
        }
        return super.mouseScrolled(mouseX, mouseY, amount);
    }

    private void toggleHistory() {
        historyOpen = !historyOpen;
        if (historyOpen) {
            buildHistoryCache();
            historyScroll = 0;
        }
    }

    private void buildHistoryCache() {
        historyLines = new ArrayList<>();
        historyColors = new ArrayList<>();
        int histW = Math.max(180, Math.min(this.width - 80, 720) - 36);
        for (int idx : visitedPages) {
            if (idx < 0 || idx >= pages.size()) {
                continue;
            }
            Page p = pages.get(idx);
            List<OrderedText> sp = this.textRenderer.wrapLines(Text.literal("◆ " + p.title), histW);
            for (OrderedText ot : sp) {
                historyLines.add(ot);
                historyColors.add(COL_SPEAKER);
            }
            for (VisLine vl : p.lines) {
                StringBuilder sb = new StringBuilder();
                for (Glyph g : vl.glyphs) {
                    sb.append(g.s);
                }
                if (sb.length() == 0) {
                    historyLines.add(OrderedText.EMPTY);
                    historyColors.add(COL_TEXT);
                    continue;
                }
                for (OrderedText ot : this.textRenderer.wrapLines(Text.literal(sb.toString()), histW)) {
                    historyLines.add(ot);
                    historyColors.add(COL_TEXT);
                }
            }
            historyLines.add(OrderedText.EMPTY);
            historyColors.add(COL_TEXT);
        }
        int histPanelH = Math.max(120, this.height - barH * 2 - 60);
        int viewH = histPanelH - 44;
        historyMaxScroll = Math.max(0, historyLines.size() * LINE_H - viewH);
    }

    // ---------- 渲染 ----------

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long now = System.currentTimeMillis();
        // 上下各 8% 黑边（世界保持可见、不暂停）
        context.fill(0, 0, this.width, barH, 0xFF000000);
        context.fill(0, this.height - barH, this.width, this.height, 0xFF000000);

        if (pages.isEmpty()) {
            return;
        }
        Page cur = current();
        if (cur == null) {
            return;
        }
        if (!textComplete) {
            float speed = CHARS_PER_SECOND * ((fastMode || Screen.hasControlDown()) ? FAST_MULTIPLIER : 1f);
            if ((now - pageStartedAtMs) * speed >= cur.glyphCount * 1000f) {
                completeText(now);
            }
        }
        if (historyOpen) {
            renderHistory(context);
            renderTopBottomAccent(context);
            return;
        }
        renderPortrait(context, cur);
        renderGlassPanel(context, cur, now, mouseX, mouseY);
        renderOptions(context, cur, now, mouseX, mouseY);
    }

    private void renderTopBottomAccent(DrawContext context) {
        // 黑边内侧极细金线，保持“上下黑边”清晰但不喧宾夺主
        context.fill(0, barH, this.width, barH + 1, 0x44D9B45A);
        context.fill(0, this.height - barH - 1, this.width, this.height - barH, 0x44D9B45A);
    }

    private void renderPortrait(DrawContext context, Page cur) {
        if (!portraitVisible || cur.portrait == null) {
            return;
        }
        int x = portraitX, y = portraitY, w = portraitW, h = portraitH;
        context.fill(x + 3, y + 4, x + w + 3, y + h + 4, 0x66000000);
        context.fill(x - 1, y - 1, x + w + 1, y + h + 1, COL_GOLD);
        context.fill(x, y, x + w, y + h, 0xFF081120);
        try {
            context.drawTexture(cur.portrait, x, y, w, h, 0f, 0f, 440, 368, 440, 368);
        } catch (Throwable ignored) {
        }
        context.fillGradient(x, y + h - 16, x + w, y + h, 0x00000000, 0xCC081020);
        context.drawCenteredTextWithShadow(this.textRenderer, "◆ 对 话 ◆", x + w / 2, y + h - 11, 0xFFFFE9A8);
    }

    private void renderGlassPanel(DrawContext context, Page cur, long now, int mouseX, int mouseY) {
        int x = panelX, y = panelY, w = panelW, h = panelH;
        // 投影 + 磨砂玻璃两层渐变 + 顶部高光
        context.fill(x + 4, y + 5, x + w + 4, y + h + 5, 0x55000000);
        context.fillGradient(x, y, x + w, y + h, 0xD21A2B45, 0xE00A1322);
        context.fillGradient(x + 1, y + 1, x + w - 1, y + Math.min(26, h / 4), 0x35FFFFFF, 0x00FFFFFF);
        context.fillGradient(x + 1, y + h - Math.min(28, h / 4), x + w - 1, y + h - 1, 0x00000000, 0x33000000);
        context.drawBorder(x, y, w, h, 0xFFD9B45A);
        context.drawBorder(x + 2, y + 2, w - 4, h - 4, 0x665EA8E0);
        context.fill(x + 3, y + 3, x + w - 3, y + 4, 0x66A9D6FF);
        drawCorner(context, x, y, 1, 1);
        drawCorner(context, x + w - 1, y, -1, 1);
        drawCorner(context, x, y + h - 1, 1, -1);
        drawCorner(context, x + w - 1, y + h - 1, -1, -1);

        // 说话人 + 对话徽记 + 分隔线
        String badge = "◆ 对话";
        int bw = this.textRenderer.getWidth(badge);
        String speaker = clip(cur.title, this.textRenderer, Math.max(60, w - BODY_PAD * 2 - bw - 10));
        context.drawText(this.textRenderer, speaker, x + BODY_PAD, y + BODY_PAD - 2, COL_SPEAKER, true);
        context.drawText(this.textRenderer, badge, x + w - BODY_PAD - bw, y + BODY_PAD, COL_SUB, false);
        context.fill(x + BODY_PAD, y + BODY_PAD + 14, x + w - BODY_PAD, y + BODY_PAD + 15, 0x55D9B45A);

        // 正文：45 字/秒逐字显示
        float speed = CHARS_PER_SECOND * ((fastMode || Screen.hasControlDown()) ? FAST_MULTIPLIER : 1f);
        int shown;
        if (textComplete) {
            shown = cur.glyphCount;
        } else {
            shown = Math.min(cur.glyphCount, (int) ((now - pageStartedAtMs) * speed / 1000f));
        }
        int ty = bodyY;
        int bottomLimit = bodyY + bodyH;
        for (VisLine vl : cur.lines) {
            if (ty + LINE_H > bottomLimit + LINE_H) {
                break;
            }
            for (Glyph g : vl.glyphs) {
                if (g.ordinal >= shown) {
                    break;
                }
                context.drawText(this.textRenderer, g.s, bodyX + g.x, ty, g.color, true);
                if (g.bold) {
                    context.drawText(this.textRenderer, g.s, bodyX + g.x + 1, ty, g.color, true);
                }
            }
            ty += LINE_H;
        }
        // 打字完成但无选项时的继续/结束提示
        if (textComplete && cur.options.isEmpty()) {
            String tip = pageIndex < pages.size() - 1 ? "▼ 空格 / 点击继续" : "■ 空格 / 点击结束";
            int tw = this.textRenderer.getWidth(tip);
            int blink = (int) ((now / 600L) % 2);
            if (pageIndex < pages.size() - 1 || blink == 0) {
                context.drawText(this.textRenderer, tip, x + w - BODY_PAD - tw, y + h - BODY_PAD - 9, COL_HINT, false);
            }
        }

        // 底部提示栏（左：按键说明；右：页码）
        StringBuilder hint = new StringBuilder();
        if (textComplete && cur.options.isEmpty()) {
            hint.append("空格继续 · ");
        } else {
            hint.append("H 历史 · ");
        }
        hint.append(autoMode ? "[A 自动开]" : "A 自动").append(" · ");
        hint.append(fastMode ? "[F 快进开]" : "F 快进").append(" · 1-9 选择 · ESC 离开");
        String hintStr = clip(hint.toString(), this.textRenderer, Math.max(40, w - BODY_PAD * 2 - 44));
        context.drawText(this.textRenderer, hintStr, x + BODY_PAD, y + h - BODY_PAD - 9, COL_HINT, false);
        String pageStr = (pageIndex + 1) + "/" + pages.size();
        context.drawText(this.textRenderer, pageStr, x + w - BODY_PAD - this.textRenderer.getWidth(pageStr),
                y + h - BODY_PAD - 9, 0xFFB7C6DB, false);
    }

    private void renderOptions(DrawContext context, Page cur, long now, int mouseX, int mouseY) {
        if (cur.options.isEmpty() || !textComplete) {
            return;
        }
        int baseY = optionBaseY(cur);
        // 裁剪到右侧选项区域，避免滚动时越界
        context.enableScissor(optX - 2, optY - 2, this.width, optY + optH + 2);
        int y = baseY;
        for (int i = 0; i < cur.options.size(); i++) {
            Option opt = cur.options.get(i);
            long start = optionRevealMs(i);
            int h = opt.height;
            if (now >= start) {
                float p = MathHelper.clamp((now - start) / (float) OPTION_SLIDE_MS, 0f, 1f);
                float eased = 1f - (1f - p) * (1f - p) * (1f - p);
                int dx = Math.round((1f - eased) * 46f);
                int x = optX + dx;
                boolean revealed = p >= 0.999f;
                boolean hover = revealed && !opt.used && mouseX >= optX && mouseX < optX + optW
                        && mouseY >= y && mouseY < y + h;

                context.fill(x + 2, y + 3, x + optW + 2, y + h + 3, 0x55000000);
                int top, bottom, border;
                if (opt.used) {
                    top = 0xC020222A;
                    bottom = 0xD0161820;
                    border = 0xFF58606E;
                } else if (opt.highlight) {
                    top = hover ? 0xF03B567C : 0xE02D4160;
                    bottom = hover ? 0xF0283C58 : 0xD0182940;
                    border = 0xFFE8C46A;
                } else {
                    top = hover ? 0xE0284B75 : 0xD01A3051;
                    bottom = hover ? 0xE01B3658 : 0xC0102038;
                    border = hover ? 0xFFB9E2FF : 0xFF6C9BD1;
                }
                context.fillGradient(x, y, x + optW, y + h, top, bottom);
                context.drawBorder(x, y, optW, h, border);
                if (opt.highlight && !opt.used) {
                    context.fill(x, y, x + 3, y + h, 0xFFFFD166);
                }
                if (hover) {
                    context.drawBorder(x - 1, y - 1, optW + 2, h + 2, 0x88FFFFFF);
                }
                // 序号徽章（1–9 可用数字键；更多候选仅以圆点提示可滚动）
                int badgeW = 15, badgeH = 14;
                int bx = x + 7;
                int by = y + (h - badgeH) / 2;
                context.fill(bx, by, bx + badgeW, by + badgeH, opt.used ? 0xFF353A44 : 0xCC0C1728);
                context.drawBorder(bx, by, badgeW, badgeH, opt.used ? 0xFF58606E : (opt.highlight ? 0xFFE8C46A : 0xFF6C9BD1));
                String num = opt.used ? "✓" : (i < 9 ? String.valueOf(i + 1) : "·");
                context.drawCenteredTextWithShadow(this.textRenderer, num, bx + badgeW / 2, by + 3,
                        opt.used ? 0xFF8C95A3 : 0xFFFFE9A8);
                // 选项文字（保留原 tellraw 的颜色样式；已选置灰）
                int textY = y + (h - opt.wrapped.size() * LINE_H) / 2 + 1;
                int defaultColor = opt.used ? 0xFF8892A0 : (hover ? 0xFFFFFFFF : 0xFFEAF4FF);
                for (OrderedText ot : opt.wrapped) {
                    context.drawText(this.textRenderer, ot, bx + badgeW + 7, textY, defaultColor, true);
                    textY += LINE_H;
                }
            }
            y += h + OPTION_GAP;
        }
        context.disableScissor();
        // 选项超出时显示滚动提示
        if (maxOptionScroll(cur) > 0) {
            String up = optionScroll > 0 ? "▲" : "　";
            String down = optionScroll < maxOptionScroll(cur) ? "▼" : "　";
            context.drawText(this.textRenderer, up, optX + optW - 10, optY - 2, COL_HINT, false);
            context.drawText(this.textRenderer, down, optX + optW - 10, optY + optH - 9, COL_HINT, false);
        }
    }

    private void renderHistory(DrawContext context) {
        int w = Math.min(this.width - 60, 760);
        int h = Math.max(120, this.height - barH * 2 - 60);
        int x = (this.width - w) / 2;
        int y = barH + 30;
        context.fill(0, barH, this.width, this.height - barH, 0x88050A12);
        context.fill(x + 4, y + 5, x + w + 4, y + h + 5, 0x66000000);
        context.fillGradient(x, y, x + w, y + h, 0xF0182742, 0xF20A1120);
        context.drawBorder(x, y, w, h, 0xFFD9B45A);
        context.drawBorder(x + 2, y + 2, w - 4, h - 4, 0x665EA8E0);
        context.drawText(this.textRenderer, "对话历史", x + 18, y + 13, COL_SPEAKER, true);
        String tip = "滚轮翻看 · H / ESC 返回";
        context.drawText(this.textRenderer, tip, x + w - 18 - this.textRenderer.getWidth(tip), y + 14, COL_HINT, false);
        context.fill(x + 16, y + 28, x + w - 16, y + 29, 0x55D9B45A);

        int viewTop = y + 34;
        int viewH = h - 44;
        int histW = w - 36;
        // 重新计算最大滚动（窗口尺寸变化时）
        historyMaxScroll = Math.max(0, historyLines.size() * LINE_H - viewH);
        historyScroll = MathHelper.clamp(historyScroll, 0, historyMaxScroll);
        context.enableScissor(x + 10, viewTop, x + w - 10, viewTop + viewH);
        int ty = viewTop - historyScroll;
        for (int i = 0; i < historyLines.size(); i++) {
            if (ty + LINE_H >= viewTop && ty <= viewTop + viewH) {
                int col = i < historyColors.size() ? historyColors.get(i) : COL_TEXT;
                context.drawText(this.textRenderer, historyLines.get(i), x + 18, ty, col, false);
            }
            ty += LINE_H;
        }
        context.disableScissor();
        if (historyMaxScroll > 0) {
            int barX = x + w - 10;
            int barHgt = Math.max(20, (int) ((float) viewH * viewH / Math.max(1, historyLines.size() * LINE_H)));
            int barY = viewTop + (int) ((float) (viewH - barHgt) * historyScroll / historyMaxScroll);
            context.fill(barX, viewTop, barX + 3, viewTop + viewH, 0x33000000);
            context.fill(barX, barY, barX + 3, barY + barHgt, 0xCCD9B45A);
        }
    }

    private static String clip(String s, TextRenderer tr, int maxW) {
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

    private static void drawCorner(DrawContext context, int x, int y, int dx, int dy) {
        int len = 14;
        int hx0 = dx > 0 ? x : x - len;
        int hy0 = dy > 0 ? y : y - 2;
        context.fill(hx0, hy0, hx0 + len, hy0 + 2, COL_GOLD);
        int vx0 = dx > 0 ? x : x - 2;
        int vy0 = dy > 0 ? y : y - len;
        context.fill(vx0, vy0, vx0 + 2, vy0 + len, COL_GOLD);
    }
}