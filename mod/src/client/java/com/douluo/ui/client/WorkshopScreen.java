package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.ProfessionManager;
import com.douluo.ui.WorkshopData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.registry.Registries;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.List;

/**
 * v1.3.0 唐门工坊界面：由魂师面板（C）左侧「工坊」按钮打开。
 * 顶部两个页签：锻造 / 炼药；左侧配方列表，右侧配方材料与制作按钮；材料数量实时按背包统计。
 */
public class WorkshopScreen extends Screen {
    private static final int W = 620;
    private static final int H = 480;
    private static final int LIST_X = 16;
    private static final int LIST_Y = 70;
    private static final int LIST_W = 256;
    private static final int ROW_H = 33;
    private static final int DETAIL_X = 282;
    private static final int DETAIL_Y = 70;

    private final CultivatorScreen parent;
    private float uiScale = 1.0f;
    private float originX;
    private float originY;
    private String profession = WorkshopData.FORGE;
    private int selectedIndex = 0;
    private long lastCraftClickMs = 0L;

    public WorkshopScreen(CultivatorScreen parent) {
        this(parent, WorkshopData.FORGE);
    }

    public WorkshopScreen(CultivatorScreen parent, String profession) {
        super(Text.literal("唐门工坊"));
        this.parent = parent;
        this.profession = WorkshopData.FORGE.equals(profession) ? WorkshopData.FORGE : WorkshopData.ALCHEMY;
    }

