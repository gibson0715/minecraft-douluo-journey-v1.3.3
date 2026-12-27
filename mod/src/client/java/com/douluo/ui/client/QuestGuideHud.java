package com.douluo.ui.client;

import com.douluo.ui.QuestGuideData;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.text.Text;
import static com.douluo.ui.client.AstralHud.*;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** The tracker yields to combat mode and the skill lists. Keep its text caches across frames. */
public final class QuestGuideHud {
    private static final String DIM_SEAGOD = "douluo:seagod_realm";
    private static final String DIM_SHALU = "douluo:slaughter_city";

    /** 逻辑坐标锚点：小地图约 x=4..139、y=5..141，坐标/群系文字到 y≈152，指引从 y=154 紧贴开始。 */
    private static final int ANCHOR_X = 4;
    private static final int ANCHOR_Y = 154;
    private static final int LOGICAL_W = 151;
    private static final int TEXT_MAX_W = LOGICAL_W - 17;

    private static volatile QuestGuideData current = null;
    private static volatile boolean visible = true;

    // 按指引对象缓存布局文本（服务端只在状态变化时下发新对象，引用变化才重算）
    private static QuestGuideData cachedGuide = null;
    private static List<String> cachedObjLines = List.of();
    private static String cachedTitle = "";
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
                    ? "§b任务指引：§a已显示"
                    : "§b任务指引：§c已隐藏"), true);
        }
    }

    private static String panelKey="",boneKey="",useKey="";
    // Also understand older servers' stock instruction text. Keep the original wire
    // value intact, so reassigning a key can reflow a quest already on screen.
    private static String hint(String text) {
        return text==null?"":text.replace("按 C ","按 "+panelKey+" ").replace("按 B ","按 "+boneKey+" ")
            .replace("右键","["+useKey+"]");
    }
    private static void ensureLayout(TextRenderer tr, QuestGuideData g) {
        var mc=MinecraftClient.getInstance();
        String panel=KeyCaps.label(DouluoUiClient.KEY_PANEL),bone=KeyCaps.label(DouluoUiClient.KEY_SOULBONE);
        String use=KeyCaps.name(mc.options.useKey);
        if (g == cachedGuide && panel.equals(panelKey) && bone.equals(boneKey) && use.equals(useKey)) {
            return;
        }
        cachedGuide = g;
        panelKey=panel;boneKey=bone;useKey=use;
        cachedObjLines = wrap(tr, hint(g.objective), TEXT_MAX_W, 2);
        String title = clip(tr, g.title, TEXT_MAX_W);
        cachedTitle = title;
        cachedProgress = (g.progress == null || g.progress.isEmpty()) ? "" : clip(tr, hint(g.progress), TEXT_MAX_W);
        cachedLocation = (g.location == null || g.location.isEmpty()) ? "" : clip(tr, "地点 " + hint(g.location), TEXT_MAX_W);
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
        int bottom=sh-74;
        int room=bottom-ANCHOR_Y;
        int x=ANCHOR_X,y=ANCHOR_Y;
        // On short screens use the space to the right of the minimap instead of backing into it.
        if(room<53){
            x=wide(sw)?(sw-LOGICAL_W)/2:sw-LOGICAL_W-4;
            y=effectsBottom(client)+3;
            bottom=dock(sw,sh)-5;
            room=bottom-y;
        }
        boolean cross=g.hasTarget && !sameDimension(client,g.dimension);
        boolean progress=!cachedProgress.isEmpty();
        boolean location=!cachedLocation.isEmpty();
        int accent=g.accent==0?AQUA:0xff000000|g.accent;
        int maxLines=Math.max(1,(room-9)/11);
        if(sh<281)maxLines=Math.min(maxLines,5);
        int wanted=1+cachedObjLines.size()+(g.hasTarget?1:0)+(progress?1:0)+(location?1:0);
        int rows=Math.min(maxLines,wanted),height=rows*11+8;
        if(rows==1){
            String line=g.hasTarget?targetLineCached(tr,client,g,cross):cachedObjLines.isEmpty()?cachedTitle:cachedObjLines.get(0);
            scroll(context,line,x+LOGICAL_W/2,y,LOGICAL_W,accent);
            return;
        }
        context.fillGradient(x+2,y,x+LOGICAL_W,y+height,0xd40b2735,0x990b202e);
        context.fill(x+2,y+2,x+3,y+height-2,accent);
        BossRibbon.gem(context,x+3,y+8,3,accent);
        int textX=x+10,dy=y+4;
        if(rows>=3 || !g.hasTarget){
            fit(context,cachedTitle,textX,dy,TEXT_MAX_W,accent,false);
            dy+=11;rows--;
        }
        if(g.hasTarget)rows--;
        for(String objective:cachedObjLines){
            if(rows<1)break;
            fit(context,objective,textX,dy,TEXT_MAX_W,PAPER,false);
            dy+=11;rows--;
        }
        if(progress && rows>0){
            fit(context,cachedProgress,textX,dy,TEXT_MAX_W,OCHRE,false);
            dy+=11;rows--;
        }
        if(location && rows>0){
            fit(context,cachedLocation,textX,dy,TEXT_MAX_W,BLUE,false);
            dy+=11;
        }
        if(g.hasTarget)fit(context,targetLineCached(tr,client,g,cross),textX,dy,TEXT_MAX_W,cross?OCHRE:AQUA,false);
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
            cachedTargetLine = clip(tr, targetLine(client, g), (int)(TEXT_MAX_W/.82f));
        }
        return cachedTargetLine;
    }

    private static String targetLine(MinecraftClient client, QuestGuideData g) {
        String coords = g.x + ", " + g.y + ", " + g.z;
        if (!sameDimension(client, g.dimension)) {
            return "前往 " + dimLabel(g.dimension) + "  " + coords;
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
        return direction(client.player.getYaw(), dx, dz) + "  " + distText + "  ·  " + coords;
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
        return switch(id) {
            case "douluo:tangmen_realm" -> "唐门秘境";
            case "douluo:scarlet_altar" -> "腥红祭坛";
            case "douluo:boss_arena" -> "首领战场";
            case "douluo:god_realm" -> "神域";
            default -> id;
        };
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
