package com.douluo.ui.client;

import com.douluo.ui.QuestGuideData;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * v38 客户端任务指引 HUD：紧贴左上角 Xaero 小地图正下方，显示
 * “接下来要做什么（目标）｜地点｜坐标/距离/方向｜进度”。
 * 数据由服务端 QuestGuideManager 计算并通过 douluoui:quest 差分同步；按 K 可临时隐藏/显示。
 *
 * v38 优化：
 * 1) 背景完全透明（不再绘制底板/投影/描边），文字用 1px 深色描边 + 阴影，保证亮色天空/雪地也能看清；
 * 2) 整体缩小到 0.70 倍、折行宽度收窄到 146，视野占用明显减小；
 * 3) 位置贴近小地图下方（y=154，紧邻小地图坐标/群系文字下缘）；
 * 4) 文本折行/截断结果按指引对象缓存，不再每帧做 O(n²) 宽度测量与字符串分配。
 */
public final class QuestGuideHud {
    private static final String DIM_SEAGOD = "douluo:seagod_realm";
    private static final String DIM_SHALU = "douluo:slaughter_city";

    /** 逻辑坐标锚点：小地图约 x=4..139、y=5..141，坐标/群系文字到 y≈152，指引从 y=154 紧贴开始。 */
    private static final int ANCHOR_X = 4;
    private static final int ANCHOR_Y = 154;
    private static final int LOGICAL_W = 150;
    private static final float SCALE = 0.70f;
    private static final int TEXT_MAX_W = LOGICAL_W - 4;

    private static volatile QuestGuideData current = null;
    private static volatile boolean visible = true;

    // 按指引对象缓存布局文本（服务端只在状态变化时下发新对象，引用变化才重算）
    private static QuestGuideData cachedGuide = null;
    private static List<String> cachedObjLines = List.of();
    private static Text cachedTitle = Text.empty();
    private static String cachedProgress = "";
    private static String cachedLocation = "";

    // v50 性能：坐标/距离/方向行按 250ms 或玩家明显移动/转向后才重算并截断，避免每帧 String.format + 测宽
    private static QuestGuideData cachedTargetGuide = null;
    private static String cachedTargetLine = "";
    private static long cachedTargetAt = 0L;
    private static double cachedTargetPx = 0.0, cachedTargetPy = 0.0, cachedTargetPz = 0.0;
    private static float cachedTargetYaw = 0.0f;
    private static boolean cachedTargetCrossDim = false;
    private static String cachedTargetDim = "";

    private QuestGuideHud() {
    }

    public static void set(QuestGuideData guide) {
        current = guide;
    }

    public static void clear() {
        current = null;
    }

    public static boolean isVisible() {
        return visible;
    }

    /** K 键切换显示/隐藏。 */
    public static void toggle(MinecraftClient client) {
        visible = !visible;
        if (client != null && client.player != null) {
            client.player.sendMessage(Text.literal(visible
                    ? "§b任务指引：§a已显示§7（左上角小地图下方 · 透明背景）"
                    : "§b任务指引：§c已隐藏§7（按 K 再次显示）"), true);
        }
    }

    private static void ensureLayout(TextRenderer tr, QuestGuideData g) {
        if (g == cachedGuide) {
            return;
        }
        cachedGuide = g;
        cachedObjLines = wrap(tr, g.objective, TEXT_MAX_W, 2);
        String title = clip(tr, g.title, TEXT_MAX_W);
        cachedTitle = Text.literal(title).formatted(Formatting.BOLD);
        cachedProgress = (g.progress == null || g.progress.isEmpty()) ? "" : clip(tr, g.progress, TEXT_MAX_W);
        cachedLocation = (g.location == null || g.location.isEmpty()) ? "" : clip(tr, "地点 " + g.location, TEXT_MAX_W);
    }

