package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;

public class LeaveDungeonScreen extends FolioScreen {
    public LeaveDungeonScreen(){super("离开副本",350,160);}
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        header(d,"离 开 副 本",DouluoUiClient.dungeonDisplayName(client));
        orbit(d,SEAL,50,78,68,rotation(),0xFFFFFF);
        fit(d,"结束本次挑战，返回主世界？",94,53,237,PAPER,1.22f,false);
        paragraph(d,DouluoUiClient.dungeonExitHint(client),94,77,233,DIM,2);
        button(d,17,118,151,25,"确认离开",false,()->{
            DouluoUiClient.sendTrigger(900);close();
        });
        button(d,182,118,151,25,"继续挑战",true,this::close);
        finish(d);
    }
}
