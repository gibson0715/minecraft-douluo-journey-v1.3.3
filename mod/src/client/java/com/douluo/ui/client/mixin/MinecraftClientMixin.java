package com.douluo.ui.client.mixin;

import com.douluo.ui.client.CombatHud;
import com.douluo.ui.client.DouluoUiClient;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.screen.ingame.InventoryScreen;
import net.minecraft.client.network.ClientPlayerEntity;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.MagmaCubeEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.EntityHitResult;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 大明 / 天青牛蟒近战攻击辅助。
 * 这两个 Boss 的碰撞载体是 Size:40 的岩浆怪，碰撞箱宽约 21 格。
 * 玩家贴近后视线起点落在碰撞箱内部，原版准星射线在箱体内 3 格内打不到箱壁，会判定为“没瞄准实体”，
 * 导致空手 / 昊天锤等器武魂平A完全打不到（不是服务端距离校验的问题）。
 * 这里在左键攻击时，如果准星没有选中实体、且前方 16 格内存在这两个巨型 Boss，
 * 就替玩家选中并攻击它；普通怪物、其他实体仍按原版逻辑。
 */
@Mixin(MinecraftClient.class)
public abstract class MinecraftClientMixin {
    /**
     * V1.4.1 双模式：战斗态禁止打开背包（E 键原版物品栏）与 Xaero 全屏世界地图（M），
     * 按 G 收回武魂回到探索态后恢复。HUD 风格的魂师面板（C）等其它界面不受影响。
     */
    @Inject(method = "setScreen", at = @At("HEAD"), cancellable = true)
    private void douluo$combatScreenGate(Screen screen, CallbackInfo ci) {
        if (screen == null || !CombatHud.combat()) return;
        boolean inventory = screen instanceof InventoryScreen;
        boolean worldMap = screen.getClass().getName().startsWith("xaero.map.gui.GuiMap");
        if (!inventory && !worldMap) return;
        MinecraftClient mc = (MinecraftClient) (Object) this;
        if (mc.player != null) {
            String reason=inventory?"战斗状态中无法打开背包":"战斗状态中无法查看世界地图";
            mc.player.sendMessage(Text.literal("§e"+reason+"（"+com.douluo.ui.client.KeyCaps.dismiss()+"）"),true);
        }
        ci.cancel();
    }

    /** v1.3.4：右键交互 NPC / 剧情模型 / 线索（准星已选中实体则优先用该实体，否则视线前方查找）。 */
    @Inject(method = "doItemUse", at = @At("HEAD"), cancellable = true)
    private void douluo$npcInteractOnUse(CallbackInfo ci) {
        try {
            MinecraftClient mc = (MinecraftClient) (Object) this;
            Entity direct = mc.crosshairTarget instanceof EntityHitResult ehr ? ehr.getEntity() : null;
            // v1.3.4：准星对准（或视线前方有）悬浮魂环 → 右键拾取，优先于 NPC 交互
            if (DouluoUiClient.tryPickupOnUse(direct)) {
                ci.cancel();
                return;
            }
            if (DouluoUiClient.tryInteractNpc(direct)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }

    @Inject(method = "doAttack", at = @At("HEAD"), cancellable = true)
    private void douluo$giantBossMeleeAssist(CallbackInfoReturnable<Boolean> cir) {
        try {
            MinecraftClient mc = (MinecraftClient) (Object) this;
            ClientPlayerEntity player = mc.player;
            if (player == null || mc.world == null || mc.interactionManager == null) return;

            HitResult target = mc.crosshairTarget;
            if (target instanceof EntityHitResult ehr) {
                Entity hit = ehr.getEntity();
                if (hit instanceof MagmaCubeEntity cube && cube.getSize() >= 35) {
                    return; // 正常选中了巨型 Boss，交给原版
                }
                if (hit instanceof LivingEntity) {
                    return; // 瞄准了其他生物，不抢原版攻击
                }
            }

            Vec3d eye = player.getEyePos();
            Vec3d look = player.getRotationVec(1.0f).normalize();
            MagmaCubeEntity best = null;
            double bestScore = Double.MAX_VALUE;
            Box search = player.getBoundingBox().expand(18.0, 6.0, 18.0);
            for (MagmaCubeEntity cube : mc.world.getEntitiesByClass(MagmaCubeEntity.class, search,
                    e -> e.getSize() >= 35 && e.isAlive() && e.getCustomName() != null)) {
                Box box = cube.getBoundingBox();
                Vec3d center = box.getCenter();
                Vec3d to = center.subtract(eye);
                double horiz = Math.sqrt(to.x * to.x + to.z * to.z);
                if (horiz > 16.0) continue;
                double boxDist = Math.sqrt(box.squaredMagnitude(eye));
                if (boxDist > 8.0) continue; // 与服务端攻击距离校验留足余量
                if (eye.y < box.minY - 3.0 || eye.y > box.maxY + 3.0) continue;
                double dot = look.dotProduct(to.normalize());
                if (dot < 0.1) continue; // 必须大致朝着 Boss 看
                double score = boxDist + (1.0 - dot) * 4.0;
                if (score < bestScore) {
                    bestScore = score;
                    best = cube;
                }
            }
            if (best == null) return;

            mc.interactionManager.attackEntity(player, best);
            player.swingHand(Hand.MAIN_HAND);
            cir.setReturnValue(true);
        } catch (Throwable ignored) {
        }
    }
}
