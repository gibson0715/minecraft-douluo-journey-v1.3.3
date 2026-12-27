package com.douluo.ui.client.mixin;

import com.douluo.ui.client.NoticeHud;
import com.douluo.ui.client.SceneOptions;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.toast.RecipeToast;
import net.minecraft.client.toast.Toast;
import net.minecraft.client.toast.ToastManager;
import net.minecraft.text.Text;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.lang.reflect.Field;
import java.lang.reflect.Method;

/**
 * 2C：拦截 FTB Quests 完成提示、原版进度提示与配方提示，改走 NoticeHud 轻提示队列，
 * 不再在屏幕右上角抢占视线/播放提示音。可用 /dlscene notice 关闭/开启。
 */
@Mixin(ToastManager.class)
public class ToastManagerMixin {
    private static boolean douluo$failed;

    @Inject(method = "add", at = @At("HEAD"), cancellable = true)
    private void douluo$quietToast(Toast toast, CallbackInfoReturnable<Boolean> cir) {
        if (douluo$failed || toast == null || !SceneOptions.current.notice) return;
        try {
            String cls = toast.getClass().getName();
            String title = null, sub = null;
            int color = 0xFFE8C77A;
            if (cls.startsWith("dev.ftb.mods.ftbquests.")) {
                title = douluo$invokeText(toast, "getTitle");
                sub = douluo$invokeText(toast, "getSubtitle");
                if (title == null || title.isBlank()) title = "任务完成";
                color = 0xFFFFD166;
            } else if (toast instanceof net.minecraft.client.toast.AdvancementToast) {
                try {
                    Field f = toast.getClass().getDeclaredField("advancementDisplay");
                    f.setAccessible(true);
                    Object display = f.get(toast);
                    if (display != null) {
                        Method getTitle = display.getClass().getMethod("getTitle");
                        Object t = getTitle.invoke(display);
                        if (t instanceof Text text) title = text.getString();
                    }
                } catch (Throwable ignored) { return; }
                if (title == null || title.isBlank()) title = "进度达成";
                color = 0xFF8FE3FF;
            } else if (toast instanceof RecipeToast) {
                title = "新配方已解锁";
                color = 0xFFA8E6A3;
            } else {
                return;
            }
            sub = sub == null ? "" : sub.trim();
            String line = sub.isEmpty() || sub.equals(title) ? title : title + " · " + sub;
            NoticeHud.notice(line, color);
            cir.setReturnValue(false);
        } catch (Throwable t) {
            douluo$failed = true;
        }
    }

    private static String douluo$invokeText(Toast toast, String name) {
        try {
            Method m = toast.getClass().getMethod(name);
            Object o = m.invoke(toast);
            if (o instanceof Text t) return t.getString();
        } catch (Throwable ignored) {}
        return null;
    }
}