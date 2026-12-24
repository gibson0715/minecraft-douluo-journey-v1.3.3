package com.douluo.ui.client;

import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.text.Text;
import org.joml.Matrix4f;

/**
 * v32 玩家头顶荣耀称号牌渲染（由 PlayerEntityRendererMixin 在 renderLabelIfPresent 中调用）。
 * 效果：深蓝金边荣耀铭牌 + 顶部金色高光 + 底部冰蓝描边 + 四角金钻 +
 *       流光渐变「✦ 渐渐斗罗 ✦」 + 玩家名，所有玩家均可看见。
 */
public final class HonorTitleRenderer {
    /** 每个封号前缀缓存当前流光帧的文本（多玩家不同封号时避免每帧反复分配）。 */
    private static final java.util.concurrent.ConcurrentHashMap<String, CachedTitle> CACHE =
            new java.util.concurrent.ConcurrentHashMap<>();
    private static final int MAX_CACHE = 256;

    private static final class CachedTitle {
        final long bucket;
        final Text text;

        CachedTitle(long bucket, Text text) {
            this.bucket = bucket;
            this.text = text;
        }
    }

    private HonorTitleRenderer() {
    }

    public static void render(AbstractClientPlayerEntity player, Text nameText, MatrixStack matrices,
                              VertexConsumerProvider vertexConsumers, int light, String prefix) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.player == null) {
            return;
        }
        TextRenderer tr = mc.textRenderer;
        long now = System.currentTimeMillis();
        long bucket = now / 80L; // 80ms 刷新一次流光渐变（平滑且省性能）

        String god = HonorTitleClient.getGod(player.getUuid());
        String base = prefix == null ? "" : prefix;
        if (base.isEmpty() && (god == null || god.isEmpty())) {
            return;
        }
        String display = god != null && !god.isEmpty()
                ? "✦ " + god + " · " + (base.isEmpty() ? "斗罗" : HonorTitleUtil.displayTitle(base)) + " ✦"
                : HonorTitleUtil.displayTitle(base);
        String cacheKey = (god == null ? "" : god) + "|" + base;
        CachedTitle cached = CACHE.get(cacheKey);
        Text title;
        if (cached != null && cached.bucket == bucket) {
            title = cached.text;
        } else {
            title = god != null && !god.isEmpty()
                    ? HonorTitleUtil.goldTitle(display, bucket * 80L)
                    : HonorTitleUtil.gradientTitle(display, bucket * 80L);
            if (CACHE.size() >= MAX_CACHE && !CACHE.containsKey(cacheKey)) {
                CACHE.clear();
            }
            CACHE.put(cacheKey, new CachedTitle(bucket, title));
        }

        String name = nameText != null ? nameText.getString() : player.getName().getString();
        int titleW = tr.getWidth(title);
        int nameW = tr.getWidth(name);
        int contentW = Math.max(titleW, nameW);
        int plateW = contentW + 28;
        float half = plateW / 2.0f;

        // 铭牌纵向范围：top=-6, bottom=24（高度 30px ≈ 0.75 格）
        final float top = -6.0f;
        final float bottom = 24.0f;

        matrices.push();
        matrices.translate(0.0f, player.getNameLabelHeight() + 0.45f, 0.0f);
        matrices.multiply(mc.getEntityRenderDispatcher().getRotation());
        matrices.scale(-0.025f, -0.025f, 0.025f);
        Matrix4f mat = matrices.peek().getPositionMatrix();

        float pulse = 0.5f + 0.5f * (float) Math.sin(now / 420.0);

        // 1) 外发光（随脉动呼吸）
        fill(vertexConsumers, mat, light, -half - 5.0f, top - 4.0f, half + 5.0f, bottom + 4.0f,
                92, 190, 255, (int) (38 + 38 * pulse));
        // 2) 暗影
        fill(vertexConsumers, mat, light, -half - 2.0f, top - 2.0f, half + 2.0f, bottom + 2.0f,
                0, 0, 0, 150);
        // 3) 金色外框
        fill(vertexConsumers, mat, light, -half - 1.5f, top - 1.5f, half + 1.5f, bottom + 1.5f,
                255, 214, 102, 240);
        // 4) 冰蓝内细框
        fill(vertexConsumers, mat, light, -half, top, half, bottom,
                120, 206, 255, 235);
        // 5) 深蓝底板
        fill(vertexConsumers, mat, light, -half + 1.0f, top + 1.0f, half - 1.0f, bottom - 1.0f,
                13, 22, 44, 236);
        // 6) 顶部金色高光带
        fill(vertexConsumers, mat, light, -half + 2.0f, top + 1.5f, half - 2.0f, top + 3.0f,
                255, 232, 160, (int) (120 + 70 * pulse));
        // 7) 底部冰蓝流光线（左右长度随脉动伸缩）
        float lineHalf = (half - 12.0f) * (0.82f + 0.18f * pulse);
        fill(vertexConsumers, mat, light, -lineHalf, bottom - 3.5f, lineHalf, bottom - 2.0f,
                126, 226, 255, 210);
        // 8) 四角金钻（小方块装饰）
        drawDiamond(vertexConsumers, mat, light, -half + 3.0f, top + 3.5f, 2.2f, 255, 236, 150, 245);
        drawDiamond(vertexConsumers, mat, light, half - 3.0f, top + 3.5f, 2.2f, 255, 236, 150, 245);
        drawDiamond(vertexConsumers, mat, light, -half + 3.0f, bottom - 3.5f, 1.8f, 140, 226, 255, 220);
        drawDiamond(vertexConsumers, mat, light, half - 3.0f, bottom - 3.5f, 1.8f, 140, 226, 255, 220);

        // 9) 流光渐变称号「✦ 渐渐斗罗 ✦」
        tr.draw(title, -titleW / 2.0f, -1.0f, 0xFFFFFFFF, true, mat, vertexConsumers,
                TextRenderer.TextLayerType.NORMAL, 0, light);

        // 10) 玩家名（位于称号下方，高亮白）
        tr.draw(name, -nameW / 2.0f, 11.0f, 0xFFF2FAFF, true, mat, vertexConsumers,
                TextRenderer.TextLayerType.NORMAL, 0, light);

        matrices.pop();
    }

    private static void fill(VertexConsumerProvider consumers, Matrix4f mat, int light,
                             float x1, float y1, float x2, float y2, int r, int g, int b, int a) {
        VertexConsumer vc = consumers.getBuffer(RenderLayer.getTextBackgroundSeeThrough());
        vc.vertex(mat, x1, y1, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, x2, y1, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, x2, y2, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, x1, y2, 0.0f).color(r, g, b, a).light(light).next();
    }

    private static void drawDiamond(VertexConsumerProvider consumers, Matrix4f mat, int light,
                                    float cx, float cy, float radius, int r, int g, int b, int a) {
        VertexConsumer vc = consumers.getBuffer(RenderLayer.getTextBackgroundSeeThrough());
        vc.vertex(mat, cx, cy - radius, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, cx + radius, cy, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, cx, cy + radius, 0.0f).color(r, g, b, a).light(light).next();
        vc.vertex(mat, cx - radius, cy, 0.0f).color(r, g, b, a).light(light).next();
    }
}