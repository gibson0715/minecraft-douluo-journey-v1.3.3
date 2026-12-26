package com.douluo.ui.client;

import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.List;
import java.util.Locale;

/**
 * v32 魂师面板（C 界面）：
 * - 修复 v31 文字重叠与超出屏幕：固定紧凑面板 620×544，按屏幕自适应缩放且不再强制下限，绝不溢出；
 * - 每个魂技只保留一行清晰标题（名称/魂力/冷却）+ 右侧「详情」按钮，避免小字堆叠；
 * - 点击「详情」弹出 SkillDetailScreen：显示魂技典故（原著/原创）、属性、伤害、攻击距离、位移控制、
 *   自身与友方加成、敌方效果、领域、地形破坏等完整信息；
 * - 左侧新增「荣耀封号」区域：达到 90 级并吸收第 9 魂环后，可打开 HonorTitleScreen 册封自己的封号。
 */
public class CultivatorScreen extends Screen {
    private static final int PANEL_W = 620;
    private static final int PANEL_H = 544;

    // 布局常量（逻辑像素）
    private static final int ROW_X = 148;
    private static final int ROW_RIGHT = PANEL_W - 18;
    private static final int ROW_Y0 = 156;
    private static final int ROW_H = 19;
    private static final int ROW_STEP = 21;
    private static final int BTN_W = 48;
    private static final int BTN_H = 15;
    private static final int GUIDE_Y = 374;
    private static final int RING_Y = 417;
    private static final int RING_H = 64;
    private static final int MED_Y = 488;
    private static final int MED_W = 180;
    private static final int MED_H = 24;

    private static final int HONOR_X = 18;
    private static final int HONOR_Y = 198;
    private static final int HONOR_W = 122;
    private static final int HONOR_H = 64;
    // v1.3.0：魂骨与唐门工坊入口按钮（位于荣耀封号下方、指引面板上方）
    private static final int BONE_BTN_Y = 270;
    private static final int WORK_BTN_Y = 306;
    private static final int SUB_BTN_H = 30;

    private float uiScale = 1.0f;
    private float originX;
    private float originY;

    private final int[] rowTop = new int[10];
    private final int[] detailX1 = new int[10];
    private final int[] detailX2 = new int[10];

    private static final int COL_GOLD = 0xFFFFD86B;
    private static final int COL_GOLD_SOFT = 0xFFE9C87A;
    private static final int COL_TEXT = 0xFFEAF6FF;
    private static final int COL_DIM = 0xFF97A9BD;

    public CultivatorScreen() {
        super(Text.literal("魂师面板"));
        for (int slot = 0; slot < 10; slot++) {
            rowTop[slot] = ROW_Y0 + slot * ROW_STEP;
            detailX1[slot] = ROW_RIGHT - BTN_W - 4;
            detailX2[slot] = ROW_RIGHT - 4;
        }
    }

    @Override
    protected void init() {
        // v32：固定面板尺寸，只在 init / 窗口尺寸变化时计算一次缩放与原点（不再每帧重排，减少开销）
        uiScale = Math.min(1.0f, Math.min((this.width - 12f) / PANEL_W, (this.height - 12f) / PANEL_H));
        if (uiScale <= 0.01f) {
            uiScale = 0.01f;
        }
        originX = (this.width - PANEL_W * uiScale) / 2.0f;
        originY = (this.height - PANEL_H * uiScale) / 2.0f;
    }

    @Override
    public boolean shouldPause() {
        return false;
    }

    @Override
    public boolean keyPressed(int keyCode, int scanCode, int modifiers) {
        if (DouluoUiClient.isPanelKey(keyCode) || keyCode == org.lwjgl.glfw.GLFW.GLFW_KEY_ESCAPE) {
            this.close();
            return true;
        }
        return super.keyPressed(keyCode, scanCode, modifiers);
    }

    @Override
    public void close() {
        DouluoUiClient.markPanelClosed();
        super.close();
    }

    private double toLogicalX(double mouseX) {
        return (mouseX - originX) / uiScale;
    }

    private double toLogicalY(double mouseY) {
        return (mouseY - originY) / uiScale;
    }

    private boolean inRect(double lx, double ly, int x1, int y1, int x2, int y2) {
        return lx >= x1 && lx <= x2 && ly >= y1 && ly <= y2;
    }

    private boolean inMeditate(double lx, double ly) {
        int btnX = (PANEL_W - MED_W) / 2;
        return inRect(lx, ly, btnX, MED_Y, btnX + MED_W, MED_Y + MED_H);
    }

