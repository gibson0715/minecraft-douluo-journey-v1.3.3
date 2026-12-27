package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Util;
import static java.lang.Math.*;

public class AwakenRollScreen extends FolioScreen {
    private final int dir;
    private final int[] pool;
    private final long startMs=Util.getMeasuringTimeMs();
    private long stopStart;
    private int result;
    private double atStop,stopAngle;
    public AwakenRollScreen(int direction){
        super("武魂觉醒 · 命运转盘",500,284);
        dir=max(1,min(5,direction))-1;
        pool=AwakenScreen.DIR_POOLS[dir];
    }
    @Override public void removed(){super.removed();DouluoUiClient.sendDialogClose();}
    @Override public void tick(){
        if(result!=0 || score("awakened")!=1)return;
        int id=score("wuhun");
        for(int i=0;i<pool.length;i++)if(id==pool[i]){
            result=id;
            stopStart=max(startMs+750,Util.getMeasuringTimeMs());
            atStop=(stopStart-startMs)*.35;
            double target=360.0-360.0*i/pool.length;
            stopAngle=target+360*ceil((atStop+165-target)/360);
            break;
        }
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        header(d,"命 运 转 盘",AwakenScreen.DIR_NAMES[dir]+"    /    "+AwakenScreen.DIR_TAGS[dir]);
        boolean expired=result==0 && now-startMs>=9000;
        double progress=result==0?0:max(0,min(1,(now-stopStart)/1650.0));
        boolean ready=progress>=1;
        double angle=progress>0?stopAngle-(stopAngle-atStop)*pow(1-progress,3):min(9000,now-startMs)*.35;
        int cx=129,cy=159;
        orbit(d,SEAL,cx,cy,206,(float)angle,0xFFFFFF);
        orbit(d,HALO,cx,cy,230,-rotation(),0xFFFFFF);
        for(int i=0;i<pool.length;i++){
            int n=pool[i];
            double theta=toRadians(angle+360.0*i/pool.length-90);
            int px=cx+(int)round(87*cos(theta)),py=cy+(int)round(87*sin(theta));
            portrait(d,n,px-14,py-14,28);
            if(n==result && ready)d.drawBorder(px-17,py-17,34,34,GREEN);
        }
        gem(d,cx,50,5,GOLD);
        if(ready)portrait(d,result,cx-31,cy-31,62);
        d.fill(248,57,249,259,LINE);
        section(d,ready?"本命武魂":expired?"尚未确认":"觉醒仪式",267,63,212);
        String name=ready?CombatBook.weapon(result).name():expired?"等待回应":"凝聚魂力";
        fit(d,name,268,88,207,ready?GOLD:expired?RED:PAPER,1.65f,false);
        String body=ready?DouluoUiClient.WUHUN_DESC[result]:expired?
                "暂未收到觉醒结果。可继续等待，或关闭后查看魂师录。若仍未觉醒，请重新与觉醒师交谈。":"命运转盘正在转动。请稍候，武魂显现后即可查看觉醒结果。";
        paragraph(d,body,268,121,211,PAPER,5);
        if(ready)fit(d,CombatInput.label(DouluoUiClient.KEY_WUHUN,"G")+" 召唤武魂    "+
                CombatInput.label(DouluoUiClient.KEY_PANEL,"C")+" 打开魂师录",268,202,211,GREEN);
        else if(!expired)meter(d,268,204,210,(int)((now-startMs)%2000),2000,GREEN);
        button(d,268,224,211,27,ready?"开启魂师之旅":expired?"暂时离开":"等待觉醒…",ready,
                ready || expired?this::close:null);
        finish(d);
    }
}
