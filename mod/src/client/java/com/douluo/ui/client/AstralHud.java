package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.util.Identifier;
import static java.lang.Math.*;

/** Layout is always in scaled GUI pixels. Keep a 246 px corridor for the hotbar and both hands. */
final class AstralHud {
    private AstralHud() {}
    static final int PAPER=0xfff1f7ef, AQUA=0xff95f2df, BLUE=0xff9edeff, OCHRE=0xfff4d29a,
            QUIET=0xffb3cdd4, CORAL=0xffffa398;
    private static final Identifier LINTEL=art("lintel"), CREST=art("crest"), FINIAL=art("finial");
    private static Identifier art(String s){return new Identifier("douluoui","textures/gui/astral/"+s+".png");}
    static boolean selecting(){return DouluoUiClient.isWheelOpen() || DouluoUiClient.isSoulBoneWheelOpen();}
    static boolean wide(int width){return width>=590;}
    static int span(int width){return min(166,(width-16)/2);}
    static int dock(int w,int h){return h-(wide(w)?53:114);}
    // Outside G mode the hotbar, hands and dungeon exit occupy the last 24 pixels.
    // On narrow windows a full-width first chat line can reach the right edge too.
    static int lifeSpan(int w){return wide(w)?span(w):min(138,w/2-99);}
    static int lifeY(int w,int h){return wide(w)?dock(w,h):h-(w>=416?65:97);}
    // The centre rail and side wings share an origin. Vanilla food/air/armour end above h-42.
    static int step(int w){return min(28,w/20);}
    static int railX(int w){return (w-step(w)*10)/2;}
    static int wing(int w){return min(162,railX(w)-8);}
    static int wingX(int w,boolean right){
        return right?railX(w)+step(w)*10+4:railX(w)-wing(w)-4;
    }
    static int bottomY(int h){return h-40;}
    static boolean film(){
        var c=MinecraftClient.getInstance();
        return c.currentScreen==null && !c.options.hudHidden && BossStage.showingIntro();
    }
    static int effectsBottom(MinecraftClient c) {
        int y=3;
        for(var effect:c.player.getStatusEffects())if(effect.shouldShowIcon())
            y=max(y,effect.getEffectType().isBeneficial()?31:58);
        return y+(c.isDemo()?15:0);
    }
    static int effectsWidth(MinecraftClient c){
        int a=0,b=0;
        for(var effect:c.player.getStatusEffects())if(effect.shouldShowIcon()){
            if(effect.getEffectType().isBeneficial())a++;else b++;
        }
        return 6+25*max(a,b);
    }
    static void texture(DrawContext d,Identifier id,int x,int y,int w,int h){
        RenderSystem.enableBlend();
        d.drawTexture(id,x,y,0,0,w,h,w,h);
        RenderSystem.disableBlend();
    }
    static void panel(DrawContext d,int x,int y,int w,int h){texture(d,LINTEL,x,y,w,h);}
    static void crest(DrawContext d,int x,int y,int size){texture(d,CREST,x,y,size,size);}
    static void ends(DrawContext d,int l,int r,int y){
        texture(d,FINIAL,l-18,y-10,23,20);
        var m=d.getMatrices();
        m.push();m.translate(r+18,y-10,0);m.scale(-1,1,1);
        texture(d,FINIAL,0,0,23,20);
        m.pop();
    }
    static int width(String s){return MinecraftClient.getInstance().textRenderer.getWidth(s);}
    static void label(DrawContext d,String s,int x,int y,int color){
        d.drawTextWithShadow(MinecraftClient.getInstance().textRenderer,s,x,y,color|0xff000000);
    }
    static void fit(DrawContext d,String s,int x,int y,int w,int color,boolean centered){
        var font=MinecraftClient.getInstance().textRenderer;
        int size=font.getWidth(s);
        if(w<4 || size==0)return;
        if(size*.82f>w){
            s=font.trimToWidth(s,max(0,(int)(w/.82f)-font.getWidth("…")))+"…";
            size=font.getWidth(s);
        }
        float scale=min(1,w/(float)max(1,size));
        var m=d.getMatrices();
        m.push();m.translate(x+(centered?(w-size*scale)*.5f:0),y+4*(1-scale),0);
        m.scale(scale,scale,1);
        d.drawTextWithShadow(font,s,0,0,0xff000000|color);
        m.pop();
    }
    /** Never trim a digit or a short binding to an ellipsis. */
    static void fittedNumber(DrawContext d,String value,int x,int y,int w,int color){
        int size=width(value);
        if(size<=0 || w<1)return;
        float scale=min(1f,w/(float)size);
        CombatInput.small(d,value,x+w/2,y+Math.round(4*(1-scale)),scale,color,true);
    }

    static String seconds(int ticks){int tenth=(max(0,ticks)+1)/2;return tenth/10+"."+tenth%10+"s";}
    static void scroll(DrawContext d,String line,int cx,int y,int maxWidth,int accent){
        int w=min(maxWidth,width(line)+28),x=cx-w/2;
        d.fillGradient(x+4,y,x+w-4,y+15,0xba092338,0xe30a1b28);
        d.fill(x+5,y+14,x+w-5,y+15,0x73000000|(accent&0xffffff));
        BossRibbon.gem(d,x+4,y+7,3,0xff000000|accent);
        BossRibbon.gem(d,x+w-4,y+7,3,0xff000000|accent);
        fit(d,line,x+10,y+3,w-20,accent,true);
    }
}
