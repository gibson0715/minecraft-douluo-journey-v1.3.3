package com.douluo.ui.client;

import com.douluo.ui.SoulBoneData;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.util.Identifier;
import com.douluo.ui.SpiritStyle;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import static java.lang.Math.*;
import static com.douluo.ui.client.AstralHud.*;

/** Skill icons, key badges and mana costs. Remaining seconds stay centred over the sweep. */
final class TechniqueHud {
    private TechniqueHud(){}
    private static final String[] BONE={"头","躯","左臂","右臂","左腿","右腿"};
    private static final String[] TIMER=new String[11],PART=new String[6],QUALITY=new String[6];
    static {
        for(int k=1;k<=10;k++)TIMER[k]="dl_cd_skill"+k;
        for(int k=0;k<6;k++){PART[k]="dl_bc"+k;QUALITY[k]="dl_sb_q"+k;}
    }
    static int left(MinecraftClient mc,int slot){
        int ticks=ScoreUtil.get(mc,TIMER[slot]);
        return slot==7?max(ticks,max(ScoreUtil.get(mc,"dl_cd_true"),ScoreUtil.get(mc,"dl_zhen_time"))):ticks;
    }
    static int boneLeft(MinecraftClient mc,int part){return max(0,ScoreUtil.get(mc,PART[part]));}
    private static String countdown(int ticks){
        if(ticks>=199)return ((ticks+19)/20)+"s";
        int n=(ticks+1)/2;
        return n/10+"."+n%10;
    }
    private static void timer(DrawContext d,int x,int y,int w,int ticks,int total,int hue){
        d.fill(x,y,x+w,y+1,0xff2e505d);
        int used=min(w,max(0,round(ticks*w/(float)max(1,total))));
        if(used<w)d.fill(x,y,x+w-used,y+1,hue);
    }
    private static final Identifier ARTS=new Identifier("douluoui","textures/gui/techniques/arts.png");
    private static final Identifier SWEEP=new Identifier("douluoui","textures/gui/techniques/sweep.png");
    private static final int[] previous=new int[11],sample=new int[11],flash=new int[11];
    private static int lastFrame=-100,lastWeapon;

    private static void art(DrawContext d,int x,int y,int size,int wid,int slot){
        d.drawTexture(ARTS,x,y,size,size,(slot-1)*64f,(wid-1)*64f,64,64,640,1024);
    }

    /** The server sends changes every five ticks. Interpolate only the mask, never readiness. */
    private static void cool(DrawContext d,int x,int y,int size,int ticks,int total,int elapsed){
        int display=max(1,ticks-min(4,max(0,elapsed)));
        int frame=min(64,max(1,(int)ceil(64f*display/max(1,total))))-1;
        RenderSystem.enableBlend();
        d.drawTexture(SWEEP,x,y,size,size,(frame%8)*64f,(frame/8)*64f,64,64,512,512);
        String number=countdown(ticks);
        float scale=min(size>=22?1.13f:1f,(size-1)/(float)max(1,width(number)));
        int backing=min(size,(int)ceil(width(number)*scale)+2);
        int mid=x+size/2,ty=y+round((size-8*scale)*.5f);
        d.fill(mid-backing/2,ty-1,mid-backing/2+backing,ty+(int)ceil(8*scale)+1,0x99081021);
        CombatInput.small(d,number,mid,ty,scale,0xfffff1c6,true);
    }

    private static void closed(DrawContext d,int x,int y,int size){
        d.fill(x,y,x+size,y+size,0xd80b1423);
        int a=x+size/2,b=y+size/2;
        d.drawBorder(a-3,b-5,6,6,0xffadc0cc);
        d.fill(a-4,b-1,a+4,b+5,0xffadc0cc);
        d.fill(a-1,b+1,a+1,b+4,0xff0a1a2c);
    }

