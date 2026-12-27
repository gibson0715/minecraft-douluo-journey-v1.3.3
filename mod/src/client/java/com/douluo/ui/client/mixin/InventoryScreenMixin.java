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

import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * V1.3.0：在原版背包界面（E）左侧增加一个魂导器安装槽（仅可安装 1 个）。
 * - 槽位为空：左键发送安装请求（服务端从背包中取最高档魂导器安装）；
 * - 已安装：左键打开魂导器存储空间，右键卸下并归还魂导器及空间内物品。
 */
@Mixin(InventoryScreen.class)
public class InventoryScreenMixin {
    private int douluo$slotX() {
        return ((HandledScreenAccessor) (Object) this).douluo$getX() - 28;
    }

    private int douluo$slotY() {
        return ((HandledScreenAccessor) (Object) this).douluo$getY() + 62;
    }

    private boolean douluo$visible() {
        // The open book can either sit on the left or replace the inventory on small screens.
        return !((InventoryScreen)(Object)this).getRecipeBookWidget().isOpen() && douluo$slotX()>=3;
    }

    private boolean douluo$hover(double x,double y) {
        int sx=douluo$slotX(), sy=douluo$slotY();
        return x>=sx && x<sx+20 && y>=sy && y<sy+20;
    }

    @Inject(method = "render", at = @At("TAIL"))
    private void douluo$renderToolSlot(DrawContext context, int mouseX, int mouseY, float delta, CallbackInfo ci) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null || !douluo$visible()) return;
        int sx = douluo$slotX(), sy = douluo$slotY();
        int tier = ScoreUtil.get(mc, "dl_tool");
        boolean installed = tier>=1 && tier<=SoulToolData.TIERS;
        boolean hover = douluo$hover(mouseX,mouseY) && mc.player.currentScreenHandler.getCursorStack().isEmpty();

        context.fill(sx-2,sy-2,sx+22,sy+22,0xe50d1722);
        context.drawBorder(sx-2,sy-2,24,24,hover?0xffffd984:0xff918161);
        context.fill(sx,sy,sx+20,sy+20,hover?0xff29425b:0xff17293a);
        context.drawBorder(sx,sy,20,20,hover?0xffa5d6d8:0xff41576c);
        if(installed) {
            ItemStack icon=CustomItems.makeStack(SoulToolData.cmdOfTier(tier),1);
            context.drawItem(icon,sx+2,sy+2);
        } else {
            context.fill(sx+5,sy+9,sx+15,sy+11,0xffcadbcf);
            context.fill(sx+9,sy+5,sx+11,sy+15,0xffcadbcf);
        }
        context.drawCenteredTextWithShadow(mc.textRenderer,"魂导",sx+10,sy-13,0xfff6daa0);

        if(hover) {
            List<Text> lines=installed ? List.of(
                    Text.literal(SoulToolData.nameOfTier(tier)).formatted(Formatting.GOLD),
                    Text.literal("存储空间  "+SoulToolData.capacityOfTier(tier)+" 格").formatted(Formatting.AQUA),
                    Text.literal("左键打开   右键卸下").formatted(Formatting.GRAY),
                    Text.literal("卸下后物品退回背包").formatted(Formatting.GRAY))
                    : List.of(Text.literal("魂导器槽位 · 空").formatted(Formatting.GOLD),
                    Text.literal("左键安装背包中的魂导器").formatted(Formatting.GRAY),
                    Text.literal("可在魂导器阁购买").formatted(Formatting.GRAY));
            // Vanilla positions and raises its own tooltip above all item layers.
            context.drawTooltip(mc.textRenderer,lines,mouseX,mouseY);
        }
    }

    @Inject(method = "mouseClicked", at = @At("HEAD"), cancellable = true)
    private void douluo$clickToolSlot(double mouseX, double mouseY, int button, CallbackInfoReturnable<Boolean> cir) {
        if (!douluo$visible() || !douluo$hover(mouseX,mouseY)) return;
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player == null) return;
        // This button sits outside the handled area. Don't let a click drop the cursor stack.
        cir.setReturnValue(true);
        if (!mc.player.currentScreenHandler.getCursorStack().isEmpty() || (button!=0 && button!=1)) return;
        int tier = ScoreUtil.get(mc, "dl_tool");
        if (button==1 && tier<=0) return;
        int action = button==1 ? 2 : tier>0 ? 1 : 0;
        if (action==1) SoulToolClientData.wantOpen=true;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(action);
        ClientPlayNetworking.send(DouluoUiMod.TOOL_SLOT_CHANNEL, buf);
        mc.player.playSound(net.minecraft.sound.SoundEvents.UI_BUTTON_CLICK.value(), 0.6f, 1.1f);
    }
}