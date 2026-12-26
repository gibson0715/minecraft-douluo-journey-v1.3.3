package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.Identifier;
import net.minecraft.util.Rarity;

import java.util.Locale;

/** Save-backed advancements own the one-time medal loot, not the animation packet. */
public final class SpiritHonors {
    public static final Identifier CHANNEL=new Identifier("douluoui","honors");
    public static final int ENCOUNTERS=35;
    public static final Item[] MEDALS=new Item[ENCOUNTERS+1];
    public static final String[] IDS=new String[55];
    // Preserve the first 35 bits for older saves and clients' journal display order.
    public static int medalBit(int number){return number<=15?number:number+19;}
    public static String encounter(int number){return IDS[medalBit(number)];}
    static {
        IDS[0]="root";IDS[16]="return";IDS[17]="manifest";IDS[18]="collection";
        for(var e:BossPattern.IDENTITIES.entrySet())IDS[e.getValue().number()]=e.getKey();
        for(var t:CombatBook.trials())IDS[medalBit(t.scene().number())]=t.key();
        for(int i=1;i<=16;i++)IDS[18+i]=String.format(Locale.ROOT,"spirit_%02d",i);
    }
    static void init(){
        for(int i=1;i<=ENCOUNTERS;i++){
            MEDALS[i]=Registry.register(Registries.ITEM,new Identifier("douluoui","memento_"+encounter(i)),
                    new Item(new Item.Settings().maxCount(16).rarity(Rarity.RARE)));
        }
    }
    private static net.minecraft.advancement.Advancement entry(ServerPlayerEntity p,int i){
        return p.getServer().getAdvancementLoader().get(new Identifier("douluoui","journal/"+IDS[i]));
    }
    static void earn(ServerPlayerEntity p,int i){
        if(i<0 || i>=IDS.length)return;
        var a=entry(p,i);
        if(a==null)return;
        if(i!=0)earn(p,0);
        var progress=p.getAdvancementTracker();
        if(!progress.getProgress(a).isDone() && progress.grantCriterion(a,"done"))sync(p);
    }
    private static final String PENDING="dl_keep_medal_";
    static void victory(ServerPlayerEntity p,String id){
        int index=BossPattern.identity(id).number();
        int bit=medalBit(index);
        var award=entry(p,bit);
        if(award!=null && p.getAdvancementTracker().getProgress(award).isDone())return;
        if(award==null || p.getInventory().getEmptySlot()<0){
            if(p.addCommandTag(PENDING+index))
                CombatEvents.message(p,"§6纪念品已暂存，腾出一格背包后补发");
            return;
        }
        deliver(p,index);
    }
    static void deliverPending(ServerPlayerEntity p){
        if(p.isSpectator() || ArenaAtlas.isArena(p.getServerWorld()) || p.getInventory().getEmptySlot()<0)return;
        // A saved tag outlives a disconnect. Deliver one trophy at a time and keep the normal loot untouched.
        for(String tag:p.getCommandTags()){
            if(!tag.startsWith(PENDING))continue;
            int index;
            try{index=Integer.parseInt(tag.substring(PENDING.length()));}
            catch(NumberFormatException ignored){continue;}
            if(index<1 || index>ENCOUNTERS || entry(p,medalBit(index))==null)continue;
            deliver(p,index);
            return;
        }
    }
    private static void deliver(ServerPlayerEntity p,int index){
        earn(p,medalBit(index));
        if(p.getAdvancementTracker().getProgress(entry(p,medalBit(index))).isDone())
            p.removeScoreboardTag(PENDING+index);
        long all=(1L<<14)-2;
        if((flags(p)&all)==all)earn(p,18);
    }
    static long flags(ServerPlayerEntity p){
        long value=0;
        for(int i=0;i<IDS.length;i++){
            var a=entry(p,i);
            if(a!=null && p.getAdvancementTracker().getProgress(a).isDone())value|=1L<<i;
        }
        return value;
    }
    static void sync(ServerPlayerEntity p){
        if(!ServerPlayNetworking.canSend(p,CHANNEL))return;
        var b=PacketByteBufs.create();b.writeLong(flags(p));
        ServerPlayNetworking.send(p,CHANNEL,b);
    }
    private SpiritHonors(){}
}
