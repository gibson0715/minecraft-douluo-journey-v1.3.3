package com.douluo.ui.client;

import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import org.lwjgl.glfw.GLFW;

import java.util.Locale;
import static com.douluo.ui.client.DouluoUiClient.*;

/** The binding objects are stable. Their bound physical keys change live in Controls. */
public final class KeyCaps {
    private KeyCaps() {}
    private static KeyBinding[] actions;
    private static KeyBinding[] vanilla;
    static boolean guarded(){return vanilla!=null;}
    static void guard(KeyBinding... bindings){vanilla=bindings;}
    private static KeyBinding reserved(String code) {
        if(vanilla!=null)for(KeyBinding k:vanilla)
            if(k!=null && code.equals(k.getBoundKeyTranslationKey()))return k;
        return null;
    }
    static KeyBinding skill(int slot) {
        return switch(slot) {
            case 1 -> KEY_SKILL1; case 2 -> KEY_SKILL2; case 3 -> KEY_SKILL3;
            case 4 -> KEY_SKILL4; case 5 -> KEY_SKILL5; case 6 -> KEY_SKILL6;
            case 7 -> KEY_SKILL7; case 8 -> KEY_SKILL8; case 9 -> KEY_SKILL9;
            case 10 -> KEY_SKILL10; default -> null;
        };
    }

