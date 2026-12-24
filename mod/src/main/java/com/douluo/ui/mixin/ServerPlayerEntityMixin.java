package com.douluo.ui.mixin;

import com.douluo.ui.DialogBridge;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * v21 「聊天栏交互 → UI 界面」：截住发给单个玩家的 tellraw 消息（数据包 NPC 对话 / 觉醒菜单 / 商店 / 帮助等），
 * 交给 DialogBridge 缓冲成一段后用 dialog 包发给客户端，以 DialogScreen 面板弹出按钮界面。
 * 仅拦截带 clickEvent 或 "italic":false 的数据包 tellraw；玩家聊天、系统消息、动作栏(overlay=true) 不受影响。
 */
@Mixin(ServerPlayerEntity.class)
public class ServerPlayerEntityMixin {
    @Inject(method = "sendMessageToClient(Lnet/minecraft/text/Text;Z)V", at = @At("HEAD"), cancellable = true)
    private void douluo$silenceTriggerFeedback(Text message, boolean overlay, CallbackInfo ci) {
        if (overlay || message == null) {
            return;
        }
        try {
            // 指令反馈走 CommandOutput.sendMessage(Text) -> sendMessageToClient，不经 sendMessage(Text, boolean)
            if (DialogBridge.isSilentTriggerFeedback((ServerPlayerEntity) (Object) this, message)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }

    @Inject(method = "sendMessage(Lnet/minecraft/text/Text;Z)V", at = @At("HEAD"), cancellable = true)
    private void douluo$captureChatUi(Text message, boolean overlay, CallbackInfo ci) {
        if (overlay || message == null) {
            return;
        }
        try {
            // 屏蔽 /trigger dl_trigger 的原版指令回执（技能/按钮操作不再在聊天栏/日志刷出“已将 dl_trigger 设为 N”）
            if (DialogBridge.isSilentTriggerFeedback((ServerPlayerEntity) (Object) this, message)) {
                ci.cancel();
                return;
            }
            if (DialogBridge.capture((ServerPlayerEntity) (Object) this, message)) {
                ci.cancel();
            }
        } catch (Throwable ignored) {
        }
    }
}