    static void draw(DrawContext d,MinecraftClient mc,int w,int h,int wid,int rings,int mana){
        if(wid<1 || wid>16 || !CombatHud.active() || selecting())return;
        int now=SceneDirector.time(),pitch=step(w),origin=railX(w);
        boolean reset=lastWeapon!=wid || now<lastFrame || now-lastFrame>10;
        lastFrame=now;
        lastWeapon=wid;
        // While riding leave both the vanilla jump meter and mount hearts intact.
        boolean mounted=mc.player.hasVehicle();
        int size=mounted?12:min(24,pitch-2);
        int y=mounted?h-21:h-size-13;
        int foot=y+size;
        int tint=0xff000000|SpiritStyle.of(wid).accent();
        CombatHud.strip(d,origin-1,y-2,pitch*10+2,h-y+1,tint);
        RenderSystem.enableBlend();
        for(int slot=1;slot<=10;slot++){
            int x=origin+(slot-1)*pitch+(pitch-size)/2;
            boolean owned=DouluoUiClient.skillUnlocked(mc,slot,rings);
            String key=KeyCaps.mini(slot);
            boolean bound=!key.equals("!") && !key.equals("—");
            int cd=owned?left(mc,slot):0,cost=SkillEffectInfo.cost(wid,slot);
            if(reset || cd!=previous[slot]){
                if(reset)flash[slot]=0;
                else if(previous[slot]>0 && cd==0 && owned)flash[slot]=now+9;
                previous[slot]=cd;
                sample[slot]=now;
            }
            boolean low=mana<cost;
            int frame=!owned?0xff4b5a6a:!bound?CORAL:cd>0?0xff766550:low?0xff4884ca:slot==10?OCHRE:0xff76b2b3;
            d.fill(x-1,y-1,x+size+1,foot+1,0xff102030);
            d.fill(x,y-1,x+size,y,frame);
            d.fill(x,foot,x+size,foot+1,frame);
            art(d,x,y,size,wid,slot);
            if(!owned)closed(d,x,y,size);
            else if(cd>0)cool(d,x,y,size,cd,SkillEffectInfo.cooldown(wid,slot),now-sample[slot]);
            else if(!bound){
                d.fill(x,y,x+size,foot,0xbc38192b);
                d.drawBorder(x,y,size,size,CORAL);
            }else if(low){
                d.fill(x,y,x+size,foot,0xc20c2852);
                BossRibbon.gem(d,x+size/2,y+size/2,4,0xff73c4ff);
                d.fill(x+size/2-1,y+size/2-1,x+size/2,y+size/2+1,PAPER);
            }else if(flash[slot]>now){
                int strength=flash[slot]-now;
                d.fill(x,y,x+size,foot,(strength*13<<24)|(tint&0xffffff));
                d.drawBorder(x-1,y-1,size+2,size+2,0xffe4ffde);
                BossRibbon.gem(d,x+(10-strength)*(size-1)/9,y,2,PAPER);
            }
            int ink=bound?owned?PAPER:QUIET:CORAL;
            // Reserve the baseline for the key. No timer, flash or padlock can cover it.
            int cell=origin+(slot-1)*pitch;
            int kw=max(9,width(key)+1);
            String mp=String.valueOf(cost);
            boolean showCost=!mounted && owned && pitch>=25 && kw+4+width(mp)*.73f<=pitch;
            int keyWidth=showCost?kw:pitch-2;
            int keyMid=cell+1+keyWidth/2;
            float scale=min(mounted?.80f:1f,keyWidth/(float)max(1,width(key)));
            int keyY=mounted?h-8:h-11+round((1-scale)*4);
            if(!bound)d.fill(cell+1,keyY,cell+pitch-1,h-1,0xff562635);
            CombatInput.small(d,key,keyMid,keyY,scale,ink,true);
            if(showCost){
                int room=pitch-kw-3;
                float mpScale=min(.77f,room/(float)max(1,width(mp)));
                CombatInput.small(d,mp,cell+kw+2+room/2,h-10,mpScale,low?CORAL:BLUE,true);
            }
        }
        RenderSystem.disableBlend();
    }