    private boolean inHonorButton(double lx, double ly) {
        return inRect(lx, ly, HONOR_X + 6, HONOR_Y + 42, HONOR_X + HONOR_W - 6, HONOR_Y + 59);
    }

    private boolean inSoulBoneButton(double lx, double ly) {
        return inRect(lx, ly, HONOR_X, BONE_BTN_Y, HONOR_X + HONOR_W, BONE_BTN_Y + SUB_BTN_H);
    }

    private boolean inWorkshopButton(double lx, double ly) {
        return inRect(lx, ly, HONOR_X, WORK_BTN_Y, HONOR_X + HONOR_W, WORK_BTN_Y + SUB_BTN_H);
    }

    private boolean inCloseButton(double lx, double ly) {
        return inRect(lx, ly, PANEL_W - 32, 6, PANEL_W - 8, 26);
    }

    private int detailSlotAt(double lx, double ly) {
        for (int slot = 0; slot < 10; slot++) {
            int sy = rowTop[slot];
            if (inRect(lx, ly, detailX1[slot], sy + 2, detailX2[slot], sy + 2 + BTN_H)) {
                return slot + 1;
            }
        }
        return 0;
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        // 背景压暗
        context.fill(0, 0, this.width, this.height, 0x99050A14);

        int power = ScoreUtil.get(client, "dl_power");
        int realm = ScoreUtil.get(client, "dl_realm");
        int wuhun = ScoreUtil.get(client, "dl_wuhun");
        int awakened = ScoreUtil.get(client, "dl_awakened");
        int rings = Math.min(9, Math.max(0, ScoreUtil.get(client, "dl_rings")));
        int mana = ScoreUtil.get(client, "dl_mana");
        int manaMax = ScoreUtil.get(client, "dl_mana_max");
        int xtg = ScoreUtil.get(client, "dl_xtg");
        int cdMeditate = ScoreUtil.get(client, "dl_cd_meditate");
        int exp = ScoreUtil.get(client, "dl_exp");
        int expNeed = ScoreUtil.get(client, "dl_exp_need");
        int godDone = ScoreUtil.get(client, "dl_god_done");
        // v49：取得神位后等级上限 99 → 100（百级成神）；未获神位仍止步 99
        int hardCap = godDone == 1 ? 100 : 99;
        int cap = ScoreUtil.get(client, "dl_cap");
        if (cap <= 0) {
            cap = Math.min(hardCap, (rings + 1) * 10);
        }
        if (expNeed <= 0) {
            expNeed = 6;
        }
        String realmName = (realm >= 0 && realm < DouluoUiClient.REALM_NAMES.length)
                ? DouluoUiClient.REALM_NAMES[realm] : "魂士";
        String wuhunName = (awakened == 1 && wuhun >= 1 && wuhun < DouluoUiClient.WUHUN_NAMES.length)
                ? DouluoUiClient.WUHUN_NAMES[wuhun] : "未觉醒";
        double lx = toLogicalX(mouseX);
        double ly = toLogicalY(mouseY);
        boolean medHovered = inMeditate(lx, ly);

        var matrices = context.getMatrices();
        matrices.push();
        matrices.translate(originX, originY, 0.0f);
        matrices.scale(uiScale, uiScale, 1.0f);

        // ---------- 面板底与边框 ----------
        context.fill(-3, 3, PANEL_W + 4, PANEL_H + 4, 0x66000000); // 柔和投影
        drawVerticalGradient(context, 0, 0, PANEL_W, PANEL_H, 0xF2182742, 0xF20B1222);
        context.drawBorder(0, 0, PANEL_W, PANEL_H, 0xFFD9B45A);
        context.drawBorder(3, 3, PANEL_W - 6, PANEL_H - 6, 0x885EA8E0);
        context.fill(5, 5, PANEL_W - 5, 31, 0xCC152A46);
        context.fill(5, 30, PANEL_W - 5, 31, 0xFFD9B45A);
        drawCorner(context, 0, 0, 1, 1);
        drawCorner(context, PANEL_W, 0, -1, 1);
        drawCorner(context, 0, PANEL_H, 1, -1);
        drawCorner(context, PANEL_W, PANEL_H, -1, -1);

        context.drawCenteredTextWithShadow(this.textRenderer, "◈  斗 罗 魂 师 面 板  ◈", PANEL_W / 2, 11, COL_GOLD);
        boolean closeHovered = inCloseButton(lx, ly);
        if (closeHovered) {
            context.fill(PANEL_W - 32, 6, PANEL_W - 8, 26, 0x55FF6666);
        }
        context.drawTextWithShadow(this.textRenderer, "✕", PANEL_W - 26, 13, closeHovered ? 0xFFFFB0B0 : COL_DIM);
        context.drawTextWithShadow(this.textRenderer, "C / ESC", PANEL_W - 78, 13, COL_DIM);

        // ---------- 左侧：武魂立绘 ----------
        int artX = 22;
        int artY = 42;
        context.fill(artX - 4, artY - 4, artX + 112, artY + 112, 0xEE070D18);
        context.drawBorder(artX - 4, artY - 4, 116, 116, 0xFFD9B45A);
        context.drawBorder(artX - 2, artY - 2, 112, 112, 0x665EA8E0);
        if (awakened == 1 && wuhun >= 1 && wuhun <= 16) {
            Identifier tex = new Identifier("douluo", "textures/gui/wuhun_portrait_" + wuhun + ".png");
            context.drawTexture(tex, artX, artY, 0, 0, 108, 108, 128, 128);
            context.fill(artX, artY + 88, artX + 108, artY + 108, 0x9908101E);
            context.drawCenteredTextWithShadow(this.textRenderer, wuhunName, artX + 54, artY + 96, COL_GOLD);
        } else {
            context.fill(artX, artY, artX + 108, artY + 108, 0xFF101B2D);
            context.drawCenteredTextWithShadow(this.textRenderer, "？", artX + 54, artY + 42, 0xFF8FB7E8);
            context.drawCenteredTextWithShadow(this.textRenderer, "尚未觉醒", artX + 54, artY + 66, COL_DIM);
        }
        context.drawCenteredTextWithShadow(this.textRenderer, "本 命 武 魂", artX + 54, artY + 117, COL_GOLD_SOFT);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "魂环 " + rings + " / 9", artX + 54, artY + 130, rings > 0 ? 0xFFFFE28A : COL_DIM);
        if (awakened == 1 && wuhun >= 1 && wuhun < DouluoUiClient.WEAPON_KIND.length) {
            context.drawCenteredTextWithShadow(this.textRenderer, DouluoUiClient.WEAPON_KIND[wuhun], artX + 54,
                    artY + 143, 0xFF9FD4FF);
        }

