package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Identifier;

abstract class JournalPanel extends FolioScreen {
    static final int W=524,H=302;
    private static final Identifier RIVER=new Identifier("douluoui","textures/gui/folio/river.png");
    JournalPanel(String title){super(title,W,H);}
    void cliffs(DrawContext d,int x,int y,int w,int h,double t){
        image(d,RIVER,x,y,w,h);
        for(int i=0;i<12;i++){
            double progress=(t*.042+i*.617)%1;
            int px=x+5+(int)((w-10)*((.438*i+t*.013)%1));
            int py=y+4+(int)((h-8)*(1-progress));
            d.fill(px,py,px+(i%3==0?2:1),py+1,0xD7F8D78B);
        }
        d.fillGradient(x,y+h-54,x+w,y+h,0x00071B21,0xF3081520);
        border(d,x,y,w,h,0xBFAE9A73);
    }
}
