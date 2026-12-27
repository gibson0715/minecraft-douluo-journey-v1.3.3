package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.ProfessionManager;
import com.douluo.ui.WorkshopData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import com.douluo.ui.CustomItems;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.registry.Registries;
import net.minecraft.util.Util;
import net.minecraft.util.Identifier;

import java.util.List;


public class WorkshopScreen extends FolioScreen {
    private final CultivatorScreen parent;
    private String profession;
    private int selected;
    private long nextCraft;
    private List<WorkshopData.Recipe> recipes;
    private final java.util.Map<String,ItemStack> icons=new java.util.HashMap<>();
    public WorkshopScreen(CultivatorScreen parent){this(parent,WorkshopData.FORGE);}
    public WorkshopScreen(CultivatorScreen parent,String job){
        super("唐门工坊",520,308);this.parent=parent;
        change(WorkshopData.FORGE.equals(job)?WorkshopData.FORGE:WorkshopData.ALCHEMY);
    }
    @Override public void close(){client.setScreen(parent);}
    private void change(String job){
        profession=job;
        recipes=WorkshopData.byProfession(job);
        selected=0;
        for(int i=0;i<recipes.size();i++)if(recipes.get(i).reqLevel()==1){selected=i;break;}
    }
    private int countIngredient(WorkshopData.Ingredient ing) {
        if (ing.isCmd() && ing.cmd() == com.douluo.ui.CustomItems.CMD_GOLD) {
            return score("gold");
        }
        if (client == null || client.player == null) return 0;
        int n = 0;
        var inv = client.player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (st == null || st.isEmpty()) continue;
            if (ing.isCmd()) {
                if (com.douluo.ui.CustomItems.cmdOf(st) == ing.cmd()) n += st.getCount();
            } else {
                Identifier id = new Identifier(ing.key());
                if (Registries.ITEM.getId(st.getItem()).equals(id)) n += st.getCount();
            }
        }
        return n;
    }

    private int level(String prof) {
        return Math.max(1, score(WorkshopData.FORGE.equals(prof) ? "forge_lv" : "alch_lv"));
    }

    private int exp(String prof) {
        return Math.max(0, score(WorkshopData.FORGE.equals(prof) ? "forge_exp" : "alch_exp"));
    }


    private ItemStack icon(String key){
        return icons.computeIfAbsent(key,s->s.startsWith("cmd:")?CustomItems.makeStack(Integer.parseInt(s.substring(4)),1):
                new ItemStack(Registries.ITEM.get(new Identifier(s))));
    }
    private void craft(WorkshopData.Recipe r){
        long t=Util.getMeasuringTimeMs();
        if(t<nextCraft || recipes.get(selected)!=r || level(profession)<r.reqLevel())return;
        for(var ing:r.inputs())if(countIngredient(ing)<ing.count())return;
        nextCraft=t+300;
        PacketByteBuf buf=new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(r.id());
        ClientPlayNetworking.send(DouluoUiMod.WORKSHOP_CHANNEL,buf);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);header(d,"唐 门 工 坊","");
        boolean forge=profession.equals(WorkshopData.FORGE);
        tab(d,184,17,114,"锻造    Lv."+level(WorkshopData.FORGE),forge,()->change(WorkshopData.FORGE));
        tab(d,312,17,114,"炼药    Lv."+level(WorkshopData.ALCHEMY),!forge,()->change(WorkshopData.ALCHEMY));
        int lv=level(profession),xp=exp(profession),need=ProfessionManager.expNeed(lv);
        for(int i=0;i<recipes.size();i++){
            int n=i,top=47+i*22;
            var recipe=recipes.get(i);
            boolean hot=over(16,top,194,21),active=i==selected,open=lv>=recipe.reqLevel();
            d.fill(16,top,210,top+21,hot?0xDB2B5C61:active?0xCD224848:INK);
            if(active)d.fill(16,top,18,top+21,GOLD);
            d.drawItem(icon("cmd:"+recipe.outputKey()),22,top+2);
            fit(d,recipe.name(),45,top+7,126,active?GOLD:open?PAPER:DIM);
            fit(d,"Lv."+recipe.reqLevel(),176,top+7,31,open?GREEN:RED);
            click(16,top,194,21,()->selected=n);
        }
        d.fill(218,47,219,266,LINE);
        var r=recipes.get(selected);
        orbit(d,HALO,261,78,66,rotation(),0xFFF6D5);
        var m=d.getMatrices();m.push();m.translate(245,62,0);m.scale(2,2,1);
        d.drawItem(icon("cmd:"+r.outputKey()),0,0);m.pop();
        fit(d,r.name(),302,58,196,GOLD,1.23f,false);
        fit(d,"需 "+r.reqLevel()+" 级    /    制作经验  +"+r.exp(),302,82,197,PAPER);
        section(d,"材料    /    持有与需求",230,115,271);
        boolean enough=true;
        int top=132;
        for(var ing:r.inputs()){
            int n=countIngredient(ing);boolean have=n>=ing.count();
            enough&=have;
            d.drawItem(icon(ing.key()),232,top);
            fit(d,WorkshopData.ingredientName(ing),256,top+4,132,PAPER);
            fit(d,n+" / "+ing.count(),398,top+4,96,have?GREEN:RED);
            top+=20;
        }
        boolean maxed=lv>=ProfessionManager.MAX_LEVEL;
        fit(d,maxed?"已达最高等级":"职业经验   "+xp+" / "+need,232,240,266,DIM);
        meter(d,232,256,267,maxed?1:xp,maxed?1:need,GOLD);
        button(d,16,274,112,22,"返回魂师录",false,this::close);
        fit(d,"金币   "+score("gold"),145,281,155,GOLD);
        String reason=lv<r.reqLevel()?"职业等级不足":!enough?"材料不足":now<nextCraft?"制作中…":"";
        button(d,313,273,191,23,reason.isEmpty()?(forge?"开始锻造":"开炉炼药"):reason,reason.isEmpty(),reason.isEmpty()?()->craft(r):null);
        finish(d);
    }
}
