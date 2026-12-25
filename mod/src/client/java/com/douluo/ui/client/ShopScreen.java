package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.ShopData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.text.Text;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * V1.3.0 商城界面：由商人对话的「打开商城」按钮（/douluo_shop mats|tools）打开。
 * 顶部可切换 万宝商会（材料）/ 魂导器阁（魂导器）；左侧商品列表（分页），右侧详情与数量选择，使用金魂币（金币栏）购买。
 */
public class ShopScreen extends Screen {
    private static final int W = 620;
    private static final int H = 440;
    private static final int LIST_X = 16;
    private static final int LIST_Y = 80;
    private static final int LIST_W = 272;
    private static final int ROW_H = 28;
    private static final int PAGE_SIZE = 10;
    private static final int DETAIL_X = 300;
    private static final int DETAIL_Y = 80;

    private final String initialShop;
    private String shop;
    private int selectedIndex = 0;
    private int listPage = 0;
    private int qty = 1;
    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private long lastClickMs = 0L;
    private final Map<Integer, ItemStack> previewCache = new HashMap<>();

    public ShopScreen(String shopId) {
        super(Text.literal("斗罗商城"));
        this.shop = ShopData.isValidShop(shopId) ? shopId : ShopData.SHOP_MATS;
        this.initialShop = this.shop;
    }

