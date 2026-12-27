package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.ShopData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Util;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;
import org.lwjgl.glfw.GLFW;


import java.util.HashMap;
import java.util.List;
import java.util.Map;


public class ShopScreen extends FolioScreen {
    private static final String[] KEYS={ShopData.SHOP_MATS,ShopData.SHOP_TOOLS,ShopData.SHOP_LEGACY};
    private static final String[] TABS={"万宝商会","魂导器阁","旧城商队"};
    private static final int PAGE=9;
    private final Map<Integer,ItemStack> cache=new HashMap<>();
    private final DialogScreen.Snapshot origin;
    private String shop;
    private List<ShopData.Goods> goods;
    private int selected,qty=1;
    private long buyAfter;
    private boolean closing;
    public ShopScreen(String id){
        super("斗罗商城",536,312);
        origin=DouluoUiClient.consumeShopReturnSnapshot();
        change(ShopData.isValidShop(id)?id:KEYS[0]);
    }
    @Override public void close(){
        if(closing)return;
        closing=true;
        if(client.player!=null && client.player.currentScreenHandler instanceof net.minecraft.screen.MerchantScreenHandler)
            client.player.closeHandledScreen();
        if(origin!=null){
            client.setScreen(new DialogScreen(origin));
            DouluoUiClient.sendDialogReopen(origin.sessionId);
        }else{
            DouluoUiClient.sendDialogModalClose();client.setScreen(null);
        }
    }
    @Override public void removed(){
        super.removed();
        if(closing)return;
        closing=true;
        // Screen#removed runs before Minecraft installs its replacement. A newer story
        // session owns the protection if this shop was replaced by another modal.
        var player=client.player;
        client.send(()->{
            var next=client.currentScreen;
            if(player!=null && player==client.player && !(next instanceof DialogScreen || next instanceof ShopScreen ||
                    next instanceof AwakenScreen || next instanceof AwakenRollScreen))DouluoUiClient.sendDialogModalClose();
        });
    }
    private int pages(){return Math.max(1,(goods.size()+PAGE-1)/PAGE);}
    private void change(String key){
        if(key.equals(shop))return;
        shop=key;goods=ShopData.byShop(key);
        select(0);
    }
    private void select(int i){clearHits();selected=i;qty=1;}
    private ItemStack icon(ShopData.Goods g){return cache.computeIfAbsent(g.id(),i->ShopData.previewStack(g));}
    private void page(int i){if(i>=0 && i<pages())select(i*PAGE);}
    @Override public boolean mouseScrolled(double x,double y,double amount){
        page(selected/PAGE+(amount>0?-1:1));return true;
    }
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(key==GLFW.GLFW_KEY_LEFT || key==GLFW.GLFW_KEY_RIGHT){page(selected/PAGE+(key==GLFW.GLFW_KEY_LEFT?-1:1));return true;}
        return super.keyPressed(key,scan,mods);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);header(d,"斗 罗 商 城","");
        for(int i=0;i<3;i++){
            String key=KEYS[i];tab(d,146+101*i,17,96,TABS[i],shop.equals(key),()->change(key));
        }
        d.fill(253,49,254,294,LINE);
        int page=selected/PAGE;
        for(int i=0;i<PAGE && page*PAGE+i<goods.size();i++){
            int idx=page*PAGE+i,top=49+i*24;
            var g=goods.get(idx);
            boolean active=selected==idx,hot=over(16,top,228,23);
            d.fill(16,top,244,top+23,hot?0xDA2B565D:active?0xF123484B:INK);
            if(active)d.fill(16,top,18,top+23,GOLD);
            d.drawItem(icon(g),23,top+3);
            fit(d,g.name(),46,top+7,144,active?GOLD:PAPER);
            fit(d,""+g.price(),197,top+7,42,GOLD);
            click(16,top,228,23,()->select(idx));
        }
        pager(d,16,275,page,pages(),this::page);
        fit(d,"余额  "+score("gold"),144,281,100,GOLD);
        if(!goods.isEmpty())details(d,goods.get(selected));
        finish(d);
    }
    private void details(DrawContext d,ShopData.Goods g){
        orbit(d,HALO,303,83,76,rotation(),0xFFFFFF);
        var m=d.getMatrices();m.push();m.translate(285,65,0);m.scale(2.25f,2.25f,1);d.drawItem(icon(g),0,0);m.pop();
        fit(d,g.name(),349,59,166,GOLD,1.24f,false);
        fit(d,g.price()+" 金魂币 / 份",349,81,166,PAPER);
        fit(d,"每份 "+g.count()+" 件",349,99,166,DIM);
        paragraph(d,g.desc(),269,126,248,DIM,3);
        int[] steps={-10,-1,1,10};
        for(int i=0;i<4;i++){
            int step=steps[i];
            button(d,269+45*i+(i>=2?76:0),175,40,21,(step>0?"+":"")+step,false,()->adjust(step));
        }
        fit(d,qty+" 份",393,181,70,GREEN,1.08f,true);
        button(d,269,201,79,19,"+64",false,()->adjust(64));
        button(d,354,201,79,19,"最大可购",false,()->qty=Math.max(1,Math.min(ShopData.MAX_QTY,score("gold")/Math.max(1,g.price()))));
        button(d,439,201,79,19,"重置",false,()->qty=1);
        long total=(long)g.price()*qty;
        boolean enough=total<=score("gold");
        fit(d,"共 "+(long)qty*g.count()+" 件      合计  "+total+" 金魂币",269,230,249,enough?GOLD:RED);
        fit(d,"背包放不下的物品会掉落在脚下。",269,248,249,DIM);
        boolean enabled=enough && now>=buyAfter;
        button(d,269,270,249,25,!enough?"金魂币不足":now<buyAfter?"已提交":"确认购买",enabled,enabled?()->{
            long time=Util.getMeasuringTimeMs();
            if(time>=buyAfter && goods.get(selected)==g && (long)qty*g.price()<=score("gold")){
                buyAfter=time+300;sendBuy(g.id(),qty);
            }
        }:null);
    }
    private void adjust(int n){qty=Math.max(1,Math.min(ShopData.MAX_QTY,qty+n));}
    private void sendBuy(int goodsId, int count) {
        if (client == null) return;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(goodsId);
        buf.writeInt(count);
        ClientPlayNetworking.send(DouluoUiMod.SHOP_BUY_CHANNEL, buf);
    }
}
