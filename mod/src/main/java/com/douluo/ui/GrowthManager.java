package com.douluo.ui;

import net.minecraft.entity.attribute.EntityAttributeInstance;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.scoreboard.Scoreboard;
import net.minecraft.scoreboard.ScoreboardObjective;
import net.minecraft.scoreboard.ScoreboardPlayerScore;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * v11 魂师成长系统：魂力等级越高，生命、防御、速度、攻击等基础属性越强；
 * 达到 40 级（魂宗）后解锁原版双击空格飞行（创造/旁观模式不受影响）。
 */
public final class GrowthManager {
    private static final Map<UUID, Boolean> FLY_UNLOCKED = new HashMap<>();
    /** v1.3.1：记录哪些玩家因进入 Boss 场地/禁飞战斗被临时收走飞行，离开后用于恢复提示。 */
    private static final Map<UUID, Boolean> FLY_BLOCKED = new HashMap<>();

    private static final UUID HP_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1001");
    private static final UUID ARMOR_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1002");
    private static final UUID TOUGH_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1003");
    private static final UUID SPEED_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1004");
    private static final UUID ATTACK_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1005");
    private static final UUID KB_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1006");
    // v12：兽武魂附体披甲期间的额外攻防加成（魂力归零解除附体时自动移除）
    private static final UUID ARMOR_ATTACK_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1007");
    private static final UUID ARMOR_BONUS_ARMOR_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1008");
    private static final UUID ARMOR_BONUS_TOUGH_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f1009");
    // v1.3.0 修复：魂环最大生命改用持久属性修饰符（原来用 health_boost 每秒续时会触发原版移除钳制，血条反复回血回不满）
    private static final UUID RING_HP_UUID = UUID.fromString("6a3f2c14-9d41-4b8e-a8f1-0d8b6f5f100a");

    private GrowthManager() {
    }

    public static int readScore(Scoreboard scoreboard, ServerPlayerEntity player, String objectiveName) {
        ScoreboardObjective objective = scoreboard.getObjective(objectiveName);
        if (objective == null) {
            return 0;
        }
        ScoreboardPlayerScore score = scoreboard.getPlayerScore(player.getName().getString(), objective);
        return score == null ? 0 : score.getScore();
    }