    /** Live captions only. The key guide is shown briefly on entering combat.
     * The 17 pixels below these rows are reserved for the optional roll widget. */
    static boolean companion(DrawContext d,MinecraftClient mc,int x,int y,int span,int wid){
        if(wid<1 || wid>16 || span<42)return false;
        var style=SpiritStyle.of(wid);
        int hue=0xff000000|style.accent();
        int count=style.limit(),points=CombatInput.resource;
        int room=span-6;
        String action=CombatInput.flank>0?"侧移反击":CombatInput.riposte>0?"反击强化":
                CombatInput.dodging?"闪避":CombatInput.guarding?"格挡":
                points>=count?"重击就绪":CombatInput.chain>0?"连携 +"+4*CombatInput.chain+"%":
                CombatInput.locked()?KeyCaps.label(CombatInput.focus)+" 解锁":"";
        String status=CombatInput.surge>0?"回魂×2 "+seconds(CombatInput.surge):
                CombatInput.parry>0?"弹刀 "+seconds(CombatInput.parry):"";
        String recovery=CombatInput.ready>0?"收招 "+seconds(CombatInput.ready):"";
        if(status.isEmpty())status=recovery;
        else if(!recovery.isEmpty() && width(status)+width(recovery)+6<=room)status+="  "+recovery;
        if(width(status)>room && CombatInput.surge>0)status="回魂×2";
        boolean tip=CombatHud.hints() && action.isEmpty() && status.isEmpty() && points==0;
        if(tip){
            String wheel=KeyCaps.label(DouluoUiClient.KEY_WHEEL),bone=KeyCaps.label(DouluoUiClient.KEY_SOULBONE);
            action=wheel+" 技  "+bone+" 骨";
            status=KeyCaps.label(CombatInput.block)+" 挡  "+KeyCaps.label(DouluoUiClient.KEY_WUHUN)+" 收";
        }
        boolean meter=points>0;
        int gap=span<89?5:7;
        int dots=gap*count;
        int title=width(style.meter())+4;
        boolean titled=meter && title+dots+(action.isEmpty()?0:width(action)+4)<=room;
        int occupied=meter?dots+(titled?title:0)+3:0;
        if(meter && width(action)>room-occupied && action.startsWith("连携"))action="+"+4*CombatInput.chain+"%";
        if(meter && !action.isEmpty() && width(action)>(room-occupied)*1.26 && status.isEmpty()){
            status=action;action="";
        }
        boolean top=meter || !action.isEmpty(),bottom=!status.isEmpty();
        int rows=(top?1:0)+(bottom?1:0);
        if(rows>0){
            int yy=y+21-rows*10;
            int extent=min(span,max(occupied+width(action),width(status))+12);
            CombatHud.strip(d,x,yy,extent,rows*10+1,tip?QUIET:hue);
            room=extent-6;
            if(meter){
                int dx=x+3;
                if(titled){label(d,style.meter(),dx,yy+1,hue);dx+=title;}
                for(int i=0;i<count;i++){
                    int px=dx+gap/2+i*gap;
                    BossRibbon.gem(d,px,yy+5,gap<6?2:3,i<points?hue:0xff405367);
                    if(i<points)d.fill(px,yy+4,px+1,yy+5,PAPER);
                }
            }
            if(!action.isEmpty())fittedNumber(d,action,x+3+occupied,yy+1,room-occupied,
                    action.contains("!")?CORAL:tip?QUIET:PAPER);
            if(bottom)fittedNumber(d,status,x+3,yy+(top?11:1),room,
                    status.contains("!")?CORAL:CombatInput.surge>0?AQUA:tip?QUIET:OCHRE);
            room=span-6;
        }
        // Idle bone slots stay available through the bound wheel. Show the familiar
        // six positions only while one or more equipped bones are cooling down.
        int cooling=0;
        for(int i=0;i<6;i++)if(boneLeft(mc,i)>0 && ScoreUtil.get(mc,QUALITY[i])>0)cooling++;
        if(cooling==0)return false;
        if(cooling<=2){
            int sx=x;
            int roomEach=(span-cooling+1)/cooling;
            int sy=y+(2-rows)*10-12;
            for(int i=0;i<6;i++){
                int cd=boneLeft(mc,i);
                if(cd<=0 || ScoreUtil.get(mc,QUALITY[i])<1)continue;
                String text=BONE[i]+" "+countdown(cd);
                int len=min(roomEach,width(text)+9);
                CombatHud.strip(d,sx,sy,len,12,AQUA);
                fittedNumber(d,text,sx+2,sy+1,len-4,OCHRE);
                timer(d,sx+2,sy+10,len-4,cd,SoulBoneData.COOLDOWN_TICKS,AQUA);
                sx+=len+1;
            }
            return false;
        }
        int cols=span>=123?6:3;
        int topY=y-(cols==3?22:12);
        CombatHud.strip(d,x,topY,span,cols==3?22:12,AQUA);
        for(int i=0;i<6;i++){
            int q=ScoreUtil.get(mc,QUALITY[i]);
            int sx=x+3+room*(i%cols)/cols,sw=room/cols-1;
            int sy=topY+1+(i/cols)*10;
            if(q<1 || q>SoulBoneData.QUALITY_TIERS){
                d.fill(sx+sw/2-2,sy+4,sx+sw/2+2,sy+5,0xff557685);
                continue;
            }
            int cd=boneLeft(mc,i);
            fittedNumber(d,cd>0?countdown(cd):BONE[i],sx,sy,sw,cd>0?OCHRE:AQUA);
            timer(d,sx,sy+8,sw,cd,SoulBoneData.COOLDOWN_TICKS,AQUA);
        }
        return cols==3;
    }

