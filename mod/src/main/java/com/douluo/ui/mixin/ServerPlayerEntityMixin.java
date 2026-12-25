package com.douluo.ui.mixin;

import com.douluo.ui.DialogBridge;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v21 / v48 修复「聊天栏交互 → 视觉小说 UI」：
 * 数据包 NPC 对话 / 商店 / 觉醒菜单 / 帮助 都是 `tellraw @s`，而原版 TellRawCommand 直接调用
 * ServerPlayerEntity.sendMessageToClient(Text, boolean)，并不经过 sendMessage(Text, boolean)。
 * v21~v47 只拦了 sendMessage，导致 tellraw 全部照常打进聊天栏、DialogScreen 从未真正弹出
 * （只有商人因为聊天里的按钮可直接点击打开商城，看起来才“有 UI”）。
 * 现在统一在 sendMessageToClient 入口截获：带 clickEvent 或 "italic":false 的数据包 tellraw
 * 交给 DialogBridge 缓冲 3 tick 后以 dialog 包发给客户端，弹出视觉小说式 DialogScreen。
 * 动作栏（overlay=true）不受影响；/trigger 指令回执仍静默丢弃。
 */
@Mixin(ServerPlayerEntity.class)
public class ServerPlayerEntityMixin {
    @Inject(method = "sendMessageToClient(Lnet/minecraft/text/Text;Z)V", at = @At("HEAD"), cancellable = true)
    private void douluo$captureChatUi(Text message, boolean overlay, CallbackInfo ci) {
        if (overlay || message == null) {
            return;
        }
        try {
            ServerPlayerEntity self = (ServerPlayerEntity) (Object) this;
            // 屏蔽 /trigger dl_trigger 的原版指令回执（技能/对话按钮不再在聊天栏与日志刷屏）
            if (DialogBridge.isSilentTriggerFeedback(self, message)) {
                ci.cancel();
                return;
            }
            if (DialogBridge.capture(self, message)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }
}