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
    /** v1.3.4：记录玩家上一次所在维度；跨维度（从副本按 L 传回主世界）后强制重发能力包，修复客户端仍显示禁飞。 */
    private static final Map<UUID, String> LAST_DIM = new HashMap<>();
    /** v1.3.4：跨维度后的能力包重发截止 tick。 */
    private static final Map<UUID, Integer> RESYNC_UNTIL = new HashMap<>();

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
            try {
            if (attrTick) {
                int wuhun = readScore(scoreboard, player, "dl_wuhun");
                int rings = Math.max(0, Math.min(9, readScore(scoreboard, player, "dl_rings")));
                // v1.3.4 v49：取得神位（dl_god_done=1）后等级上限由 99 突破至 100 级；未获神位仍止步 99
                int godDone = readScore(scoreboard, player, "dl_god_done");
                int maxLevel = godDone >= 1 ? 100 : 99;
                int effective = awakened == 1 ? Math.max(1, Math.min(maxLevel, power)) : 0;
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
                double hp = effective * 0.30;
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
                double ringHp = Math.max(0,Math.min(9,rings)) * 2.5;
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
            } catch (Exception ignored) {
                // v1.3.4 飞行修复：属性计算异常不得阻断飞行判定
            }
            // v1.3.1：飞行状态每 tick 检查，进入/离开禁飞区、战斗结束或残留 dl_nofly 标签时立即恢复，不再延迟 5 tick
            try {
                tickFlight(server, player, scoreboard, power, awakened);
            } catch (Exception ignored) {
            }
        }
    }

    static boolean grounded(ServerPlayerEntity player) {
        String dimension=player.getWorld().getRegistryKey().getValue().toString();
        boolean inBossArena = "douluo:boss_arena".equals(dimension) || "douluo:seagod_realm".equals(dimension)
                || "douluo:scarlet_altar".equals(dimension) || "douluo:slaughter_city".equals(dimension)
                || "douluo:god_realm".equals(dimension);
        boolean inTangmen = "douluo:tangmen_realm".equals(dimension);
        int tmFight = readScore(player.getScoreboard(), player, "dl_tm_fight");
        boolean activeTangmenFight = inTangmen && tmFight >= 1 && tmFight <= 2;
        return inBossArena || activeTangmenFight;
    }

    /** Recompute the no-flight rule from live dimension and quest state, including after reconnect. */
    private static void tickFlight(MinecraftServer server, ServerPlayerEntity player, Scoreboard scoreboard, int power, int awakened) {
        String dimension = player.getWorld().getRegistryKey().getValue().toString();
        int ticks = server.getTicks();
        String prevDim = LAST_DIM.put(player.getUuid(), dimension);
        boolean dimChanged = prevDim != null && !prevDim.equals(dimension);
        if (dimChanged) {
            // 跨维度后客户端会重建玩家实体；在接下来 100 tick 内持续重发能力包，避免 respawn 包覆盖导致无法起飞
            RESYNC_UNTIL.put(player.getUuid(), ticks + 100);
        }
        boolean noFlyZone=grounded(player);
        if(!noFlyZone)player.removeScoreboardTag("dl_nofly");
        boolean innate=awakened==1 && power>=40;
        boolean temporary=WingGift.tick(player,ticks,noFlyZone,innate);
        boolean canFly=innate || temporary;
        boolean creative = player.isCreative() || player.isSpectator();
        int resyncUntil = RESYNC_UNTIL.getOrDefault(player.getUuid(), -1);
        if (resyncUntil >= 0 && ticks > resyncUntil) {
            RESYNC_UNTIL.remove(player.getUuid());
            resyncUntil = -1;
        }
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
            boolean changed = false;
            if (!player.getAbilities().allowFlying) {
                player.getAbilities().allowFlying = true;
                player.getAbilities().flying = false;
                changed = true;
            }
            // 跨维度后定时重发，以及平时每 40 tick 兜底同步一次，保证客户端 abilities.allowFlying 与服务端一致
            if (changed || dimChanged || ticks <= resyncUntil || ticks % 40 == 0) {
                player.sendAbilitiesUpdate();
            }
            if (innate && changed && !Boolean.TRUE.equals(FLY_UNLOCKED.get(player.getUuid()))) {
                player.sendMessageToClient(Text.literal("§b【魂宗】魂力达到 40 级，已解锁飞行！双击 ").append(Text.keybind("key.jump")).append(" 起飞，").append(Text.keybind("key.sneak")).append(" 降落。"), false);
            }
            if(innate)FLY_UNLOCKED.put(player.getUuid(), true);
            if (FLY_BLOCKED.remove(player.getUuid()) != null && innate && (changed || dimChanged)) {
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
        LAST_DIM.remove(uuid); RESYNC_UNTIL.remove(uuid);
    }
}
