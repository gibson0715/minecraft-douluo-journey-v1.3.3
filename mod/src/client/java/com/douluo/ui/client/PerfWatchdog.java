package com.douluo.ui.client;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.Entity;
import net.minecraft.registry.RegistryKey;
import net.minecraft.world.World;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.util.List;

/**
 * v50 性能看门狗（纯客户端、低开销）：
 * 1) 记录维度切换（进入/离开唐门、海神领域、Boss 战场、返回主世界等），方便在日志里定位「从副本回到主世界」时刻；
 * 2) 逐帧统计帧耗时，单帧 >= 180ms 视为明显卡顿：写入一行 [douluo-perf] 日志，
 *    附带该帧内 GC 暂停耗时/次数、堆内存占用、已加载实体数；
 * 3) 每 30 秒若窗口内出现过卡顿帧，再输出一条汇总（帧数、卡顿次数、最大帧耗时、GC 总耗时）。
 * 正常帧只做 2 次 nanoTime 与 2 次 MXBean 计数读取，不分配对象；只有真正卡顿时才拼字符串写日志。
 * 排查「返回主世界后每隔几秒卡一次」时，直接看 logs/latest.log 中的 [douluo-perf] 即可区分：
 *   gcInFrame 接近帧耗时 → GC 暂停；gcInFrame 很小 → 渲染/区块重建/其他 mod 开销。
 */
public final class PerfWatchdog {
    private static final Logger LOG = LoggerFactory.getLogger("douluo-perf");
    private static final long HICCUP_MS = 180L;
    private static final long LOG_GAP_MS = 1500L;
    private static final long SUMMARY_GAP_MS = 30000L;
    private static final long MB = 1024L * 1024L;

    private static List<GarbageCollectorMXBean> gcs;
    private static long lastFrameNs = 0L;
    private static long lastGcMs = 0L;
    private static long lastGcCount = 0L;
    private static long lastLogMs = 0L;
    private static long windowStartMs = 0L;
    private static long windowGcMs0 = 0L;
    private static long windowGcCount0 = 0L;
    private static int windowFrames = 0;
    private static int windowHiccups = 0;
    private static long windowMaxFrameMs = 0L;
    private static long windowMaxGcMs = 0L;
    private static RegistryKey<World> lastDimKey = null;
    private static String lastDimName = "(none)";

    private PerfWatchdog() {
    }

    public static void init() {
        try {
            gcs = ManagementFactory.getGarbageCollectorMXBeans();
        } catch (Throwable ignored) {
            gcs = null;
        }
        HudRenderCallback.EVENT.register(PerfWatchdog::onHud);
        ClientTickEvents.END_CLIENT_TICK.register(PerfWatchdog::onClientTick);
    }

    private static long gcTimeMs() {
        if (gcs == null) return 0L;
        long sum = 0L;
        for (int i = 0; i < gcs.size(); i++) {
            long v = gcs.get(i).getCollectionTime();
            if (v > 0L) sum += v;
        }
        return sum;
    }

    private static long gcCount() {
        if (gcs == null) return 0L;
        long sum = 0L;
        for (int i = 0; i < gcs.size(); i++) {
            long v = gcs.get(i).getCollectionCount();
            if (v > 0L) sum += v;
        }
        return sum;
    }

    private static long usedMb() {
        Runtime rt = Runtime.getRuntime();
        return (rt.totalMemory() - rt.freeMemory()) / MB;
    }

    private static long maxMb() {
        return Runtime.getRuntime().maxMemory() / MB;
    }

    private static int loadedEntities(MinecraftClient client) {
        int n = 0;
        try {
            for (Entity ignored : client.world.getEntities()) {
                n++;
            }
        } catch (Throwable ignored) {
        }
        return n;
    }

    /** 切维度时由 tick 记录并重置帧计时，避免把传送瞬间的长帧误记成持续卡顿。 */
    private static void onClientTick(MinecraftClient client) {
        if (client == null || client.world == null) {
            lastDimKey = null;
            lastFrameNs = 0L;
            return;
        }
        RegistryKey<World> key = client.world.getRegistryKey();
        if (key != lastDimKey) {
            lastDimKey = key;
            String name;
            try {
                name = key.getValue().toString();
            } catch (Throwable t) {
                name = "?";
            }
            if (!name.equals(lastDimName)) {
                LOG.info("[douluo-perf] dimension {} -> {}", lastDimName, name);
            }
            lastDimName = name;
            lastFrameNs = 0L;
        }
    }

    private static void onHud(DrawContext context, float tickDelta) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client == null || client.world == null || client.player == null || client.options == null
                || client.options.hudHidden || client.currentScreen != null) {
            // 打开任何界面（背包/对话/ESC 菜单）时不计帧，避免把暂停后的首帧误判为卡顿
            lastFrameNs = 0L;
            return;
        }
        long nowNs = System.nanoTime();
        long nowMs = System.currentTimeMillis();
        long gcMs = gcTimeMs();
        long gcCnt = gcCount();
        if (lastFrameNs == 0L) {
            lastFrameNs = nowNs;
            lastGcMs = gcMs;
            lastGcCount = gcCnt;
            if (windowStartMs == 0L) {
                windowStartMs = nowMs;
                windowGcMs0 = gcMs;
                windowGcCount0 = gcCnt;
            }
            return;
        }
        long dtMs = (nowNs - lastFrameNs) / 1_000_000L;
        lastFrameNs = nowNs;
        windowFrames++;
        long dGcMs = gcMs - lastGcMs;
        if (dGcMs < 0L) dGcMs = 0L;
        long dGcCnt = gcCnt - lastGcCount;
        if (dGcCnt < 0L) dGcCnt = 0L;
        lastGcMs = gcMs;
        lastGcCount = gcCnt;

        if (dtMs >= HICCUP_MS) {
            windowHiccups++;
            if (dtMs > windowMaxFrameMs) windowMaxFrameMs = dtMs;
            if (dGcMs > windowMaxGcMs) windowMaxGcMs = dGcMs;
            if (nowMs - lastLogMs >= LOG_GAP_MS) {
                lastLogMs = nowMs;
                LOG.info("[douluo-perf] hiccup={}ms gcInFrame={}ms/{}x heap={}/{}MB entities={} dim={}",
                        dtMs, dGcMs, dGcCnt, usedMb(), maxMb(), loadedEntities(client), lastDimName);
            }
        }

        if (windowStartMs == 0L) {
            windowStartMs = nowMs;
            windowGcMs0 = gcMs;
            windowGcCount0 = gcCnt;
            return;
        }
        if (nowMs - windowStartMs >= SUMMARY_GAP_MS) {
            if (windowHiccups > 0) {
                LOG.info("[douluo-perf] 30s frames={} hiccups={} maxFrame={}ms maxGcInFrame={}ms gcTotal={}ms/{}x heap={}/{}MB dim={}",
                        windowFrames, windowHiccups, windowMaxFrameMs, windowMaxGcMs,
                        gcMs - windowGcMs0, gcCnt - windowGcCount0, usedMb(), maxMb(), lastDimName);
            }
            windowStartMs = nowMs;
            windowGcMs0 = gcMs;
            windowGcCount0 = gcCnt;
            windowFrames = 0;
            windowHiccups = 0;
            windowMaxFrameMs = 0L;
            windowMaxGcMs = 0L;
        }
    }
}