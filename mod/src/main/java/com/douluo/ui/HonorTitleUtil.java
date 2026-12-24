package com.douluo.ui;

import net.minecraft.text.MutableText;
import net.minecraft.text.Style;
import net.minecraft.text.Text;
import net.minecraft.text.TextColor;

/**
 * v32 封号规则（服务端 / 客户端共用纯逻辑）：
 * - 玩家到达 90 级并吸收第 9 魂环后，可自定义 1~4 个字的封号前缀；
 * - 展示时自动加上「斗罗」后缀，例如输入「渐渐」→ 头顶显示「✦ 渐渐斗罗 ✦」；
 * - 如果输入已经是「XX斗罗」，自动去掉末尾「斗罗」避免重复；
 * - 只允许文字/数字，禁止空白、控制字符与 § 格式化符号。
 */
public final class HonorTitleUtil {
    private HonorTitleUtil() {
    }

    /** 最多 4 个 Unicode 码点（中文 4 个字）。 */
    public static final int MAX_PREFIX_CODE_POINTS = 4;

    /**
     * 规范化玩家输入的封号前缀。
     *
     * @return 规范化后的前缀；空字符串表示清除封号；null 表示输入不合法。
     */
    public static String sanitizePrefix(String raw) {
        if (raw == null) {
            return "";
        }
        String s = raw.trim();
        if (s.isEmpty()) {
            return "";
        }
        // 去掉玩家可能输入的「斗罗」后缀（恰为「斗罗」时视为无效，避免出现「斗罗斗罗」）
        if (s.endsWith("斗罗")) {
            String stripped = s.substring(0, s.length() - 2);
            if (stripped.isEmpty()) {
                return null;
            }
            s = stripped;
        }
        int count = s.codePointCount(0, s.length());
        if (count < 1 || count > MAX_PREFIX_CODE_POINTS) {
            return null;
        }
        int i = 0;
        while (i < s.length()) {
            int cp = s.codePointAt(i);
            if (Character.isISOControl(cp) || Character.isWhitespace(cp) || Character.isSpaceChar(cp)
                    || cp == '§' || cp == '\u00a7' || !Character.isLetterOrDigit(cp)) {
                return null;
            }
            i += Character.charCount(cp);
        }
        return s;
    }

    /** 完整封号称号：前缀 + 斗罗。 */
    public static String displayTitle(String prefix) {
        if (prefix == null || prefix.isEmpty()) {
            return "";
        }
        return prefix + "斗罗";
    }

    /**
     * v32：生成炫酷的流光渐变称号文本：「✦ 渐渐斗罗 ✦」。
     * 逐字颜色按 金 → 玫红 → 冰蓝 渐变，并随 phaseMs 产生流光呼吸效果，全部加粗带阴影。
     */
    public static MutableText gradientTitle(String display, long phaseMs) {
        String full = "✦ " + display + " ✦";
        MutableText out = Text.literal("");
        int total = full.codePointCount(0, full.length());
        int[] gold = {255, 216, 107};
        int[] rose = {255, 128, 190};
        int[] ice = {126, 220, 255};
        int idx = 0;
        for (int i = 0; i < full.length(); ) {
            int cp = full.codePointAt(i);
            i += Character.charCount(cp);
            float t = total <= 1 ? 0f : idx / (float) (total - 1);
            int[] col;
            if (t < 0.5f) {
                col = lerpRgb(gold, rose, t * 2f);
            } else {
                col = lerpRgb(rose, ice, (t - 0.5f) * 2f);
            }
            // 流光：一条缓慢移动的高光带，经过的字更亮
            double wave = 0.5 + 0.5 * Math.sin(phaseMs / 260.0 + idx * 0.62);
            float bright = 0.82f + 0.18f * (float) wave;
            int rgb = (clamp255(col[0] * bright) << 16) | (clamp255(col[1] * bright) << 8) | clamp255(col[2] * bright);
            MutableText piece = Text.literal(new String(Character.toChars(cp)))
                    .setStyle(Style.EMPTY.withColor(TextColor.fromRgb(rgb)).withBold(true));
            out.append(piece);
            idx++;
        }
        return out;
    }

    /** V1.3.1 神位称号：通体金色流光（神位名更深金、封号更亮金），加粗带柔和呼吸高光。 */
    public static MutableText goldTitle(String full, long phaseMs) {
        MutableText out = Text.literal("");
        int total = full.codePointCount(0, full.length());
        int idx = 0;
        for (int i = 0; i < full.length(); ) {
            int cp = full.codePointAt(i);
            i += Character.charCount(cp);
            double wave = 0.5 + 0.5 * Math.sin(phaseMs / 240.0 + idx * 0.55);
            float t = total <= 1 ? 0f : idx / (float) (total - 1);
            int r = clamp255(225 + 30 * (float) wave);
            int g = clamp255(170 + 55 * (float) wave - 20 * t);
            int b = clamp255(40 + 70 * (float) wave + 30 * t);
            MutableText piece = Text.literal(new String(Character.toChars(cp)))
                    .setStyle(Style.EMPTY.withColor(TextColor.fromRgb((r << 16) | (g << 8) | b)).withBold(true));
            out.append(piece);
            idx++;
        }
        return out;
    }

    private static int[] lerpRgb(int[] a, int[] b, float t) {
        return new int[]{
                clamp255(a[0] + (b[0] - a[0]) * t),
                clamp255(a[1] + (b[1] - a[1]) * t),
                clamp255(a[2] + (b[2] - a[2]) * t)
        };
    }

    private static int clamp255(float v) {
        int i = Math.round(v);
        return i < 0 ? 0 : (i > 255 ? 255 : i);
    }
}