    static void resource(DrawContext d,int x,int y,int span,int wid){
        if(wid<1 || wid>16)return;
        var style=SpiritStyle.of(wid);
        int accent=0xff000000|style.accent();
        d.fillGradient(x+2,y,x+span-3,y+15,0xbf072234,0xdd0c2333);
        boolean compact=span<120;
        if(!compact)label(d,style.meter(),x+5,y+3,accent);
        int dx=x+(compact?6:9+width(style.meter())),gap=compact?5:7;
        for(int k=0;k<style.limit();k++){
            BossRibbon.gem(d,dx+k*gap,y+7,compact?2:3,k<CombatInput.resource?accent:0xff617882);
            if(k<CombatInput.resource)d.fill(dx+k*gap,y+6,dx+k*gap+1,y+7,PAPER);
        }
        dx+=style.limit()*gap+3;
        String action=CombatInput.flank>0?"侧步反击":CombatInput.dodging?"闪避":
                CombatInput.riposte>0?"反击强化":CombatInput.guarding?"正面格挡":
                CombatInput.resource>=style.limit()?"重击就绪":CombatInput.chain>0?"连携 +"+4*CombatInput.chain+"%":
                CombatInput.locked()?"锁定":CombatInput.stance?"架势":"";
        String guard=CombatInput.surge>0?"回魂×2 "+seconds(CombatInput.surge):
                CombatInput.parry>0?"弹刀 "+seconds(CombatInput.parry):"可弹刀";
        int avail=x+span-dx-6;
        if(span>=228 && CombatInput.chain>0 && !action.startsWith("连携"))
            action+="  连携 +"+4*CombatInput.chain+"%";
        String line=action.isEmpty()?guard:action+"  "+guard;
        if(width(line)*.82f>avail)line=CombatInput.surge>0?guard:action;
        if(width(line)*.82f>avail){
            if(CombatInput.surge>0)line=avail>=31?"回魂×2":"×2";
            else if(line.startsWith("连携"))line="+"+4*CombatInput.chain+"%";
            else line=line.substring(0,min(2,line.length()));
        }
        fit(d,line,dx,y+3,avail,CombatInput.surge>0?AQUA:PAPER,true);
    }