        // ---------- 左侧：荣耀封号 ----------
        boolean titleEligible = awakened == 1 && power >= 90 && rings >= 9;
        String myPrefix = HonorTitleClient.getSelfPrefix(client);
        context.fill(HONOR_X, HONOR_Y, HONOR_X + HONOR_W, HONOR_Y + HONOR_H, 0xCC0A1526);
        context.drawBorder(HONOR_X, HONOR_Y, HONOR_W, HONOR_H, titleEligible ? 0x99D9B45A : 0x555E6E84);
        context.drawCenteredTextWithShadow(this.textRenderer, "✦ 荣 耀 封 号 ✦", HONOR_X + HONOR_W / 2, HONOR_Y + 4, COL_GOLD);
        if (myPrefix != null && !myPrefix.isEmpty()) {
            context.drawCenteredTextWithShadow(this.textRenderer,
                    "✦ " + HonorTitleUtil.displayTitle(myPrefix) + " ✦", HONOR_X + HONOR_W / 2, HONOR_Y + 17, 0xFFFFE9A8);
        } else {
            context.drawCenteredTextWithShadow(this.textRenderer, "尚未册封", HONOR_X + HONOR_W / 2, HONOR_Y + 17, COL_DIM);
        }
        context.drawCenteredTextWithShadow(this.textRenderer,
                titleEligible ? "已满足册封条件" : "需 Lv.90 + 第九魂环", HONOR_X + HONOR_W / 2, HONOR_Y + 29,
                titleEligible ? 0xFF9AD7B5 : 0xFF697B90);
        boolean honorHovered = inHonorButton(lx, ly) && titleEligible;
        int hbX1 = HONOR_X + 6;
        int hbY1 = HONOR_Y + 42;
        int hbX2 = HONOR_X + HONOR_W - 6;
        int hbY2 = HONOR_Y + 59;
        context.fill(hbX1, hbY1, hbX2, hbY2, titleEligible ? (honorHovered ? 0xFF3D5C86 : 0xFF253B5C) : 0xFF2A3038);
        context.drawBorder(hbX1, hbY1, hbX2 - hbX1, hbY2 - hbY1, titleEligible ? (honorHovered ? 0xFFFFE08A : 0xFF9CC4EE) : 0xFF4C5563);
        String hbText = titleEligible ? ((myPrefix != null && !myPrefix.isEmpty()) ? "修改封号" : "设置封号") : "封号未解锁";
        context.drawCenteredTextWithShadow(this.textRenderer, hbText, HONOR_X + HONOR_W / 2, hbY1 + 4,
                titleEligible ? 0xFFFFFFFF : 0xFF7A8494);

