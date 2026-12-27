package com.douluo.ui;

import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.network.packet.s2c.play.UpdateSelectedSlotS2CPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Combat weapons belong to the first- and third-person hand rigs. BasicAttacks
 * reads combat state. No weapon token, escrow copy, inventory move or spare slot
 * is needed, including while a container is open, on death and on disconnect.
 */
public final class WuhunManager {
    private record Slot(int actor,int index){}
    private static final Map<UUID,Slot> LOCKED_SLOT=new HashMap<>();
    private static final String KEY_WID="dl_wuhun_weapon";
    private static final String KEY_SAVED_ORIG="dl_saved_orig";
    private WuhunManager(){}

    public static boolean isWuhunWeapon(ItemStack stack){
        return stack!=null && stack.isOf(Items.SNOWBALL) && stack.hasNbt() && stack.getNbt().contains(KEY_WID);
    }

    /** Import the actual contents of an old weapon where the token currently
     * resides. A second scan cannot restore a second copy. Never read from an
     * external container or replace an unrelated slot. */
    private static ItemStack unwrap(ItemStack stack){
        if(!isWuhunWeapon(stack))return stack;
        NbtCompound data=stack.getNbt();
        int wid=data.getInt(KEY_WID);
        if(wid!=1 && wid!=5 || stack.getCount()!=1)return stack;
        if(!data.contains(KEY_SAVED_ORIG))return ItemStack.EMPTY;
        ItemStack original=ItemStack.fromNbt(data.getCompound(KEY_SAVED_ORIG));
        // Preserve malformed saves for manual recovery. A nested token must
        // not be opened recursively whenever the periodic sweep runs.
        if(original.isEmpty() || isWuhunWeapon(original))return stack;
        return original;
    }
    private static void oldLease(ServerPlayerEntity p,StatusEffect type,int strength){
        var e=p.getStatusEffect(type);
        if(e!=null && !e.isAmbient() && !e.shouldShowParticles() && e.getAmplifier()==strength
                && e.getDuration()>=16_000_000 && e.getDuration()<=20_000_000)p.removeStatusEffect(type);
    }
    private static void migrate(ServerPlayerEntity p){
        // Only the former million-second, hidden command effects. Never clear
        // ordinary potions, infinite buffs, beacon effects or stronger levels.
        if(p.hasStatusEffect(StatusEffects.ABSORPTION))oldLease(p,StatusEffects.ABSORPTION,0);
        int path=CombatEvents.score(p,"dl_direction");
        if(path==1)oldLease(p,StatusEffects.STRENGTH,0);
        if(path==1 || path==3)oldLease(p,StatusEffects.RESISTANCE,0);
        if(path==2)oldLease(p,StatusEffects.JUMP_BOOST,1);
        if(path==2 || path==3 || path==5)oldLease(p,StatusEffects.SPEED,path==2?1:0);
        if(path==4 || path==5)oldLease(p,StatusEffects.REGENERATION,0);
        var inventory=p.getInventory();
        boolean changed=false;
        for(int i=0;i<inventory.size();i++){
            var old=inventory.getStack(i);
            var item=unwrap(old);
            if(item==old)continue;
            inventory.setStack(i,item);
            changed=true;
        }
        var screen=p.currentScreenHandler;
        var cursor=screen.getCursorStack();
        var item=unwrap(cursor);
        if(item!=cursor){
            screen.setCursorStack(item);
            changed=true;
        }
        if(changed){
            inventory.markDirty();
            screen.sendContentUpdates();
        }
    }
    public static void tick(MinecraftServer server){
        for(var p:server.getPlayerManager().getPlayerList()){
            var id=p.getUuid();
            if(p.isAlive() && !p.isSpectator() && CombatEvents.combat(p) && CombatEvents.score(p,"dl_awakened")==1){
                var locked=LOCKED_SLOT.get(id);
                var inv=p.getInventory();
                if(locked==null || locked.actor!=p.getId()){
                    if(inv.selectedSlot>=0 && inv.selectedSlot<9)LOCKED_SLOT.put(id,new Slot(p.getId(),inv.selectedSlot));
                }else if(inv.selectedSlot!=locked.index){
                    inv.selectedSlot=locked.index;
                    p.networkHandler.sendPacket(new UpdateSelectedSlotS2CPacket(locked.index));
                }
            }else LOCKED_SLOT.remove(id);
            if(p.age<2 || (server.getTicks()+p.getId())%20==0)migrate(p);
        }
    }
    public static void restore(ServerPlayerEntity p){
        LOCKED_SLOT.remove(p.getUuid());
        migrate(p);
    }
}
