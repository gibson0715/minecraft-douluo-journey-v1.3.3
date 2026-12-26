package com.douluo.ui.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;
import java.util.*;
import static java.lang.Math.*;

/** A fixed internal page with uniform GUI scaling and inverse-scaled hit targets. */
abstract class JournalPanel extends Screen {
    static final int W=524,H=302, PAPER=0xFFF3D8,GOLD=0xF5C778,DIM=0x96B3BB,GREEN=0x6DDFD1;
    float scale=1,ox,oy;
    int mx,my;
    private record Hit(int x,int y,int w,int h,Runnable run){}
    final List<Hit> taps=new ArrayList<>();
    JournalPanel(String title){super(Text.literal(title));}
    void start(DrawContext c,int mouseX,int mouseY){
        scale=min((width-4f)/W,(height-4f)/H);
        ox=(width-W*scale)/2;oy=(height-H*scale)/2;
        mx=(int)floor((mouseX-ox)/scale);my=(int)floor((mouseY-oy)/scale);
        taps.clear();
        c.fill(0,0,width,height,0xb9081018);
        var m=c.getMatrices();m.push();m.translate(ox,oy,0);m.scale(scale,scale,1);
        c.fillGradient(0,0,W,H,0xff10222e,0xff071119);
        border(c,1,1,W-2,H-2,0xff745f43);
        border(c,4,4,W-8,H-8,0xff2e4448);
        for(int a:new int[]{5,W-6})for(int b:new int[]{5,H-6})gem(c,a,b,3,GOLD);
    }
    void finish(DrawContext c){c.getMatrices().pop();}
    void border(DrawContext c,int x,int y,int w,int h,int color){
        c.fill(x,y,x+w,y+1,color);c.fill(x,y+h-1,x+w,y+h,color);
        c.fill(x,y,x+1,y+h,color);c.fill(x+w-1,y,x+w,y+h,color);
    }
    void label(DrawContext c,String s,int x,int y,int col){
        c.drawTextWithShadow(textRenderer,s,x,y,0xff000000|col);
    }
    void txt(DrawContext c,String s,int x,int y,int col,float size,boolean middle){
        BossRibbon.text(c,s,x,y,col,size,middle);
    }
    void centered(DrawContext c,String s,int x,int y,int col){
        txt(c,s,x,y,col,1,true);
    }
    void fit(DrawContext c,String s,int x,int y,int w,int col){
        txt(c,s,x,y,col,min(1f,w/(float)max(1,textRenderer.getWidth(s))),false);
    }
    int paragraph(DrawContext c,String s,int x,int y,int width,int col,int lines){
        int n=0;
        for(var line:textRenderer.wrapLines(Text.literal(s),width)){
            if(n>=lines)break;
            c.drawText(textRenderer,line,x,y+14*n,0xff000000|col,true);n++;
        }
        return n;
    }
    void gem(DrawContext c,int x,int y,int r,int rgb){BossRibbon.gem(c,x,y,r,0xff000000|rgb);}
    void line(DrawContext c,int x,int y,int x2,int y2,int color){
        int n=max(abs(x-x2),abs(y-y2));
        for(int i=0;i<=n;i++){
            int px=x+(x2-x)*i/max(n,1),py=y+(y2-y)*i/max(n,1);
            c.fill(px,py,px+1,py+1,color);
        }
    }
    void disc(DrawContext c,int x,int y,int radius,int rgb){
        for(int i=-radius;i<=radius;i++){
            int k=(int)sqrt(radius*radius-i*i);
            c.fill(x-k,y+i,x+k+1,y+i+1,rgb);
        }
    }
    void round(DrawContext c,int x,int y,double r,int col){
        for(double a=0;a<PI*2;a+=.038){
            int px=(int)Math.round(x+r*cos(a)),py=(int)Math.round(y+r*sin(a));
            c.fill(px,py,px+1,py+1,col);
        }
    }
    boolean over(int x,int y,int w,int h){return mx>=x && my>=y && mx<x+w && my<y+h;}
    void click(int x,int y,int w,int h,Runnable fn){taps.add(new Hit(x,y,w,h,fn));}
    void button(DrawContext c,int x,int y,int w,int h,String s,boolean selected,Runnable fn){
        boolean hot=over(x,y,w,h);
        c.fill(x,y,x+w,y+h,selected?0xff254943:hot?0xff2b3d45:0xff102530);
        border(c,x,y,w,h,selected?0xffd8a966:hot?0xff8fccbd:0xff2e4a54);
        int color=selected?GOLD:hot?PAPER:0xb9d0d1;
        if(selected)gem(c,x+2,y+h/2,3,color);
        txt(c,s,x+w/2,y+(h-8)/2,color,min(1f,(w-6f)/max(textRenderer.getWidth(s),1)),true);
        click(x,y,w,h,fn);
    }
    void cliffs(DrawContext c,int x,int y,int w,int h,double t){
        c.fillGradient(x,y,x+w,y+h,0xff1b3d50,0xff77b0ac);
        int q=x+w*3/5,v=y+h/3;
        round(c,q,v,41,0x72f1c77c);round(c,q,v,36,0x65fad78c);
        disc(c,q,v,29,0xffd9b679);disc(c,q,v,27,0xffebd7ae);
        for(int layer=0;layer<3;layer++)for(int i=0;i<w;i+=2){
            int top=(int)(y+h*(.51+.13*layer)-15*sin(i*.061+layer)-11*abs(sin(1.3*layer+i*.114))-5*cos(i*.257));
            c.fill(x+i,top,x+i+2,y+h,new int[]{0xff4b7e82,0xff2a5662,0xff123344}[layer]);
        }
        // Cliff ledge and the guide's robe, shoulders, hair and long sword.
        int tx=x+w/2-13,ty=y+h*2/3;
        c.fill(tx-13,ty+32,tx+21,ty+38,0xff091824);c.fill(x,ty+37,tx+16,y+h,0xff081824);
        for(int i=0;i<37;i++){
            int k=4+i/3;c.fill(tx-k,ty+i,tx+k-i/9,ty+i+1,0xff071420);
            if(i>6)c.fill(tx-k+1,ty+i,tx-k+3,ty+i+1,0xff51818a);
        }
        disc(c,tx,ty-4,6,0xff07131e);disc(c,tx-2,ty-11,3,0xff07131e);
        line(c,tx-13,ty+31,tx+14,ty-12,0xffefce80);line(c,tx-12,ty+31,tx+15,ty-12,0xff071420);
        line(c,tx,ty+9,tx+12,ty+13,0xff091723);line(c,tx+12,ty+13,tx+19,ty+1,0xff081825);
        line(c,tx-2,ty+3,tx-20,ty,0xffcf8f53);line(c,tx-20,ty,tx-33,ty+6,0xffce844d);
        for(int i=0;i<23;i++){
            double u=(t*.031+i*.617)%1;
            int px=x+5+(int)((w-10)*((.438*i+t*.013)%1)),py=y+5+(int)((h-12)*(1-u));
            c.fill(px,py,px+1+(i%3==0?1:0),py+1,0xffdfc980);
        }
        c.fillGradient(x,y+h-46,x+w,y+h,0x00071b21,0xf3081520);
        border(c,x,y,w,h,0xff4e6c66);
    }
    @Override public boolean mouseClicked(double x,double y,int n){
        if(n!=0)return super.mouseClicked(x,y,n);
        double px=(x-ox)/scale,py=(y-oy)/scale;
        for(Hit h:taps)if(px>=h.x && px<h.x+h.w && py>=h.y && py<h.y+h.h){
            h.run.run();return true;
        }
        return true;
    }
}
