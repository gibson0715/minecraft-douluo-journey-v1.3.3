package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;

/**
 * 2C 统一轻提示队列：屏幕上方的小通知条，不抢焦点、不打开 any Screen、不挡准星。
 * 最多同时显示 2 条，每条 2.5 秒淡出；升级/传送/探索里程碑/任务完成统一走这里。
 */
public final class NoticeHud {
    private static final int LIFE = 50;        // 2.5s = 50 ticks
    private static final int FADE = 8;
    private static final int MAX_SHOW = 2;
    private static final int QUEUE_CAP = 8;
    private static final class Item {
        final String text; final int color; final int born;
        Item(String text,int color,int born){this.text=text;this.color=color;this.born=born;}
    }
    private static final List<Item> SHOWN = new ArrayList<>(MAX_SHOW);
    private static final ArrayDeque<Item> QUEUED = new ArrayDeque<>();
    private static int tick;
    private static String lastText = ""; private static int lastAt = -100;

    private NoticeHud() {}

    static void init() {
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.NOTICE, (mc, handler, buf, sender) -> {
            String text;
            int color;
            try { text = buf.readString(256); color = buf.readInt() & 0xffffff; }
            catch (Throwable t) { return; }
            mc.execute(() -> notice(text, color));
        });
    }

    public static void notice(String text, int color) {
        if (text == null) return;
        text = text.trim();
        if (text.isEmpty()) return;
        // 同一事件在极短时间内重复送入（例如任务与提示同时触发）只保留一条。
        if (text.equals(lastText) && tick - lastAt < 20) return;
        lastText = text; lastAt = tick;
        if (QUEUED.size() >= QUEUE_CAP) QUEUED.pollFirst();
        QUEUED.addLast(new Item(text, color, tick));
        pump();
    }

    private static void pump() {
        while (SHOWN.size() < MAX_SHOW && !QUEUED.isEmpty()) SHOWN.add(QUEUED.pollFirst());
    }

    static void tick() {
        tick++;
        if (!SHOWN.isEmpty()) {
            boolean changed = false;
            for (int i = SHOWN.size() - 1; i >= 0; i--) {
                if (tick - SHOWN.get(i).born >= LIFE) { SHOWN.remove(i); changed = true; }
            }
            if (changed) pump();
        }
        if (SHOWN.isEmpty() && tick % 200 == 0) { lastText = ""; }
    }

    static void clear() { SHOWN.clear(); QUEUED.clear(); lastText = ""; }

    static void render(DrawContext dc, int sw, int sh) {
        if (!SceneOptions.current.notice || SHOWN.isEmpty()) return;
        MinecraftClient mc = MinecraftClient.getInstance();
        var font = mc.textRenderer;
        int maxW = Math.min(232, Math.max(120, sw - 24));
        int y = Math.min(sh - 60, 18);
        for (Item it : SHOWN) {
            int age = tick - it.born;
            if (age < 0 || age >= LIFE) continue;
            int fade = Math.min(1f, Math.min(age + 1, LIFE - age) / (float) FADE) > 0
                    ? (int)(255 * Math.min(1f, Math.min(age + 1, LIFE - age) / (float) FADE)) : 0;
            String text = it.text;
            if (font.getWidth(text) > maxW - 22) {
                while (text.length() > 1 && font.getWidth(text + "…") > maxW - 22) text = text.substring(0, text.length() - 1);
                text = text + "…";
            }
            int tw = font.getWidth(text);
            int w = tw + 24;
            int x = (sw - w) / 2;
            int bgA = (int)(196 * fade / 255f);
            int accentA = (int)(245 * fade / 255f);
            dc.fill(x + 1, y + 1, x + w - 1, y + 16, (bgA << 24));
            dc.fill(x, y, x + 3, y + 15, (accentA << 24) | (it.color & 0xffffff));
            dc.fill(x + 3, y, x + w, y + 1, (accentA << 24) | (it.color & 0xffffff));
            dc.drawText(font, text, x + 12, y + 4, (fade << 24) | (it.color & 0xffffff), false);
            y += 20;
        }
    }
}