        // ---------- v1.3.0 左侧：魂骨 / 唐门工坊 入口 ----------
        int boneEquipped = 0;
        for (int i = 0; i < 6; i++) {
            if (ScoreUtil.get(client, "dl_sb_q" + i) > 0) boneEquipped++;
        }
        boolean boneHover = inSoulBoneButton(lx, ly);
        context.fill(HONOR_X, BONE_BTN_Y, HONOR_X + HONOR_W, BONE_BTN_Y + SUB_BTN_H,
                boneHover ? 0xFF3D5C86 : 0xDD172A44);
        context.drawBorder(HONOR_X, BONE_BTN_Y, HONOR_W, SUB_BTN_H, boneHover ? 0xFFFFE08A : 0xFFD9B45A);
        context.drawCenteredTextWithShadow(this.textRenderer, "❖ 魂 骨 ❖", HONOR_X + HONOR_W / 2, BONE_BTN_Y + 5, 0xFFFFE9A8);
        context.drawCenteredTextWithShadow(this.textRenderer, "已吸收 " + boneEquipped + " / 6", HONOR_X + HONOR_W / 2,
                BONE_BTN_Y + 17, 0xFF9FD4E8);

        boolean workHover = inWorkshopButton(lx, ly);
        context.fill(HONOR_X, WORK_BTN_Y, HONOR_X + HONOR_W, WORK_BTN_Y + SUB_BTN_H,
                workHover ? 0xFF2E7D5B : 0xDD163A36);
        context.drawBorder(HONOR_X, WORK_BTN_Y, HONOR_W, SUB_BTN_H, workHover ? 0xFFB8FFD6 : 0xFF6FD6AE);
        context.drawCenteredTextWithShadow(this.textRenderer, "⚒ 唐门工坊 ⚒", HONOR_X + HONOR_W / 2, WORK_BTN_Y + 5, 0xFFD8FFE9);
        int flv = Math.max(1, ScoreUtil.get(client, "dl_forge_lv"));
        int alv = Math.max(1, ScoreUtil.get(client, "dl_alch_lv"));
        context.drawCenteredTextWithShadow(this.textRenderer, "锻造" + flv + " · 炼药" + alv,
                HONOR_X + HONOR_W / 2, WORK_BTN_Y + 17, 0xFFB9E8D3);
        context.drawCenteredTextWithShadow(this.textRenderer, "长按 B 魂骨技 · V 闪避", HONOR_X + HONOR_W / 2, WORK_BTN_Y + 36, 0xFF8FA9C6);

