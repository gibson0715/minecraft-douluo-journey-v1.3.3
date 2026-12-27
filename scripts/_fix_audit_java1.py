# -*- coding: utf-8 -*-
"""Terence 审计表 · Java 批量修复（第一批）。
逐项：P0-4 药剂名称/描述；P1-2 饱食度免费回血；P1-8 杀戮之都禁飞；P0-9 魂导器吞武魂武器；
P0-7 战场内模态商店/无敌残留 + /douluo_shop /douluo_beast 权限；P0-13 命令源维度；P0-14 命令源权限等级；
P0-8 重生清魂骨缓存；P0-12 魂兽/Boss 标签同步给客户端；P0-3 海神套装材质白名单。"""
import re
from pathlib import Path

R = Path(r"D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133\mod\src")
M = R / "main" / "java" / "com" / "douluo" / "ui"
C = R / "client" / "java" / "com" / "douluo" / "ui" / "client"
done, errors = [], []


def rd(p):
    return p.read_text(encoding="utf-8")


def wr(p, t):
    p.write_text(t, encoding="utf-8")


def rep(path, old, new, count=1, name=""):
    t = rd(path)
    n = t.count(old)
    if n == 0:
        errors.append(f"MISS {path.name}: {name or old[:60]!r}")
        return
    if count and n < count:
        errors.append(f"COUNT {path.name}: {name} found {n} < {count}")
        return
    t = t.replace(old, new) if count == 0 else t.replace(old, new, count)
    wr(path, t)
    done.append(f"{path.name}: {name or old[:50]}")


def sub_re(path, pat, repl, name="", expect=1, flags=re.S):
    t = rd(path)
    n = len(re.findall(pat, t, flags))
    if n < expect:
        errors.append(f"RE-MISS {path.name}: {name} found {n}")
        return
    t = re.sub(pat, repl, t, count=expect if expect else 0, flags=flags)
    wr(path, t)
    done.append(f"{path.name}: {name}")


# ---------- P0-4 药剂显示 ----------
ci = M / "CustomItems.java"
anchor = '        INFOS.put(CMD_GOLD, new Info("金魂币", Formatting.GOLD, "斗罗大陆通用货币，可在商人与工坊使用"));\n'
add = ('        INFOS.put(CMD_MANA_POTION, new Info("魂力药剂", Formatting.AQUA, "右键使用：回复魂力"));\n'
       '        INFOS.put(CMD_HEAL_POTION, new Info("疗伤药", Formatting.RED, "右键使用：快速回复生命"));\n'
       '        INFOS.put(CMD_ANTIDOTE, new Info("解毒剂", Formatting.GREEN, "右键使用：解除中毒状态"));\n')
rep(ci, anchor, anchor + add, name="INFOS potions")

# ---------- P1-2 饱食度锁定不再白嫖自然回血（饱和度锁 0） ----------
hm = M / "mixin" / "HungerManagerMixin.java"
rep(hm,
    "        if (self.getSaturationLevel() != 20.0f) {\n            self.setSaturationLevel(20.0f);\n        }",
    "        // V1.5.0 审计 P1-2：饱和度固定为 0 —— 饱食度仍锁 20 不会挨饿，但不再触发自然回血（此前 20 饱和度 = 白嫖 2HP/s）\n        if (self.getSaturationLevel() != 0.0f) {\n            self.setSaturationLevel(0.0f);\n        }",
    name="saturation 0")

# ---------- P1-8 杀戮之都禁飞 ----------
gm = M / "GrowthManager.java"
rep(gm,
    '        boolean inBossArena = "douluo:boss_arena".equals(dimension) || "douluo:seagod_realm".equals(dimension)\n'
    '                || "douluo:scarlet_altar".equals(dimension);',
    '        boolean inBossArena = "douluo:boss_arena".equals(dimension) || "douluo:seagod_realm".equals(dimension)\n'
    '                || "douluo:scarlet_altar".equals(dimension) || "douluo:slaughter_city".equals(dimension);',
    name="slaughter nofly")

