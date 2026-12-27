package com.douluo.ui;

import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtList;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.PersistentState;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * V1.4.1 7B：唐门「冰火阴阳培育」持久化数据（按玩家 UUID 存储）。
 * 9 块药田：0..2 冰泉田、3..5 火泉田、6..8 阴阳田；另有温度 0..100、仙草图鉴位掩码、每日/每周订单状态。
 */
public final class HerbGardenData extends PersistentState {
    private static final String KEY = "douluo_herb_garden_v1";

    public static final class Plot {
        public int crop;          // 0 空；1 普通药草 2 八角玄冰草 3 烈火杏娇疏 4 水仙玉肌骨 5 望穿秋水露 6 绮罗郁金香
        public long plantedAt;
        public long readyAt;
        public boolean ready(long now) { return crop > 0 && now >= readyAt; }
    }

    public static final class PlayerData {
        public int temp = 50;
        public final Plot[] plots = new Plot[9];
        public int codex;
        public long dayKey = -1;
        public long weekKey = -1;
        public int dailyMask;
        public boolean weeklyClaimed;
        public boolean initialized;
        public PlayerData() { for (int i = 0; i < 9; i++) plots[i] = new Plot(); }
    }

    private final Map<UUID, PlayerData> players = new HashMap<>();

    public static HerbGardenData get(ServerWorld world) {
        return world.getServer().getOverworld().getPersistentStateManager()
                .getOrCreate(HerbGardenData::read, HerbGardenData::new, KEY);
    }

    public PlayerData of(UUID uuid) {
        PlayerData d = players.get(uuid);
        if (d == null) { d = new PlayerData(); players.put(uuid, d); markDirty(); }
        return d;
    }

    public void changed() { markDirty(); }

    private static HerbGardenData read(NbtCompound nbt) {
        HerbGardenData out = new HerbGardenData();
        NbtCompound all = nbt.getCompound("Players");
        for (String key : all.getKeys()) {
            try {
                UUID id = UUID.fromString(key);
                NbtCompound c = all.getCompound(key);
                PlayerData d = new PlayerData();
                d.temp = Math.max(0, Math.min(100, c.getInt("Temp")));
                d.codex = c.getInt("Codex");
                d.dayKey = c.getLong("Day");
                d.weekKey = c.getLong("Week");
                d.dailyMask = c.getInt("Daily");
                d.weeklyClaimed = c.getBoolean("Weekly");
                d.initialized = c.getBoolean("Init");
                NbtList list = c.getList("Plots", 10);
                for (int i = 0; i < Math.min(9, list.size()); i++) {
                    NbtCompound p = list.getCompound(i);
                    Plot plot = d.plots[i];
                    plot.crop = p.getInt("Crop");
                    plot.plantedAt = p.getLong("Planted");
                    plot.readyAt = p.getLong("Ready");
                }
                out.players.put(id, d);
            } catch (Throwable ignored) {}
        }
        return out;
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt) {
        NbtCompound all = new NbtCompound();
        for (var e : players.entrySet()) {
            PlayerData d = e.getValue();
            NbtCompound c = new NbtCompound();
            c.putInt("Temp", d.temp);
            c.putInt("Codex", d.codex);
            c.putLong("Day", d.dayKey);
            c.putLong("Week", d.weekKey);
            c.putInt("Daily", d.dailyMask);
            c.putBoolean("Weekly", d.weeklyClaimed);
            c.putBoolean("Init", d.initialized);
            NbtList list = new NbtList();
            for (Plot plot : d.plots) {
                NbtCompound p = new NbtCompound();
                p.putInt("Crop", plot.crop);
                p.putLong("Planted", plot.plantedAt);
                p.putLong("Ready", plot.readyAt);
                list.add(p);
            }
            c.put("Plots", list);
            all.put(e.getKey().toString(), c);
        }
        nbt.put("Players", all);
        return nbt;
    }
}