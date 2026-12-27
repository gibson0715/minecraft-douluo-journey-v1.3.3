package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import net.minecraft.client.gui.DrawContext;
import org.lwjgl.glfw.GLFW;

public class AwakenScreen extends FolioScreen {
    public static final String[] DIR_NAMES = {"强攻系", "敏攻系", "控制系", "辅助系", "食物系"};
    public static final String[] DIR_TAGS = {
            "正面攻坚 · 爆发压制", "高速突进 · 灵活追击", "束缚削弱 · 掌控战场",
            "治疗增益 · 团队守护", "恢复魂力 · 团队补给"
    };
    public static final String[] DIR_DESC = {
            "以绝对力量正面碾碎对手，伤害与爆发最高。",
            "身法轻灵、来去如风，擅长突进与追击。",
            "缠绕、剧毒、迷踪，掌控战场节奏。",
            "治疗与增幅队友，团队中最可靠的后盾。",
            "以香肠等食物恢复状态，越战越持久。"
    };
    public static final int[][] DIR_POOLS = {
            {1, 2, 3, 5, 6, 10},
            {4, 9, 12, 16},
            {7, 8, 11},
            {13, 14},
            {15}
    };
    private static final int[] ACCENTS = {0xFFE06C75, 0xFF56B6C2, 0xFF7BD88F, 0xFFC678DD, 0xFFFFC857};


    private int path;
    private boolean sent;
    public AwakenScreen(){super("武魂觉醒",514,310);}
    @Override public void removed(){
        super.removed();
        if(!sent)DouluoUiClient.sendDialogClose();
    }
    static String school(int id){
        for(int i=0;i<DIR_POOLS.length;i++)for(int n:DIR_POOLS[i])if(n==id)return DIR_NAMES[i];
        return "";
    }
    private void choose(){
        if(sent || client.player==null || client.player.networkHandler==null || score("awakened")==1)return;
        sent=true;
        DouluoUiClient.sendTrigger(path+1);
        client.setScreen(new AwakenRollScreen(path+1));
    }
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(key>=GLFW.GLFW_KEY_1 && key<=GLFW.GLFW_KEY_5){clearHits();path=key-GLFW.GLFW_KEY_1;return true;}
        if(key==GLFW.GLFW_KEY_UP || key==GLFW.GLFW_KEY_DOWN){
            clearHits();path=Math.floorMod(path+(key==GLFW.GLFW_KEY_UP?-1:1),5);return true;
        }
        return super.keyPressed(key,scan,mods);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        header(d,"武 魂 觉 醒","圣魂村    /    选择你的修行方向");
        for(int i=0;i<5;i++){
            int y0=47+i*43,n=i;
            boolean hot=over(16,y0,146,39);
            if(i==path || hot)d.fillGradient(16,y0,162,y0+39,hot?0xAA2C6970:0xAB2A5155,0x95173944);
            d.fill(16,y0+38,162,y0+39,LINE);
            gem(d,28,y0+19,4,ACCENTS[i]);
            if(i!=path)gem(d,28,y0+19,2,0x0F2839);
            fit(d,""+(i+1)+"   "+DIR_NAMES[i],44,y0+6,110,i==path?GOLD:PAPER,1.18f,false);
            fit(d,DIR_TAGS[i],44,y0+23,114,DIM);
            click(16,y0,146,39,()->path=n);
        }
        int[] pool=DIR_POOLS[path];
        section(d,DIR_NAMES[path]+"   /   "+pool.length+" 门武魂",179,49,316);
        fit(d,DIR_DESC[path],179,70,315,PAPER);
        int rows=(pool.length+2)/3;
        int focus=-1;
        for(int i=0;i<pool.length;i++){
            int n=Math.min(3,pool.length-i/3*3),cx=337-(n-1)*53+i%3*106;
            int cy=162-(rows-1)*41+i/3*82;
            int size=rows==1?76:54;
            boolean hot=over(cx-50,cy-size/2-3,100,size+20);
            if(hot)focus=pool[i];
            if(hot || pool.length==1)orbit(d,HALO,cx,cy,size+29,rotation(),0xFFFFFF);
            portrait(d,pool[i],cx-size/2,cy-size/2,size);
            fit(d,CombatBook.weapon(pool[i]).name(),cx,cy+size/2+6,100,hot?GREEN:GOLD,1,true);
        }
        d.fill(15,259,499,260,LINE);
        boolean done=score("awakened")==1;
        fit(d,done?"已完成觉醒":focus>0?CombatBook.weapon(focus).name()+"   /   "+SkillEffectInfo.attribute(focus)+"属性":
                "数字键 1 至 5 预览，各系武魂随机觉醒。",18,268,298,GREEN);
        fit(d,done?"可在魂师录查看本命武魂。":"确认后无法更改武魂。按 Esc 可暂时离开。",18,285,298,DIM);
        button(d,326,268,171,28,done?"返回":"确认觉醒   /   "+DIR_NAMES[path],true,done?this::close:this::choose);
        finish(d);
    }
}