# ---------- P0-9 魂导器存入拒绝武魂临时武器 ----------
st = M / "SoulToolManager.java"
rep(st,
    "        ItemStack src = inv.getStack(invIndex);\n        if (src == null || src.isEmpty()) return false;\n        int move = half ? Math.max(1, (src.getCount() + 1) / 2) : src.getCount();",
    "        ItemStack src = inv.getStack(invIndex);\n        if (src == null || src.isEmpty()) return false;\n        if (WuhunManager.isWuhunWeapon(src)) {\n            player.sendMessage(Text.literal(\"§c武魂凝成的武器不能存入魂导器。\"), true);\n            return false;\n        }\n        int move = half ? Math.max(1, (src.getCount() + 1) / 2) : src.getCount();",
    name="deposit wuhun weapon block")

# ---------- P0-7 战场/试炼禁止模态商店 & 对话无敌 ----------
db = M / "DialogBridge.java"
sub_re(db,
       r"(    /\*\* 对话选项打开商城 / 觉醒等模态界面：保留当前会话与无敌。 \*/\n    public static void noteModalOpen\(ServerPlayerEntity player\) \{\n        if \(player == null\) \{\n            return;\n        \}\n)",
       "    /** V1.5.0：玩家是否处于战场 / 试炼等战斗场景（这些场景禁止模态界面与对话无敌留存）。 */\n"
       "    public static boolean inCombatZone(ServerPlayerEntity player) {\n"
       "        if (player == null) return false;\n"
       "        String dim = player.getWorld().getRegistryKey().getValue().toString();\n"
       "        if (\"douluo:boss_arena\".equals(dim) || \"douluo:slaughter_city\".equals(dim)\n"
       "                || \"douluo:scarlet_altar\".equals(dim) || \"douluo:tangmen_realm\".equals(dim)) {\n"
       "            return true;\n"
       "        }\n"
       "        return player.getCommandTags().contains(\"dl_in_arena\") || player.getCommandTags().contains(\"dl_shalu_fighting\");\n"
       "    }\n\n"
       "\\1"
       "        if (inCombatZone(player)) {\n"
       "            closeDialog(player);\n"
       "            return;\n"
       "        }\n",
       name="inCombatZone + noteModalOpen guard")
sub_re(db,
       r"(    public static void reopenDialog\(MinecraftServer server, ServerPlayerEntity player, int sessionId\) \{\n        if \(player == null \|\| sessionId <= 0\) \{\n            return;\n        \}\n)",
       "\\1        if (inCombatZone(player)) {\n            return;\n        }\n",
       name="reopenDialog guard")
rep(db,
    "server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent(), raw);",
    "server.getCommandSource().withEntity(player).withPosition(player.getPos()).withWorld(player.getServerWorld()).withSilent(), raw);",
    name="handleChoice withWorld")

# ---------- ShopManager / ProfessionManager 战场守卫 ----------
sm = M / "ShopManager.java"
sub_re(sm,
       r"(    public static void openShop\(MinecraftServer server, ServerPlayerEntity player, String shopId\) \{\n        if \(player == null\) return;\n)",
       "\\1        if (DialogBridge.inCombatZone(player)) {\n            player.sendMessage(Text.literal(\"§e战斗或试炼进行中，无法打开商店。\"), true);\n            return;\n        }\n",
       name="openShop guard")
sub_re(sm,
       r"(    public static boolean handleBuy\(MinecraftServer server, ServerPlayerEntity player, int goodsId, int qty\) \{\n        if \(player == null\) return false;\n)",
       "\\1        if (DialogBridge.inCombatZone(player)) {\n            player.sendMessage(Text.literal(\"§e战斗或试炼进行中，无法购买物品。\"), true);\n            return false;\n        }\n",
       name="handleBuy guard")
