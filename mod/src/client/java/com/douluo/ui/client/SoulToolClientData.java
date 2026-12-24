package com.douluo.ui.client;

import net.minecraft.item.ItemStack;

/** 客户端持有的魂导器存储快照（由服务端 TOOL_SYNC_CHANNEL 下发）。 */
public final class SoulToolClientData {
    private SoulToolClientData() {}

    public static int tier = 0;
    public static int capacity = 0;
    public static ItemStack[] slots = new ItemStack[0];
    public static boolean wantOpen = false;

    public static void apply(int newTier, int newCapacity, ItemStack[] newSlots) {
        tier = newTier;
        capacity = Math.max(0, newCapacity);
        if (newSlots == null) {
            slots = new ItemStack[0];
        } else {
            slots = newSlots;
        }
    }

    public static void clear() {
        tier = 0;
        capacity = 0;
        slots = new ItemStack[0];
        wantOpen = false;
    }

    public static int usedSlots() {
        int n = 0;
        for (ItemStack st : slots) {
            if (st != null && !st.isEmpty()) n++;
        }
        return n;
    }
}