        // ---------- 右侧：基础资料 ----------
        int rx = ROW_X;
        int rw = PANEL_W - rx - 20;
        if (awakened != 1) {
            context.drawTextWithShadow(this.textRenderer, "尚未觉醒武魂", rx, 38, 0xFFFF9B7A);
            context.drawTextWithShadow(this.textRenderer, "请到圣魂村中央右键与「武魂觉醒师」对话，选择方向后转动武魂转盘完成觉醒。", rx, 56, COL_TEXT);
            context.drawTextWithShadow(this.textRenderer, "觉醒师会打开界面：先选方向（强攻/敏攻/控制/辅助/食物），再由命运转盘抽出武魂。", rx, 72, COL_DIM);
            context.drawTextWithShadow(this.textRenderer, "觉醒并吸收魂环后，这里会显示 10 个魂技与「详情」入口。", rx, 90, COL_DIM);
        } else {
            int cpValue = ScoreUtil.get(client, "dl_combat_power");
            String cpText = "战力 ★ " + (cpValue > 0 ? cpValue : 0);
            int cpWidth = this.textRenderer.getWidth(cpText);
            context.drawTextWithShadow(this.textRenderer, cpText, ROW_RIGHT - cpWidth, 36, 0xFFFFE08A);
            context.drawTextWithShadow(this.textRenderer, "武魂：" + wuhunName, rx, 36, COL_GOLD);
            context.drawTextWithShadow(this.textRenderer,
                    "Lv." + power + "/" + cap + "  " + realmName + "    魂环 " + rings + "/9" + (xtg == 1 ? "    玄天功·已习得" : ""),
                    rx, 50, COL_TEXT);
            String expLine = "修为 " + exp + " / " + expNeed
                    + (rings < 9 && power >= cap ? "  ★已达当前上限，吸收第" + (rings + 1) + "魂环突破"
                    : (godDone == 1 && cap >= 100 && power >= 99 ? "  ★神位已解锁百级上限，继续修炼至 Lv.100" : ""));
            context.drawTextWithShadow(this.textRenderer, expLine, rx, 63, 0xFF9FE0FF);

            // 魂力条
            int barX = rx;
            int barY = 78;
            int barW = 210;
            int barH = 9;
            int denom = Math.max(1, manaMax);
            float ratio = Math.max(0f, Math.min(1f, mana / (float) denom));
            context.fill(barX, barY, barX + barW, barY + barH, 0xFF070D18);
            context.drawBorder(barX, barY, barW, barH, 0xFF7FAFE0);
            int fillW = (int) Math.floor((barW - 2) * ratio);
            if (fillW > 0) {
                context.fill(barX + 1, barY + 1, barX + 1 + fillW, barY + barH - 1,
                        ratio > 0.3f ? 0xFF39A7FF : 0xFFFF8A3D);
            }
            context.drawTextWithShadow(this.textRenderer, "魂力 " + mana + " / " + Math.max(0, manaMax),
                    barX + barW + 8, barY, 0xFF9FD4FF);

            // 武魂简介（最多两行）
            if (wuhun >= 1 && wuhun < DouluoUiClient.WUHUN_DESC.length) {
                List<OrderedText> lines = this.textRenderer.wrapLines(
                        Text.literal(DouluoUiClient.WUHUN_DESC[wuhun]), rw);
                int dy = 91;
                for (int i = 0; i < Math.min(2, lines.size()); i++) {
                    context.drawText(this.textRenderer, lines.get(i), rx, dy, 0xFFB9CBE0, false);
                    dy += 11;
                }
            }

            int eff = Math.max(1, Math.min(100, power));
            String statLine = String.format(Locale.ROOT,
                    "成长：生命 +%.1f  护甲 +%.1f  攻击 +%.1f  速度 +%.0f%%",
                    eff * 0.6, eff * 0.25, eff * 0.18, eff * 0.65);
            context.drawTextWithShadow(this.textRenderer, statLine, rx, 115, 0xFF9AD7B5);
            String flyLine = power >= 40 ? "★ 已解锁飞行（双击空格起飞 / Shift 降落）"
                    : "飞行：40 级魂宗解锁（当前 " + power + "/40）";
            context.drawTextWithShadow(this.textRenderer, flyLine, rx, 128, power >= 40 ? 0xFFFFE28A : COL_DIM);

            // ---------- 核心魂技（每槽一行 + 右侧「详情」按钮） ----------
            context.drawTextWithShadow(this.textRenderer, "核心魂技（10 个）", rx, 143, 0xFF8FB7E8);
            context.drawTextWithShadow(this.textRenderer, "点击右侧「详情」查看魂技典故与完整数值", rx + 108, 143, 0xFF6E859E);
            int hoverSlot = detailSlotAt(lx, ly);
            for (int slot = 1; slot <= 10; slot++) {
                int i = slot - 1;
                int sy = rowTop[i];
                int needRings = DouluoUiClient.requiredRings(slot);
                boolean unlocked = rings >= needRings && (slot != 7 || ScoreUtil.get(client, "dl_ring7") > 0);
                String sname = (wuhun >= 1 && wuhun <= DouluoUiClient.SKILL_NAMES.length)
                        ? DouluoUiClient.SKILL_NAMES[wuhun - 1][slot - 1] : "？？？";
                context.fill(ROW_X, sy, ROW_RIGHT, sy + ROW_H, unlocked ? 0xCC0F1B2F : 0x770A1018);
                context.fill(ROW_X, sy, ROW_X + 2, sy + ROW_H, unlocked ? 0xFFD9B45A : 0xFF4A5566);
                String line;
                int color;
                if (!unlocked) {
                    line = slot == 10
                            ? "[10] 未解锁 · 九环圆满后解锁第10魂技·神技"
                            : "[" + slot + "] 未解锁 · 吸收第 " + needRings + " 魂环";
                    color = 0xFF77839A;
                } else {
                    int cdTicks = ScoreUtil.get(client, "dl_cd_skill" + slot);
                    int baseTicks = SkillEffectInfo.cooldown(wuhun,slot);
                    line = "[" + slot + "] " + sname + "   魂力 " + SkillEffectInfo.cost(wuhun,slot)
                            + "   冷却 " + String.format(Locale.ROOT, "%.1f", baseTicks / 20.0) + "s"
                            + (cdTicks > 0 ? " · 剩" + String.format(Locale.ROOT, "%.1f", cdTicks / 20.0) + "s" : "");
                    color = cdTicks > 0 ? 0xFFA8B4C4 : 0xFFF4FAFF;
                }
                context.drawTextWithShadow(this.textRenderer, line, ROW_X + 6, sy + 5, color);

                boolean btnHover = hoverSlot == slot;
                int bx1 = detailX1[i];
                int by1 = sy + 2;
                int bx2 = detailX2[i];
                int by2 = by1 + BTN_H;
                context.fill(bx1, by1, bx2, by2, btnHover ? 0xFF3D5C86 : 0xFF1B304E);
                context.drawBorder(bx1, by1, bx2 - bx1, BTN_H, btnHover ? 0xFFFFE08A : 0xFF6C9BC8);
                context.drawCenteredTextWithShadow(this.textRenderer, "详情 »", (bx1 + bx2) / 2, by1 + 4,
                        btnHover ? 0xFFFFF2C4 : 0xFFD6ECFF);
            }
        }