    @Override
    public void init() {
        // 若另一个界面（如对话界面）打开商城后切过来，保持传入的页签
        if (!initialShop.equals(shop) && selectedIndex == 0 && listPage == 0) {
            shop = initialShop;
        }
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / H));
        if (uiScale <= 0.01f) uiScale = 0.01f;
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - H * uiScale) / 2.0f;
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public void close() {
        if (client != null) {
            // 旧村民 MerchantScreen 被重定向到本商城时，先正常关闭村民容器，避免残留幽灵交易栏/物品不同步
            if (client.player != null
                    && client.player.currentScreenHandler instanceof net.minecraft.screen.MerchantScreenHandler) {
                client.player.closeHandledScreen();
            }
            // V1.3.5：从对话选项打开的商城，关店后回到原对话节点（保留页/已选状态并恢复无敌）
            DialogScreen.Snapshot ret = DouluoUiClient.consumeShopReturnSnapshot();
            if (ret != null) {
                client.setScreen(new DialogScreen(ret));
                DouluoUiClient.sendDialogReopen(ret.sessionId);
            } else {
                DouluoUiClient.sendDialogModalClose();
                client.setScreen(null);
            }
        }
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

    private List<ShopData.Goods> goods() {
        return ShopData.byShop(shop);
    }

    private ShopData.Goods selected() {
        List<ShopData.Goods> list = goods();
        if (list.isEmpty()) return null;
        selectedIndex = Math.max(0, Math.min(list.size() - 1, selectedIndex));
        return list.get(selectedIndex);
    }

    /** 图标只生成一次并缓存：旧城商队商品要用 SNBT 解析，不能每帧重复解析。 */
    private ItemStack preview(ShopData.Goods g) {
        return previewCache.computeIfAbsent(g.id(), id -> ShopData.previewStack(g));
    }

    private int gold() {
        return client == null ? 0 : ScoreUtil.get(client, "dl_gold");
    }

    private void changeQty(int delta) {
        long nq = (long) qty + delta;
        if (nq < 1) nq = 1;
        if (nq > ShopData.MAX_QTY) nq = ShopData.MAX_QTY;
        qty = (int) nq;
    }

    private void switchShop(String newShop) {
        if (shop.equals(newShop)) return;
        shop = newShop;
        selectedIndex = 0;
        listPage = 0;
        qty = 1;
    }

    private void clickSound() {
        if (client != null && client.player != null) {
            client.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.5f, 1.15f);
        }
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
        context.fill(5, 5, W - 5, 32, 0xCC1F2E45);
        context.fill(5, 31, W - 5, 32, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "✦  斗 罗 商 城  ·  金 魂 币 交 易  ✦", W / 2, 12, 0xFFFFD86B);

        // 页签
        drawTab(context, "万宝商会 · 材料", ShopData.SHOP_MATS, 16, 38, 136, 26, lx, ly);
        drawTab(context, "魂导器阁 · 魂导器", ShopData.SHOP_TOOLS, 158, 38, 136, 26, lx, ly);
        drawTab(context, "旧城商队 · 兑换", ShopData.SHOP_LEGACY, 300, 38, 136, 26, lx, ly);

        // 金币栏余额
        int gold = gold();
        String bal = "金币栏：" + gold + " 金魂币";
        int bw = this.textRenderer.getWidth(bal) + 16;
        int bx = Math.max(440, W - 18 - bw);
        context.fill(bx, 40, bx + bw, 60, 0xCC14243A);
        context.drawBorder(bx, 40, bw, 20, 0xFFD9B45A);
        context.drawTextWithShadow(this.textRenderer, bal, bx + 8, 46, 0xFFFFD86B);

        // 列表
        context.fill(LIST_X, LIST_Y, LIST_X + LIST_W, LIST_Y + PAGE_SIZE * ROW_H, 0xBB101A2B);
        context.drawBorder(LIST_X, LIST_Y, LIST_W, PAGE_SIZE * ROW_H, 0xFF3D5878);
        List<ShopData.Goods> list = goods();
        int pages = Math.max(1, (list.size() + PAGE_SIZE - 1) / PAGE_SIZE);
        if (listPage >= pages) listPage = pages - 1;
        int start = listPage * PAGE_SIZE;
        for (int r = 0; r < PAGE_SIZE; r++) {
            int idx = start + r;
            if (idx >= list.size()) break;
            ShopData.Goods g = list.get(idx);
            int y = LIST_Y + r * ROW_H;
            boolean sel = idx == selectedIndex;
            boolean hover = inRect(lx, ly, LIST_X, y, LIST_W, ROW_H);
            context.fill(LIST_X + 1, y + 1, LIST_X + LIST_W - 1, y + ROW_H - 1,
                    sel ? 0xE02E4A70 : (hover ? 0xCC223A58 : (r % 2 == 0 ? 0x88131F33 : 0x66131F33)));
            if (sel) context.fill(LIST_X + 1, y + 1, LIST_X + 4, y + ROW_H - 1, 0xFFFFD86B);
            ItemStack icon = preview(g);
            if (!icon.isEmpty()) context.drawItem(icon, LIST_X + 8, y + 6);
            context.drawTextWithShadow(this.textRenderer, g.name(), LIST_X + 30, y + 4, 0xFFFFFFFF);
            context.drawTextWithShadow(this.textRenderer, "单价 " + g.price() + " 金魂币", LIST_X + 30, y + 15, 0xFF9FD4E8);
            String price = g.price() + " 金魂币";
            context.drawTextWithShadow(this.textRenderer, price, LIST_X + LIST_W - 8 - this.textRenderer.getWidth(price), y + 10,
                    sel ? 0xFFFFD86B : 0xFFE0C070);
        }
        // 翻页
        boolean prevHover = inRect(lx, ly, 16, 384, 62, 20);
        boolean nextHover = inRect(lx, ly, 226, 384, 62, 20);
        context.fill(16, 384, 78, 404, listPage > 0 ? (prevHover ? 0xE02E4A70 : 0xCC223A58) : 0xAA1A2334);
        context.drawBorder(16, 384, 62, 20, listPage > 0 ? 0xFF5E8AB8 : 0xFF3A4658);
        context.drawCenteredTextWithShadow(this.textRenderer, "◀ 上页", 47, 390, listPage > 0 ? 0xFFDDEBFA : 0xFF6B7788);
        context.drawCenteredTextWithShadow(this.textRenderer, "第 " + (listPage + 1) + " / " + pages + " 页", 152, 390, 0xFFB9D6F2);
        context.fill(226, 384, 288, 404, listPage + 1 < pages ? (nextHover ? 0xE02E4A70 : 0xCC223A58) : 0xAA1A2334);
        context.drawBorder(226, 384, 62, 20, listPage + 1 < pages ? 0xFF5E8AB8 : 0xFF3A4658);
        context.drawCenteredTextWithShadow(this.textRenderer, "下页 ▶", 257, 390, listPage + 1 < pages ? 0xFFDDEBFA : 0xFF6B7788);

        // 详情面板
        int dx = DETAIL_X, dy = DETAIL_Y;
        int dw = W - 16 - dx;
        int dh = H - 24 - dy;
        context.fill(dx, dy, dx + dw, dy + dh, 0xBB101A2B);
        context.drawBorder(dx, dy, dw, dh, 0xFF3D5878);
        ShopData.Goods g = selected();
        if (g == null) {
            context.drawTextWithShadow(this.textRenderer, "暂无商品", dx + 16, dy + 16, 0xFF93A4BD);
        } else {
            ItemStack icon = preview(g);
            if (!icon.isEmpty()) context.drawItem(icon, dx + 14, dy + 12);
            context.drawTextWithShadow(this.textRenderer, "◈ " + g.name(), dx + 38, dy + 12, 0xFFFFD86B);
            String unit = g.count() > 1 ? ("单价：" + g.price() + " 金魂币 / 份（每份 " + g.count() + " 件，购买 1 份 = " + g.count() + " 件）")
                    : ("单价：" + g.price() + " 金魂币 / 件 · 每次购买 1 件（数量可调）");
            context.drawTextWithShadow(this.textRenderer, unit, dx + 14, dy + 36, 0xFFB9D6F2);
            // 描述换行
            int lineY = dy + 58;
            for (String line : wrap(g.desc(), 27)) {
                context.drawTextWithShadow(this.textRenderer, line, dx + 14, lineY, 0xFFB9CBE0);
                lineY += 12;
            }
            context.fill(dx + 12, dy + 118, dx + dw - 12, dy + 119, 0x55D9B45A);

            // 数量
            context.drawTextWithShadow(this.textRenderer, "购买数量（份）：" + qty
                    + (g.count() > 1 ? ("  → 共 " + ((long) g.count() * qty) + " 件") : ""), dx + 14, dy + 128, 0xFFFFD86B);
            drawSmallButton(context, dx + 14, dy + 146, 44, 22, "-10", inRect(lx, ly, dx + 14, dy + 146, 44, 22));
            drawSmallButton(context, dx + 62, dy + 146, 44, 22, "-1", inRect(lx, ly, dx + 62, dy + 146, 44, 22));
            context.fill(dx + 110, dy + 146, dx + 186, dy + 168, 0xCC0E1726);
            context.drawBorder(dx + 110, dy + 146, 76, 22, 0xFFFFD86B);
            context.drawCenteredTextWithShadow(this.textRenderer, "× " + qty, dx + 148, dy + 153, 0xFFFFFFFF);
            drawSmallButton(context, dx + 190, dy + 146, 44, 22, "+1", inRect(lx, ly, dx + 190, dy + 146, 44, 22));
            drawSmallButton(context, dx + 238, dy + 146, 44, 22, "+10", inRect(lx, ly, dx + 238, dy + 146, 44, 22));
            drawSmallButton(context, dx + 14, dy + 174, 64, 22, "+64", inRect(lx, ly, dx + 14, dy + 174, 64, 22));
            drawSmallButton(context, dx + 82, dy + 174, 64, 22, "最大", inRect(lx, ly, dx + 82, dy + 174, 64, 22));
            drawSmallButton(context, dx + 150, dy + 174, 64, 22, "重置", inRect(lx, ly, dx + 150, dy + 174, 64, 22));

            long total = (long) g.price() * qty;
            boolean afford = total <= gold;
            context.drawTextWithShadow(this.textRenderer, "合计：", dx + 14, dy + 214, 0xFFB9D6F2);
            context.drawTextWithShadow(this.textRenderer, total + " 金魂币", dx + 56, dy + 214, afford ? 0xFFFFD86B : 0xFFFF7A7A);
            context.drawTextWithShadow(this.textRenderer,
                    afford ? ("购买后金币栏余额：" + (gold - total) + " 金魂币")
                            : ("金魂币不足：还差 " + (total - gold) + " 金魂币"),
                    dx + 14, dy + 232, afford ? 0xFF9CF0B4 : 0xFFFF8F8F);

            // 购买按钮
            int bx2 = dx + 70, by2 = dy + dvBuyTop(), bw2 = 164, bh2 = 42;
            boolean hover = inRect(lx, ly, bx2, by2, bw2, bh2);
            context.fill(bx2, by2, bx2 + bw2, by2 + bh2, afford ? (hover ? 0xFF2E7D5B : 0xDD1F6246) : 0xAA3A3F4A);
            context.drawBorder(bx2, by2, bw2, bh2, afford ? 0xFF9CF0B4 : 0xFF6B7280);
            context.drawCenteredTextWithShadow(this.textRenderer, afford ? "⚒ 购 买 ⚒" : "金 魂 币 不 足",
                    bx2 + bw2 / 2, by2 + 16, afford ? 0xFFFFFFFF : 0xFFB0B8C4);
        }

        // 底部说明 + 关闭
        context.drawTextWithShadow(this.textRenderer,
                "万宝商会 / 魂导器阁 / 旧城商队均从金币栏扣款 · 购买后物品直接进入背包（满则掉落在脚下）",
                16, H - 24, 0xFF8FA9C6);
        boolean closeHover = inRect(lx, ly, W - 78, 10, 66, 20);
        context.fill(W - 78, 10, W - 12, 30, closeHover ? 0xE0A83A3A : 0xAA16263D);
        context.drawBorder(W - 78, 10, 66, 20, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "关 闭", W - 45, 16, 0xFFFFD86B);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private int dvBuyTop() {
        // 详情面板内的购买按钮纵向偏移（304 宽面板中居中）
        return 258;
    }

    private void drawTab(DrawContext context, String label, String id, int x, int y, int w, int h, double lx, double ly) {
        boolean active = shop.equals(id);
        boolean hover = inRect(lx, ly, x, y, w, h);
        context.fill(x, y, x + w, y + h, active ? 0xE02E4A70 : (hover ? 0xCC223A58 : 0xAA16263D));
        context.drawBorder(x, y, w, h, active ? 0xFFFFD86B : 0xFF4E6A8A);
        context.drawCenteredTextWithShadow(this.textRenderer, label, x + w / 2, y + 9, active ? 0xFFFFD86B : 0xFFB9D6F2);
    }

    private void drawSmallButton(DrawContext context, int x, int y, int w, int h, String label, boolean hover) {
        context.fill(x, y, x + w, y + h, hover ? 0xE02E4A70 : 0xCC223A58);
        context.drawBorder(x, y, w, h, hover ? 0xFFFFD86B : 0xFF5E7EA0);
        context.drawCenteredTextWithShadow(this.textRenderer, label, x + w / 2, y + (h - 8) / 2, 0xFFF0F6FF);
    }

    private static List<String> wrap(String s, int maxChars) {
        List<String> out = new ArrayList<>();
        if (s == null) return out;
        int i = 0;
        while (i < s.length()) {
            int end = Math.min(s.length(), i + maxChars);
            out.add(s.substring(i, end));
            i = end;
        }
        return out;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);

        if (inRect(lx, ly, W - 78, 10, 66, 20)) {
            close();
            return true;
        }
        // 页签
        if (inRect(lx, ly, 16, 38, 136, 26)) {
            switchShop(ShopData.SHOP_MATS);
            clickSound();
            return true;
        }
        if (inRect(lx, ly, 158, 38, 136, 26)) {
            switchShop(ShopData.SHOP_TOOLS);
            clickSound();
            return true;
        }
        if (inRect(lx, ly, 300, 38, 136, 26)) {
            switchShop(ShopData.SHOP_LEGACY);
            clickSound();
            return true;
        }
        // 列表
        if (inRect(lx, ly, LIST_X, LIST_Y, LIST_W, PAGE_SIZE * ROW_H)) {
            int r = (int) ((ly - LIST_Y) / ROW_H);
            int idx = listPage * PAGE_SIZE + r;
            List<ShopData.Goods> list = goods();
            if (idx >= 0 && idx < list.size()) {
                if (selectedIndex != idx) {
                    selectedIndex = idx;
                    qty = 1;
                    clickSound();
                }
            }
            return true;
        }
        // 翻页
        List<ShopData.Goods> list = goods();
        int pages = Math.max(1, (list.size() + PAGE_SIZE - 1) / PAGE_SIZE);
        if (inRect(lx, ly, 16, 384, 62, 20)) {
            if (listPage > 0) {
                listPage--;
                selectedIndex = listPage * PAGE_SIZE;
                qty = 1;
                clickSound();
            }
            return true;
        }
        if (inRect(lx, ly, 226, 384, 62, 20)) {
            if (listPage + 1 < pages) {
                listPage++;
                selectedIndex = listPage * PAGE_SIZE;
                qty = 1;
                clickSound();
            }
            return true;
        }
        // 详情区按钮
        int dx = DETAIL_X, dy = DETAIL_Y;
        ShopData.Goods g = selected();
        if (g != null) {
            if (inRect(lx, ly, dx + 14, dy + 146, 44, 22)) {
                changeQty(-10);
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 62, dy + 146, 44, 22)) {
                changeQty(-1);
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 190, dy + 146, 44, 22)) {
                changeQty(1);
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 238, dy + 146, 44, 22)) {
                changeQty(10);
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 14, dy + 174, 64, 22)) {
                changeQty(64);
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 82, dy + 174, 64, 22)) {
                int maxAffordable = Math.max(1, gold() / Math.max(1, g.price()));
                qty = Math.max(1, Math.min(ShopData.MAX_QTY, maxAffordable));
                clickSound();
                return true;
            }
            if (inRect(lx, ly, dx + 150, dy + 174, 64, 22)) {
                qty = 1;
                clickSound();
                return true;
            }
            long total = (long) g.price() * qty;
            if (inRect(lx, ly, dx + 70, dy + dvBuyTop(), 164, 42)) {
                long now = System.currentTimeMillis();
                if (now - lastClickMs > 220L) {
                    lastClickMs = now;
                    if (total <= gold()) {
                        sendBuy(g.id(), qty);
                        clickSound();
                    } else if (client != null && client.player != null) {
                        client.player.sendMessage(Text.literal("§c金魂币不足，无法购买。"), true);
                    }
                }
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    private void sendBuy(int goodsId, int count) {
        if (client == null) return;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(goodsId);
        buf.writeInt(count);
        ClientPlayNetworking.send(DouluoUiMod.SHOP_BUY_CHANNEL, buf);
    }
}