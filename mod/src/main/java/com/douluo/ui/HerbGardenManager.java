package com.douluo.ui;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.ClickEvent;
import net.minecraft.text.HoverEvent;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * V1.4.1 7B：唐门「冰火阴阳培育」。
 * 9 块药田（冰 0-2 / 火 3-5 / 阴阳 6-8）、温度调节、冰火杂交、阴阳培育、图鉴、每日/每周订单与进阶丹药。
 * 入口：右键「唐门·药圃玉简」（CMD 2340）、独孤博对话、或 /douluo_herb 命令。
 */
public final class HerbGardenManager {
    private HerbGardenManager() {}

    private static final long DAY_MS = 86_400_000L;
    private static final String[] CROP_NAMES = {"空地", "普通药草", "八角玄冰草", "烈火杏娇疏", "水仙玉肌骨", "望穿秋水露", "绮罗郁金香"};
    private static final int[] CROP_CMD = {0, CustomItems.CMD_HERB_COMMON, CustomItems.CMD_HERB_BING, CustomItems.CMD_HERB_HUO,
            CustomItems.CMD_HERB_SHUIXIAN, CustomItems.CMD_HERB_WANGCHUAN, CustomItems.CMD_HERB_QILUO};
    private static final String[] CODEX_NAMES = {"普通药草", "八角玄冰草", "烈火杏娇疏", "水仙玉肌骨", "望穿秋水露",
            "绮罗郁金香", "冰火双生莲", "九叶阴阳芝", "冰心回魂丹", "赤阳淬体丹", "阴阳洗练散"};

    // 每日订单模板（按天轮换），每条：{需求CMD, 数量, 奖励类型, 奖励数量, 金魂币}；奖励类型 1=灵种 2=冰火灵液 3=魂环结晶
    private static final int[][][] DAILY_TASKS = {
            {{CustomItems.CMD_HERB_COMMON, 8, 1, 2, 30}, {CustomItems.CMD_HERB_BING, 1, 2, 1, 25}},
            {{CustomItems.CMD_HERB_COMMON, 6, 1, 2, 20}, {CustomItems.CMD_HERB_HUO, 1, 2, 1, 25}},
            {{CustomItems.CMD_HERB_COMMON, 10, 2, 1, 35}, {CustomItems.CMD_HERB_SHUIXIAN, 1, 1, 2, 30}},
            {{CustomItems.CMD_HERB_COMMON, 8, 1, 2, 30}, {CustomItems.CMD_HERB_WANGCHUAN, 1, 2, 1, 28}},
    };