    public static void render(DrawContext context, MinecraftClient client, int sw, int sh) {
        QuestGuideData g = current;
        if (!visible || g == null || client == null || client.player == null || client.world == null) {
            return;
        }
        TextRenderer tr = client.textRenderer;
        if (tr == null) {
            return;
        }
        ensureLayout(tr, g);
        List<String> objLines = cachedObjLines;
        boolean hasProgress = !cachedProgress.isEmpty();
        boolean hasLocation = !cachedLocation.isEmpty();

        // 逻辑高度：标题 11 + 目标行 10/行 + 进度 10 + 间隔 3 + 地点 10 + 坐标 10
        int logicalH = 11 + objLines.size() * 10 + (hasProgress ? 10 : 0) + 3
                + (hasLocation ? 10 : 0) + (g.hasTarget ? 10 : 0);
        int boxH = Math.round(logicalH * SCALE);

        // 小屏幕下避免面板顶到屏幕底部（保留快捷栏/状态栏空间）
        int maxBottom = sh - 50;
        int y0 = ANCHOR_Y;
        if (y0 + boxH > maxBottom && maxBottom > 80) {
            y0 = Math.max(84, maxBottom - boxH);
        }

        int accent = g.accent == 0 ? 0xFFFFC857 : g.accent;

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(ANCHOR_X, y0, 0.0f);
        matrices.scale(SCALE, SCALE, 1.0f);

        int y = 0;
        // 标题（加粗 + 主题色）
        drawOutlined(tr, context, cachedTitle, 0, y, 0xFF000000 | (accent & 0x00FFFFFF));
        y += 11;

        // 目标：白色，最多两行
        for (String line : objLines) {
            drawOutlinedString(tr, context, line, 0, y, 0xFFF2F6FF);
            y += 10;
        }
        // 进度/计数器：金色
        if (hasProgress) {
            drawOutlinedString(tr, context, cachedProgress, 0, y, 0xFFFFD86B);
            y += 10;
        }
        y += 3;

        // 地点
        if (hasLocation) {
            drawOutlinedString(tr, context, cachedLocation, 0, y, 0xFF8FE3FF);
            y += 10;
        }

        // 坐标 + 距离 + 方向（同维度）或跨维度提示（v50：结果缓存，不再每帧拼字符串/测宽）
        if (g.hasTarget) {
            boolean crossDim = !sameDimension(client, g.dimension);
            drawOutlinedString(tr, context, targetLineCached(tr, client, g, crossDim), 0, y,
                    crossDim ? 0xFFFFB86B : 0xFFD2DCEA);
        }

        matrices.pop();
    }

    /** 1px 深色四向描边 + 本体文字：背景全透明时在天空、雪地、亮色建筑上都能清晰阅读。 */
    private static void drawOutlined(TextRenderer tr, DrawContext ctx, Text text, int x, int y, int color) {
        int outline = 0xD0000000;
        ctx.drawText(tr, text, x + 1, y, outline, false);
        ctx.drawText(tr, text, x - 1, y, outline, false);
        ctx.drawText(tr, text, x, y + 1, outline, false);
        ctx.drawText(tr, text, x, y - 1, outline, false);
        ctx.drawTextWithShadow(tr, text, x, y, color);
    }

    private static void drawOutlinedString(TextRenderer tr, DrawContext ctx, String text, int x, int y, int color) {
        int outline = 0xD0000000;
        ctx.drawText(tr, text, x + 1, y, outline, false);
        ctx.drawText(tr, text, x - 1, y, outline, false);
        ctx.drawText(tr, text, x, y + 1, outline, false);
        ctx.drawText(tr, text, x, y - 1, outline, false);
        ctx.drawTextWithShadow(tr, text, x, y, color);
    }

    /**
     * v50：坐标/距离/方向行缓存。指引对象变化、跨维度状态变化、超过 250ms、
     * 或玩家移动超过 0.75 格 / 转向超过 6° 时才重算并截断。
     */
    private static String targetLineCached(TextRenderer tr, MinecraftClient client, QuestGuideData g, boolean crossDim) {
        long now = System.currentTimeMillis();
        double px = client.player.getX();
        double py = client.player.getY();
        double pz = client.player.getZ();
        float yaw = client.player.getYaw();
        String dim = g.dimension == null ? "" : g.dimension;
        boolean dirty = g != cachedTargetGuide || crossDim != cachedTargetCrossDim || !dim.equals(cachedTargetDim)
                || now - cachedTargetAt >= 250L
                || Math.abs(px - cachedTargetPx) > 0.75 || Math.abs(py - cachedTargetPy) > 0.75
                || Math.abs(pz - cachedTargetPz) > 0.75 || Math.abs(yaw - cachedTargetYaw) > 6.0f;
        if (dirty) {
            cachedTargetGuide = g;
            cachedTargetAt = now;
            cachedTargetPx = px;
            cachedTargetPy = py;
            cachedTargetPz = pz;
            cachedTargetYaw = yaw;
            cachedTargetCrossDim = crossDim;
            cachedTargetDim = dim;
            cachedTargetLine = clip(tr, targetLine(client, g), TEXT_MAX_W);
        }
        return cachedTargetLine;
    }

