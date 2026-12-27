package com.douluo.ui.client;

import com.douluo.ui.GuardRules;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import static com.douluo.ui.BossBattle.*;
import static com.douluo.ui.client.BossStage.*;
import static java.lang.Math.*;
import static com.douluo.ui.client.AstralHud.*;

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
            case GuardRules.RED -> "不可挡 · 闪避";
            case GuardRules.BLUE -> "可闪挡 · 弹刀回魂";
            case GuardRules.YELLOW -> "格挡或闪避";
            default -> "可防御";
        };
    }
    private static int executionTick=-1;
    static boolean execution(){
        return engaged() && SceneOptions.current.hud && executionTick==SceneDirector.time();
    }
    static void draw(DrawContext c,State s,float delta){
        executionTick=s.action==DOWN || s.finishing()?SceneDirector.time():-1;
        int w=c.getScaledWindowWidth(),h=c.getScaledWindowHeight(),x=w/2;
        int tone=s.id.tint(),bright=0xFF000000|tone;
        double t=s.t(delta),u=s.pct(delta);
        if(MinecraftClient.getInstance().options.debugEnabled)return;
        if(showingIntro()){
            if(u>=.996)return;
            double a=ease(0,.10,u)*(1-ease(.84,.997,u));
            int bar=(int)(min(29,h*.09)*a);
            c.fill(0,0,w,bar,0xff070b11);c.fill(0,h-bar,w,h,0xff070b11);
            if(s.action!=DEATH && bar>11){
                String hint="["+CombatInput.label(CombatInput.skip,"Enter")+"] 跳过";
                text(c,hint,w-37,h-bar/2-3,0xcebd9c,.77f,true);
            }
            if(s.finishing()){
                String finale=s.wid>0 && s.wid<=16?BossArt.ENDINGS[s.wid-1]:"尘埃落定";
                if(u>.39 && u<.91){
                    int z=(int)(70*ease(.38,.57,u));
                    c.fill(x-z,h/4,x+z,h/4+1,bright);
                    text(c,finale,x,h/4-17,0xffe0a0,1.27f,true);
                    text(c,(s.action==DEATH?"击败  ":"破势  ")+s.spec.name(),x,h/4+5,0xfffff6,.84f,true);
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
        var mc=MinecraftClient.getInstance();
        // Protect the minimap and vanilla effect icons. On short displays give cues a full line.
        int margin=selecting()?min(w/2-9,184):CombatHud.active()?6:min(145,w/4);
        int reserve=effectsWidth(mc);
        int top=3;
        if(w-margin-reserve<168){
            if(h>=300 || selecting()){top=effectsBottom(mc);reserve=6;}
            else margin=max(4,w-reserve-168);
        }
        int available=w-margin-reserve;
        if(available<144){top=effectsBottom(mc);reserve=6;available=w-margin-reserve;}
        int span=min(min(348,max(208,w/2)),available);
        x=max(margin+span/2,min(x,w-reserve-(span+1)/2));
        int left=x-span/2+17,right=x+span/2-17;
        int y=top+13,room=right-left;
        int level=0xffc4e9e1;
        int hp=max(0,(int)ceil(s.hp)),full=(int)ceil(s.full);
        String count=hp+"/"+full;
        String phase="第"+s.phase+"阶";
        String title=room<150?s.spec.name():"Lv."+s.level+"  "+s.spec.name();
        int valueWidth=min(width(count),room/2);
        c.fillGradient(left-8,top-3,right+8,y+14,0xbd0a1b2b,0xc8091f2d);
        fit(c,title,left,top+1,room-valueWidth-5,PAPER,false);
        fit(c,count,right-valueWidth,top+1,valueWidth,PAPER,false);
        int now=left+(int)round(room*max(0,min(1,s.hp/max(1,s.full))));
        int late=left+(int)round(room*min(1,s.laggingHp/max(1,s.full)));
        c.fill(left-1,y-1,right+1,y+6,0xffa29573);
        c.fill(left,y,right,y+5,0xff311d2a);
        if(late>now)c.fill(now,y,late,y+5,0xffe8a96d);
        if(now>left){
            c.fillGradient(left,y,now,y+5,0xffed7059,0xff972038);
            if(s.barrier)c.fill(left,y,now,y+2,0xffb6e8ff);
        }
        for(int i=1;i<4;i++){
            int tx=left+i*room/4;
            c.fill(tx,y,tx+1,y+3,0xdd381629);
        }
        ends(c,left,right,y+2);
        int bottom=y+8;
        c.fill(left-4,bottom-1,right+4,bottom+10,0xd3091b2a);
        String stage=s.rite==null || room<153?phase:phase+"  "+(s.second?s.rite.second():s.rite.first());
        if(s.barrier)stage+="  护体";
        String poise="破势 "+s.posture+"%";
        int end=right-width(poise)-5;
        int start=left+min(width(stage),max(24,end-left-36))+4;
        fit(c,stage,left,bottom,end-left-36,level,false);
        label(c,poise,end+5,bottom,OCHRE);
        c.fill(start,bottom+3,end,bottom+6,0xff43525b);
        int pip=start+round((end-start)*min(s.posture,100)/100f);
        if(pip>start)c.fillGradient(start,bottom+3,pip,bottom+6,0xffffedac,0xffd8874c);

        int cue=bottom+12;
        if(s.action==SHIFT || s.action==INTRO){
            scroll(c,"候场  ·  "+(s.action==INTRO?s.id.title():s.rite==null?phase:s.rite.prompt()),x,cue,span,level);
            return;
        }
        if(s.finishing()){
            scroll(c,s.action==DEATH?"击败  "+s.spec.name():"破势追击  ·  保持近身",x,cue,span,OCHRE);
            return;
        }
        if(s.action==DOWN){
            String hint=s.executed || !s.member?"失衡":"失衡  ·  近身普攻处决";
            scroll(c,hint+"  "+seconds((int)ceil(s.duration-t)),x,cue,span,OCHRE);
            return;
        }
        if(s.striking() && s.hits()>0){
            int k=s.kind(),col=GuardRules.COLOR[k];
            int part=max(0,min(s.hits()-1,max(s.pass,(int)floor((t-s.wind)/max(1,s.interval()))+1)));
            int target=s.wind+part*s.interval();
            int startTick=part==0?0:target-s.interval();
            double a=min(1,max(0,(t-startTick)/max(1,target-startTick)));
            String name=s.action==DOMAIN?s.spec.domainName():s.action==BASIC_HIT?"普攻":s.move().name();
            String index=s.hits()>1?" "+(part+1)+"/"+s.hits():"";
            if(t<target+4){
                int z=min(114,span/2-2);
                c.fillGradient(x-z,cue,x+z,cue+17,0xec0a1828,0xce112635);
                sign(c,x-z+9,cue+7,k,(int)t);
                String advice=advice(k);
                int msg=min(width(advice),z-1);
                int hintColor=k==GuardRules.RED?0xffff938a:k==GuardRules.BLUE?0xff9cdcff:0xff000000|col;
                fit(c,name+index,x-z+19,cue+3,2*z-26-msg,PAPER,false);
                fit(c,advice,x+z-msg-4,cue+3,msg,hintColor,false);
                int dist=(int)(z*(1-a));
                c.fill(x-z,cue+15,x-dist,cue+17,0xff000000|col);
                c.fill(x+dist,cue+15,x+z,cue+17,0xff000000|col);
                gem(c,x,cue+15,2,PAPER);
                return;
            }
        }
        if(s.second && s.rite!=null && s.spent!=7)
            scroll(c,s.rite.task()+"  "+Integer.bitCount(s.spent)+"/3",x,cue,span,AQUA);
    }
    private BossRibbon(){}
}
