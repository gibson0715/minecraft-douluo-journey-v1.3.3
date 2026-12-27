package com.douluo.ui;

import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/** Interact with the held stack synchronously, before a vanilla projectile exists. */
final class HandItems {
    private HandItems() {}

    static boolean owns(ItemStack stack, int cmd) {
        if (!stack.isOf(Items.SNOWBALL) || cmd <= 0) return false;
        return (cmd >= 1001 && cmd <= 1016) || (cmd >= 2101 && cmd <= 2106)
                || (cmd >= 2201 && cmd <= 2203) || cmd == 2210 || cmd == 2211
                || (cmd >= 2213 && cmd <= 2222) || (cmd >= 3001 && cmd <= 3010)
                || CustomItems.isModHandled(cmd) || CustomItems.isKnown(cmd);
    }

    static void use(ServerPlayerEntity player, ItemStack held, int cmd) {
        if (player.isSpectator() || !player.isAlive() || held.isEmpty()
                || player.getMainHandStack() != held || !owns(held, cmd)
                || CustomItems.cmdOf(held) != cmd || player.getServer() == null) return;
        // The ring, bone, herb, manual and tool branches are resolved by the caller.
        if (cmd == 2214 && CombatEvents.score(player, "dl_awakened") != 1) {
            hint(player, "尚未觉醒武魂，无法炼化魂力药剂。");
            return;
        }
        if (cmd == 2221) {
            if (CombatEvents.score(player, "dl_awakened") != 1) {
                hint(player, "尚未觉醒武魂，无法接取悬赏。");
                return;
            }
            if (CombatEvents.score(player, "dl_bounty") == 1) {
                hint(player, "完成当前悬赏后再接取新的。");
                return;
            }
        }
        String path = switch (cmd) {
            case 2210 -> "awaken/start";
            case 2211 -> player.isSneaking() ? "panel/use" : "meditate/use";
            case 2213 -> "items/use_storage_ring";
            case 2214 -> "items/use_power_potion";
            case 2215 -> "items/use_heal_potion";
            case 2216 -> "items/use_antidote";
            case 2219 -> "items/use_tangmen_bolt";
            case 2221 -> "bounty/accept";
            default -> cmd >= 3001 && cmd <= 3010 ? "skills/cast_" + (cmd - 3000) : null;
        };
        if (path == null) {
            if (cmd >= 1001 && cmd <= 1016) hint(player, "武魂印记已停用，请使用武魂召唤键。");
            else hint(player, "材料与货币可在商店或工坊使用。");
            return;
        }
        var manager = player.getServer().getCommandFunctionManager();
        var function = manager.getFunction(new Identifier("douluo", "gameplay/" + path));
        if (function.isEmpty()) {
            hint(player, "斗罗数据包尚未就绪，已保留物品。");
            return;
        }
        var source = player.getCommandSource().withLevel(2).withSilent();
        boolean consumed = cmd == 2213 || cmd == 2214 || cmd == 2215 || cmd == 2216 || cmd == 2219 || cmd == 2221;
        // Refresh before checking the cap. The legacy potion function refunds a spent
        // potion at the cap. Skipping it here also prevents a creative-mode duplicate.
        if (cmd == 2214) {
            var refresh = manager.getFunction(new Identifier("douluo", "gameplay/train/refresh"));
            if (refresh.isEmpty() || manager.execute(refresh.get(), source) == 0) {
                hint(player, "修为信息尚未就绪，已保留药剂。");
                return;
            }
            if (CombatEvents.score(player, "dl_power") >= CombatEvents.score(player, "dl_cap")) {
                hint(player, "已达当前等级上限，突破后再使用魂力药剂。");
                return;
            }
        }
        if (manager.execute(function.get(), source) > 0 && consumed && !player.getAbilities().creativeMode) {
            held.decrement(1);
            player.getInventory().markDirty();
            player.currentScreenHandler.sendContentUpdates();
        }
    }

    private static void hint(ServerPlayerEntity player, String message) {
        player.sendMessage(Text.literal("§e" + message), true);
    }
}