    private static String targetLine(MinecraftClient client, QuestGuideData g) {
        String coords = g.x + ", " + g.y + ", " + g.z;
        if (!sameDimension(client, g.dimension)) {
            return "跨维度 → " + dimLabel(g.dimension) + " · " + coords;
        }
        double px = client.player.getX();
        double py = client.player.getY();
        double pz = client.player.getZ();
        double dx = g.x - px;
        double dy = g.y - py;
        double dz = g.z - pz;
        double dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
        String distText = formatDistance(dist);
        if (dist <= 4.0) {
            return coords + " · 已抵达附近";
        }
        return coords + " · " + distText + " · " + direction(client.player.getYaw(), dx, dz);
    }

    private static boolean sameDimension(MinecraftClient client, String targetDim) {
        if (client.world == null || targetDim == null || targetDim.isEmpty()) {
            return true;
        }
        String cur = client.world.getRegistryKey().getValue().toString();
        return targetDim.equals(cur);
    }

    private static String dimLabel(String id) {
        if (id == null) {
            return "";
        }
        if ("minecraft:overworld".equals(id)) {
            return "主世界";
        }
        if (DIM_SEAGOD.equals(id)) {
            return "海神领域";
        }
        if (DIM_SHALU.equals(id)) {
            return "杀戮之都";
        }
        if ("minecraft:the_nether".equals(id)) {
            return "下界";
        }
        if ("minecraft:the_end".equals(id)) {
            return "末地";
        }
        return id;
    }

    private static String formatDistance(double dist) {
        if (dist >= 1000.0) {
            return String.format(Locale.ROOT, "%.1fkm", dist / 1000.0);
        }
        return Math.round(dist) + "m";
    }

    /**
     * 以玩家视角方向给出目标方位。Minecraft 偏航角：0=+Z（南），90=-X（西），
     * 相对角为正表示目标在玩家右侧。
     */
    private static String direction(float playerYaw, double dx, double dz) {
        if (Math.abs(dx) < 0.001 && Math.abs(dz) < 0.001) {
            return "原地";
        }
        double targetYaw = Math.toDegrees(Math.atan2(-dx, dz));
        double rel = targetYaw - playerYaw;
        rel = ((rel % 360.0) + 540.0) % 360.0 - 180.0;
        if (rel >= -22.5 && rel < 22.5) {
            return "正前方";
        }
        if (rel >= 22.5 && rel < 67.5) {
            return "右前方";
        }
        if (rel >= 67.5 && rel < 112.5) {
            return "正右方";
        }
        if (rel >= 112.5 && rel < 157.5) {
            return "右后方";
        }
        if (rel < -157.5 || rel >= 157.5) {
            return "正后方";
        }
        if (rel >= -157.5 && rel < -112.5) {
            return "左后方";
        }
        if (rel >= -112.5 && rel < -67.5) {
            return "正左方";
        }
        return "左前方";
    }

    /** 按像素宽度折行（中文逐字、英文按字符），超出 maxLines 时末行加省略号。 */
    private static List<String> wrap(TextRenderer tr, String text, int maxWidth, int maxLines) {
        List<String> all = new ArrayList<>();
        if (text == null || text.isEmpty()) {
            return all;
        }
        StringBuilder cur = new StringBuilder();
        int curW = 0;
        for (int i = 0; i < text.length(); ) {
            int cp = text.codePointAt(i);
            String ch = new String(Character.toChars(cp));
            i += Character.charCount(cp);
            int chW = tr.getWidth(ch);
            if (curW > 0 && curW + chW > maxWidth) {
                all.add(cur.toString());
                cur.setLength(0);
                curW = 0;
            }
            cur.append(ch);
            curW += chW;
        }
        if (cur.length() > 0) {
            all.add(cur.toString());
        }
        if (all.size() <= maxLines) {
            return all;
        }
        List<String> out = new ArrayList<>(all.subList(0, Math.max(1, maxLines)));
        int lastIdx = out.size() - 1;
        String last = out.get(lastIdx);
        while (last.length() > 1 && tr.getWidth(last + "…") > maxWidth) {
            last = last.substring(0, last.length() - 1);
        }
        out.set(lastIdx, last + "…");
        return out;
    }

    /** 单行截断，超宽时末尾加省略号。 */
    private static String clip(TextRenderer tr, String text, int maxWidth) {
        if (text == null || tr.getWidth(text) <= maxWidth) {
            return text == null ? "" : text;
        }
        String s = text;
        while (s.length() > 1 && tr.getWidth(s + "…") > maxWidth) {
            s = s.substring(0, s.length() - 1);
        }
        return s + "…";
    }
}