pm = M / "ProfessionManager.java"
sub_re(pm,
       r"(    public static boolean craft\(MinecraftServer server, ServerPlayerEntity player, int recipeId\) \{\n        WorkshopData\.Recipe r = WorkshopData\.find\(recipeId\);\n        if \(r == null\) \{\n            return false;\n        \}\n)",
       "\\1        if (DialogBridge.inCombatZone(player)) {\n            player.sendMessage(Text.literal(\"§e战斗或试炼进行中，无法进行工坊制作。\"), true);\n            return false;\n        }\n",
       name="craft guard")

# ---------- P0-14 / P0-13 命令源权限与维度 ----------
tm = M / "TangmenManager.java"
rep(tm, "player.getCommandSource().withSilent()", "player.getCommandSource().withLevel(2).withSilent()", count=0, name="withLevel(2)")
sb = M / "SoulBoneManager.java"
rep(sb, "player.getCommandSource().withSilent()", "player.getCommandSource().withLevel(2).withSilent()", count=0, name="withLevel(2)")
rep(sb,
    "    private static boolean useQiluo(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {",
    "    /** V1.5.0 审计 P0-8：重生后清掉魂骨加成缓存，下一 tick 按实际魂骨重算（防死亡掉落魂骨后加成残留）。 */\n"
    "    public static void forgetBonus(java.util.UUID uuid) {\n"
    "        BONUS_CACHE.remove(uuid);\n"
    "    }\n\n"
    "    private static boolean useQiluo(MinecraftServer server, ServerPlayerEntity player, ItemStack held) {",
    name="forgetBonus")

du = M / "DouluoUiMod.java"
rep(du, "server.getCommandSource().withEntity(player).withPosition(player.getPos()).withSilent()",
    "server.getCommandSource().withEntity(player).withPosition(player.getPos()).withWorld(player.getServerWorld()).withSilent()",
    count=0, name="withWorld x N")
rep(du,
    'dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluo_shop")\n                        .executes(ctx -> {',
    'dispatcher.register(net.minecraft.server.command.CommandManager.literal("douluo_shop")\n                        .requires(src -> src.hasPermissionLevel(2))\n                        .executes(ctx -> {',
    name="douluo_shop perm")
# 频道与缓存
rep(du, '    public static final Identifier BOSS_CHANNEL = new Identifier("douluoui", "boss");',
    '    public static final Identifier BOSS_CHANNEL = new Identifier("douluoui", "boss");\n'
    '    /** v1.5.0：附近魂兽（实体 id + 年份档位）同步通道。 */\n'
    '    public static final Identifier BEAST_CHANNEL = new Identifier("douluoui", "beast");',
    name="BEAST_CHANNEL")
rep(du, '    private static final Map<UUID, String> LAST_BOSS = new java.util.concurrent.ConcurrentHashMap<>();',
    '    private static final Map<UUID, String> LAST_BOSS = new java.util.concurrent.ConcurrentHashMap<>();\n'
    '    private static final Map<UUID, String> LAST_BEAST = new java.util.concurrent.ConcurrentHashMap<>();',
    name="LAST_BEAST")
rep(du, '                LAST_BOSS.remove(handler.player.getUuid());',
    '                LAST_BOSS.remove(handler.player.getUuid());\n                LAST_BEAST.remove(handler.player.getUuid());',
    name="disconnect LAST_BEAST")
rep(du, '            LAST_BOSS.clear();', '            LAST_BOSS.clear();\n            LAST_BEAST.clear();', name="stop LAST_BEAST")
rep(du,
    "                    try {\n                        syncBoss(server);\n                    } catch (Exception ignored) {\n                    }",
    "                    try {\n                        syncBoss(server);\n                        syncBeasts(server);\n                    } catch (Exception ignored) {\n                    }",
    name="call syncBeasts")
