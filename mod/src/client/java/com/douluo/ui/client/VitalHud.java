package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.attribute.EntityAttributeModifier;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.math.MathHelper;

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
    public static void draw(DrawContext dc,PlayerEntity p,int x,int y) {
        float base=permanent(p), life=Math.min(base,p.getHealth()), gold=p.getAbsorptionAmount();
        float bonus=Math.max(0,p.getHealth()-base)+CombatInput.ward;
        if(p!=owner || stamp>p.age){ owner=p;trail=life;stamp=p.age; }
        if(stamp<p.age) {
            trail=Math.max(life,trail-(p.age-stamp)*base*.018f);
            stamp=p.age;
        }
        int bar= p.hasStatusEffect(StatusEffects.POISON)?0xFF7CA542:
                p.hasStatusEffect(StatusEffects.WITHER)?0xFF885078:0xFFCB3445;
        row(dc,x,y,81,9,"生命",life,base,trail,bar,0xFFFFB3A4,true);
        row(dc,x,y-9,81,8,"护盾",gold,Math.max(gold,base*.25f),0,0xFFB88227,0xFFFFDD8A,false);
        row(dc,x,y-18,81,8,"临时",bonus,Math.max(1,base*.25f+p.getMaxHealth()-base),0,0xFF17877F,0xFF9FFFF1,false);
    }
    static void mana(DrawContext dc,int w,int h,int value,int max) {
        var c=MinecraftClient.getInstance();
        int y=h-49-CombatHud.lift(); // V1.4.1 双模式：战斗态血条整体上移时，魂力条同步上移
        if(c.player!=null && (c.player.getAir()<c.player.getMaxAir() || c.player.hasVehicle())) y-=20;
        row(dc,w/2+10,y,81,9,"魂力",value,max,0,0xFF2D66B4,0xFFA1E6FF,true);
    }
    static void row(DrawContext d,int x,int y,int w,int h,String label,float value,float max,float peak,int color,int upper,boolean both){
        int fill=Math.round(MathHelper.clamp(value/Math.max(1,max),0,1)*(w-2));
        int tail=Math.round(MathHelper.clamp(peak/Math.max(1,max),0,1)*(w-2));
        d.fill(x,y,x+w,y+h,0xE30C131F);
        d.fill(x+1,y+1,x+w-1,y+h-1,0xE9293240);
        if(tail>fill)d.fill(x+1+fill,y+1,x+1+tail,y+h-1,0xFFDB9567);
        if(fill>0){
            d.fill(x+1,y+1,x+1+fill,y+h-1,color);
            d.fill(x+1,y+1,x+1+fill,y+2,upper);
            d.fill(x+fill,y+1,x+1+fill,y+h-1,upper);
        }
        d.fill(x,y+1,x+1,y+h-1,upper);
        var font=MinecraftClient.getInstance().textRenderer;
        var m=d.getMatrices();
        m.push();
        m.translate(x+3,y+(h-6)*.5f,0);
        m.scale(.69f,.69f,1);
        String n=String.valueOf((int)Math.ceil(value))+(both?" / "+(int)Math.ceil(max):"");
        d.drawTextWithShadow(font,label,0,0,0xfff8f7ef);
        d.drawTextWithShadow(font,n,(int)((w-6)/.69f)-font.getWidth(n),0,0xffffffff);
        m.pop();
    }
}
