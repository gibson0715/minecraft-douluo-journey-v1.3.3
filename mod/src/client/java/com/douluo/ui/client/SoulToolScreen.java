package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.SoulToolData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.text.Text;

/**
 * V1.3.0 魂导器存储空间界面：上方为魂导器格（每页 45 格，分页），下方为玩家背包（3 行主背包 + 快捷栏）。
 * 左键整组存入/取出，右键半组存入/取出，支持「全部取出」。所有操作由服务端校验并回包刷新。
 */
public class SoulToolScreen extends Screen {
    private static final int W = 202;
    private static final int H = 312;
    private static final int PER_PAGE = 45;
    private static final int SX = 20;
    private static final int SY = 40;
    private static final int PX = 20;
    private static final int PY = 172;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private int page = 0;

    public SoulToolScreen() {
        super(Text.literal("魂导器"));
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / H));
        if (uiScale <= 0.01f) uiScale = 0.01f;
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - H * uiScale) / 2.0f;
        clampPage();
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void close() {
        if (client != null) client.setScreen(null);
    }

    public void refreshFromData() {
        clampPage();
    }

    private void clampPage() {
        int cap = Math.max(0, SoulToolClientData.capacity);
        int maxPage = Math.max(0, (cap - 1) / PER_PAGE);
        if (page < 0) page = 0;
        if (page > maxPage) page = maxPage;
    }

    private double toLogicalX(double mouseX) {
        return (mouseX - originX) / uiScale;
    }

    private double toLogicalY(double mouseY) {
        return (mouseY - originY) / uiScale;
    }

    private static boolean inRect(double x, double y, int rx, int ry, int rw, int rh) {
        return x >= rx && x < rx + rw && y >= ry && y < ry + rh;
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        context.fill(0, 0, this.width, this.height, 0xAA050A14);
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);
        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        context.fill(-3, 3, W + 4, H + 4, 0x66000000);
        context.fillGradient(0, 0, W, H, 0xF21C2334, 0xF20B101A);
        context.drawBorder(0, 0, W, H, 0xFFD9B45A);
        context.drawBorder(3, 3, W - 6, H - 6, 0x885EA8E0);
        context.fill(5, 5, W - 5, 30, 0xCC1F2E45);
        context.fill(5, 29, W - 5, 30, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "✦  魂  导  器  ·  存  储  空  间  ✦", W / 2, 11, 0xFFFFD86B);

        int tier = SoulToolClientData.tier;
        if (tier <= 0) {
            context.drawCenteredTextWithShadow(this.textRenderer, "尚未安装魂导器", W / 2, 130, 0xFFB9D6F2);
            context.drawCenteredTextWithShadow(this.textRenderer, "请在背包界面左键魂导器槽位安装", W / 2, 148, 0xFF8FA9C6);
            matrices.pop();
            super.render(context, mouseX, mouseY, delta);
            return;
        }

        int cap = Math.max(0, SoulToolClientData.capacity);
        ItemStack[] slots = SoulToolClientData.slots;
        clampPage();
        String toolName = SoulToolData.nameOfTier(tier);
        context.drawTextWithShadow(this.textRenderer, "魂导器：" + toolName, 14, 35, 0xFF9FD4E8);
        String usedText = "已用 " + SoulToolClientData.usedSlots() + " / " + cap + " 格";
        context.drawTextWithShadow(this.textRenderer, usedText, W - 14 - this.textRenderer.getWidth(usedText), 35, 0xFFFFD86B);

        int hoverSlot = -1;
        int hoverInv = -1;
        boolean hoverPagePrev = inRect(lx, ly, 20, 134, 48, 16);
        boolean hoverPageNext = inRect(lx, ly, 134, 134, 48, 16);
        boolean hoverTakeAll = inRect(lx, ly, 54, 280, 94, 20);
        boolean hoverClose = inRect(lx, ly, W - 22, 7, 15, 15);

        // ---- 存储格 ----
        for (int r = 0; r < 5; r++) {
            for (int c = 0; c < 9; c++) {
                int idx = page * PER_PAGE + r * 9 + c;
                if (idx >= cap) continue;
                int sx = SX + c * 18;
                int sy = SY + r * 18;
                ItemStack st = idx < slots.length ? slots[idx] : ItemStack.EMPTY;
                boolean hover = inRect(lx, ly, sx, sy, 18, 18);
                if (hover) hoverSlot = idx;
                drawSlot(context, sx, sy, st, hover);
            }
        }

        // ---- 翻页 ----
        context.fill(20, 134, 68, 150, hoverPagePrev && page > 0 ? 0xE02E4A70 : 0xAA16263D);
        context.drawBorder(20, 134, 48, 16, page > 0 ? 0xFF5E8AB8 : 0xFF3A4658);
        context.drawCenteredTextWithShadow(this.textRenderer, "◀ 上页", 44, 138, page > 0 ? 0xFFDDEBFA : 0xFF6B7788);
        int pages = Math.max(1, (cap + PER_PAGE - 1) / PER_PAGE);
        String pageText = "第 " + (page + 1) + " / " + pages + " 页";
        context.drawCenteredTextWithShadow(this.textRenderer, pageText, W / 2, 138, 0xFFFFD86B);
        context.fill(134, 134, 182, 150, hoverPageNext && page + 1 < pages ? 0xE02E4A70 : 0xAA16263D);
        context.drawBorder(134, 134, 48, 16, page + 1 < pages ? 0xFF5E8AB8 : 0xFF3A4658);
        context.drawCenteredTextWithShadow(this.textRenderer, "下页 ▶", 158, 138, page + 1 < pages ? 0xFFDDEBFA : 0xFF6B7788);

        // ---- 玩家背包 ----
        context.drawTextWithShadow(this.textRenderer, "背包物品（点击存入魂导器）", 20, 158, 0xFFB9D6F2);
        if (client != null && client.player != null) {
            var inv = client.player.getInventory();
            for (int r = 0; r < 4; r++) {
                for (int c = 0; c < 9; c++) {
                    int invIdx = r < 3 ? 9 + r * 9 + c : c;
                    int sx = PX + c * 18;
                    int sy = PY + r * 18 + (r == 3 ? 4 : 0);
                    ItemStack st = inv.getStack(invIdx);
                    boolean hover = inRect(lx, ly, sx, sy, 18, 18);
                    if (hover) hoverInv = invIdx;
                    drawSlot(context, sx, sy, st, hover);
                }
            }
        }

        // ---- 全部取出 ----
        boolean hasAny = false;
        for (ItemStack st : slots) {
            if (st != null && !st.isEmpty()) {
                hasAny = true;
                break;
            }
        }
        context.fill(54, 280, 148, 300, hasAny ? (hoverTakeAll ? 0xFF2E7D5B : 0xDD1F6246) : 0xAA3A3F4A);
        context.drawBorder(54, 280, 94, 20, hasAny ? 0xFF9CF0B4 : 0xFF6B7280);
        context.drawCenteredTextWithShadow(this.textRenderer, "全部取出到背包", 101, 286, hasAny ? 0xFFFFFFFF : 0xFFB0B8C4);

        context.drawTextWithShadow(this.textRenderer, "左键整组存入/取出 · 右键一半", 26, 252, 0xFF8FA9C6);
        context.drawTextWithShadow(this.textRenderer, "ESC 关闭 · 魂导器可在背包界面右键卸下", 16, 263, 0xFF8FA9C6);

        // 关闭按钮
        context.fill(W - 22, 7, W - 7, 22, hoverClose ? 0xE0A83A3A : 0xAA16263D);
        context.drawBorder(W - 22, 7, 15, 15, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "×", W - 14, 9, 0xFFFFD86B);

        // ---- 悬浮提示 ----
        ItemStack hovered = ItemStack.EMPTY;
        String actionHint = "";
        if (hoverSlot >= 0 && hoverSlot < slots.length) {
            hovered = slots[hoverSlot];
            actionHint = "左键取出整组 · 右键取出一半";
        } else if (hoverInv >= 0 && client != null && client.player != null) {
            hovered = client.player.getInventory().getStack(hoverInv);
            actionHint = "左键存入整组 · 右键存入一半";
        }
        if (hovered != null && !hovered.isEmpty()) {
            drawItemTooltip(context, hovered, (int) lx, (int) ly, actionHint);
        }

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private void drawSlot(DrawContext context, int x, int y, ItemStack st, boolean hover) {
        context.fill(x, y, x + 16, y + 16, hover ? 0xDD2E4A70 : 0xCC0E1726);
        context.drawBorder(x, y, 16, 16, hover ? 0xFFFFD86B : 0xFF3D5878);
        if (st != null && !st.isEmpty()) {
            context.drawItem(st, x, y);
            context.drawItemInSlot(this.textRenderer, st, x, y);
        }
    }

    private void drawItemTooltip(DrawContext context, ItemStack stack, int mx, int my, String hint) {
        String name = stack.getName().getString();
        String count = "数量 ×" + stack.getCount();
        int w = Math.max(this.textRenderer.getWidth(name), Math.max(this.textRenderer.getWidth(count), this.textRenderer.getWidth(hint))) + 12;
        int h = 38;
        int tx = mx + 10;
        int ty = my - h - 4;
        if (tx + w > W) tx = mx - w - 8;
        if (tx < 2) tx = 2;
        if (ty < 2) ty = my + 12;
        context.fill(tx, ty, tx + w, ty + h, 0xF0101828);
        context.drawBorder(tx, ty, w, h, 0xFFD9B45A);
        context.drawTextWithShadow(this.textRenderer, name, tx + 6, ty + 4, 0xFFFFD86B);
        context.drawTextWithShadow(this.textRenderer, count, tx + 6, ty + 15, 0xFFB9D6F2);
        context.drawTextWithShadow(this.textRenderer, hint, tx + 6, ty + 26, 0xFF8FA9C6);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);

        if (inRect(lx, ly, W - 22, 7, 15, 15)) {
            close();
            return true;
        }
        if (SoulToolClientData.tier <= 0) {
            return super.mouseClicked(mouseX, mouseY, button);
        }
        if (button != 0 && button != 1) {
            return super.mouseClicked(mouseX, mouseY, button);
        }
        int cap = Math.max(0, SoulToolClientData.capacity);
        int pages = Math.max(1, (cap + PER_PAGE - 1) / PER_PAGE);
        if (inRect(lx, ly, 20, 134, 48, 16)) {
            if (page > 0) page--;
            playClick();
            return true;
        }
        if (inRect(lx, ly, 134, 134, 48, 16)) {
            if (page + 1 < pages) page++;
            playClick();
            return true;
        }
        if (inRect(lx, ly, 54, 280, 94, 20)) {
            boolean hasAny = false;
            for (ItemStack st : SoulToolClientData.slots) {
                if (st != null && !st.isEmpty()) {
                    hasAny = true;
                    break;
                }
            }
            if (hasAny) {
                sendAction(2, 0, false);
                playClick();
            }
            return true;
        }
        // 存储格
        for (int r = 0; r < 5; r++) {
            for (int c = 0; c < 9; c++) {
                int idx = page * PER_PAGE + r * 9 + c;
                if (idx >= cap) continue;
                int sx = SX + c * 18;
                int sy = SY + r * 18;
                if (inRect(lx, ly, sx, sy, 18, 18)) {
                    ItemStack st = idx < SoulToolClientData.slots.length ? SoulToolClientData.slots[idx] : ItemStack.EMPTY;
                    if (st != null && !st.isEmpty()) {
                        sendAction(1, idx, button == 1);
                        playClick();
                    }
                    return true;
                }
            }
        }
        // 玩家背包格
        for (int r = 0; r < 4; r++) {
            for (int c = 0; c < 9; c++) {
                int sx = PX + c * 18;
                int sy = PY + r * 18 + (r == 3 ? 4 : 0);
                if (inRect(lx, ly, sx, sy, 18, 18)) {
                    int invIdx = r < 3 ? 9 + r * 9 + c : c;
                    ItemStack st = client != null && client.player != null
                            ? client.player.getInventory().getStack(invIdx) : ItemStack.EMPTY;
                    if (st != null && !st.isEmpty()) {
                        sendAction(0, invIdx, button == 1);
                        playClick();
                    }
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    private void sendAction(int action, int index, boolean half) {
        if (client == null) return;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(action);
        buf.writeInt(index);
        buf.writeBoolean(half);
        ClientPlayNetworking.send(DouluoUiMod.TOOL_ACTION_CHANNEL, buf);
    }

    private void playClick() {
        if (client != null && client.player != null) {
            client.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.5f, 1.15f);
        }
    }
}