package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector4f;

/** Render-thread snapshot of the world pass. By HUD time the active matrices are orthographic. */
final class WorldProjection {
    private static final Matrix4f clipFromEye = new Matrix4f();
    private static final Vector4f clip = new Vector4f();
    private static ClientWorld world;
    private static Vec3d eye;
    private static float delta;

    static void capture(SceneFrame frame) {
        clipFromEye.set(RenderSystem.getProjectionMatrix())
                .mul(RenderSystem.getModelViewMatrix())
                .mul(frame.matrixStack().peek().getPositionMatrix());
        eye = frame.camera().getPos();
        delta = frame.tickDelta();
        world = frame.world();
    }

    static void clear() {
        world = null;
        eye = null;
        delta = 0;
    }

    static float delta() { return delta; }

    record Point(int x, int y) {}

    static Point project(ClientWorld current, int width, int height, double x, double y, double z) {
        if (current == null || current != world || width < 1 || height < 1) return null;
        // Subtract in double precision, as in the world renderer, even near the world border.
        clip.set((float)(x-eye.x), (float)(y-eye.y), (float)(z-eye.z), 1).mul(clipFromEye);
        float w = clip.w;
        if (!Float.isFinite(w) || !(w > 0 && clip.z >= -w && clip.z <= w)) return null;
        double nx = clip.x / (double)w, ny = clip.y / (double)w;
        if (!(Math.abs(nx) <= 1.25 && Math.abs(ny) <= 1.25)) return null;
        return new Point((int)Math.round((1 + nx) * .5 * width), (int)Math.round((1 - ny) * .5 * height));
    }

    private WorldProjection() {}
}