    public static void init() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registry, environment) ->
                dispatcher.register(CommandManager.literal("douluo_herb")
                        .executes(ctx -> { menu(ctx.getSource().getPlayerOrThrow()); return 1; })
                        .then(CommandManager.argument("args", StringArgumentType.greedyString())
                                .executes(ctx -> {
                                    handleCommand(ctx.getSource(), StringArgumentType.getString(ctx, "args"));
                                    return 1;
                                }))));
    }

    // ===== 右键物品入口 =====
    public static boolean handleUse(ServerPlayerEntity player, ItemStack held, int cmd) {
        if (cmd == CustomItems.CMD_HERB_TABLET) {
            menu(player);
            return true;
        }
        HerbGardenData.PlayerData d = data(player);
        markCodex(player, d, cmd);
        switch (cmd) {
            case CustomItems.CMD_HERB_SHUANGLIAN -> {
                consumeOne(player, held);
                player.heal(player.getMaxHealth());
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 20 * 60, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 20 * 30, 0, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 20 * 10, 1, true, true, true));
                msg(player, "§d服下冰火双生莲：回满生命，力量 II 60 秒、抗性提升 30 秒。");
            }
            case CustomItems.CMD_HERB_YINZHI -> {
                consumeOne(player, held);
                player.heal(player.getMaxHealth() * 0.5f);
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 20 * 15, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 20 * 45, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 20 * 60, 0, true, true, true));
                msg(player, "§d服下九叶阴阳芝：回复 50% 生命，抗性 II 15 秒、伤害吸收与夜视。");
            }
            case CustomItems.CMD_BINGXIN_PILL -> {
                consumeOne(player, held);
                player.heal(player.getMaxHealth() * 0.4f);
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 20 * 10, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.FIRE_RESISTANCE, 20 * 20, 0, true, true, true));
                msg(player, "§b服下冰心回魂丹：回复 40% 生命，抗性 II 10 秒、防火 20 秒。");
            }
            case CustomItems.CMD_CHIYANG_PILL -> {
                consumeOne(player, held);
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 20 * 30, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 20 * 30, 1, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 20 * 12, 0, true, true, true));
                msg(player, "§c服下赤阳淬体丹：力量 II 与速度 II 30 秒，附带再生。");
            }
            case CustomItems.CMD_YINYANG_POWDER -> {
                consumeOne(player, held);
                for (var eff : List.copyOf(player.getStatusEffects())) {
                    var t = eff.getEffectType();
                    if (t == StatusEffects.POISON || t == StatusEffects.WITHER || t == StatusEffects.WEAKNESS
                            || t == StatusEffects.SLOWNESS || t == StatusEffects.MINING_FATIGUE
                            || t == StatusEffects.BLINDNESS || t == StatusEffects.NAUSEA || t == StatusEffects.HUNGER
                            || t == StatusEffects.LEVITATION || t == StatusEffects.DARKNESS || t == StatusEffects.UNLUCK) {
                        player.removeStatusEffect(t);
                    }
                }
                player.heal(player.getMaxHealth() * 0.25f);
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 20 * 60, 3, true, true, true));
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 20 * 15, 1, true, true, true));
                msg(player, "§6服下阴阳洗练散：净化负面状态，回复 25% 生命，伤害吸收 IV 60 秒。");
            }
            default -> { return false; }
        }
        player.getServerWorld().spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,
                player.getX(), player.getY() + 1.0, player.getZ(), 16, 0.4, 0.6, 0.4, 0.05);
        player.getServerWorld().playSound(null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.BLOCK_BREWING_STAND_BREW, SoundCategory.PLAYERS, 0.6f, 1.3f);
        return true;
    }

    // ===== 命令入口 =====
    private static void handleCommand(ServerCommandSource src, String raw) {
        ServerPlayerEntity p;
        try { p = src.getPlayerOrThrow(); } catch (Exception e) { return; }
        String[] a = raw.trim().split("\\s+");
        if (a.length == 0 || a[0].isEmpty()) { menu(p); return; }
        switch (a[0].toLowerCase()) {
            case "menu" -> menu(p);
            case "view" -> view(p);
            case "plant" -> plant(p, a);
            case "harvest" -> harvest(p, a);
            case "temp" -> temp(p, a);
            case "cross" -> cross(p, a);
            case "yin" -> yin(p, a);
            case "order" -> orders(p);
            case "deliver" -> deliver(p, a);
            case "codex" -> codex(p);
            case "help" -> help(p);
            default -> msg(p, "§c未知子命令，输入 /douluo_herb menu 打开药圃面板。");
        }
    }

    private static HerbGardenData.PlayerData data(ServerPlayerEntity p) {
        HerbGardenData g = HerbGardenData.get(p.getServerWorld());
        HerbGardenData.PlayerData d = g.of(p.getUuid());
        if (!d.initialized) {
            d.initialized = true;
            give(p, CustomItems.makeStack(CustomItems.CMD_HERB_SEED, 6));
            give(p, CustomItems.makeStack(CustomItems.CMD_HERB_TABLET, 1));
            g.changed();
            msg(p, "§6独孤博赠予你 §e6 枚冰火灵种§6 与 §e药圃玉简§6。右键玉简或输入 /douluo_herb 开始培育。");
        }
        rollPeriods(g, d);
        return d;
    }

    private static void rollPeriods(HerbGardenData g, HerbGardenData.PlayerData d) {
        long now = System.currentTimeMillis();
        long day = Math.floorDiv(now, DAY_MS);
        long week = Math.floorDiv(day - 3, 7);
        boolean dirty = false;
        if (d.dayKey != day) { d.dayKey = day; d.dailyMask = 0; dirty = true; }
        if (d.weekKey != week) { d.weekKey = week; d.weeklyClaimed = false; dirty = true; }
        if (dirty) g.changed();
    }

    // ===== 菜单 =====
    public static void menu(ServerPlayerEntity p) {
        HerbGardenData.PlayerData d = data(p);
        long now = System.currentTimeMillis();
        msg(p, "§6§l══ 唐门 · 冰火阴阳药圃 ══");
        msg(p, "§7温度：§f" + tempLabel(d.temp) + "§7（" + d.temp + "）  §7已种：" + plantedCount(d) + "/9  §7图鉴：" + Integer.bitCount(d.codex) + "/11");
        click(p, "§b[查看九宫药田]", "/douluo_herb view", "查看每块药田的作物与成熟倒计时");
        click(p, "§4[降温 · 冰泉田]  §7消耗冰火灵液×1", "/douluo_herb temp ice", "温度 -12（≤35 为极寒，冰系仙草加速）");
        click(p, "§c[升温 · 火泉田]  §7消耗冰火灵液×1", "/douluo_herb temp fire", "温度 +12（≥65 为炽热，火系仙草加速）");
        click(p, "§e[阴阳调和]  §7消耗冰火灵液×1", "/douluo_herb temp balance", "把温度调回 50（40~60 可杂交与培育阴阳仙草）");
        click(p, "§d[冰火杂交 / 阴阳培育]", "/douluo_herb help", "查看杂交配方与操作说明");
        click(p, "§a[每日 · 每周订单]", "/douluo_herb order", "提交药草换取金魂币、灵种、灵液与魂环结晶");
        click(p, "§6[仙草图鉴]", "/douluo_herb codex", "查看已发现的 11 种药草与丹药");
        click(p, "§7[刷新面板]", "/douluo_herb menu", "重新打开药圃面板");
        if (d.temp >= 40 && d.temp <= 60) msg(p, "§a当前阴阳调和，可进行杂交与阴阳培育。");
        else msg(p, "§7提示：杂交需要先把温度调到 40~60（阴阳台）。");
        p.getServerWorld().playSound(null, p.getX(), p.getY(), p.getZ(),
                SoundEvents.UI_BUTTON_CLICK.value(), SoundCategory.PLAYERS, 0.35f, 1.3f);
    }

    private static void view(ServerPlayerEntity p) {
        HerbGardenData.PlayerData d = data(p);
        long now = System.currentTimeMillis();
        msg(p, "§6══ 九宫药田（温度 " + d.temp + " · " + tempLabel(d.temp) + "）══");
        for (int i = 0; i < 9; i++) {
            String zone = i < 3 ? "§b冰田" : i < 6 ? "§c火田" : "§e阴阳田";
            var plot = d.plots[i];
            String body;
            if (plot.crop == 0) body = "§7空地";
            else if (plot.ready(now)) body = "§a" + CROP_NAMES[plot.crop] + " §2[已成熟]";
            else body = "§f" + CROP_NAMES[plot.crop] + " §7剩余 " + formatMs(plot.readyAt - now);
            msg(p, "§7[" + i + "] " + zone + " §7" + body);
        }
        click(p, "§a[一键收获全部成熟药草]", "/douluo_herb harvest all", "收获所有已成熟的地块");
        click(p, "§b[返回药圃面板]", "/douluo_herb menu", "返回");
    }

    private static void plant(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        if (a.length < 3) { msg(p, "§7用法：/douluo_herb plant <0-8> <1-6>"); return; }
        int slot, crop;
        try { slot = Integer.parseInt(a[1]); crop = Integer.parseInt(a[2]); }
        catch (Exception e) { msg(p, "§c编号必须是数字。"); return; }
        if (slot < 0 || slot > 8) { msg(p, "§c地块编号应为 0~8。"); return; }
        if (crop < 1 || crop > 6) { msg(p, "§c作物编号应为 1~6（1 普通药草、2 八角玄冰草、3 烈火杏娇疏、4 水仙玉肌骨、5 望穿秋水露、6 绮罗郁金香）。"); return; }
        if (d.plots[slot].crop != 0) { msg(p, "§c该地块已有作物，请先收获。"); return; }
        if (!zoneAllows(slot, crop)) {
            msg(p, "§c该作物不能种在此田：2/4 需冰田(0-2)，3/5 需火田(3-5)，6 需阴阳田(6-8)，1 可任意。");
            return;
        }
        if (countCmd(p, CustomItems.CMD_HERB_SEED) < 1) { msg(p, "§c缺少冰火灵种。可在工坊用 2 普通药草 + 1 冰火灵液 炼制 3 枚，或完成每日订单获取。"); return; }
        removeCmd(p, CustomItems.CMD_HERB_SEED, 1);
        long now = System.currentTimeMillis();
        boolean match = tempMatchesZone(d.temp, slot);
        long base = switch (crop) {
            case 1 -> 60_000L;
            case 2, 3 -> 150_000L;
            case 4, 5 -> 180_000L;
            default -> 240_000L;
        };
        long dur = (long) (base * (match ? 0.5 : 1.5));
        var plot = d.plots[slot];
        plot.crop = crop; plot.plantedAt = now; plot.readyAt = now + dur;
        HerbGardenData.get(p.getServerWorld()).changed();
        msg(p, "§a已种下 " + CROP_NAMES[crop] + " 到 [" + slot + "]，约 " + formatMs(dur) + (match ? " §2（温度适宜，生长加速）" : " §e（温度不适宜，生长减缓）"));
    }

    private static void harvest(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        if (a.length < 2) { msg(p, "§7用法：/douluo_herb harvest <0-8|all>"); return; }
        long now = System.currentTimeMillis();
        boolean changed = false;
        int got = 0;
        if ("all".equalsIgnoreCase(a[1])) {
            for (int i = 0; i < 9; i++) if (d.plots[i].ready(now)) { harvestOne(p, d, i, now); changed = true; got++; }
            if (got == 0) msg(p, "§7药田里还没有成熟的药草。");
        } else {
            int slot;
            try { slot = Integer.parseInt(a[1]); } catch (Exception e) { msg(p, "§c地块编号必须是数字。"); return; }
            if (slot < 0 || slot > 8) { msg(p, "§c地块编号应为 0~8。"); return; }
            if (d.plots[slot].crop == 0) { msg(p, "§7这块地是空的。"); return; }
            if (!d.plots[slot].ready(now)) { msg(p, "§7尚未成熟，还需 " + formatMs(d.plots[slot].readyAt - now) + "。"); return; }
            harvestOne(p, d, slot, now); changed = true; got = 1;
        }
        if (changed) { markCodexBits(p, d); HerbGardenData.get(p.getServerWorld()).changed(); }
    }

    private static void harvestOne(ServerPlayerEntity p, HerbGardenData.PlayerData d, int slot, long now) {
        var plot = d.plots[slot];
        int crop = plot.crop;
        boolean match = tempMatchesZone(d.temp, slot);
        int amount = crop == 1 ? 2 : 1;
        if (crop > 1 && match && p.getRandom().nextFloat() < 0.45f) amount++;
        if (crop == 6 && match && p.getRandom().nextFloat() < 0.25f) amount++;
        give(p, CustomItems.makeStack(CROP_CMD[crop], amount));
        if (crop > 1 && p.getRandom().nextFloat() < 0.25f) give(p, CustomItems.makeStack(CustomItems.CMD_HERB_SEED, 1));
        markCodexBit(d, crop);
        plot.crop = 0; plot.plantedAt = 0; plot.readyAt = 0;
        msg(p, "§a收获 " + CROP_NAMES[crop] + " ×" + amount + " §7（地块 [" + slot + "]）");
        p.getServerWorld().spawnParticles(net.minecraft.particle.ParticleTypes.HAPPY_VILLAGER,
                p.getX(), p.getY() + 1.0, p.getZ(), 8, 0.4, 0.5, 0.4, 0.05);
    }

    private static void temp(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        String mode = a.length > 1 ? a[1].toLowerCase() : "";
        int next;
        switch (mode) {
            case "ice", "cold" -> next = Math.max(0, d.temp - 12);
            case "fire", "hot" -> next = Math.min(100, d.temp + 12);
            case "balance", "mid" -> next = 50;
            default -> { msg(p, "§7用法：/douluo_herb temp <ice|fire|balance>"); return; }
        }
        if (next == d.temp) { msg(p, "§7温度已经到位，无需继续调节。"); return; }
        if (countCmd(p, CustomItems.CMD_YINYE) < 1) { msg(p, "§c需要 1 份冰火灵液（采药、炼药或订单获得）。"); return; }
        removeCmd(p, CustomItems.CMD_YINYE, 1);
        d.temp = next;
        HerbGardenData.get(p.getServerWorld()).changed();
        msg(p, "§b药圃温度已调至 " + d.temp + "（" + tempLabel(d.temp) + "）。");
        p.getServerWorld().playSound(null, p.getX(), p.getY(), p.getZ(),
                SoundEvents.BLOCK_FIRE_EXTINGUISH, SoundCategory.PLAYERS, 0.5f, mode.equals("fire") ? 0.8f : 1.3f);
    }

    private static void cross(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        if (a.length < 3) { msg(p, "§7用法：/douluo_herb cross <冰田格> <火田格>（两格相邻、都已成熟、温度 40~60）"); return; }
        if (d.temp < 40 || d.temp > 60) { msg(p, "§c需要阴阳调和温度（40~60），先用 /douluo_herb temp balance 调平。"); return; }
        int x, y;
        try { x = Integer.parseInt(a[1]); y = Integer.parseInt(a[2]); } catch (Exception e) { msg(p, "§c编号必须是数字。"); return; }
        if (x < 0 || x > 8 || y < 0 || y > 8 || x == y) { msg(p, "§c请选择两块不同的药田（0~8）。"); return; }
        if (!adjacent(x, y)) { msg(p, "§c两块药田必须上下或左右相邻才能授粉杂交。"); return; }
        long now = System.currentTimeMillis();
        var px = d.plots[x]; var py = d.plots[y];
        if (!px.ready(now) || !py.ready(now)) { msg(p, "§c两块地都必须有已成熟的药草。"); return; }
        boolean xIce = isIce(x, px.crop), xFire = isFire(x, py.crop);
        boolean yIce = isIce(y, py.crop), yFire = isFire(y, px.crop);
        if (!((xIce && yFire) || (yIce && xFire))) {
            msg(p, "§c冰火杂交需要一块成熟冰系药草（八角玄冰草/水仙玉肌骨）与一块成熟火系药草（烈火杏娇疏/望穿秋水露）。");
            return;
        }
        px.crop = 0; py.crop = 0; px.readyAt = 0; py.readyAt = 0;
        int amount = 1 + (p.getRandom().nextFloat() < 0.12f ? 1 : 0);
        give(p, CustomItems.makeStack(CustomItems.CMD_HERB_SHUANGLIAN, amount));
        markCodexBit(d, 7);
        HerbGardenData.get(p.getServerWorld()).changed();
        msg(p, "§d冰火交融！收获 §f冰火双生莲 §d×" + amount + "（已记入仙草图鉴）。");
        p.getServerWorld().spawnParticles(net.minecraft.particle.ParticleTypes.END_ROD,
                p.getX(), p.getY() + 1.2, p.getZ(), 18, 0.5, 0.7, 0.5, 0.08);
    }

    private static void yin(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        if (a.length < 3) { msg(p, "§7用法：/douluo_herb yin <阴阳田格> <相邻冰/火田格>（温度 40~60）"); return; }
        if (d.temp < 40 || d.temp > 60) { msg(p, "§c需要阴阳调和温度（40~60），先用 /douluo_herb temp balance 调平。"); return; }
        int x, y;
        try { x = Integer.parseInt(a[1]); y = Integer.parseInt(a[2]); } catch (Exception e) { msg(p, "§c编号必须是数字。"); return; }
        if (x < 0 || x > 8 || y < 0 || y > 8 || x == y || !adjacent(x, y)) { msg(p, "§c需要选择两块相邻的药田。"); return; }
        long now = System.currentTimeMillis();
        var px = d.plots[x]; var py = d.plots[y];
        if (!px.ready(now) || !py.ready(now)) { msg(p, "§c两块地都必须有已成熟的药草。"); return; }
        boolean xYin = x >= 6 && px.crop == 6 && (isIce(y, py.crop) || isFire(y, py.crop));
        boolean yYin = y >= 6 && py.crop == 6 && (isIce(x, px.crop) || isFire(x, px.crop));
        if (!(xYin || yYin)) { msg(p, "§c阴阳培育需要一株成熟的绮罗郁金香（种在阴阳田 6-8）与相邻的成熟冰系或火系药草。"); return; }
        px.crop = 0; py.crop = 0; px.readyAt = 0; py.readyAt = 0;
        int amount = 1 + (p.getRandom().nextFloat() < 0.10f ? 1 : 0);
        give(p, CustomItems.makeStack(CustomItems.CMD_HERB_YINZHI, amount));
        markCodexBit(d, 8);
        HerbGardenData.get(p.getServerWorld()).changed();
        msg(p, "§d阴阳二气交泰！收获 §f九叶阴阳芝 §d×" + amount + "（已记入仙草图鉴）。");
        p.getServerWorld().spawnParticles(net.minecraft.particle.ParticleTypes.TOTEM_OF_UNDYING,
                p.getX(), p.getY() + 1.2, p.getZ(), 20, 0.5, 0.7, 0.5, 0.1);
    }

    // ===== 订单 =====
    private static void orders(ServerPlayerEntity p) {
        HerbGardenData.PlayerData d = data(p);
        int[][] tasks = DAILY_TASKS[(int) Math.floorMod(d.dayKey, (long) DAILY_TASKS.length)];
        msg(p, "§6══ 药圃订单（每日 2 项 · 每周 1 项）══");
        for (int i = 0; i < 2; i++) {
            int[] t = tasks[i];
            boolean claimed = (d.dailyMask & (1 << i)) != 0;
            String reward = rewardName(t[2]) + "×" + t[3] + " + 金魂币×" + t[4];
            msg(p, "§e每日 " + (i + 1) + "：§f提交 " + CustomItems.nameOf(t[0]) + " ×" + t[1] + " §7→ " + reward + (claimed ? " §8[已领取]" : " §a[可领取]"));
            if (!claimed) click(p, "  §a[提交每日订单 " + (i + 1) + "]", "/douluo_herb deliver daily" + (i + 1), "持有足够材料时点击提交");
        }
        boolean odd = Math.floorMod(d.weekKey, 2L) == 1;
        int needCmd = odd ? CustomItems.CMD_HERB_YINZHI : CustomItems.CMD_HERB_SHUANGLIAN;
        String reward = odd ? "魂骨碎片×2 + 魂环结晶×4 + 金魂币×120" : "魂环结晶×3 + 金魂币×80";
        msg(p, "§6每周：§f提交 " + CustomItems.nameOf(needCmd) + " ×2 §7→ " + reward + (d.weeklyClaimed ? " §8[已领取]" : " §a[可领取]"));
        if (!d.weeklyClaimed) click(p, "  §6[提交每周订单]", "/douluo_herb deliver weekly", "持有足够仙草时点击提交");
        click(p, "§c[返回药圃面板]", "/douluo_herb menu", "返回");
    }

    private static void deliver(ServerPlayerEntity p, String[] a) {
        HerbGardenData.PlayerData d = data(p);
        if (a.length < 2) { msg(p, "§7用法：/douluo_herb deliver <daily1|daily2|weekly>"); return; }
        String which = a[1].toLowerCase();
        if (which.equals("weekly")) {
            if (d.weeklyClaimed) { msg(p, "§7本周订单已领取，下周刷新。"); return; }
            boolean odd = Math.floorMod(d.weekKey, 2L) == 1;
            int needCmd = odd ? CustomItems.CMD_HERB_YINZHI : CustomItems.CMD_HERB_SHUANGLIAN;
            if (countCmd(p, needCmd) < 2) { msg(p, "§c材料不足：需要 " + CustomItems.nameOf(needCmd) + " ×2。"); return; }
            removeCmd(p, needCmd, 2);
            if (odd) {
                give(p, CustomItems.makeStack(CustomItems.CMD_BONE_SHARD, 2));
                give(p, CustomItems.makeStack(CustomItems.CMD_CRYSTAL, 4));
                addGold(p, 120);
            } else {
                give(p, CustomItems.makeStack(CustomItems.CMD_CRYSTAL, 3));
                addGold(p, 80);
            }
            d.weeklyClaimed = true;
            HerbGardenData.get(p.getServerWorld()).changed();
            msg(p, "§6每周订单已提交，奖励已发放！");
            return;
        }
        if (!which.startsWith("daily")) { msg(p, "§7用法：/douluo_herb deliver <daily1|daily2|weekly>"); return; }
        int idx;
        try { idx = Integer.parseInt(which.substring(5)) - 1; } catch (Exception e) { idx = -1; }
        if (idx < 0 || idx > 1) { msg(p, "§c每日订单编号应为 1 或 2。"); return; }
        if ((d.dailyMask & (1 << idx)) != 0) { msg(p, "§7该每日订单今日已领取，明天刷新。"); return; }
        int[] t = DAILY_TASKS[(int) Math.floorMod(d.dayKey, (long) DAILY_TASKS.length)][idx];
        if (countCmd(p, t[0]) < t[1]) { msg(p, "§c材料不足：需要 " + CustomItems.nameOf(t[0]) + " ×" + t[1] + "。"); return; }
        removeCmd(p, t[0], t[1]);
        int rewardCmd = switch (t[2]) { case 1 -> CustomItems.CMD_HERB_SEED; case 2 -> CustomItems.CMD_YINYE; default -> CustomItems.CMD_CRYSTAL; };
        give(p, CustomItems.makeStack(rewardCmd, t[3]));
        addGold(p, t[4]);
        d.dailyMask |= 1 << idx;
        HerbGardenData.get(p.getServerWorld()).changed();
        msg(p, "§a每日订单已提交，获得 " + rewardName(t[2]) + "×" + t[3] + " 与 金魂币×" + t[4] + "。");
    }

    // ===== 图鉴 / 帮助 =====
    private static void codex(ServerPlayerEntity p) {
        HerbGardenData.PlayerData d = data(p);
        msg(p, "§6══ 冰火仙草图鉴（" + Integer.bitCount(d.codex) + "/11）══");
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < CODEX_NAMES.length; i++) {
            boolean has = (d.codex & (1 << (i + 1))) != 0;
            if (i > 0 && i % 4 == 0) { msg(p, sb.toString()); sb.setLength(0); }
            sb.append(has ? "§a✔ " : "§8✘ ").append(has ? CODEX_NAMES[i] : "？？？").append("  ");
        }
        if (sb.length() > 0) msg(p, sb.toString());
        click(p, "§b[返回药圃面板]", "/douluo_herb menu", "返回");
    }

    private static void help(ServerPlayerEntity p) {
        msg(p, "§6══ 冰火阴阳培育说明 ══");
        msg(p, "§7① 播种：/douluo_herb plant <0-8> <1-6>，每次消耗 1 冰火灵种。");
        msg(p, "§7  冰田 0-2 种 2/4；火田 3-5 种 3/5；阴阳田 6-8 种 6 绮罗郁金香；1 普通药草任意。");
        msg(p, "§7② 调温：温度 ≤35 冰田加速、≥65 火田加速、40~60 阴阳调和（可杂交）。调一次消耗 1 冰火灵液。");
        msg(p, "§7③ 冰火杂交：温度 40~60，相邻成熟的冰系 + 火系药草 → 冰火双生莲。");
        msg(p, "§7④ 阴阳培育：温度 40~60，相邻成熟的绮罗郁金香（阴阳田）+ 冰/火系药草 → 九叶阴阳芝。");
        msg(p, "§7⑤ 三件新丹方已加入唐门工坊·炼药（冰心回魂丹 / 赤阳淬体丹 / 阴阳洗练散）。");
        click(p, "§b[查看九宫药田]", "/douluo_herb view", "查看地块编号");
        click(p, "§a[返回药圃面板]", "/douluo_herb menu", "返回");
    }

    // ===== 工具函数 =====
    private static boolean zoneAllows(int slot, int crop) {
        return switch (crop) {
            case 2, 4 -> slot <= 2;
            case 3, 5 -> slot >= 3 && slot <= 5;
            case 6 -> slot >= 6;
            default -> true;
        };
    }
    private static boolean isIce(int slot, int crop) { return slot >= 0 && slot <= 2 && (crop == 2 || crop == 4); }
    private static boolean isFire(int slot, int crop) { return slot >= 3 && slot <= 5 && (crop == 3 || crop == 5); }
    private static boolean tempMatchesZone(int temp, int slot) {
        return slot <= 2 ? temp <= 35 : slot <= 5 ? temp >= 65 : temp >= 40 && temp <= 60;
    }
    private static String tempLabel(int temp) {
        if (temp <= 35) return "§b极寒";
        if (temp >= 65) return "§c炽热";
        if (temp >= 40 && temp <= 60) return "§e阴阳调和";
        return "§7温凉";
    }
    private static boolean adjacent(int a, int b) {
        int r1 = a / 3, c1 = a % 3, r2 = b / 3, c2 = b % 3;
        return Math.abs(r1 - r2) + Math.abs(c1 - c2) == 1;
    }
    private static int plantedCount(HerbGardenData.PlayerData d) {
        int n = 0; for (var plot : d.plots) if (plot.crop != 0) n++; return n;
    }
    private static String rewardName(int type) { return type == 1 ? "冰火灵种" : type == 2 ? "冰火灵液" : "魂环结晶"; }
    private static String formatMs(long ms) {
        long sec = Math.max(0, (ms + 999) / 1000);
        return sec >= 60 ? (sec / 60) + " 分 " + (sec % 60) + " 秒" : sec + " 秒";
    }
    private static void markCodex(ServerPlayerEntity p, HerbGardenData.PlayerData d, int cmd) {
        int bit = switch (cmd) {
            case CustomItems.CMD_HERB_COMMON -> 1;
            case CustomItems.CMD_HERB_BING -> 2;
            case CustomItems.CMD_HERB_HUO -> 3;
            case CustomItems.CMD_HERB_SHUIXIAN -> 4;
            case CustomItems.CMD_HERB_WANGCHUAN -> 5;
            case CustomItems.CMD_HERB_QILUO -> 6;
            case CustomItems.CMD_HERB_SHUANGLIAN -> 7;
            case CustomItems.CMD_HERB_YINZHI -> 8;
            case CustomItems.CMD_BINGXIN_PILL -> 9;
            case CustomItems.CMD_CHIYANG_PILL -> 10;
            case CustomItems.CMD_YINYANG_POWDER -> 11;
            default -> 0;
        };
        if (bit > 0) { d.codex |= 1 << bit; HerbGardenData.get(p.getServerWorld()).changed(); }
    }
    private static void markCodexBit(HerbGardenData.PlayerData d, int bit) { d.codex |= 1 << bit; }
    private static void markCodexBits(ServerPlayerEntity p, HerbGardenData.PlayerData d) {}

    private static void msg(ServerPlayerEntity p, String s) { p.sendMessage(Text.literal(s), false); }

    private static void click(ServerPlayerEntity p, String label, String command, String hover) {
        Text t = Text.literal(label).styled(s -> s
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND, command))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT, Text.literal(hover))));
        p.sendMessage(t, false);
    }

    private static void consumeOne(ServerPlayerEntity p, ItemStack held) {
        if (held == null || held.isEmpty()) return;
        held.decrement(1);
        if (held.isEmpty()) p.getInventory().setStack(p.getInventory().selectedSlot, ItemStack.EMPTY);
    }

    private static void give(ServerPlayerEntity p, ItemStack stack) {
        if (stack == null || stack.isEmpty()) return;
        if (!p.giveItemStack(stack)) p.dropItem(stack, false);
    }

    private static int countCmd(ServerPlayerEntity p, int cmd) {
        int n = 0;
        var inv = p.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack s = inv.getStack(i);
            if (!s.isEmpty() && CustomItems.cmdOf(s) == cmd) n += s.getCount();
        }
        ItemStack off = p.getOffHandStack();
        if (!off.isEmpty() && CustomItems.cmdOf(off) == cmd) n += off.getCount();
        return n;
    }

    private static boolean removeCmd(ServerPlayerEntity p, int cmd, int count) {
        int left = count;
        var inv = p.getInventory();
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack s = inv.getStack(i);
            if (!s.isEmpty() && CustomItems.cmdOf(s) == cmd) {
                int take = Math.min(left, s.getCount());
                s.decrement(take); left -= take;
                if (s.isEmpty()) inv.setStack(i, ItemStack.EMPTY);
            }
        }
        if (left > 0) {
            ItemStack off = p.getOffHandStack();
            if (!off.isEmpty() && CustomItems.cmdOf(off) == cmd) {
                int take = Math.min(left, off.getCount());
                off.decrement(take); left -= take;
            }
        }
        return left == 0;
    }

    private static void addGold(ServerPlayerEntity p, int amount) {
        try {
            int cur = SoulBoneManager.readScore(p, CurrencyManager.SCORE_GOLD);
            SoulBoneManager.setScore(p.getServer(), p, CurrencyManager.SCORE_GOLD, cur + amount);
        } catch (Throwable ignored) {}
    }
}