    /** Hold R/B. Selection indices and key-release handling live in DouluoUiClient. */
    static void wheel(DrawContext d,MinecraftClient mc,int w,int h,boolean bones,int selected){
        int n=bones?6:10,span=min(174,w/2-15);
        int step=max(12,min(bones?31:26,(h-110)/n));
        int y=max(4,(h-70-step*n-34)/2),x=4;
        int bottom=y+17+n*step;
        panel(d,x,y,span,18);
        String key=CombatInput.label(bones?DouluoUiClient.KEY_SOULBONE:DouluoUiClient.KEY_WHEEL,bones?"B":"R");
        fit(d,bones?"魂骨  ·  各自冷却":"魂技  ·  滚轮选择",x+10,y+5,span-20,AQUA,false);
        int rings=ScoreUtil.get(mc,"dl_rings"),wid=ScoreUtil.get(mc,"dl_wuhun"),mana=ScoreUtil.get(mc,"dl_mana");
        int kw=16;
        for(int slot=1;slot<=n;slot++)kw=max(kw,min(36,width(KeyCaps.label(KeyCaps.skill(slot)))+2));
        int icon=bones || wid<1 || wid>16?0:min(20,step-2);
        int nx=x+13+kw+(icon==0?0:icon+3);
        for(int i=0;i<n;i++){
            int slot=i+1,sy=y+17+i*step,quality=bones?ScoreUtil.get(mc,QUALITY[i]):0;
            boolean owned=bones?quality>=1&&quality<=SoulBoneData.QUALITY_TIERS:
                    wid>=1 && wid<=16 && DouluoUiClient.skillUnlocked(mc,slot,rings);
            boolean hot=selected==(bones?i:slot);
            int hue=owned?(bones?SoulBoneData.QUALITY_COLORS[quality-1]:AQUA):QUIET;
            d.fillGradient(x+2,sy,x+span-2,sy+step,hot?0xff245761:0xea112c38,hot?0xff103342:0xe50c1d30);
            if(hot)BossRibbon.gem(d,x+3,sy+step/2,3,OCHRE);
            int cd=!owned?0:bones?boneLeft(mc,i):left(mc,slot);
            int cost=owned&&!bones?SkillEffectInfo.cost(wid,slot):0;
            String name=bones?SoulBoneData.PART_NAMES[i]+(owned?"  "+SoulBoneData.skillName(i):""):
                    wid>=1&&wid<=16?com.douluo.ui.CombatBook.skill(wid,slot).name():"未觉醒";
            String value=!owned?(bones?"未吸收":slot==10?"需神赐环":"需第"+slot+"环"):
                    cd>0?seconds(cd):bones?"就绪":step<23?"耗 "+cost:cost>mana?"不足":"就绪";
            int valueWidth=min(46,width(value)),tx=x+span-8-valueWidth,ty=sy+(step>=23?3:(step-8)/2);
            String cap=KeyCaps.label(KeyCaps.skill(slot));
            int capY=sy+(step-8)/2;
            d.fill(x+7,capY-1,x+9+kw,capY+9,hot?0xff3b524d:0xff1c3c4c);
            d.fill(x+7,capY+8,x+9+kw,capY+9,hot?OCHRE:0xff3e6976);
            fittedNumber(d,cap,x+8,capY,kw,!KeyCaps.active(KeyCaps.skill(slot))?CORAL:hot?OCHRE:PAPER);
            if(icon>0){
                int ix=x+13+kw,iy=sy+(step-icon)/2;
                art(d,ix,iy,icon,wid,slot);
                if(!owned)d.fill(ix,iy,ix+icon,iy+icon,0xc30d1b2b);
            }
            fit(d,name,nx,ty,tx-nx-4,owned?PAPER:QUIET,false);

            fit(d,value,tx,ty,valueWidth,!owned?QUIET:cd>0?OCHRE:cost>mana?CORAL:step>=23?AQUA:BLUE,false);
            if(step>=23 && owned){
                String info=bones?SoulBoneData.QUALITY_NAMES[quality-1]+"魂骨":
                        "耗魂 "+cost+"  ·  冷却 "+seconds(SkillEffectInfo.cooldown(wid,slot));
                fit(d,info,nx,sy+13,x+span-nx-6,hue,false);
            }
            if(owned)timer(d,x+6,sy+step-1,span-12,cd,bones?SoulBoneData.COOLDOWN_TICKS:SkillEffectInfo.cooldown(wid,slot),hue);
        }
        String footer="按键直选  ·  松开 "+key+" 释放";
        if(!bones && step<23 && wid>=1 && wid<=16 && DouluoUiClient.skillUnlocked(mc,selected,rings))
            footer="耗魂 "+SkillEffectInfo.cost(wid,selected)+"  ·  松开 "+key+" 释放";
        scroll(d,footer,x+span/2,bottom+1,span,PAPER);
    }
}