rep(du,
    '    /** v26：把玩家附近最近存活的 Boss 载体（带 dl_boss 标签的 LivingEntity）id 与名字下发给客户端顶部血条。 */',
    '    /** v1.5.0：dl_boss 或 dl_boss_*（试炼 Boss 只带后缀标签）都算 Boss，修复试炼 Boss 无 BGM / 无顶部血条。 */\n'
    '    private static boolean hasBossTag(net.minecraft.entity.mob.MobEntity e) {\n'
    '        for (String t : e.getCommandTags()) {\n'
    '            if (t.equals("dl_boss") || t.startsWith("dl_boss_")) return true;\n'
    '        }\n'
    '        return false;\n'
    '    }\n\n'
    '    /** v26：把玩家附近最近存活的 Boss 载体（带 dl_boss 标签的 LivingEntity）id 与名字下发给客户端顶部血条。 */',
    name="hasBossTag")
rep(du,
    '                    e -> e.isAlive() && !e.isRemoved() && e.getCommandTags().contains("dl_boss"));',
    '                    e -> e.isAlive() && !e.isRemoved() && hasBossTag(e));',
    name="syncBoss predicate")
beasts_src = '''    /** v1.5.0：把玩家 48 格内的魂兽（实体 id + 年份档位）同步给客户端 —— 客户端拿不到命令标签，魂兽血条此前全部失效。 */
    private static void syncBeasts(MinecraftServer server) {
        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!hasUiClient(player)) {
                continue;
            }
            if (!(player.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            List<net.minecraft.entity.mob.MobEntity> cands = world.getEntitiesByClass(net.minecraft.entity.mob.MobEntity.class,
                    player.getBoundingBox().expand(48.0, 24.0, 48.0),
                    e -> e.isAlive() && !e.isRemoved() && e.getCommandTags().contains("dl_soulbeast"));
            int n = cands.size();
            int[] ids = new int[n];
            int[] tiers = new int[n];
            for (int i = 0; i < n; i++) {
                net.minecraft.entity.mob.MobEntity e = cands.get(i);
                ids[i] = e.getId();
                int tier = 1;
                for (String t : e.getCommandTags()) {
                    if (t.startsWith("dl_beast_agetier")) {
                        try { tier = Integer.parseInt(t.substring("dl_beast_agetier".length())); } catch (NumberFormatException ignored) {}
                        break;
                    }
                    if (t.startsWith("dl_beast_tier")) {
                        try { tier = Integer.parseInt(t.substring("dl_beast_tier".length())); } catch (NumberFormatException ignored) {}
                    }
                }
                tiers[i] = tier;
            }
            StringBuilder sigb = new StringBuilder();
            for (int i = 0; i < n; i++) sigb.append(ids[i]).append(':').append(tiers[i]).append(',');
            String sig = sigb.toString();
            if (sig.equals(LAST_BEAST.get(player.getUuid()))) {
                continue;
            }
            PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
            buf.writeVarInt(n);
            for (int i = 0; i < n; i++) {
                buf.writeVarInt(ids[i]);
                buf.writeVarInt(tiers[i]);
            }
            ServerPlayNetworking.send(player, BEAST_CHANNEL, buf);
            LAST_BEAST.put(player.getUuid(), sig);
        }
    }

'''
rep(du, "    private static int readScore(Scoreboard scoreboard, ServerPlayerEntity player, String objectiveName) {",
    beasts_src + "    private static int readScore(Scoreboard scoreboard, ServerPlayerEntity player, String objectiveName) {",
    name="syncBeasts method")
sub_re(du,
       r"(ServerPlayerEvents\.AFTER_RESPAWN\.register\(\(oldPlayer, newPlayer, alive\) -> \{\s*\n(\s*)DialogBridge\.onPlayerRespawn\(newPlayer\);)",
       "\\1\n\\2SoulBoneManager.forgetBonus(newPlayer.getUuid());",
       name="AFTER_RESPAWN forgetBonus")

