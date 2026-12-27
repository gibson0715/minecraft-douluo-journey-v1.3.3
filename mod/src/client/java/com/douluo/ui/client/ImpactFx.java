package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.math.RotationAxis;

/**
 * 4A 轻量打击感（客户端表现层）：
 * 分级顿帧（1/2/3 帧，受 /dlscene stop 控制）、定向震屏（CameraMotion，受 /dlscene camera 控制）、
 * 屏幕边缘脉冲 + 准星命中标记 + 暴击提示（受 /dlscene flash 控制）。
 * 服务端只在真实命中后发送 IMPACT 包，客户端不改动瞄准、移动或伤害结算。
 */
public final class ImpactFx {
    private static int pulseAt = -100, power, tier;
    private static boolean kill;
    private static float dmg;
    private static final int SPAN = 9;

    private ImpactFx() {}

    static void trigger(float damage, int hitTier, float dirX, float dirZ, boolean killed) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null) return;
        int now = SceneDirector.time();
        if (now - pulseAt < 2 && hitTier < tier) return;   // 短时间多段命中只保留更强的一击表现
        pulseAt = now; tier = Math.max(0, Math.min(2, hitTier)); power = tier == 2 ? 255 : tier == 1 ? 190 : 120;
        kill = killed; dmg = Math.max(0f, damage);
        // 分级顿帧：轻击 1 帧、重击 2 帧、暴击/击杀 3 帧。
        if (SceneOptions.current.hitStop) {
            SkillAnimPlayer.hitStop(mc.player, tier == 2 ? 3 : tier == 1 ? 2 : 1);
        }
        // 定向震屏：按命中方向相对镜头的左右侧给一个不对称的侧向摆动。
        if (SceneOptions.current.camera) {
            var look = mc.player.getRotationVec(1);
            float side = (float)(look.x * dirZ - look.z * dirX);
            int dir = side >= 0 ? 1 : -1;
            float amp = tier == 2 ? .36f : tier == 1 ? .23f : .13f;
            CameraMotion.kick(0, amp, dir, tier == 2);
        }
    }

    static void tick() {
        if (pulseAt > -100 && SceneDirector.time() - pulseAt > SPAN + 4) power = 0;
    }

    static void clear() { pulseAt = -100; power = 0; tier = 0; kill = false; dmg = 0; }

    static void render(DrawContext dc, int sw, int sh) {
        if (power <= 0) return;
        int now = SceneDirector.time();
        int age = now - pulseAt;
        if (age < 0 || age > SPAN) return;
        float u = 1f - age / (float) SPAN;
        var mc = MinecraftClient.getInstance();
        if (mc.player == null || !mc.player.isAlive()) return;
        int rgb = tier == 2 ? (kill ? 0xFF6A5A : 0xFFC861) : tier == 1 ? 0xFFD9A0 : 0xE8F1FF;
        // 1) 屏幕边缘脉冲（只压四周，不盖准星）。
        if (SceneOptions.current.flash) {
            int a = (int)(50 * u * power / 255f);
            if (a > 0) {
                int edge = (int)(Math.min(sw, sh) * (.09 + .035 * (1 - u)));
                int c = (a << 24) | rgb;
                dc.fill(0, 0, sw, edge, c);
                dc.fill(0, sh - edge, sw, sh, c);
                dc.fill(0, edge, edge, sh - edge, c);
                dc.fill(sw - edge, edge, sw, sh - edge, c);
            }
        }
        // 2) 准星命中标记：四道短斜线向外弹开。
        int cx = sw / 2, cy = sh / 2;
        int rad = 4 + (tier + 1) * 2 + (int)(3 * (1 - u));
        int len = tier == 2 ? 7 : tier == 1 ? 6 : 5;
        int ma = (int)(235 * Math.min(1f, u * 2.2f));
        int c = (ma << 24) | rgb;
        var m = dc.getMatrices();
        for (int i = 0; i < 4; i++) {
            m.push();
            m.translate(cx, cy, 0);
            m.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(45 + i * 90));
            int x0 = rad, x1 = rad + len;
            if (i % 2 == 1) { x0 = -rad - len; x1 = -rad; }
            int yy = i >= 2 ? -1 : 0;
            dc.fill(x0, yy, x1, yy + 1, c);
            m.pop();
        }
        // 3) 暴击 / 击杀提示。
        if (tier == 2) {
            String tag = kill ? "击 杀" : "暴 击";
            int tw = mc.textRenderer.getWidth(tag);
            int ta = (int)(240 * Math.min(1f, u * 2.5f));
            dc.drawTextWithShadow(mc.textRenderer, tag, cx - tw / 2, cy + 20 - (int)(4 * (1 - u)), (ta << 24) | rgb);
        }
    }
}