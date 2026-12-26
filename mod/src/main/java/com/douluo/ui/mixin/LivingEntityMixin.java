package com.douluo.ui.mixin;

import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.Set;

/**
 * v22 玩家击退怪物：
 * 在 LivingEntity.damage 成功返回后拦截，若伤害来源的攻击者是玩家、受击者是魂兽（dl_soulbeast）
 * 或 Boss 载体（dl_boss / dl_boss_*），则沿「玩家 → 怪物」水平方向直接 addVelocity 施加击退。
 * 用 addVelocity 而不是 takeKnockback，可无视 Raverger 等载体自带的高击退抗性，保证每种怪物都能被玩家打退。
 * v26 魂技伤害成长：在 damage 头部把“施法者玩家（带 dl_caster 标签）打出的伤害”乘以 (1 + 魂力 × 2.5%)，
 * 魂力越高魂技越强（30 级 ×1.75、60 级 ×2.5、99 级 ×3.5）；普通攻击不带 dl_caster 标签，不受影响。
 * v26 中立魂兽激怒：玩家打中魂兽时调用 SoulBeastManager.provoke，30 秒内中立魂兽会反击。
 */
@Mixin(LivingEntity.class)
public abstract class LivingEntityMixin {
    /**
     * v26 中立魂兽兜底：未激怒的中立魂兽对「其它生物主动攻击」一律无效
     * （覆盖 Brain 类载体 Zoglin 等不走 setTarget 的 AI，保证曼陀罗蛇/幽冥狼等平时绝对不伤人）。
     * 玩家亲自打中（近战或玩家发射的弹射物）则放行，交给下方 RETURN 注入完成激怒与反击。
     * v27 修正：只拦截“生物实体（MobEntity，不含玩家）造成的伤害”，
     * `/damage ... out_of_world`、岩浆/摔落/持续伤害等无生物来源的伤害一律放行，
     * 否则探针与命令造成的伤害也会被当成“魂兽打人”而无效。
     */
    @Inject(method = "damage", at = @At("HEAD"), cancellable = true)
    private void douluo$neutralBeastPacifist(DamageSource source, float amount, CallbackInfoReturnable<Boolean> cir) {
        try {
            LivingEntity self = (LivingEntity) (Object) this;
            if (self instanceof PlayerEntity) return;
            if (!(self.getWorld() instanceof ServerWorld)) return;
            if (!self.getCommandTags().contains("dl_soulbeast")) return;
            if (com.douluo.ui.SoulBeastManager.isHostileSpecies(self)) return;
            Entity attacker = source.getAttacker();
            Entity direct = source.getSource();
            boolean byMob = (attacker instanceof net.minecraft.entity.mob.MobEntity && !(attacker instanceof PlayerEntity))
                    || (direct instanceof net.minecraft.entity.mob.MobEntity && !(direct instanceof PlayerEntity));
            if (!byMob) return; // 非生物来源（命令 / 环境 / 无主弹射物等）不拦
            if (com.douluo.ui.SoulBeastManager.isProvoked(self)) return;
            cir.setReturnValue(false);
        } catch (Throwable ignored) {
        }
    }

    @ModifyVariable(method = "damage", at = @At("HEAD"), argsOnly = true, index = 2)
    private float douluo$scaleSkillDamage(float amount, DamageSource source, float amountArg) {
        try {
            if((Object)this instanceof LivingEntity target && !target.getWorld().isClient)
                amount=com.douluo.ui.BossBattle.adjust(target,amount);
            if (source.isOf(com.douluo.ui.CombatEvents.SPIRIT) || source.isOf(com.douluo.ui.CombatEvents.TRIAL)) return amount;
            if ((Object)this instanceof ServerPlayerEntity p) return com.douluo.ui.CombatEvents.ordinary(p,source,amount);
            if (!(source.getAttacker() instanceof ServerPlayerEntity player)) return amount;
            if (!player.getCommandTags().contains("dl_caster")) return amount;
            Scoreboard sb = player.getScoreboard();
            ScoreboardObjective obj = sb.getObjective("dl_power");
            if (obj == null) return amount;
            ScoreboardPlayerScore sc = sb.getPlayerScore(player.getName().getString(), obj);
            int power = sc == null ? 0 : Math.max(0, Math.min(100, sc.getScore()));
            // 魂技伤害随魂力成长：基础 ×(1 + 魂力 × 2.5%)
            double mul = 1.0 + power * 0.025;
            // v27 魂环年份加成：Σ 已吸收魂环的年份强度（每条 2% ~ 35%，年份越高魂技越强）
            mul *= 1.0 + com.douluo.ui.RingMeta.totalBonus(sb, player);
            // v27 魂环属性加成：主属性 100% + 其余属性 30% 特性收益（混搭也有回报）
            mul *= com.douluo.ui.RingMeta.totalDamageMultiplier(sb, player);
            // v1.3.3 武魂真身：15 秒内普攻与直伤魂技统一 ×1.20（由数据包 zhen/begin 打上 dl_zhen_on 标签）
            if (com.douluo.ui.CombatEvents.inForm(player)) mul *= 1.20;
            return amount * (float) mul;
        } catch (Throwable ignored) {
            return amount;
        }
    }

