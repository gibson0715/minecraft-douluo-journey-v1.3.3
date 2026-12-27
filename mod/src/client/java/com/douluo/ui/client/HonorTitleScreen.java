package com.douluo.ui.client;

import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;

public class HonorTitleScreen extends FolioScreen {
    private final CultivatorScreen parent;
    private TextFieldWidget field;
    private String error="";
    public HonorTitleScreen(CultivatorScreen parent){
        super("荣耀封号",396,226);this.parent=parent;
    }
    @Override protected void init(){
        super.init();
        String value=field==null?HonorTitleClient.getSelfPrefix(client):field.getText();
        field=new TextFieldWidget(textRenderer,160,91,208,14,Text.literal("封号前缀"));
        field.setMaxLength(16);
        field.setText(value==null?"":value);
        field.setDrawsBackground(false);
        field.setChangedListener(s->error="");
        addSelectableChild(field);
        setInitialFocus(field);
    }
    @Override public void tick(){field.tick();}
    @Override public void close(){client.setScreen(parent);}
    private void submit(){
        String prefix=HonorTitleUtil.sanitizePrefix(field.getText());
        if(!HonorTitleClient.isEligible(client))error="需达到 90 级并吸收第九魂环";
        else if(prefix==null)error="仅支持 1 至 4 个汉字、字母或数字";
        else if(prefix.isEmpty())error="请先输入封号前缀";
        else {HonorTitleClient.requestSet(client,prefix);close();}
    }
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(key==GLFW.GLFW_KEY_ENTER || key==GLFW.GLFW_KEY_KP_ENTER){submit();return true;}
        if(key==GLFW.GLFW_KEY_ESCAPE){close();return true;}
        return super.keyPressed(key,scan,mods);
    }
    @Override public boolean mouseClicked(double x,double y,int b){
        if(field.mouseClicked(lx(x),ly(y),b)){setFocused(field);return true;}
        return super.mouseClicked(x,y,b);
    }
    @Override public boolean mouseDragged(double x,double y,int b,double dx,double dy){
        return field.mouseDragged(lx(x),ly(y),b,dx/scale,dy/scale);
    }
    @Override public boolean mouseReleased(double x,double y,int b){return field.mouseReleased(lx(x),ly(y),b);}
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);header(d,"荣 耀 封 号","九环圆满   /   题名");
        orbit(d,SEAL,78,110,126,rotation(),0xffffff);
        String prefix=HonorTitleUtil.sanitizePrefix(field.getText());
        fit(d,prefix==null || prefix.isEmpty()?"尚未题名":HonorTitleUtil.displayTitle(prefix),78,181,127,GOLD,1.28f,true);
        section(d,"封号前缀",153,57,223);
        d.fill(153,84,376,107,INK);d.fill(153,106,376,107,GREEN);
        field.render(d,mx,my,delta);
        fit(d,error.isEmpty()?"输入 1 至 4 字，自动附加「斗罗」。":error,154,119,222,error.isEmpty()?DIM:RED);
        button(d,153,146,223,24,"确认册封",true,this::submit);
        String old=HonorTitleClient.getSelfPrefix(client);
        button(d,153,179,107,22,"清除封号",false,old==null || old.isEmpty()?null:()->{
            HonorTitleClient.requestSet(client,"");close();
        });
        button(d,269,179,107,22,"返回魂师录",false,this::close);
        finish(d);
    }
}