        // ---------- 魂环开启指引 ----------
        int gx = 18;
        int gw = PANEL_W - 36;
        int gh = 38;
        context.fill(gx, GUIDE_Y, gx + gw, GUIDE_Y + gh, 0xCC0A1526);
        context.drawBorder(gx, GUIDE_Y, gw, gh, 0x66D9B45A);
        context.drawTextWithShadow(this.textRenderer, "【魂环与等级上限指引】", gx + 7, GUIDE_Y + 4, COL_GOLD);
        if (awakened == 1) {
            int nextRing = rings + 1;
            String line1;
            if (nextRing > 9) {
                line1 = "已获得全部 9 个魂环位，可继续挑战各地 Boss 与神考。";
            } else {
                int need = nextRing * 10;
                boolean enough = power >= need;
                line1 = "每 10 级必须吸收下一魂环才能突破上限：第" + nextRing + "魂环需 Lv." + need
                        + "（当前 " + power + "/" + cap + "）" + (enough ? " ✔ 已达上限，可吸收魂环突破" : " ✘ 继续修炼/历练");
            }
            context.drawTextWithShadow(this.textRenderer, line1, gx + 7, GUIDE_Y + 15, 0xFFFFE28A);
            int plotStep = ScoreUtil.get(client, "dl_plot_step");
            if (plotStep > 0 && cap < hardCap && power >= cap) {
                context.drawTextWithShadow(this.textRenderer,
                        "【三重瓶颈】第" + plotStep + "/9 档：吸收下一魂环并完成主线/关键 Boss 后自动解封",
                        gx + 7, GUIDE_Y + 26, 0xFFFFB86B);
            } else {
                context.drawTextWithShadow(this.textRenderer,
                        "① 击败魂兽 → ② 点按魂环键跟随，无需长按 → ③ 到安全处再点一次入定。右键可直接收存",
                        gx + 7, GUIDE_Y + 26, 0xFFB9CBE0);
            }
        } else {
            context.drawTextWithShadow(this.textRenderer,
                    "先到圣魂村右键「武魂觉醒师」对话，选择方向并转动转盘觉醒武魂。", gx + 7, GUIDE_Y + 15, 0xFFB9CBE0);
            context.drawTextWithShadow(this.textRenderer,
                    "森林中魂兽极多（部分种类天生敌对），击败即可获得魂环与经验。", gx + 7, GUIDE_Y + 26, COL_DIM);
        }

