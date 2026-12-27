package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import static com.douluo.ui.client.AstralHud.*;
import static java.lang.Math.*;

/** Red = permanent life. Gold = absorption. Teal = temporary skill pool or health above base. */
public final class VitalHud {
    private static float trail;
    private static int stamp=-1;
    private static PlayerEntity owner;
    private VitalHud() {}
    public static boolean enabled() {
        var c=MinecraftClient.getInstance();
        return SceneOptions.current.hud && c.player!=null && c.getCameraEntity()==c.player
                && ScoreUtil.get(c,"dl_awakened")==1;
    }
    private static float permanent(PlayerEntity p) {
        var a=p.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH);
        var boost=StatusEffects.HEALTH_BOOST.getAttributeModifiers().get(EntityAttributes.GENERIC_MAX_HEALTH);
        if(a==null || boost==null || a.getModifier(boost.getId())==null)return p.getMaxHealth();
        double base=a.getBaseValue(),scale=1,total=1;
        for(var m:a.getModifiers()){
            if(m.getId().equals(boost.getId()))continue;
            if(m.getOperation()==EntityAttributeModifier.Operation.ADDITION)base+=m.getValue();
            else if(m.getOperation()==EntityAttributeModifier.Operation.MULTIPLY_BASE)scale+=m.getValue();
            else total*=1+m.getValue();
        }
        return (float)Math.min(p.getMaxHealth(),Math.max(1,base*scale*total));
    }
    public static boolean film(){return AstralHud.film();}

    public static void draw(DrawContext d,PlayerEntity p,int vanillaX,int vanillaY){
        float base=permanent(p),life=min(base,p.getHealth());
        float shield=p.getAbsorptionAmount(),temp=max(0,p.getHealth()-base)+CombatInput.ward;
        if(p!=owner || stamp>p.age){owner=p;trail=life;stamp=p.age;}
        if(stamp<p.age){
            trail=max(life,trail-(p.age-stamp)*base*.018f);
            stamp=p.age;
        }
        var mc=MinecraftClient.getInstance();
        int w=d.getScaledWindowWidth(),h=d.getScaledWindowHeight();
        boolean combat=CombatHud.active();
        int span=combat?wing(w):lifeSpan(w);
        int x=combat?wingX(w,selecting()):!selecting() && wide(w)?4:w-span-4;
        int y=combat?bottomY(h):lifeY(w,h);
        if(combat && selecting() && p.hasVehicle()){
            int move=max(0,w/2+94-x);
            span-=move;
            x+=move;
        }
        int bar=p.hasStatusEffect(StatusEffects.POISON)?0xff729730:
                p.hasStatusEffect(StatusEffects.WITHER)?0xff835078:0xffc6374c;
        if(combat && CombatHud.vitals(d,life,base,trail,bar,shield,temp))return;
        if(mc.currentScreen!=null || mc.options.debugEnabled){
            row(d,vanillaX,vanillaY,81,"生命",life,base,trail,bar,CORAL);
            return;
        }
        int mana=ScoreUtil.get(mc,"dl_mana"),cap=ScoreUtil.get(mc,"dl_mana_max");
        int ridge=combat?38:wide(w)?48:40;
        int emblem=span>=124?min(40,ridge):span>=96?23:0;
        panel(d,x+emblem/3,y,span-emblem/3,ridge);
        if(emblem>0)crest(d,x,y+(ridge-emblem)/2,emblem);
        int pad=max(emblem,6);
        int dx=x+pad,dy=y+(ridge-33)/2,bw=span-pad-6;
        row(d,dx,dy,bw,"生命",life,base,trail,bar,0xffffb7a8);
        row(d,dx,dy+11,bw,"魂力",mana,cap,0,0xff24699b,0xff90eaff);
        int half=bw/2;
        if(combat && shield<=0 && temp<=0){
            String status=KeyCaps.label(DouluoUiClient.KEY_WUHUN)+" 收武魂";
            fit(d,status,dx,dy+23,bw,QUIET,true);
        }else{
            reserve(d,dx,dy+23,half-2,"护盾","盾",shield,OCHRE);
            reserve(d,dx+half,dy+23,half,"临时","暂",temp,AQUA);
        }
    }
    static String amount(float v){
        if(v>0 && v<1){
            int tenth=round(v*10f);
            if(tenth==0)return "<0.1";
            if(tenth<10)return "0."+tenth;
        }
        return String.valueOf((int)ceil(v));
    }
    static void reserve(DrawContext d,int x,int y,int w,String title,String shortTitle,float v,int ink){
        String value=amount(v),line=title+" "+value;
        if(w<43 || width(line)>w)line=shortTitle+" "+value;
        if(width(line)>w)line=shortTitle+value;
        if(width(line)>w)fittedNumber(d,line,x,y,w,v>0?ink:QUIET);
        else label(d,line,x,y,v>0?ink:QUIET);
    }
    private static void row(DrawContext d,int x,int y,int w,String title,float v,float max,float peak,int color,int light){
        int filled=max(v>0?1:0,min(w,round(w*v/max(1,max)))), tail=min(w,round(w*peak/max(1,max)));
        d.fill(x-1,y,x+w+1,y+10,0xff061522);
        d.fill(x,y,x+w,y+10,0xff263646);
        if(tail>filled)d.fill(x+filled,y,x+tail,y+10,0xffde9565);
        if(filled>0){
            d.fillGradient(x,y,x+filled,y+10,color,0xff000000|((color&0x00fefefe)>>>1));
            d.fill(x,y,x+filled,y+1,light);
            d.fill(x+filled-1,y+1,x+filled,y+9,light);
        }
        String value=amount(v)+"/"+(int)ceil(max);
        if(w<75)title=title.equals("生命")?"血":"魂";
        int room=w-6-width(title)-2;
        if(width(value)>room/.82f)fittedNumber(d,value,x+2,y+1,w-4,PAPER);
        else{
            label(d,title,x+2,y+1,PAPER);
            int ww=min(room,width(value));
            fit(d,value,x+w-ww-3,y+1,ww,PAPER,false);
        }
    }
}
