package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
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

/** Visual novel reader. Pages preserve the original server-assigned option order. */
public class DialogScreen extends FolioScreen {
    public static final float CHARS_PER_SECOND=45f;
    public static final long OPTION_START_DELAY_MS=50L, OPTION_STAGGER_MS=80L, OPTION_SLIDE_MS=170L;
    private static final long AUTO_ADVANCE_MS=800L;
    private static final int LINE_H=13,OPTION_GAP=6,bodyWrapW=279,bodyH=78;
    private static final int optX=339,optY=50,optW=192,optH=211;
    private static final int COL_TEXT=PAPER,COL_SPEAKER=GOLD;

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

    private record VisLine(OrderedText text,String plain,int start,int end) {}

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

    private double revealed;
    private long lastTypingMs;

    // 页面/打字机/选项动画状态
    private int pageIndex;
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
        super("对话",552,312);
        this.sourceLines = lines == null ? new ArrayList<>() : new ArrayList<>(lines);
        this.sessionId = sessionId;
        this.flags = flags;
        this.restore = restore;
        // The opener queries this flag before Minecraft calls init().
        for(Text t:sourceLines){
            if(t==null)continue;
            String raw=t.getString().trim();
            if(isHeader(raw) && raw.contains("武魂觉醒")){awakenMenu=true;break;}
            List<Entry> entries=new ArrayList<>();
            flatten(t,entries,new int[]{0});
            if(entries.stream().anyMatch(e->e.option && parseAwakenDir(e.command)>0)){
                awakenMenu=true;break;
            }
        }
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
        super.init();
        if(initializedOnce)return;
        initializedOnce=true;
        buildPages();
        if(pages.isEmpty())pages.add(new Page());
        startPage(restore==null?0:restore.pageIndex);
        if(restore!=null){
            textComplete=true;
            textDoneAtMs=System.currentTimeMillis()-100000L;
        }
    }

    private static boolean reusable(String command){
        return command!=null && command.trim().matches("/?douluo_shop (tools|mats|legacy)");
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
                    if(reusable(o.command))usedOptions.remove(o.globalIndex);
                    o.used = usedOptions.contains(o.globalIndex);
                    o.wrapped = this.textRenderer.wrapLines(Text.literal(o.label), optTextW);
                    if (o.wrapped.isEmpty()) {
                        o.wrapped = Collections.singletonList(OrderedText.styledForwardsVisitedString(o.label, Style.EMPTY));
                    }
                    o.height = Math.max(1, o.wrapped.size()) * LINE_H + 12;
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
        if(p.portrait==null && flags==3)p.portrait=PortraitLibrary.resolve("线索","");
        return p;
    }

    private VisLine makeVisLine(OrderedText ot, Page page) {
        int start=page.glyphCount;
        StringBuilder plain=new StringBuilder();
        ot.accept((index,style,cp)->{
            plain.appendCodePoint(cp);page.glyphCount++;return true;
        });
        // Some source lines target Minecraft's black chat backdrop. Lift dark text
        // while retaining the original glyph order, font, emphasis and wrapping.
        OrderedText readable=visitor->ot.accept((index,style,cp)->{
            if(style.getColor()!=null){
                int rgb=style.getColor().getRgb();
                int brightness=3*(rgb>>16&255)+6*(rgb>>8&255)+(rgb&255);
                if(brightness<1060)style=style.withColor(DIM&0xFFFFFF);
            }
            return visitor.accept(index,style,cp);
        });
        return new VisLine(readable,plain.toString(),start,page.glyphCount);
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
        MutableText own = node.copyContentOnly().setStyle(style);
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
        clearHits();
        long now = System.currentTimeMillis();
        pageIndex = MathHelper.clamp(index, 0, pages.size() - 1);
        revealed=0;
        lastTypingMs=now;
        textComplete = false;
        textDoneAtMs = 0L;
        optionScroll = 0;
        boolean seen=!visitedPages.add(pageIndex);
        Page p = pages.get(pageIndex);
        if (p.glyphCount <= 0 || seen) {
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
        if(!reusable(opt.command)){
            opt.used=true;
            usedOptions.add(opt.globalIndex);
        }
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
        if(awakenMenu && restore!=null && client.currentScreen==this){
            markSuperseded();
            client.setScreen(new AwakenScreen());
            return;
        }
        Page cur = current();
        if (cur == null) {
            return;
        }
        long now = System.currentTimeMillis();
        if (!textComplete) {
            updateTyping(now);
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

    private void updateTyping(long t){
        if(textComplete)return;
        revealed+=Math.max(0,t-lastTypingMs)*CHARS_PER_SECOND*(fastMode || Screen.hasControlDown()?4:1)/1000;
        lastTypingMs=t;
        if(revealed>=current().glyphCount)completeText(t);
    }

    // ---------- 输入 ----------

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        clearHits();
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
            if (autoMode && textComplete && current().options.isEmpty()) {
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
        if(keyCode==GLFW.GLFW_KEY_LEFT){
            if(pageIndex>0){autoMode=false;startPage(pageIndex-1);}
            return true;
        }
        if(keyCode==GLFW.GLFW_KEY_DOWN || keyCode==GLFW.GLFW_KEY_UP){
            optionScroll+=keyCode==GLFW.GLFW_KEY_DOWN?30:-30;
            clampOptionScroll();return true;
        }
        if (keyCode >= GLFW.GLFW_KEY_1 && keyCode <= GLFW.GLFW_KEY_9) {
            int idx = keyCode - GLFW.GLFW_KEY_1;
            Page cur = current();
            if (cur != null && idx < cur.options.size() && textComplete) {
                long now = System.currentTimeMillis();
                if (now >= optionRevealMs(idx) + OPTION_SLIDE_MS) {
                    int y=optionBaseY(cur);
                    for(int i=0;i<idx;i++)y+=cur.options.get(i).height+OPTION_GAP;
                    Option target=cur.options.get(idx);
                    if(Math.min(y+target.height,optY+optH)-Math.max(y,optY)<LINE_H){
                        optionScroll+=y-optY;clampOptionScroll();
                    }else activateOption(target);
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
    public boolean mouseScrolled(double mouseX, double mouseY, double amount) {
        clearHits();
        if (historyOpen) {
            historyScroll = MathHelper.clamp(historyScroll - (int) Math.round(amount * 28), 0, Math.max(0, historyMaxScroll));
            return true;
        }
        Page cur = current();
        if (cur != null) {
            int max = maxOptionScroll(cur);
            if (max > 0 && lx(mouseX) >= optX - 8) {
                optionScroll = MathHelper.clamp(optionScroll - (int) Math.round(amount * 24), 0, max);
                return true;
            }
        }
        return super.mouseScrolled(mouseX, mouseY, amount);
    }

    private void toggleHistory() {
        clearHits();
        historyOpen = !historyOpen;
        if (historyOpen) {
            buildHistoryCache();
            historyScroll = 0;
        }
    }

    private void buildHistoryCache() {
        historyLines = new ArrayList<>();
        historyColors = new ArrayList<>();
        int histW = 438;
        for (int idx : visitedPages) {
            if (idx < 0 || idx >= pages.size()) {
                continue;
            }
            Page p = pages.get(idx);
            List<OrderedText> sp = this.textRenderer.wrapLines(Text.literal(p.title), histW);
            for (OrderedText ot : sp) {
                historyLines.add(ot);
                historyColors.add(COL_SPEAKER);
            }
            for (VisLine vl : p.lines) {
                String sb=vl.plain;
                if (sb.length() == 0) {
                    historyLines.add(OrderedText.EMPTY);
                    historyColors.add(COL_TEXT);
                    continue;
                }
                for (OrderedText ot : this.textRenderer.wrapLines(Text.literal(sb), histW)) {
                    historyLines.add(ot);
                    historyColors.add(COL_TEXT);
                }
            }
            historyLines.add(OrderedText.EMPTY);
            historyColors.add(COL_TEXT);
        }
        historyMaxScroll = Math.max(0, historyLines.size()*LINE_H - 208);
    }

    private void crop(DrawContext d,int x,int y,int w,int h){
        d.enableScissor(Math.round(ox+x*scale),Math.round(oy+y*scale),
                Math.round(ox+(x+w)*scale),Math.round(oy+(y+h)*scale));
    }
    @Override public void render(DrawContext d,int mouseX,int mouseY,float delta){
        d.fillGradient(0,0,width,height/5,0x8F040D18,0x00040D18);
        d.fillGradient(0,height/2,width,height,0x00040813,0xB305101B);
        start(d,mouseX,mouseY,false);
        if(historyOpen){
            history(d);finish(d);return;
        }
        long time=System.currentTimeMillis();
        updateTyping(time);
        Page p=current();
        if(p.portrait!=null){
            frame(d,23,25,156,132);
            image(d,p.portrait,26,28,150,126);
            d.fillGradient(26,129,176,154,0x0006131D,0x9506131D);
        }else orbit(d,SEAL,83,103,108,rotation(),0xFFF5D8);
        frame(d,12,153,310,146);
        gem(d,28,172,3,GOLD);
        fit(d,p.title,39,166,211,GOLD,1.22f,false);
        fit(d,(pageIndex+1)+" / "+pages.size(),284,168,47,DIM,1,true);
        d.fill(27,185,307,186,LINE);
        int ty=193,shown=textComplete?p.glyphCount:(int)revealed;
        for(VisLine row:p.lines){
            if(shown>row.start){
                OrderedText visible=row.text;
                if(shown<row.end)visible=visitor->{
                    int[] index={row.start};
                    return row.text.accept((i,s,c)->index[0]++<shown && visitor.accept(i,s,c));
                };
                d.drawText(textRenderer,visible,28,ty,PAPER,false);
            }
            ty+=LINE_H;
        }
        boolean canAdvance=!textComplete || pageIndex+1<pages.size() || p.options.isEmpty();
        if(canAdvance)click(19,159,296,109,this::advance);
        button(d,25,270,50,19,"< 上页",false,pageIndex==0?null:()->{autoMode=false;startPage(pageIndex-1);});
        button(d,79,270,51,19,"H 回顾",false,this::toggleHistory);
        button(d,134,270,49,19,"A 自动",autoMode,()->autoMode=!autoMode);
        button(d,187,270,49,19,"F 快进",fastMode,()->fastMode=!fastMode);
        String action=!textComplete?"显示全文":pageIndex+1<pages.size()?"下一页 >":p.options.isEmpty()?"结束":"请选择";
        button(d,240,270,69,19,action,canAdvance,canAdvance?this::advance:null);
        button(d,481,12,54,21,"Esc 离开",false,this::closeFromUser);
        if(textComplete && !p.options.isEmpty())options(d,p,time);
        finish(d);
    }
    private void options(DrawContext d,Page p,long time){
        int top=optionBaseY(p),maximum=maxOptionScroll(p);
        crop(d,optX,optY,optW,optH);
        for(int i=0;i<p.options.size();i++){
            Option o=p.options.get(i);
            int y=top;top+=o.height+OPTION_GAP;
            if(y>=optY+optH || y+o.height<=optY)continue;
            long elapsed=time-optionRevealMs(i);
            if(elapsed<0)continue;
            float t=Math.min(1,elapsed/(float)OPTION_SLIDE_MS);
            int x=optX+Math.round(36*(1-t)*(1-t));
            int topY=Math.max(y,optY),h=Math.min(optY+optH,y+o.height)-topY;
            boolean enabled=t>=1 && !o.used && h>=LINE_H;
            boolean hot=enabled && over(optX,topY,optW,h);
            int accent=o.used?MUTED:hot?GREEN:o.highlight?GOLD:PAPER;
            d.fillGradient(x,y,x+optW,y+o.height,hot?0xFF296468:0xF5183643,0xF7081927);
            d.drawBorder(x,y,optW,o.height,hot?GREEN:o.highlight && !o.used?GOLD:LINE);
            if(hot)d.fill(x,y,x+3,y+o.height,GREEN);
            fit(d,o.used?"已选":Integer.toString(i+1),x+14,y+(o.height-8)/2,18,accent,1,true);
            d.fill(x+25,y+5,x+26,y+o.height-5,LINE);
            int lineY=y+7;
            for(OrderedText line:o.wrapped){
                d.drawText(textRenderer,line,x+32,lineY,accent,false);
                lineY+=LINE_H;
            }
            if(enabled)click(optX,topY,optW,h,()->activateOption(o));
        }
        d.disableScissor();
        if(maximum>0){
            int thumb=optH*optH/(optH+maximum),startY=optY+(optH-thumb)*optionScroll/maximum;
            d.fill(535,optY,537,optY+optH,INK);d.fill(535,startY,537,startY+thumb,GREEN);
        }
        d.fill(339,273,531,292,INK);
        fit(d,maximum>0?"滚轮查看更多    数字键 1 至 9 选择":"点击选项或使用数字键 1 至 9",435,279,180,DIM,1,true);
    }
    private void history(DrawContext d){
        frame(d,39,22,474,268);
        section(d,"往事回顾",56,42,318);
        button(d,418,36,76,20,"H 返回",true,this::toggleHistory);
        crop(d,56,64,438,208);
        for(int i=0;i<historyLines.size();i++){
            int y=64+i*LINE_H-historyScroll;
            if(y>51 && y<272)d.drawText(textRenderer,historyLines.get(i),56,y,historyColors.get(i),false);
        }
        d.disableScissor();
        if(historyMaxScroll>0){
            int thumb=208*208/(208+historyMaxScroll),y=64+(208-thumb)*historyScroll/historyMaxScroll;
            d.fill(500,64,502,272,LINE);d.fill(500,y,502,y+thumb,GREEN);
        }
    }
}