        // ---------- 魂环年份 / 属性列表（3 列 × 3 行，省出高度避免重叠） ----------
        context.fill(gx, RING_Y, gx + gw, RING_Y + RING_H, 0xCC0A1526);
        context.drawBorder(gx, RING_Y, gw, RING_H, 0x66D9B45A);
        int bonusPct = ScoreUtil.get(client, "dl_ring_bonus");
        context.drawTextWithShadow(this.textRenderer,
                "【魂环】" + RingInfoUtil.primarySummary(client) + " ｜ 年份加成 +" + bonusPct + "%（逐环触发，年份越高越强）",
                gx + 7, RING_Y + 4, COL_GOLD);
        if (awakened == 1) {
            int colW = (gw - 14) / 3;
            String circle = "①②③④⑤⑥⑦⑧⑨";
            for (int i = 1; i <= 9; i++) {
                int col = (i - 1) % 3;
                int row = (i - 1) / 3;
                int ex = gx + 7 + col * colW;
                int ey = RING_Y + 17 + row * 11;
                char mark = circle.charAt(i - 1);
                int tier = Math.min(5, Math.max(0, ScoreUtil.get(client, "dl_ring" + i)));
                int year = RingInfoUtil.ringYear(client, i);
                if (i <= rings && year > 0) {
                    int sp = ScoreUtil.get(client, "dl_ringsp" + i);
                    int t = RingInfoUtil.tierOfYear(year);
                    int attr = RingInfoUtil.attrOfSp(sp);
                    String txt = mark + " " + RingInfoUtil.speciesName(sp) + "·" + RingInfoUtil.TIER_NAMES[Math.max(1, Math.min(5, t))]
                            + " " + RingInfoUtil.fmtYear(year) + "年·" + RingInfoUtil.attrName(attr);
                    context.drawTextWithShadow(this.textRenderer, txt, ex, ey, RingInfoUtil.tierColor(t));
                } else if (i <= rings) {
                    String txt = mark + " " + RingInfoUtil.TIER_NAMES[Math.max(1, Math.min(5, tier))] + "魂环（旧·无年份）";
                    context.drawTextWithShadow(this.textRenderer, txt, ex, ey, RingInfoUtil.tierColor(Math.max(1, tier)));
                } else {
                    context.drawTextWithShadow(this.textRenderer, mark + " 未吸收", ex, ey, 0xFF5E6B7C);
                }
            }
            context.drawTextWithShadow(this.textRenderer,
                    "吸收上限：第1~3环 ≤9999年 ｜ 第4~6环 ≤99999年 ｜ 第7~9环 不限（越级吸收会失败并退回魂环）",
                    gx + 7, RING_Y + 51, 0xFF8FA2B8);
        } else {
            context.drawTextWithShadow(this.textRenderer,
                    "吸收魂环后，这里会显示每一枚魂环的年份与魂兽属性（毒/力量/冰/雷霆/火/暗影/生命/疾风/精神）。",
                    gx + 7, RING_Y + 20, COL_DIM);
            context.drawTextWithShadow(this.textRenderer,
                    "吸收上限：第1~3环 ≤9999年 ｜ 第4~6环 ≤99999年 ｜ 第7~9环 不限",
                    gx + 7, RING_Y + 38, 0xFF8FA2B8);
        }

        // ---------- 修炼按钮 ----------
        int btnX = (PANEL_W - MED_W) / 2;
        boolean maxed = awakened == 1 && power >= hardCap;
        boolean capBlocked = awakened == 1 && rings < 9 && cap < hardCap && power >= cap;
        boolean disabled = awakened != 1 || maxed || capBlocked;
        int btnBg;
        if (disabled) {
            btnBg = medHovered ? 0xFF4A505B : 0xFF3A3F48;
        } else if (medHovered) {
            btnBg = 0xFF3E9E6E;
        } else {
            btnBg = 0xFF2C7652;
        }
        context.fill(btnX, MED_Y, btnX + MED_W, MED_Y + MED_H, btnBg);
        context.fill(btnX + 1, MED_Y + 1, btnX + MED_W - 1, MED_Y + 2, 0x66FFFFFF);
        context.drawBorder(btnX, MED_Y, MED_W, MED_H, medHovered && !disabled ? 0xFFFFE08A : 0xFF9AD7B5);
        String btnText = awakened != 1 ? "未觉醒 · 无法修炼"
                : (maxed ? "魂力已达 " + hardCap + " 级极限"
                : (capBlocked ? "已达 Lv." + cap + " 上限 · 吸收魂环突破" : "修  炼"));
        context.drawCenteredTextWithShadow(this.textRenderer, btnText, PANEL_W / 2, MED_Y + 8, 0xFFFFFFFF);