# ---------- P0-12 客户端魂兽同步 ----------
cl = C / "DouluoUiClient.java"
boss_rx = '''        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.BOSS_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int bossId = buf.readInt();
                    final String bossName = buf.readString(96);
                    client.execute(() -> MobOverlayRenderer.setBoss(bossId, bossName));
                });
'''
beast_rx = '''        // v1.5.0：接收服务端同步的附近魂兽（实体 id + 年份档位），修复客户端无命令标签导致魂兽血条/样式全部失效
        ClientPlayNetworking.registerGlobalReceiver(DouluoUiMod.BEAST_CHANNEL,
                (client, handler, buf, responseSender) -> {
                    final int n = buf.readVarInt();
                    final int[] ids = new int[n];
                    final int[] tiers = new int[n];
                    for (int i = 0; i < n; i++) {
                        ids[i] = buf.readVarInt();
                        tiers[i] = buf.readVarInt();
                    }
                    client.execute(() -> MobOverlayRenderer.setBeasts(ids, tiers));
                });
'''
rep(cl, boss_rx, boss_rx + beast_rx, name="BEAST receiver")

mo = C / "MobOverlayRenderer.java"
rep(mo, "    private static final Set<UUID> SEEN = new HashSet<>();",
    "    private static final Set<UUID> SEEN = new HashSet<>();\n"
    "    /** v1.5.0：服务端同步的附近魂兽（实体 id → 年份档位）；客户端实体没有命令标签，必须靠同步。 */\n"
    "    private static final Map<Integer, Integer> SOUL_BEASTS = new HashMap<>();\n\n"
    "    public static void setBeasts(int[] ids, int[] tiers) {\n"
    "        SOUL_BEASTS.clear();\n"
    "        for (int i = 0; i < ids.length && i < tiers.length; i++) {\n"
    "            SOUL_BEASTS.put(ids[i], tiers[i]);\n"
    "        }\n"
    "    }\n\n"
    "    public static void clearBeasts() {\n"
    "        SOUL_BEASTS.clear();\n"
    "    }",
    name="SOUL_BEASTS map")
rep(mo,
    "    private static boolean isSoulBeast(Entity e) {\n        return e.getCommandTags().contains(\"dl_soulbeast\");\n    }",
    "    private static boolean isSoulBeast(Entity e) {\n        return SOUL_BEASTS.containsKey(e.getId()) || e.getCommandTags().contains(\"dl_soulbeast\");\n    }",
    name="isSoulBeast")
rep(mo,
    "    private static int beastTier(Entity e) {\n        int fallback = 1;",
    "    private static int beastTier(Entity e) {\n        Integer synced = SOUL_BEASTS.get(e.getId());\n        if (synced != null) return synced;\n        int fallback = 1;",
    name="beastTier synced")
rep(mo,
    "            NEARBY.clear();\n            TRACK.clear();\n            DMGS.clear();\n            HUD_MOBS.clear();\n            return;",
    "            NEARBY.clear();\n            TRACK.clear();\n            DMGS.clear();\n            HUD_MOBS.clear();\n            SOUL_BEASTS.clear();\n            return;",
    name="clear on world null")

# ---------- P0-3 海神套装材质白名单 ----------
ps = C / "PlayerStage.java"
rep(ps,
    'Set.of("leather","chainmail","gold","iron","diamond","netherite","turtle")',
    'Set.of("leather","chainmail","gold","iron","diamond","netherite","turtle","seagod")',
    name="MATERIALS seagod")

# ---------- /douluo_beast 权限 ----------
sbm = M / "SoulBeastManager.java"
rep(sbm,
    'dispatcher.register(CommandManager.literal("douluo_beast")',
    'dispatcher.register(CommandManager.literal("douluo_beast")\n                .requires(src -> src.hasPermissionLevel(2))',
    name="douluo_beast perm")

print("DONE", len(done))
print("\n".join(done))
if errors:
    print("\nERRORS:")
    print("\n".join(errors))