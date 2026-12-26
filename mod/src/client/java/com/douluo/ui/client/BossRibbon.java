package com.douluo.ui.client;

import com.douluo.ui.GuardRules;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import static com.douluo.ui.BossBattle.*;
import static com.douluo.ui.client.BossStage.*;
import static java.lang.Math.*;

final class BossRibbon {
    static void text(DrawContext c,String s,int x,int y,int rgb,float scale,boolean center){
        var tr=MinecraftClient.getInstance().textRenderer;
        var m=c.getMatrices();
        m.push();m.translate(x,y,0);m.scale(scale,scale,1);
        c.drawTextWithShadow(tr,s,center?-tr.getWidth(s)/2:0,0,0xff000000|rgb);
        m.pop();
    }
    static void gem(DrawContext c,int x,int y,int r,int color){
        for(int i=0;i<r;i++)c.fill(x-r+i+1,y-i,x+r-i,y+i+1,color);
    }
    static void sign(DrawContext c,int x,int y,int kind,int t){
        int col=0xFF000000|GuardRules.COLOR[kind];
        switch(kind){
            case GuardRules.RED -> {
                for(int i=0;i<9;i++)c.fill(x-i/2,y-4+i,x+1+i/2,y-3+i,col);
                c.fill(x,y-1,x+1,y+2,0xff591425);
            }
            case GuardRules.BLUE -> {gem(c,x,y,6,col);gem(c,x,y,3,0xff24344c);gem(c,x,y,1,0xffecfaff);}
            case GuardRules.YELLOW -> {
                for(int d:new int[]{-1,1}){
                    c.fill(x+4*d-1,y-3,x+4*d+1,y+4,col);
                    c.fill(x+3*d-1,y-5,x+3*d+1,y-3,col);
                    c.fill(x+3*d-1,y+4,x+3*d+1,y+6,col);
                }
                c.fill(x-1,y-3,x+1,y+4,col);
            }
            default -> {for(int i=-3;i<=3;i++)c.fill(x+i,y-i-1,x+i+1,y-i+2,col);}
        }
    }
    static String advice(int kind){
        return switch(kind){
            case GuardRules.RED -> "闪避或离开";
            case GuardRules.BLUE -> "可闪可挡 · 弹刀回魂";
            case GuardRules.YELLOW -> "可挡可闪";
            default -> "可防御";
        };
    }
    static void draw(DrawContext c,State s,float delta){
        int w=c.getScaledWindowWidth(),h=c.getScaledWindowHeight(),x=w/2;
        int tone=s.id.tint(),bright=0xFF000000|tone;
        double t=s.t(delta),u=s.pct(delta);
        if(showingIntro()){
            if(u>=.996)return;
            double a=ease(0,.10,u)*(1-ease(.84,.997,u));
            int bar=(int)(min(29,h*.09)*a);
            c.fill(0,0,w,bar,0xff070b11);c.fill(0,h-bar,w,h,0xff070b11);
            if(s.action!=DEATH && bar>11){
                String hint="["+CombatInput.label(CombatInput.skip,"Enter")+"] 跳过";
                text(c,hint,w-37,h-bar/2-3,0xcebd9c,.77f,true);
            }
            if(s.action==DEATH){
                String finale=s.wid>0 && s.wid<=16?BossArt.ENDINGS[s.wid-1]:"尘埃落定";
                if(u>.39 && u<.91){
                    int z=(int)(70*ease(.38,.57,u));
                    c.fill(x-z,h/4,x+z,h/4+1,bright);
                    text(c,finale,x,h/4-17,0xffe0a0,1.27f,true);
                    text(c,"击败  "+s.spec.name(),x,h/4+5,0xfffff6,.84f,true);
                }
                return;
            }
            double reveal=ease(s.action==INTRO?.33:.16,s.action==INTRO?.56:.41,u)*(1-ease(.81,.97,u));
            if(reveal>.02){
                boolean left=s.id.number()%2!=0;
                int foot=h-bar-9,wide=min(152,(int)(w*.48)),z=(int)(wide*reveal);
                int anchor=left?13:w-13,sign=left?1:-1;
                int l=left?anchor:anchor-z,r=l+z;
                c.fillGradient(l,foot-48,r,foot,0x20050912,0xe0050912);
                c.fill(l,foot-16,r,foot-15,bright);
                gem(c,anchor,foot-16,3,bright);
                if(reveal>.68){
                    String subtitle=s.action==INTRO?s.id.title():s.rite.prompt();
                    String title=s.action==INTRO?s.spec.name():s.rite.second();
                    int middle=anchor+sign*(z/2);
                    float fit=min(1.71f,(z-4f)/max(1,MinecraftClient.getInstance().textRenderer.getWidth(title)));
                    text(c,title,middle,foot-39,0xfff1d2,fit,true);
                    text(c,subtitle,middle,foot-11,tone,min(.87f,(z-3f)/max(1,MinecraftClient.getInstance().textRenderer.getWidth(subtitle))),true);
                }
            }
            return;
        }
        int half=min(max(73,w*23/100),169),left=x-half,right=x+half,y=15;
        c.fillGradient(left-6,0,right+6,y+13,0xd0070b16,0x8208131d);
        String p=s.rite!=null?(s.second?"贰  "+s.rite.second():"壹  "+s.rite.first()):s.id.title();
        text(c,s.spec.name(),x,3,0xffedc9,.94f,true);
        text(c,"Lv."+s.level,left,4,tone,.74f,false);
        text(c,(int)ceil(s.hp)+" / "+(int)ceil(s.full),right-22,4,0xe2ded7,.66f,true);
        int now=left+(int)round(2*half*max(0,min(1,s.hp/max(1,s.full))));
        int late=left+(int)round(2*half*min(1,s.laggingHp/max(1,s.full)));
        c.fill(left-1,y-1,right+1,y+6,0xff846949);
        c.fill(left,y,right,y+5,0xff211421);
        c.fill(left,y,late,y+5,0xffe9b063);
        c.fillGradient(left,y,now,y+5,0xffea6551,0xff8a2637);
        if(s.barrier)c.fill(left,y,now,y+2,0xffb6e8ff);
        c.fill(left,y+7,right,y+9,0xff453946);
        c.fill(left,y+7,left+half*2*s.posture/100,y+9,0xffffd187);
        gem(c,left-3,y+2,4,bright);gem(c,right+3,y+2,4,bright);
        if(s.action==SHIFT || s.action==INTRO){text(c,"候场  ·  "+p,x,31,tone,.78f,true);return;}
        if(s.action==DEATH)return;
        if(s.action==DOWN){
            text(c,(s.executed?"失衡":"失衡  ·  靠近重击")+"  "+(int)ceil((s.duration-t)*.05)+" 秒",x,30,0xffda89,1f,true);
            return;
        }
        if(s.striking() && s.hits()>0){
            int k=s.kind(),col=GuardRules.COLOR[k];
            int part=max(0,min(s.hits()-1,max(s.pass,(int)floor((t-s.wind)/max(1,s.interval()))+1)));
            int target=s.wind+part*s.interval();
            int start=part==0?0:target-s.interval();
            double a=min(1,max(0,(t-start)/max(1,target-start)));
            String name=s.action==DOMAIN?s.spec.domainName():s.action==BASIC_HIT?"普攻":s.move().name();
            String count=s.hits()>1?"  "+(part+1)+"/"+s.hits():"";
            if(t<target+4){
                int z=min(85,half-1);
                c.fill(x-z,27,x+z,44,0xb3050b18);
                sign(c,x-z+8,34,k,(int)t);
                text(c,name+count+"   "+advice(k),x+6,30,col,min(.81f,(2*z-20f)/max(1,MinecraftClient.getInstance().textRenderer.getWidth(name+count+"   "+advice(k)))),true);
                int wide=(int)(z*(1-a));
                c.fill(x-z,42,x-wide,44,0xff000000|col);c.fill(x+wide,42,x+z,44,0xff000000|col);
                gem(c,x,42,2,0xfffdf4df);
            }
        }else{
            if(s.barrier)p+="  ·  护体";
            if(s.second && s.spent!=7)p=s.rite.task()+"   "+Integer.bitCount(s.spent)+"/3";
            text(c,p,x,29,tone,.75f,true);
        }
    }
    private BossRibbon(){}
}