    static boolean bound(KeyBinding key) {
        return key != null && !key.isUnbound();
    }
    // Never consume a roll owned by Combat Roll. Within this mod prefer a deliberate
    // rebind over a default, then the first entry. Do not rewrite the user's options.
    private static KeyBinding winner(KeyBinding key) {
        if(!bound(key))return null;
        if(actions==null || actions[0]!=KEY_WUHUN || actions[1]!=CombatInput.block
                || actions[2]!=CombatInput.dodge || actions[3]!=KEY_PICKUP) {
            actions=new KeyBinding[]{KEY_WUHUN,CombatInput.block,CombatInput.dodge,KEY_PICKUP,
                    KEY_WHEEL,KEY_SOULBONE,KEY_SKILL1,KEY_SKILL2,KEY_SKILL3,KEY_SKILL4,KEY_SKILL5,
                    KEY_SKILL6,KEY_SKILL7,KEY_SKILL8,KEY_SKILL9,KEY_SKILL10,CombatInput.focus,
                    CombatInput.skip,KEY_PANEL,KEY_DIALOG,KEY_QUEST,KEY_LEAVE,CombatInput.lesson};
        }
        KeyBinding first=null;
        boolean member=false;
        String code=key.getBoundKeyTranslationKey();
        for(KeyBinding a:actions) {
            if(a==key)member=true;
            if(a==null || !code.equals(a.getBoundKeyTranslationKey()))continue;
            if(a==CombatInput.dodge && "keybinds.combatroll.roll".equals(a.getTranslationKey()))return a;
            if(first==null || (first.isDefault() && !a.isDefault()))first=a;
        }
        // A key that opens a vanilla screen cannot act as a reliable hold binding.
        // The number row is intentionally shared with the hotbar outside combat.
        if(member && vanilla!=null) {
            KeyBinding external=reserved(code);
            if(external!=null)return external;
        }
        return member?first:key;
    }
    static boolean active(KeyBinding key) {
        return key!=null && winner(key)==key;
    }
    static boolean conflict(KeyBinding key) {
        return bound(key) && !active(key);
    }
    static boolean keyboard(KeyBinding key,int code,int scan) {
        return active(key) && key.matchesKey(code,scan);
    }
    static boolean mouse(KeyBinding key,int button) {
        return active(key) && key.matchesMouse(button);
    }
    static boolean down(MinecraftClient mc,KeyBinding binding) {
        if(mc==null || mc.getWindow()==null || !mc.isWindowFocused() || !active(binding))return false;
        InputUtil.Key key=KeyBindingHelper.getBoundKeyOf(binding);
        int code=key.getCode();
        long window=mc.getWindow().getHandle();
        if(key.getCategory()==InputUtil.Type.MOUSE)
            return code>=0 && code<=GLFW.GLFW_MOUSE_BUTTON_LAST && GLFW.glfwGetMouseButton(window,code)==GLFW.GLFW_PRESS;
        if(key.getCategory()==InputUtil.Type.KEYSYM)
            return code>=GLFW.GLFW_KEY_SPACE && code<=GLFW.GLFW_KEY_LAST && InputUtil.isKeyPressed(window,code);
        return binding.isPressed(); // SCANCODE layouts with no GLFW symbol
    }
    /** Drain our own queued taps, even on screens or a conflict, so none leak into play. */
    static boolean tap(KeyBinding key) {
        if(key==null || "keybinds.combatroll.roll".equals(key.getTranslationKey()))return false;
        boolean queued=false;
        while(key.wasPressed())queued=true;
        return queued && active(key);
    }
    static String name(KeyBinding key) {
        if(!bound(key))return "未绑定";
        String code=key.getBoundKeyTranslationKey();
        if(code.startsWith("key.mouse.")) {
            return switch(code.substring(10)) {
                case "left" -> "左键"; case "right" -> "右键"; case "middle" -> "中键";
                default -> "鼠"+code.substring(10);
            };
        }
        if(code.startsWith("key.keyboard.keypad."))return "N"+code.substring(20).toUpperCase(Locale.ROOT);
        return switch(code) {
            case "key.keyboard.left.alt" -> "左Alt"; case "key.keyboard.right.alt" -> "右Alt";
            case "key.keyboard.left.shift" -> "左Shift"; case "key.keyboard.right.shift" -> "右Shift";
            case "key.keyboard.left.control" -> "左Ctrl"; case "key.keyboard.right.control" -> "右Ctrl";
            case "key.keyboard.left.win" -> "左Win"; case "key.keyboard.right.win" -> "右Win";
            case "key.keyboard.space" -> "空格"; case "key.keyboard.comma" -> "逗号";
            case "key.keyboard.enter" -> "回车"; case "key.keyboard.backspace" -> "退格";
            case "key.keyboard.caps.lock" -> "Caps"; case "key.keyboard.page.up" -> "PgUp";
            case "key.keyboard.page.down" -> "PgDn"; case "key.keyboard.tab" -> "Tab";
            default -> key.getBoundKeyLocalizedText().getString();
        };
    }
    static String label(KeyBinding key) {
        return conflict(key)?name(key)+"!":name(key);
    }
    static String mini(int slot) {
        KeyBinding key=skill(slot);
        if(!bound(key))return "—";
        if(conflict(key))return "!";
        String code=key.getBoundKeyTranslationKey();
        if(code.startsWith("key.mouse."))return "M"+(KeyBindingHelper.getBoundKeyOf(key).getCode()+1);
        return switch(name(key)) {
            case "左Alt" -> "LA"; case "右Alt" -> "RA"; case "左Ctrl" -> "LC"; case "右Ctrl" -> "RC";
            case "左Shift" -> "LS"; case "右Shift" -> "RS"; case "左Win" -> "LW"; case "右Win" -> "RW";
            case "空格" -> "SP"; case "逗号" -> ","; case "回车" -> "EN"; case "退格" -> "BS";
            case "PgUp" -> "PU"; case "PgDn" -> "PD"; case "Caps" -> "CL";
            default -> name(key);
        };
    }
    static String journal() {
        return active(CombatInput.lesson)?"按 "+name(CombatInput.lesson):"输入 /dlguide";
    }
    private static String conflictNotice;
    static void warn(MinecraftClient client) {
        if(client.player==null){conflictNotice=null;return;}
        if(client.currentScreen!=null || actions==null || !client.isWindowFocused())return;
        for(KeyBinding k:actions) {
            if(!conflict(k))continue;
            String message=k.getTranslationKey()+"="+k.getBoundKeyTranslationKey();
            if(!message.equals(conflictNotice)){
                client.player.sendMessage(net.minecraft.text.Text.literal("§6键位冲突 · "+name(k)+"  ")
                        .append(net.minecraft.text.Text.translatable(k.getTranslationKey()))
                        .append(" 与 ").append(net.minecraft.text.Text.translatable(winner(k).getTranslationKey()))
                        .append(" 重复，请在「控制」中改键"),false);
                conflictNotice=message;
            }
            return;
        }
        conflictNotice=null;
    }
    static String summary(int slot) {
        KeyBinding key=skill(slot);
        return conflict(key)?name(key)+" 已被占用":name(key);
    }
    public static String dismiss() {
        return active(KEY_WUHUN)?"按 "+name(KEY_WUHUN)+" 收回武魂":"请在控制设置中调整召唤武魂键";
    }
}