    public static void tick(MinecraftServer server) {
        Scoreboard scoreboard = server.getScoreboard();
        boolean attrTick = server.getTicks() % 5 == 0;
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            int power = readScore(scoreboard, player, "dl_power");
            int awakened = readScore(scoreboard, player, "dl_awakened");
            if (attrTick) {
                int wuhun = readScore(scoreboard, player, "dl_wuhun");
                int rings = Math.max(0, Math.min(9, readScore(scoreboard, player, "dl_rings")));
                int effective = awakened == 1 ? Math.max(1, Math.min(99, power)) : 0;
                // v27 魂环年份加成写入计分板（dl_ring_bonus = 百分比整数，供修炼面板展示）
                ScoreboardObjective bonusObj = scoreboard.getObjective("dl_ring_bonus");
                if (bonusObj != null) {
                    int bonusPct = (int) Math.round(RingMeta.totalBonus(scoreboard, player) * 100.0);
                    ScoreboardPlayerScore bs = scoreboard.getPlayerScore(player.getName().getString(), bonusObj);
                    if (bs != null) {
                        bs.setScore(bonusPct);
                    }
                }

                // v1.3.0 战力体系平衡（参考原著）：整体下调等级成长，40 级魂宗不再拥有夸张的三条血条
                double hp = effective * 0.22;
                double armor = effective * 0.12;
                double tough = effective * 0.04;
                double speed = effective * 0.00045;
                double attack = effective * 0.10;
                double kb = Math.min(0.35, effective * 0.003);

                apply(player, EntityAttributes.GENERIC_MAX_HEALTH, HP_UUID, "douluo.power.health", hp);
                apply(player, EntityAttributes.GENERIC_ARMOR, ARMOR_UUID, "douluo.power.armor", armor);
                apply(player, EntityAttributes.GENERIC_ARMOR_TOUGHNESS, TOUGH_UUID, "douluo.power.toughness", tough);
                apply(player, EntityAttributes.GENERIC_MOVEMENT_SPEED, SPEED_UUID, "douluo.power.speed", speed);
                apply(player, EntityAttributes.GENERIC_ATTACK_DAMAGE, ATTACK_UUID, "douluo.power.attack", attack);
                apply(player, EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, KB_UUID, "douluo.power.kb", kb);
                // 魂环生命加成：1~3 环 +4、4~6 环 +8、7~8 环 +12、9 环 +16（与原被动档位一致）
                double ringHp = rings >= 9 ? 16.0 : rings >= 7 ? 12.0 : rings >= 4 ? 8.0 : rings >= 1 ? 4.0 : 0.0;
                apply(player, EntityAttributes.GENERIC_MAX_HEALTH, RING_HP_UUID, "douluo.rings.health", ringHp);

                // v12：兽武魂附体（元素铠甲）期间视为披在身上的器武魂，额外提高攻击与防御
                boolean beastWuhun = wuhun == 2 || wuhun == 3 || wuhun == 4 || wuhun == 6 || wuhun == 8
                        || wuhun == 9 || wuhun == 11 || wuhun == 12 || wuhun == 16;
                boolean possessing = awakened == 1 && beastWuhun && player.getCommandTags().contains("dl_possessing");
                double armorAttack = possessing ? 1.5 + effective * 0.12 : 0.0;
                double armorDefense = possessing ? 3.0 + effective * 0.15 : 0.0;
                double armorTough = possessing ? 1.5 + effective * 0.06 : 0.0;
                apply(player, EntityAttributes.GENERIC_ATTACK_DAMAGE, ARMOR_ATTACK_UUID, "douluo.possess.attack", armorAttack);
                apply(player, EntityAttributes.GENERIC_ARMOR, ARMOR_BONUS_ARMOR_UUID, "douluo.possess.armor", armorDefense);
                apply(player, EntityAttributes.GENERIC_ARMOR_TOUGHNESS, ARMOR_BONUS_TOUGH_UUID, "douluo.possess.toughness", armorTough);

                // 仅当当前生命确实超过最大生命（例如魂环减少或临时增益结束）时钳制，平时不触碰血量
                float maxHealth = player.getMaxHealth();
                if (player.getHealth() > maxHealth) {
                    player.setHealth(maxHealth);
                }
            }
            // v1.3.1：飞行状态每 tick 检查，进入/离开禁飞区、战斗结束或残留 dl_nofly 标签时立即恢复，不再延迟 5 tick
            tickFlight(player, scoreboard, power, awakened);
        }
    }

    /**
     * v1.3.1 飞行修复：
     * - 仅在 douluo:boss_arena 维度，或唐门秘境试炼/药园战斗进行中（dl_tm_fight=1..2 且在该维度）禁止 40 级魂宗飞行；
     * - 离开禁飞机体/战斗后自动清理过期的 dl_nofly 标签（旧版异常退出可能残留，导致回到主世界也不能飞）；
     * - 离开禁飞区后立即恢复 allowFlying，并提示玩家飞行已恢复。
     */
    private static void tickFlight(ServerPlayerEntity player, Scoreboard scoreboard, int power, int awakened) {
        String dimension = player.getWorld().getRegistryKey().getValue().toString();
        boolean inBossArena = "douluo:boss_arena".equals(dimension);
        boolean inTangmen = "douluo:tangmen_realm".equals(dimension);
        int tmFight = readScore(scoreboard, player, "dl_tm_fight");
        boolean activeTangmenFight = inTangmen && tmFight >= 1 && tmFight <= 2;
        boolean hadNoFlyTag = player.getCommandTags().contains("dl_nofly");
        // 过期标签清理：不在 Boss 战场，也不在唐门试炼/药园战斗中，dl_nofly 不应继续生效
        if (hadNoFlyTag && !inBossArena && !activeTangmenFight) {
            player.getCommandTags().remove("dl_nofly");
            hadNoFlyTag = false;
        }
        boolean noFlyZone = inBossArena || (hadNoFlyTag && activeTangmenFight);
        boolean canFly = awakened == 1 && power >= 40;
        boolean creative = player.isCreative() || player.isSpectator();
        if (noFlyZone && !creative) {
            if (player.getAbilities().allowFlying || player.getAbilities().flying) {
                player.getAbilities().allowFlying = false;
                player.getAbilities().flying = false;
                player.sendAbilitiesUpdate();
            }
            if (canFly) {
                FLY_UNLOCKED.put(player.getUuid(), true);
                FLY_BLOCKED.put(player.getUuid(), true);
            }
        } else if (canFly) {
            if (!player.getAbilities().allowFlying) {
                player.getAbilities().allowFlying = true;
                player.getAbilities().flying = false;
                player.sendAbilitiesUpdate();
                if (!Boolean.TRUE.equals(FLY_UNLOCKED.get(player.getUuid()))) {
                    player.sendMessageToClient(Text.literal("§b【魂宗】魂力达到 40 级，已解锁飞行！双击空格起飞，Shift 降落。"), false);
                }
            }
            FLY_UNLOCKED.put(player.getUuid(), true);
            if (FLY_BLOCKED.remove(player.getUuid()) != null) {
                player.sendMessageToClient(Text.literal("§b已离开禁飞区域，40 级魂宗飞行已恢复。"), true);
            }
        } else if (!creative) {
            Boolean owned = FLY_UNLOCKED.remove(player.getUuid());
            FLY_BLOCKED.remove(player.getUuid());
            if ((owned != null && owned) || player.getAbilities().allowFlying) {
                player.getAbilities().allowFlying = false;
                player.getAbilities().flying = false;
                player.sendAbilitiesUpdate();
            }
        }
    }

    private static void apply(ServerPlayerEntity player, net.minecraft.entity.attribute.EntityAttribute attribute,
                              UUID uuid, String name, double amount) {
        EntityAttributeInstance inst = player.getAttributeInstance(attribute);
        if (inst == null) {
            return;
        }
        // 数值未变化时保持修饰符不动（避免反复移除最大生命修饰符导致当前血量被临时钳制而丢失）
        EntityAttributeModifier old = inst.getModifier(uuid);
        if (old != null && Math.abs(old.getValue() - amount) < 0.0001) {
            return;
        }
        if (old != null) {
            inst.removeModifier(uuid);
        }
        if (amount > 0.00001) {
            inst.addPersistentModifier(new EntityAttributeModifier(
                    uuid, name, amount, EntityAttributeModifier.Operation.ADDITION));
        }
    }

    public static void clear(UUID uuid) {
        FLY_UNLOCKED.remove(uuid);
        FLY_BLOCKED.remove(uuid);
    }
}