package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

/**
 * V1.3.3 第三批：副本退出二次确认界面。
 * 屏幕右侧常驻「离开副本」提示按钮（按 L 或 ESC 菜单中点击打开本界面），
 * 确认后通过 /trigger dl_trigger set 900 让数据包把玩家传回主世界 / 入口小镇。
 */
public class LeaveDungeonScreen extends Screen {
    private static final int PANEL_W = 276;
    private static final int PANEL_H = 124;
    private int px;
    private int py;

    public LeaveDungeonScreen() {
        super(Text.literal("离开副本"));
    }

    @Override
    protected void init() {
        px = (this.width - PANEL_W) / 2;
        py = (this.height - PANEL_H) / 2;
        int bw = 118;
        int bh = 20;
        int by = py + PANEL_H - 30;
        addDrawableChild(ButtonWidget.builder(Text.literal("确认离开"), b -> {
            DouluoUiClient.sendTrigger(900);
            close();
        }).dimensions(px + 14, by, bw, bh).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("继续挑战"), b -> close())
                .dimensions(px + PANEL_W - 14 - bw, by, bw, bh).build());
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        this.renderBackground(context);
        context.fill(px, py, px + PANEL_W, py + PANEL_H, 0xE80B1220);
        context.drawBorder(px, py, PANEL_W, PANEL_H, 0xFFFFD86B);
        context.fill(px + 1, py + 1, px + PANEL_W - 1, py + 20, 0xCC122136);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "离 开 副 本 · " + DouluoUiClient.dungeonDisplayName(this.client), px + PANEL_W / 2, py + 6, 0xFFFFD86B);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "确定要离开当前副本并返回主世界吗？", px + PANEL_W / 2, py + 36, 0xFFEAF6FF);
        context.drawCenteredTextWithShadow(this.textRenderer,
                DouluoUiClient.dungeonExitHint(this.client), px + PANEL_W / 2, py + 54, 0xFF9FD4E8);
        context.drawCenteredTextWithShadow(this.textRenderer,
                "已获得的奖励与海神九考等进度不会丢失。", px + PANEL_W / 2, py + 70, 0xFF97A9BD);
        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}