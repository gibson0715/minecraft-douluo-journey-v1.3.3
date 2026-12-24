package com.douluo.ui.client.mixin;

import com.douluo.ui.CustomItems;
import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.SoulToolData;
import com.douluo.ui.client.ScoreUtil;
import com.douluo.ui.client.SoulToolClientData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.InventoryScreen;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.ArrayList;
import java.util.List;

/**
 * V1.3.0：在原版背包界面（E）左侧增加一个魂导器安装槽（仅可安装 1 个）。
 * - 槽位为空：左键发送安装请求（服务端从背包中取最高档魂导器安装）；
 * - 已安装：左键打开魂导器存储空间，右键卸下并归还魂导器及空间内物品。
 */
@Mixin(InventoryScreen.class)
public class InventoryScreenMixin {
    private static final int SLOT_OFFSET_X = -26;
    private static final int SLOT_OFFSET_Y = 62;

    private int douluo$slotX() {
        return ((HandledScreenAccessor) (Object) this).douluo$getX() + SLOT_OFFSET_X;
    }

    private int douluo$slotY() {
        return ((HandledScreenAccessor) (Object) this).douluo$getY() + SLOT_OFFSET_Y;
    }

    @Inject(method = "render", at = @At("TAIL"))
    private void douluo$renderToolSlot(DrawContext context, int mouseX, int mouseY, float delta, CallbackInfo ci) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null) return;
        int sx = douluo$slotX();
        int sy = douluo$slotY();
        int tier = ScoreUtil.get(mc, "dl_tool");
        boolean hover = mouseX >= sx && mouseX < sx + 18 && mouseY >= sy && mouseY < sy + 18;

        // 槽位底板
        context.fill(sx - 3, sy - 14, sx + 21, sy + 21, 0xDD0E1626);
        context.drawBorder(sx - 3, sy - 14, 24, 35, 0xFFD9B45A);
        context.drawCenteredTextWithShadow(mc.textRenderer, "魂导器", sx + 9, sy - 10, 0xFFE8C874);

        context.fill(sx, sy, sx + 16, sy + 16, hover ? 0xDD2E4A70 : 0xCC1A2438);
        context.drawBorder(sx, sy, 16, 16, hover ? 0xFFFFD86B : 0xFF5E7EA0);
        ItemStack icon;
        if (tier >= 1 && tier <= SoulToolData.TIERS) {
            icon = CustomItems.makeStack(SoulToolData.cmdOfTier(tier), 1);
        } else {
            icon = CustomItems.makeStack(SoulToolData.cmdOfTier(1), 1);
        }
        context.drawItem(icon, sx, sy);

        if (hover) {
            List<String> lines = new ArrayList<>();
            if (tier >= 1 && tier <= SoulToolData.TIERS) {
                lines.add("§6魂导器 · " + SoulToolData.nameOfTier(tier));
                lines.add("§7存储空间：§e+" + SoulToolData.capacityOfTier(tier) + " 格");
                lines.add("§7左键：打开存储空间");
                lines.add("§7右键：卸下魂导器（物品退回背包）");
            } else {
                lines.add("§e魂导器槽位（空）");
                lines.add("§7左键：安装背包中的魂导器");
                lines.add("§7每个角色只能安装 1 个魂导器");
                lines.add("§7魂导器可在魂导器阁用金魂币购买");
            }
            int tw = 0;
            for (String line : lines) {
                tw = Math.max(tw, mc.textRenderer.getWidth(stripSection(line)));
            }
            int boxW = tw + 12;
            int boxH = lines.size() * 11 + 8;
            int tx = sx - boxW - 6;
            if (tx < 2) tx = sx + 24;
            int ty = sy + 8 - boxH / 2;
            if (ty < 2) ty = 2;
            context.fill(tx, ty, tx + boxW, ty + boxH, 0xF0101828);
            context.drawBorder(tx, ty, boxW, boxH, 0xFFD9B45A);
            for (int i = 0; i < lines.size(); i++) {
                context.drawTextWithShadow(mc.textRenderer, lines.get(i), tx + 6, ty + 5 + i * 11, 0xFFFFFFFF);
            }
        }
    }

    private static String stripSection(String s) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '§' && i + 1 < s.length()) {
                i++;
                continue;
            }
            sb.append(c);
        }
        return sb.toString();
    }

    @Inject(method = "mouseClicked", at = @At("HEAD"), cancellable = true)
    private void douluo$clickToolSlot(double mouseX, double mouseY, int button, CallbackInfoReturnable<Boolean> cir) {
        int sx = douluo$slotX();
        int sy = douluo$slotY();
        if (mouseX < sx || mouseX >= sx + 18 || mouseY < sy || mouseY >= sy + 18) return;
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null) return;
        int tier = ScoreUtil.get(mc, "dl_tool");
        int action;
        if (button == 1) {
            action = 2; // 卸下
        } else if (button == 0) {
            action = tier > 0 ? 1 : 0; // 打开 / 安装
            if (action == 1) SoulToolClientData.wantOpen = true;
        } else {
            cir.setReturnValue(true);
            return;
        }
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(action);
        ClientPlayNetworking.send(DouluoUiMod.TOOL_SLOT_CHANNEL, buf);
        mc.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.6f, 1.1f);
        cir.setReturnValue(true);
    }
}