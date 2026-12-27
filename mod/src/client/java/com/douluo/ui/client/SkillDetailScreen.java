package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.text.OrderedText;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;
import java.util.ArrayList;
import java.util.List;
import static java.lang.Math.*;

public class SkillDetailScreen extends FolioScreen {
    private final CultivatorScreen parent;
    private final int id;
    private int slot,offset;
    private record Line(OrderedText text,int color){}
    private final List<Line> lines=new ArrayList<>();
    private static final int ROWS=12;
    public SkillDetailScreen(int wuhun,int slot,CultivatorScreen parent){
        super("魂技详情",490,292);
        this.parent=parent;id=wuhun;this.slot=slot;
    }
    @Override protected void init(){super.init();load();}
    @Override public void close(){client.setScreen(parent);}
    private void add(String text,int color){
        for(var row:textRenderer.wrapLines(Text.literal(text),318))lines.add(new Line(row,color));
    }
    private void load(){
        lines.clear();offset=0;
        add("魂技典故",GOLD);
        add(SkillLore.lore(id,slot),DIM);
        add("招式解析",GOLD);
        for(String line:SkillEffectInfo.lines(id,slot))add(line,PAPER);
        boolean terrain=CombatBook.skill(id,slot).damage().hits()>0 && !CombatBook.weapon(id).support();
        add(terrain?"地形效果受世界规则限制。可破碎的地表会在短时间后复原。":"此招不会破坏地形。",GREEN);
    }
    private void turn(int i){slot=floorMod(slot-1+i,10)+1;load();}
    private void scroll(int i){offset=max(0,min(offset+i,lines.size()-ROWS));}
    @Override public boolean mouseScrolled(double x,double y,double v){scroll(v>0?-1:1);return true;}
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(DouluoUiClient.isPanelKey(key,scan)){close();return true;}
        if(key==GLFW.GLFW_KEY_LEFT || key==GLFW.GLFW_KEY_RIGHT){turn(key==GLFW.GLFW_KEY_LEFT?-1:1);return true;}
        if(key==GLFW.GLFW_KEY_UP || key==GLFW.GLFW_KEY_DOWN){scroll(key==GLFW.GLFW_KEY_UP?-1:1);return true;}
        if(select(DouluoUiClient.skillSlotForKey(key,scan)))return true;
        return super.keyPressed(key,scan,mods);
    }
    private boolean select(int n){if(n<=0)return false;slot=n;load();return true;}
    @Override public boolean mouseClicked(double x,double y,int button){
        if(button>=2){
            if(KeyCaps.mouse(DouluoUiClient.KEY_PANEL,button)){close();return true;}
            if(select(DouluoUiClient.skillSlotForMouse(button)))return true;
        }
        return super.mouseClicked(x,y,button);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        var s=CombatBook.skill(id,slot);
        header(d,s.name(),CombatBook.weapon(id).name()+"  /  第 "+slot+" 魂技   ["+KeyCaps.summary(slot)+"]");
        portrait(d,id,33,54,82);
        fit(d,SkillEffectInfo.attribute(id)+"属性",74,149,108,GOLD,1.13f,true);
        fit(d,"魂力   "+s.mp(),74,171,108,PAPER,1,true);
        fit(d,"冷却   "+SpiritJournal.seconds(s.cdTicks())+" 秒",74,189,108,PAPER,1,true);
        boolean learned=DouluoUiClient.skillUnlocked(client,slot,score("rings"));
        fit(d,learned?"已解锁":slot==10?"需九环及神赐环":"需第 "+DouluoUiClient.requiredRings(slot)+" 魂环",74,213,117,learned?GREEN:RED,1,true);
        d.fill(137,46,476,233,INK);
        for(int i=0;i<ROWS && i+offset<lines.size();i++){
            Line row=lines.get(i+offset);
            d.drawText(textRenderer,row.text,146,52+i*15,row.color,false);
        }
        if(lines.size()>ROWS){
            int h=175*ROWS/lines.size(),y0=52+offset*(175-h)/(lines.size()-ROWS);
            d.fill(471,52,473,227,LINE);d.fill(471,y0,473,y0+h,GREEN);
            button(d,377,246,46,22,"上移",false,offset==0?null:()->scroll(-4));
            button(d,428,246,46,22,"下移",false,offset+ROWS>=lines.size()?null:()->scroll(4));
        }
        button(d,18,246,112,22,"返回魂师录",false,this::close);
        button(d,146,246,92,22,"<  上一技",false,()->turn(-1));
        button(d,245,246,92,22,"下一技  >",false,()->turn(1));
        finish(d);
    }
}
