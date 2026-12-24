# -*- coding: utf-8 -*-
"""v22 补丁：SoulBeastManager —— 仅野外+森林、森林更密且含专属品种、击退抗性下调、生成判定优化。"""
p = r"D:\Users\32088\桌面\mc\work_uimod\src\main\java\com\douluo\ui\SoulBeastManager.java"
s = open(p, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, f"expect {cnt} got {s.count(old)}: {old[:70]}"
    s = s.replace(old, new)


# 1) 分区枚举：去掉 ICE
rep("    private enum ZoneKind {\n        NONE, WILD, FOREST, ICE\n    }",
    "    private enum ZoneKind {\n        NONE, WILD, FOREST\n    }")

# 2) 配置
rep("""    /** 森林：96 格内 110 只，进入立刻 36 只铺在 5~30 格视野内。 */
    private static final ZoneConfig FOREST_CFG = new ZoneConfig(110, 200L, 9, 36, 4.0, 40.0, 44);
    /** 极北之地：96 格内 50 只。 */
    private static final ZoneConfig ICE_CFG = new ZoneConfig(50, 360L, 7, 24, 6.0, 40.0, 40);
    /** 主世界野外：96 格内 42 只，接近原版生物密度。 */
    private static final ZoneConfig WILD_CFG = new ZoneConfig(42, 420L, 6, 18, 8.0, 44.0, 36);""",
    """    /** v22 森林：96 格内 150 只、每 2.8 秒补 10 只，进入立刻 44 只铺在 5~32 格视野内（魂兽极多）。 */
    private static final ZoneConfig FOREST_CFG = new ZoneConfig(150, 140L, 10, 44, 4.0, 42.0, 48);
    /** v22 主世界野外：96 格内 56 只、每 6.8 秒补 7 只，只生成常见品种。 */
    private static final ZoneConfig WILD_CFG = new ZoneConfig(56, 340L, 7, 22, 7.0, 46.0, 40);""")

# 3) zoneOf：极北不再刷魂兽；原版冰雪群系并入 WILD；皇家狩猎场并入 FOREST
rep("""            if (path.equals("xingdou_forest") || path.equals("xingdou_lake")
                    || path.equals("hunt_soul_forest") || path.equals("luori_forest")
                    || path.equals("binghuo")) {
                return ZoneKind.FOREST;
            }
            if (path.equals("jibei")) {
                return ZoneKind.ICE;
            }
            return ZoneKind.NONE;""",
    """            if (path.equals("xingdou_forest") || path.equals("xingdou_lake")
                    || path.equals("hunt_soul_forest") || path.equals("luori_forest")
                    || path.equals("binghuo") || path.equals("royal_hunt")) {
                return ZoneKind.FOREST;
            }
            // 极北之地（jibei）与所有城池/学院/宫殿等 douluo 群系：v22 起不再生成魂兽
            return ZoneKind.NONE;""")
rep("""        if (isIceZone(biome)) {
            return ZoneKind.ICE;
        }
        return ZoneKind.WILD;""",
    """        // v22：冰雪/针叶林等原版群系统一按野外处理（不再有独立的极北魂兽区）
        return ZoneKind.WILD;""")
rep("/** 是否允许魂兽出没的自然地带（主世界原版野外 + 星斗/猎魂/落日森林 + 极北之地）。 */",
    "/** 是否允许魂兽出没的自然地带（仅主世界原版野外 + 星斗/猎魂/落日/皇家狩猎场等森林；极北之地与各城池不生成）。 */")
rep(""" * 2) 星斗大森林/猎魂森林/落日森林（含中心湖、冰火两仪眼）密度远高于野外：96 格内最多约 110 只，
 *    进入区域立刻在 5~30 格内补刷 36 只；野外 96 格内约 42 只，接近原版生物的观感密度；极北之地 50 只；""",
    """ * 2) v22：魂兽只在「主世界野外」与「森林」生成（极北之地与各城池不再生成）；
 *    森林（星斗大森林/猎魂森林/落日森林/冰火两仪眼/皇家狩猎场）96 格内最多约 150 只、进入立刻铺 44 只，
 *    并拥有野外没有的专属品种（人面魔蛛、凤尾鸡冠蛇、冰晶雪狐、紫晶翼狮、冰原冰蝎、暗金恐爪熊、地穴蛛皇、
 *    极北雪猿、噬魂妖花、黄金鳄王、玄冰蛇皇）；野外 96 格内约 56 只，只生成曼陀罗蛇/幽冥狼/大地暴熊/疾风魔狼/紫雷鹰；""")

# 4) 击退抗性：从 0.25+tier*0.05 降到 0.04+tier*0.02（更容易被玩家击退）
rep("carrier.getAttributeInstance(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE).setBaseValue(0.25 + tier * 0.05);",
    "carrier.getAttributeInstance(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE).setBaseValue(0.04 + tier * 0.02);")

# 5) purgeVanillaMobs：只扫描玩家周围 100 格内的原版生物（空间检索，替代全维度遍历）
rep("""    private static void purgeVanillaMobs(ServerWorld world) {
        List<Entity> doomed = null;
        for (Entity e : world.iterateEntities()) {
            if (!(e instanceof MobEntity mob)) continue;
            if (!isSoulBeastZone(world, mob.getBlockPos())) continue;
            if (!isPurgeableVanillaMob(mob)) continue;
            if (doomed == null) doomed = new ArrayList<>();
            doomed.add(mob);
        }
        if (doomed != null) {
            for (Entity e : doomed) {
                e.discard();
            }
        }
    }""",
    """    private static void purgeVanillaMobs(ServerWorld world, ServerPlayerEntity around) {
        // v22 性能：只在玩家周围 100×56×100 的范围内做空间检索，不再每 20 tick 全维度遍历实体
        net.minecraft.util.math.Box box = around.getBoundingBox().expand(100.0, 56.0, 100.0);
        List<MobEntity> list = world.getEntitiesByClass(MobEntity.class, box,
                mob -> isSoulBeastZone(world, mob.getBlockPos()) && isPurgeableVanillaMob(mob));
        for (MobEntity mob : list) {
            mob.discard();
        }
    }""")

# 6) tick：自然生成逻辑重排（先判间隔再计数）、清理按 40 tick 且按玩家空间检索
rep("""        // 每 20 tick：清剿魂兽生态区内残留的原版自然生物（含旧存档里已经刷出的僵尸/骷髅等）
        if (tick % 20 == 0) {
            boolean anyInZone = false;
            for (ServerPlayerEntity player : overworld.getPlayers()) {
                if (!player.isSpectator() && isSoulBeastZone(overworld, player.getBlockPos())) {
                    anyInZone = true;
                    break;
                }
            }
            if (anyInZone) {
                purgeVanillaMobs(overworld);
            }
        }""",
    """        // 每 40 tick（v22：20→40，且只扫玩家周围 100 格）：清剿魂兽生态区内残留的原版自然生物
        if (tick % 40 == 0) {
            for (ServerPlayerEntity player : overworld.getPlayers()) {
                if (!player.isSpectator() && isSoulBeastZone(overworld, player.getBlockPos())) {
                    purgeVanillaMobs(overworld, player);
                }
            }
        }""")
rep("""                ZoneConfig cfg = zone == ZoneKind.FOREST ? FOREST_CFG
                        : (zone == ZoneKind.ICE ? ICE_CFG : WILD_CFG);
                int nearby = countNearbyBeasts(overworld, player, 96.0);
                if (nearby >= cfg.cap) continue;

                boolean entered = prev != zone;
                long last = LAST_SPAWN_MS.getOrDefault(uk, 0L);
                if (!entered && now - last < cfg.intervalMs) continue;
                LAST_SPAWN_MS.put(uk, now);
                if (entered) {
                    // 刚进入魂兽区域（含传送/读档/跨群系）：立刻在视野内铺开一大片
                    int burst = Math.min(cfg.burst, cfg.cap - nearby);
                    tryNaturalSpawn(overworld, player, burst, 5.0, 30.0, 40);
                } else {
                    int batch = Math.min(cfg.batch, cfg.cap - nearby);
                    tryNaturalSpawn(overworld, player, batch, cfg.minDist, cfg.maxDist, cfg.attempts);
                }""",
    """                ZoneConfig cfg = zone == ZoneKind.FOREST ? FOREST_CFG : WILD_CFG;
                // v22 性能：先判断刷新间隔 / 是否刚进入，再统计附近数量，避免每 5 tick 做无意义计数
                boolean entered = prev != zone;
                long last = LAST_SPAWN_MS.getOrDefault(uk, 0L);
                if (!entered && now - last < cfg.intervalMs) continue;
                int nearby = countNearbyBeasts(overworld, player, 96.0);
                if (nearby >= cfg.cap) continue;
                LAST_SPAWN_MS.put(uk, now);
                if (entered) {
                    // 刚进入魂兽区域（含传送/读档/跨群系）：立刻在视野内铺开一大片
                    int burst = Math.min(cfg.burst, cfg.cap - nearby);
                    tryNaturalSpawn(overworld, player, burst, 5.0, 32.0, 48);
                } else {
                    int batch = Math.min(cfg.batch, cfg.cap - nearby);
                    tryNaturalSpawn(overworld, player, batch, cfg.minDist, cfg.maxDist, cfg.attempts);
                }""")

# 7) countNearbyBeasts：空间检索
rep("""    private static int countNearbyBeasts(ServerWorld world, ServerPlayerEntity player, double radius) {
        int nearby = 0;
        double maxSq = radius * radius;
        for (Entity e : world.iterateEntities()) {
            if (e instanceof MobEntity && e.getCommandTags().contains("dl_soulbeast")
                    && e.squaredDistanceTo(player) < maxSq) {
                nearby++;
            }
        }
        return nearby;
    }""",
    """    private static int countNearbyBeasts(ServerWorld world, ServerPlayerEntity player, double radius) {
        double maxSq = radius * radius;
        // v22 性能：按 96 格包围盒做空间检索（只查 MobEntity），不再遍历全维度所有实体
        net.minecraft.util.math.Box box = player.getBoundingBox().expand(radius, 56.0, radius);
        List<MobEntity> list = world.getEntitiesByClass(MobEntity.class, box,
                e -> e.getCommandTags().contains("dl_soulbeast") && e.squaredDistanceTo(player) < maxSq);
        return list.size();
    }""")

# 8) isNearNpcOrVillage：空间检索
rep("""    private static boolean isNearNpcOrVillage(ServerWorld world, Vec3d pos) {
        for (Entity e : world.iterateEntities()) {
            if (e instanceof VillagerEntity && e.squaredDistanceTo(pos) < 24.0 * 24.0) return true;
            // 剧情 NPC（含中心湖两只 21 格巨兽）：只保留 10 格净空，避免巨兽周围大片湖岸刷不出魂兽
            if (e.getCommandTags().contains("dl_story_npc") && e.squaredDistanceTo(pos) < 10.0 * 10.0) return true;
        }
        return false;
    }""",
    """    private static boolean isNearNpcOrVillage(ServerWorld world, Vec3d pos) {
        // v22 性能：用空间索引分类型查询，替代每次生成尝试都全维度遍历实体
        net.minecraft.util.math.Box vBox = new net.minecraft.util.math.Box(pos, pos).expand(24.0, 24.0, 24.0);
        if (!world.getEntitiesByClass(VillagerEntity.class, vBox, e -> true).isEmpty()) return true;
        // 剧情 NPC（含中心湖两只 21 格巨兽）：只保留 10 格净空，避免巨兽周围大片湖岸刷不出魂兽
        net.minecraft.util.math.Box nBox = new net.minecraft.util.math.Box(pos, pos).expand(10.0, 10.0, 10.0);
        return !world.getOtherEntities(null, nBox, e -> e.getCommandTags().contains("dl_story_npc")).isEmpty();
    }""")

# 9) 物种池
rep("""    private static final String[] FOREST_SPECIES = {
            "mandala_snake", "man_face_spider", "ghost_wolf", "phoenix_tail_snake", "earth_bear",
            "amethyst_wing_lion", "gale_wolf", "purple_thunder_eagle", "crypt_spider_empress",
            "soul_eater_flower", "dark_gold_bear"
    };
    private static final int[] FOREST_WEIGHTS = {16, 12, 14, 12, 10, 9, 10, 8, 5, 4, 3};

    private static final String[] HUNT_SPECIES = {
            "mandala_snake", "man_face_spider", "ghost_wolf", "phoenix_tail_snake", "earth_bear",
            "ice_snow_fox", "gale_wolf", "amethyst_wing_lion", "purple_thunder_eagle"
    };
    private static final int[] HUNT_WEIGHTS = {24, 14, 18, 14, 12, 5, 8, 4, 3};

    private static final String[] ICE_SPECIES = {
            "ice_snow_fox", "ice_snow_fox", "icefield_scorpion", "icefield_scorpion",
            "polar_snow_ape", "xuanbing_snake_emperor"
    };

    private static final String[] WILD_SPECIES = {
            "mandala_snake", "ghost_wolf", "earth_bear", "gale_wolf",
            "purple_thunder_eagle", "soul_eater_flower", "man_face_spider"
    };
    private static final int[] WILD_WEIGHTS = {20, 18, 16, 12, 7, 4, 10};

    private static String pickSpecies(ServerWorld world, String biome) {
        if (biome.equals("douluo:jibei") || (biome.startsWith("minecraft:") && isIceZone(biome))) {
            return ICE_SPECIES[world.random.nextInt(ICE_SPECIES.length)];
        }
        if (biome.equals("douluo:xingdou_forest") || biome.equals("douluo:xingdou_lake")
                || biome.equals("douluo:luori_forest") || biome.equals("douluo:binghuo")) {
            return weightedPick(world, FOREST_SPECIES, FOREST_WEIGHTS);
        }
        if (biome.equals("douluo:hunt_soul_forest")) {
            return weightedPick(world, HUNT_SPECIES, HUNT_WEIGHTS);
        }
        return weightedPick(world, WILD_SPECIES, WILD_WEIGHTS);
    }

    private static boolean isIceZone(String biome) {
        return biome.equals("douluo:jibei") || biome.contains("snow") || biome.contains("frozen")
                || biome.contains("ice") || biome.contains("taiga") || biome.contains("grove")
                || biome.contains("peaks");
    }""",
    """    /**
     * v22 森林物种池（16 种全部可出现）。其中 11 种为「森林专属」，野外不会生成：
     * 人面魔蛛、凤尾鸡冠蛇、冰晶雪狐、紫晶翼狮、冰原冰蝎、暗金恐爪熊、地穴蛛皇、极北雪猿、噬魂妖花、黄金鳄王、玄冰蛇皇。
     * 权重上森林专属占比约 2/3，常见种（曼陀罗蛇/幽冥狼/大地暴熊/疾风魔狼/紫雷鹰）占比约 1/3。
     */
    private static final String[] FOREST_SPECIES = {
            "mandala_snake", "ghost_wolf", "earth_bear", "gale_wolf", "purple_thunder_eagle",
            "man_face_spider", "phoenix_tail_snake", "ice_snow_fox", "amethyst_wing_lion",
            "icefield_scorpion", "dark_gold_bear", "crypt_spider_empress", "polar_snow_ape",
            "soul_eater_flower", "golden_crocodile_king", "xuanbing_snake_emperor"
    };
    private static final int[] FOREST_WEIGHTS = {8, 7, 5, 6, 5, 12, 11, 7, 9, 6, 6, 4, 4, 4, 2, 2};

    /** v22 野外物种池：只生成 5 种常见魂兽，绝不出现森林专属品种。 */
    private static final String[] WILD_SPECIES = {
            "mandala_snake", "ghost_wolf", "earth_bear", "gale_wolf", "purple_thunder_eagle"
    };
    private static final int[] WILD_WEIGHTS = {26, 22, 20, 18, 14};

    private static String pickSpecies(ServerWorld world, String biome) {
        // 所有 douluo 命名空间的森林群系（由 zoneOf 放行）共用森林池；原版群系（野外）用野外池
        if (biome.startsWith("douluo:")) {
            return weightedPick(world, FOREST_SPECIES, FOREST_WEIGHTS);
        }
        return weightedPick(world, WILD_SPECIES, WILD_WEIGHTS);
    }""")

# 10) /douluo_beast list 输出补充栖息提示
rep("""                    .then(CommandManager.literal("list").executes(ctx -> {
                        StringBuilder sb = new StringBuilder("§6魂兽图鉴：");
                        for (String s : SPECIES) {
                            sb.append("\\n§7- ").append(DISPLAY_NAME.get(s)).append(" §8[碰撞箱 ")
                                    .append(CARRIER_DESC.get(s)).append("]");
                        }""",
    """                    .then(CommandManager.literal("list").executes(ctx -> {
                        StringBuilder sb = new StringBuilder("§6魂兽图鉴：§7（★=森林专属，野外不会生成）");
                        for (String s : SPECIES) {
                            boolean forestOnly = true;
                            for (String w : WILD_SPECIES) {
                                if (w.equals(s)) {
                                    forestOnly = false;
                                    break;
                                }
                            }
                            sb.append("\\n§7- ").append(DISPLAY_NAME.get(s)).append(forestOnly ? " §2★森林专属" : " §8野外常见")
                                    .append(" §8[碰撞箱 ").append(CARRIER_DESC.get(s)).append("]");
                        }""")

open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched SoulBeastManager OK, length", len(s))