    @Override
    protected void init() {
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / W, (this.height - 12f) / H));
        if (uiScale <= 0.01f) uiScale = 0.01f;
        originX = (this.width - W * uiScale) / 2.0f;
        originY = (this.height - H * uiScale) / 2.0f;
        this.addDrawableChild(ButtonWidget.builder(Text.literal("返回魂师面板"), b -> back())
                .dimensions(18, H - 34, 126, 24).build());
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    private void back() {
        if (client != null) client.setScreen(parent);
    }

    private double toLogicalX(double mouseX) {
        return (mouseX - originX) / uiScale;
    }

    private double toLogicalY(double mouseY) {
        return (mouseY - originY) / uiScale;
    }

    @Override
    public void close() {
        back();
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            back();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    private List<WorkshopData.Recipe> currentRecipes() {
        return WorkshopData.byProfession(profession);
    }

    private WorkshopData.Recipe selectedRecipe() {
        List<WorkshopData.Recipe> list = currentRecipes();
        if (list.isEmpty()) return null;
        selectedIndex = Math.max(0, Math.min(list.size() - 1, selectedIndex));
        return list.get(selectedIndex);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);
        // 顶部页签
        if (ly >= 38 && ly < 64) {
            if (lx >= 16 && lx < 146) {
                profession = WorkshopData.FORGE;
                selectedIndex = 0;
                return true;
            }
            if (lx >= 152 && lx < 282) {
                profession = WorkshopData.ALCHEMY;
                selectedIndex = 0;
                return true;
            }
        }
        // 左侧配方列表
        if (lx >= LIST_X && lx < LIST_X + LIST_W && ly >= LIST_Y && ly < LIST_Y + 380) {
            int row = (int) ((ly - LIST_Y) / ROW_H);
            List<WorkshopData.Recipe> list = currentRecipes();
            if (row >= 0 && row < list.size()) {
                if (selectedIndex != row) {
                    selectedIndex = row;
                    if (client != null && client.player != null) {
                        client.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.5f, 1.2f);
                    }
                }
                return true;
            }
        }
        // 右侧制作按钮
        if (lx >= DETAIL_X + 128 && lx < DETAIL_X + 310 && ly >= DETAIL_Y + 336 && ly < DETAIL_Y + 372) {
            long now = System.currentTimeMillis();
            if (now - lastCraftClickMs > 250L) {
                lastCraftClickMs = now;
                WorkshopData.Recipe r = selectedRecipe();
                if (r != null && client != null) {
                    PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
                    buf.writeInt(r.id());
                    ClientPlayNetworking.send(DouluoUiMod.WORKSHOP_CHANNEL, buf);
                    if (client.player != null) {
                        client.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.8f, 1.0f);
                    }
                }
            }
            return true;
        }
        return super.mouseClicked(lx, ly, button);
    }

    @Override
    public boolean mouseReleased(double mouseX, double mouseY, int button) {
        return super.mouseReleased(toLogicalX(mouseX), toLogicalY(mouseY), button);
    }

    private int score(String obj) {
        return client == null ? 0 : ScoreUtil.get(client, obj);
    }

    private int countIngredient(WorkshopData.Ingredient ing) {
        if (ing.isCmd() && ing.cmd() == com.douluo.ui.CustomItems.CMD_GOLD) {
            return score("dl_gold");
        }
        if (client == null || client.player == null) return 0;
        int n = 0;
        var inv = client.player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (st == null || st.isEmpty()) continue;
            if (ing.isCmd()) {
                if (com.douluo.ui.CustomItems.cmdOf(st) == ing.cmd()) n += st.getCount();
            } else {
                Identifier id = new Identifier(ing.key());
                if (Registries.ITEM.getId(st.getItem()).equals(id)) n += st.getCount();
            }
        }
        return n;
    }

    private int level(String prof) {
        return Math.max(1, score(WorkshopData.FORGE.equals(prof) ? "dl_forge_lv" : "dl_alch_lv"));
    }

    private int exp(String prof) {
        return Math.max(0, score(WorkshopData.FORGE.equals(prof) ? "dl_forge_exp" : "dl_alch_exp"));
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
        context.drawCenteredTextWithShadow(this.textRenderer, "✦  唐  门  工  坊  ·  锻 造 / 炼 药  ✦", W / 2, 12, 0xFFFFD86B);

        // 页签
        drawTab(context, "锻造", WorkshopData.FORGE, 16, 38, 130, 26, lx, ly);
        drawTab(context, "炼药", WorkshopData.ALCHEMY, 152, 38, 130, 26, lx, ly);

        int flv = level(WorkshopData.FORGE), fexp = exp(WorkshopData.FORGE);
        int alv = level(WorkshopData.ALCHEMY), aexp = exp(WorkshopData.ALCHEMY);
        context.drawTextWithShadow(this.textRenderer, "锻造 Lv." + flv + "  经验 " + fexp + "/" + ProfessionManager.expNeed(flv),
                300, 42, 0xFFB9D6F2);
        context.drawTextWithShadow(this.textRenderer, "炼药 Lv." + alv + "  经验 " + aexp + "/" + ProfessionManager.expNeed(alv),
                300, 56, 0xFFB9D6F2);

        // 列表背景
        context.fill(LIST_X, LIST_Y, LIST_X + LIST_W, LIST_Y + 380, 0xBB101A2B);
        context.drawBorder(LIST_X, LIST_Y, LIST_W, 380, 0xFF3D5878);
        List<WorkshopData.Recipe> list = currentRecipes();
        for (int i = 0; i < list.size(); i++) {
            WorkshopData.Recipe r = list.get(i);
            int y = LIST_Y + i * ROW_H;
            boolean sel = i == selectedIndex;
            boolean hover = lx >= LIST_X && lx < LIST_X + LIST_W && ly >= y && ly < y + ROW_H;
            int bg = sel ? 0xE02E4A70 : (hover ? 0xCC223A58 : (i % 2 == 0 ? 0x88131F33 : 0x66131F33));
            context.fill(LIST_X + 1, y + 1, LIST_X + LIST_W - 1, y + ROW_H - 1, bg);
            if (sel) context.fill(LIST_X + 1, y + 1, LIST_X + 4, y + ROW_H - 1, 0xFFFFD86B);
            boolean unlocked = level(profession) >= r.reqLevel();
            context.drawTextWithShadow(this.textRenderer, r.name(), LIST_X + 10, y + 5, unlocked ? 0xFFFFFFFF : 0xFF93A4BD);
            context.drawTextWithShadow(this.textRenderer, "Lv." + r.reqLevel() + " · +" + r.exp() + " 经验"
                            + (unlocked ? "" : " · 未解锁"),
                    LIST_X + 10, y + 18, unlocked ? 0xFF9FD4E8 : 0xFFC98989);
        }

        // 详情面板
        int dx = DETAIL_X, dy = DETAIL_Y;
        context.fill(dx, dy, W - 18, dy + 380, 0xBB101A2B);
        context.drawBorder(dx, dy, W - 18 - dx, 380, 0xFF3D5878);
        WorkshopData.Recipe r = selectedRecipe();
        if (r == null) {
            context.drawTextWithShadow(this.textRenderer, "暂无配方", dx + 16, dy + 16, 0xFF93A4BD);
        } else {
            context.drawTextWithShadow(this.textRenderer, "◈ " + r.name(), dx + 14, dy + 10, 0xFFFFD86B);
            context.drawTextWithShadow(this.textRenderer, "所属职业：" + WorkshopData.professionName(r.profession())
                    + "  ·  需求等级：Lv." + r.reqLevel() + "  ·  制作经验：+" + r.exp(), dx + 14, dy + 32, 0xFFB9D6F2);
            context.fill(dx + 12, dy + 52, W - 32, dy + 53, 0x55D9B45A);
            context.drawTextWithShadow(this.textRenderer, "【所需材料】", dx + 14, dy + 62, 0xFFFFD86B);
            int iy = dy + 84;
            boolean allOk = true;
            for (WorkshopData.Ingredient ing : r.inputs()) {
                int have = countIngredient(ing);
                boolean ok = have >= ing.count();
                if (!ok) allOk = false;
                int color = ok ? 0xFF9CF0B4 : 0xFFFF8F8F;
                context.drawTextWithShadow(this.textRenderer,
                        "· " + WorkshopData.ingredientName(ing) + "  ×" + ing.count() + "   （持有 " + have + "）",
                        dx + 20, iy, color);
                iy += 19;
            }
            context.fill(dx + 12, iy + 6, W - 32, iy + 7, 0x55D9B45A);
            context.drawTextWithShadow(this.textRenderer, "【产出】", dx + 14, iy + 16, 0xFFFFD86B);
            context.drawTextWithShadow(this.textRenderer, "· " + WorkshopData.outputName(r) + "  ×" + r.outputCount(),
                    dx + 20, iy + 36, 0xFFDDEBFA);
            context.drawTextWithShadow(this.textRenderer, "制作后立即发放到背包（背包满则掉落在脚下），并增加职业经验；",
                    dx + 14, iy + 64, 0xFF9FB3CC);
            context.drawTextWithShadow(this.textRenderer, "等级越高可解锁更高年份魂骨匣与唐门暗器配方。",
                    dx + 14, iy + 80, 0xFF9FB3CC);

            boolean lvOk = level(profession) >= r.reqLevel();
            boolean can = lvOk && allOk;
            int bx = dx + 128, by = dy + 336, bw = 182, bh = 36;
            boolean hover = lx >= bx && lx < bx + bw && ly >= by && ly < by + bh;
            context.fill(bx, by, bx + bw, by + bh, can ? (hover ? 0xFF2E7D5B : 0xDD1F6246) : 0xAA3A3F4A);
            context.drawBorder(bx, by, bw, bh, can ? 0xFF9CF0B4 : 0xFF6B7280);
            context.drawCenteredTextWithShadow(this.textRenderer, can ? "⚒ 制 作 ⚒" : (lvOk ? "材料不足" : "职业等级不足"),
                    bx + bw / 2, by + 12, can ? 0xFFFFFFFF : 0xFFB0B8C4);
            String tip = can ? "点击制作；配方可重复制作" : (!lvOk ? "提升职业等级后解锁" : "收集足够材料后再来");
            context.drawTextWithShadow(this.textRenderer, tip, dx + 14, dy + 350, 0xFF8FA9C6);
        }

        context.drawTextWithShadow(this.textRenderer, "唐门工坊：锻造（魂骨匣/唐门暗器/秘籍）+ 炼药（药水/冰火玉露丸） · 按 C 打开魂师面板",
                160, H - 26, 0xFF8FA9C6);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private void drawTab(DrawContext context, String label, String prof, int x, int y, int w, int h, double lx, double ly) {
        boolean active = profession.equals(prof);
        boolean hover = lx >= x && lx < x + w && ly >= y && ly < y + h;
        context.fill(x, y, x + w, y + h, active ? 0xE02E4A70 : (hover ? 0xCC223A58 : 0xAA16263D));
        context.drawBorder(x, y, w, h, active ? 0xFFFFD86B : 0xFF4E6A8A);
        context.drawCenteredTextWithShadow(this.textRenderer, label, x + w / 2, y + 7, active ? 0xFFFFD86B : 0xFFB9D6F2);
    }
}