    @Inject(method = "damage", at = @At("RETURN"))
    private void douluo$playerKnockbackMonster(DamageSource source, float amount, CallbackInfoReturnable<Boolean> cir) {
        if (!cir.getReturnValueZ()) return;
        try {
            LivingEntity self = (LivingEntity) (Object) this;
            if (!(self.getWorld() instanceof ServerWorld)) return;
            if (self instanceof PlayerEntity || !self.isAlive()) return;
            Entity attacker = source.getAttacker();
            if (!(attacker instanceof ServerPlayerEntity player)) return;
            Set<String> tags = self.getCommandTags();
            boolean beast = tags.contains("dl_soulbeast");
            boolean boss = false;
            int tier = 1;
            boolean hasAgeTier = false;
            for (String t : tags) {
                if (t.equals("dl_boss") || t.startsWith("dl_boss_")) boss = true;
                // v28：优先用这只魂兽「自己的年份档位」（dl_beast_agetier）；旧实体没有时退回物种基础档位
                if (t.startsWith("dl_beast_agetier")) {
                    try {
                        tier = Integer.parseInt(t.substring("dl_beast_agetier".length()));
                        hasAgeTier = true;
                    } catch (NumberFormatException ignored) {
                    }
                } else if (!hasAgeTier && t.startsWith("dl_beast_tier")) {
                    try {
                        tier = Integer.parseInt(t.substring("dl_beast_tier".length()));
                    } catch (NumberFormatException ignored) {
                    }
                }
            }
            if (!beast && !boss) return;
            // v27 魂环属性命中特效：仅魂技伤害（玩家带 dl_caster 标签）触发
            // v1.3.3 逐环触发：每个已吸收魂环都按自身物种属性与年份触发；非主属性按 30% 强度保留收益
            if (player.getCommandTags().contains("dl_caster")) {
                try {
                    Scoreboard sb = player.getScoreboard();
                    double[] dom = com.douluo.ui.RingMeta.dominantAttribute(sb, player);
                    int bestAttr = (int) dom[0];
                    ScoreboardObjective ringObj = sb.getObjective("dl_rings");
                    int ringCount = ringObj == null ? 0
                            : Math.max(0, Math.min(9, sb.getPlayerScore(player.getName().getString(), ringObj).getScore()));
                    for (int slot = 1; slot <= ringCount; slot++) {
                        int attr = com.douluo.ui.RingMeta.ringAttr(sb, player, slot);
                        if (attr <= 0) continue;
                        double power = com.douluo.ui.RingMeta.ringStrength(com.douluo.ui.RingMeta.ringYear(sb, player, slot));
                        if (attr != bestAttr) power *= 0.30;
                        if (power > 0.0) {
                            com.douluo.ui.RingMeta.applyAttributeHit(player, self, attr, power);
                        }
                    }
                } catch (Throwable ignored) {
                }
            }
            // v26：魂兽被玩家打中 → 中立魂兽激怒 30 秒并反击（天然敌对种本来就会打人）
            if (beast) {
                com.douluo.ui.SoulBeastManager.provoke(self);
                // 主动锁定攻击者：中立魂兽平时 setTarget 被拦截，原版索敌目标可能“卡在未锁定状态”，
                // 激怒后直接 setTarget(攻击者) 保证立刻反击，而不是等 AI 自己重新索敌。
                if (self instanceof net.minecraft.entity.mob.MobEntity mob) {
                    mob.setTarget(player);
                    mob.setAttacker(player);
                }
            }
            // Multi-hit skills apply their own final-strike impulse, never one per damage tick.
            if(source.isOf(com.douluo.ui.CombatEvents.SPIRIT))return;
            Vec3d d = self.getPos().subtract(player.getPos());
            Vec3d flat = new Vec3d(d.x, 0.0, d.z);
            if (flat.lengthSquared() < 1e-4) {
                Vec3d look = player.getRotationVec(1.0f);
                flat = new Vec3d(look.x, 0.0, look.z);
            }
            if (flat.lengthSquared() < 1e-4) {
                flat = new Vec3d(0.0, 0.0, 1.0);
            }
            flat = flat.normalize();
            double k;
            double up;
            if (boss) {
                // Boss 体量大：小幅击退 + 轻微上挑，既有反馈又不会被打出战场节奏
                k = 0.34;
                up = 0.12;
            } else {
                // 魂兽：一阶约 0.48，五阶约 0.70（越高阶越重但都能明显击退）
                k = 0.42 + Math.min(5, Math.max(1, tier)) * 0.055;
                up = 0.18;
            }
            self.addVelocity(flat.x * k, up, flat.z * k);
            self.velocityModified = true;
        } catch (Throwable ignored) {
            // 击退失败不影响正常伤害结算
        }
    }

    @ModifyVariable(method="heal", at=@At("HEAD"), argsOnly=true,index=1)
    private float douluo$healing(float value) {
        return com.douluo.ui.ElementSystem.heal((LivingEntity)(Object)this,value);
    }
}
