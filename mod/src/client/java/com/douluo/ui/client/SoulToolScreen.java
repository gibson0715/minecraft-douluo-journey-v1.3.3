package com.douluo.ui.client;

import com.douluo.ui.DouluoUiMod;
import com.douluo.ui.SoulToolData;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import org.lwjgl.glfw.GLFW;
import net.minecraft.item.ItemStack;
import net.minecraft.network.PacketByteBuf;



public class SoulToolScreen extends FolioScreen {
    private static final int PAGE=45;
    private int page;
    private ItemStack hover;
    private boolean deposit;
    public SoulToolScreen(){super("魂导器",472,241);}
    private int pages(){return Math.max(1,(SoulToolClientData.capacity+PAGE-1)/PAGE);}
    public void refreshFromData(){clearHits();page=Math.min(page,pages()-1);}
    private void turn(int n){clearHits();page=Math.min(pages()-1,Math.max(0,page+n));}
    @Override public boolean mouseScrolled(double x,double y,double amount){turn(amount>0?-1:1);return true;}
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(key==GLFW.GLFW_KEY_LEFT || key==GLFW.GLFW_KEY_RIGHT){turn(key==GLFW.GLFW_KEY_LEFT?-1:1);return true;}
        return super.keyPressed(key,scan,mods);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        int tier=SoulToolClientData.tier;
        header(d,"魂 导 器",tier>0?SoulToolData.nameOfTier(tier):"存储空间");
        if(tier<=0){
            orbit(d,SEAL,236,100,102,rotation(),0xFFFFFF);
            centered(d,"尚未安装魂导器",236,161,GOLD);
            centered(d,"请在背包界面左键魂导器槽位安装。",236,184,DIM);
        }else{
            hover=ItemStack.EMPTY;
            page=Math.min(page,pages()-1);
            int used=SoulToolClientData.usedSlots();
            section(d,"储物   "+used+" / "+SoulToolClientData.capacity+" 格",18,50,197);
            section(d,"随身背包",256,50,197);
            d.fill(235,49,236,203,LINE);gem(d,235,120,3,GOLD);
            var slots=SoulToolClientData.slots;
            for(int i=0;i<PAGE;i++){
                int idx=page*PAGE+i;
                if(idx>=SoulToolClientData.capacity)break;
                slot(d,18+i%9*22,68+i/9*22,idx<slots.length?slots[idx]:ItemStack.EMPTY,idx,false);
            }
            if(client.player!=null)for(int i=0;i<36;i++){
                int idx=(9+i)%36;
                slot(d,256+i%9*22,68+i/9*22+(i>=27?22:0),client.player.getInventory().getStack(idx),idx,true);
            }
            fit(d,"快捷栏",256,140,195,DIM);
            pager(d,18,184,page,pages(),n->page=n);
            button(d,256,184,196,20,"全部取至背包",false,used==0?null:()->sendAction(2,0,false));
            fit(d,"左键转移整组    右键转移一半    滚轮翻页    在背包右键卸下魂导器",236,217,436,DIM,1,true);
            if(!hover.isEmpty())tooltip(d);
        }
        finish(d);
    }
    private void slot(DrawContext d,int x,int y,ItemStack stack,int idx,boolean fromBag){
        boolean hot=over(x,y,21,21);
        d.fill(x,y,x+21,y+21,hot?0xD8326669:INK);
        d.drawBorder(x,y,21,21,hot?GOLD:LINE);
        if(stack==null || stack.isEmpty())return;
        if(hot){hover=stack;deposit=fromBag;}
        d.drawItem(stack,x+2,y+2);
        d.drawItemInSlot(textRenderer,stack,x+2,y+2);
        both(x,y,21,21,b->{
            if(!fromBag && idx/PAGE!=page)return;
            sendAction(fromBag?0:1,idx,b==1);
        });
    }
    private void tooltip(DrawContext d){
        String name=hover.getName().getString();
        if(textRenderer.getWidth(name)>310)name=textRenderer.trimToWidth(name,297)+"…";
        int w=Math.min(265,Math.max(154,textRenderer.getWidth(name)+16));
        int x=mx+w+12<=pw-5?mx+12:Math.max(6,mx-w-10);
        int y=my>=56?my-50:my+15;
        var m=d.getMatrices();m.push();m.translate(0,0,350);
        d.fill(x,y,x+w,y+46,0xFF081929);
        d.drawBorder(x,y,w,46,GOLD);
        fit(d,name,x+7,y+6,w-14,GOLD);
        fit(d,"数量   "+hover.getCount(),x+7,y+19,w-14,PAPER);
        fit(d,(deposit?"存入":"取出")+"    左键整组 / 右键一半",x+7,y+32,w-14,GREEN);
        m.pop();
    }
    private void sendAction(int action, int index, boolean half) {
        if (client == null) return;
        PacketByteBuf buf = new PacketByteBuf(Unpooled.buffer());
        buf.writeInt(action);
        buf.writeInt(index);
        buf.writeBoolean(half);
        ClientPlayNetworking.send(DouluoUiMod.TOOL_ACTION_CHANNEL, buf);
    }


}