        String hint;
        if (awakened != 1) {
            hint = "右键圣魂村「武魂觉醒师」对话，完成觉醒后即可开始修炼";
        } else if (maxed) {
            hint = "魂力已满，去挑战更强的对手吧";
        } else if (capBlocked) {
            hint = "等级已达上限 Lv." + cap + "：吸收第" + (rings + 1) + "魂环并完成当前主线瓶颈后突破";
        } else if (cdMeditate > 0) {
            hint = String.format(Locale.ROOT, "气息尚未平复：%.1f 秒后可再次修炼（%s）",
                    cdMeditate / 20.0, xtg == 1 ? "+15 修为 / 2秒" : "+3 修为 / 4秒");
        } else {
            hint = "点击「修炼」：" + (xtg == 1 ? "每次 +15 修为 / 冷却 2 秒（玄天功）" : "每次 +3 修为 / 冷却 4 秒");
        }
        context.drawCenteredTextWithShadow(this.textRenderer, hint, PANEL_W / 2, MED_Y + 28, 0xFFB8CBE0);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "G：武魂变身/收回并开魂环 ｜ 器武魂：左键轻击 / Shift+左键重击 ｜ 1~9/0 直放魂技 ｜ 10 槽神技需九环圆满",
                PANEL_W / 2, MED_Y + 40, 0xFF7F94AA);

        matrices.pop();
        super.render(context, mouseX, mouseY, delta);
    }

    private static void drawVerticalGradient(DrawContext context, int x, int y, int w, int h, int top, int bottom) {
        int bands = Math.max(1, h / 4);
        for (int i = 0; i < bands; i++) {
            float t = i / (float) Math.max(1, bands - 1);
            int color = lerpColor(top, bottom, t);
            int y0 = y + h * i / bands;
            int y1 = y + h * (i + 1) / bands;
            context.fill(x, y0, x + w, y1, color);
        }
    }

    private static int lerpColor(int a, int b, float t) {
        int aa = (a >>> 24) & 0xFF, ar = (a >>> 16) & 0xFF, ag = (a >>> 8) & 0xFF, ab = a & 0xFF;
        int ba = (b >>> 24) & 0xFF, br = (b >>> 16) & 0xFF, bg = (b >>> 8) & 0xFF, bb = b & 0xFF;
        int ca = (int) (aa + (ba - aa) * t);
        int cr = (int) (ar + (br - ar) * t);
        int cg = (int) (ag + (bg - ag) * t);
        int cb = (int) (ab + (bb - ab) * t);
        return (ca << 24) | (cr << 16) | (cg << 8) | cb;
    }

    private static void drawCorner(DrawContext context, int x, int y, int dx, int dy) {
        int len = 14;
        context.fill(Math.min(x, x + dx * len), y, Math.max(x, x + dx * len), y + 2, 0xFFD9B45A);
        context.fill(x, Math.min(y, y + dy * len), x + 2, Math.max(y, y + dy * len), 0xFFD9B45A);
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        if (button == 0) {
            double lx = toLogicalX(mouseX);
            double ly = toLogicalY(mouseY);
            if (inCloseButton(lx, ly)) {
                this.close();
                return true;
            }
            if (inHonorButton(lx, ly)) {
                int awakened = ScoreUtil.get(client, "dl_awakened");
                int power = ScoreUtil.get(client, "dl_power");
                int rings = Math.min(9, Math.max(0, ScoreUtil.get(client, "dl_rings")));
                boolean eligible = awakened == 1 && power >= 90 && rings >= 9;
                if (eligible) {
                    client.setScreen(new HonorTitleScreen(this));
                } else if (client.player != null) {
                    client.player.sendMessage(Text.literal("§c【荣耀封号】需达到 Lv.90 并吸收第 9 魂环后方可册封"), true);
                }
                return true;
            }
            if (inSoulBoneButton(lx, ly)) {
                client.setScreen(new SoulBoneScreen(this));
                return true;
            }
            if (inWorkshopButton(lx, ly)) {
                client.setScreen(new WorkshopScreen(this));
                return true;
            }
            int wuhun = ScoreUtil.get(client, "dl_wuhun");
            int awakened = ScoreUtil.get(client, "dl_awakened");
            int slot = detailSlotAt(lx, ly);
            if (slot > 0 && awakened == 1 && wuhun >= 1 && wuhun <= 16) {
                client.setScreen(new SkillDetailScreen(wuhun, slot, this));
                return true;
            }
            if (inMeditate(lx, ly)) {
                int power = ScoreUtil.get(client, "dl_power");
                int rings = Math.min(9, Math.max(0, ScoreUtil.get(client, "dl_rings")));
                int cap = ScoreUtil.get(client, "dl_cap");
                int godDone = ScoreUtil.get(client, "dl_god_done");
                int hardCap = godDone == 1 ? 100 : 99;
                if (cap <= 0) cap = Math.min(hardCap, (rings + 1) * 10);
                boolean blocked = awakened != 1 || power >= hardCap || (rings < 9 && cap < hardCap && power >= cap);
                if (!blocked) {
                    DouluoUiClient.sendTrigger(30);
                }
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }
}