package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.douluo.ui.HonorTitleUtil;
import net.minecraft.client.gui.DrawContext;
import org.lwjgl.glfw.GLFW;

import java.util.Locale;
import static java.lang.Math.*;

public class CultivatorScreen extends FolioScreen {
    private static final String[] CHAPTERS={"修 行","魂 技","魂 环"};
    private int page;
    private int spirit,level,cap,rings,limit;
    public CultivatorScreen(){super("魂师面板",524,308);}
    @Override public void close(){DouluoUiClient.markPanelClosed();super.close();}
    @Override public boolean keyPressed(int key,int scan,int mods){
        if(DouluoUiClient.isPanelKey(key,scan)){close();return true;}
        if(key==GLFW.GLFW_KEY_LEFT || key==GLFW.GLFW_KEY_RIGHT || key==GLFW.GLFW_KEY_TAB){
            clearHits();
            page=floorMod(page+(key==GLFW.GLFW_KEY_LEFT || key==GLFW.GLFW_KEY_TAB && hasShiftDown()?-1:1),3);
            return true;
        }
        if(page==1 && preview(DouluoUiClient.skillSlotForKey(key,scan)))return true;
        return super.keyPressed(key,scan,mods);
    }
    private boolean preview(int n){
        if(spirit<1 || n<1)return false;
        client.setScreen(new SkillDetailScreen(spirit,n,this));
        return true;
    }
    @Override public boolean mouseClicked(double x,double y,int button){
        if(button>=2){
            if(KeyCaps.mouse(DouluoUiClient.KEY_PANEL,button)){close();return true;}
            if(page==1 && preview(DouluoUiClient.skillSlotForMouse(button)))return true;
        }
        return super.mouseClicked(x,y,button);
    }
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        int id=score("wuhun");
        spirit=score("awakened")==1 && id>=1 && id<=16?id:0;
        level=score("power");rings=max(0,min(9,score("rings")));
        limit=score("god_done")>=1?100:99;
        cap=score("cap");if(cap<=0)cap=min(limit,(rings+1)*10);
        header(d,"魂 师 录","");
        for(int i=0;i<3;i++){
            int n=i;tab(d,155+92*i,17,86,CHAPTERS[i],i==page,()->page=n);
        }
        d.fill(146,47,147,260,LINE);
        identity(d);
        if(page==1 && spirit!=0)skills(d);
        else if(page==2)rings(d);
        else if(spirit!=0)practice(d);
        else prologue(d);
        d.fill(15,266,pw-15,267,LINE);
        int bone=0;
        for(int i=0;i<6;i++)if(score("sb_q"+i)>0)bone++;
        button(d,15,274,104,23,"魂骨  "+bone+" / 6",false,()->client.setScreen(new SoulBoneScreen(this)));
        button(d,125,274,105,23,"唐门工坊",false,()->client.setScreen(new WorkshopScreen(this)));
        boolean can=HonorTitleClient.isEligible(client);
        button(d,236,274,126,23,can?"荣耀封号":"封号需 90 级九环",false,
                can?()->client.setScreen(new HonorTitleScreen(this)):null);
        int cd=score("cd_meditate");
        boolean ok=spirit>0 && level<cap && level<limit && cd<=0;
        String action=spirit==0?"觉醒后可修炼":level>=limit?"已达 "+limit+" 级":level>=cap?"等待突破":
                cd>0?"调息  "+SpiritJournal.seconds(cd)+" 秒":"盘 膝 修 炼";
        button(d,368,274,141,23,action,ok,ok?()->DouluoUiClient.sendTrigger(30):null);
        finish(d);
    }
    private void identity(DrawContext d){
        String name=spirit>0?CombatBook.weapon(spirit).name():"武魂未醒";
        fit(d,name,80,48,120,GOLD,1.30f,true);
        if(spirit>0){
            orbit(d,HALO,80,124,124,rotation(),0xFFFFFF);
            portrait(d,spirit,41,85,78);
        }else orbit(d,SEAL,80,124,117,rotation(),0xFFFFFF);
        String[] realms=DouluoUiClient.REALM_NAMES;
        int realm=max(0,min(realms.length-1,score("realm")));
        fit(d,spirit>0?realms[realm]+"    Lv."+level:"初入圣魂村",80,190,120,PAPER,1.08f,true);
        String prefix=HonorTitleClient.getSelfPrefix(client);
        String title=prefix==null || prefix.isBlank()?"尚未册封":HonorTitleUtil.displayTitle(prefix);
        fit(d,title,80,208,120,DIM,1,true);
        d.fill(28,225,132,226,LINE);gem(d,80,225,2,GOLD);
        fit(d,"战力   "+max(0,score("combat_power")),80,237,121,GREEN,1.17f,true);
    }
    private void prologue(DrawContext d){
        section(d,page==1?"魂技尚未开启":"第一程   圣魂村",160,52,344);
        String[] stages={"寻找武魂觉醒师","选定修行方向","猎取第一枚魂环"};
        String[] advice={"在村中找到觉醒师，按 "+KeyCaps.name(client.options.useKey)+" 交谈，开启觉醒仪式。","可以先查看各系的武魂。确认后，由转盘决定本命武魂。","历练至十级，击败魂兽，收取魂环并在安全处入定。"};
        d.fill(172,84,173,198,LINE);
        for(int i=0;i<3;i++){
            int y=80+52*i;
            gem(d,172,y+5,6,i==0?GREEN:GOLD);gem(d,172,y+5,3,0x153443);
            label(d,stages[i],191,y,i==0?GREEN:PAPER);
            fit(d,advice[i],191,y+18,310,DIM);
        }
        fit(d,KeyCaps.journal()+" 翻开魂师手札，可先看武魂图鉴和试手教学。",161,238,344,GOLD);
    }
    private void practice(DrawContext d){
        int mana=score("mana"),maxMana=score("mana_max"),xp=score("exp"),need=score("exp_need");
        fit(d,"魂力    "+mana+" / "+maxMana,161,51,158,GREEN);
        fit(d,"修为    "+xp+" / "+need,342,51,160,GOLD);
        meter(d,161,66,160,mana,maxMana,GREEN);meter(d,342,66,161,xp,need,GOLD);
        section(d,"等级成长",161,83,342);
        int n=max(1,min(level,limit));
        String[] stats={"生命","护甲","攻击","移速"};
        double[] values={.30,.12,.10,.45};
        for(int i=0;i<4;i++){
            int x=162+i*87;
            label(d,stats[i],x,100,DIM);
            String v=String.format(Locale.ROOT,"+%.2f",n*values[i])+(i==3?"%":"");
            fit(d,v,x,114,75,PAPER,1.14f,false);
        }
        d.fill(161,135,503,136,LINE);
        fit(d,"魂环   "+rings+" / 9     等级上限   "+cap+"     "+(score("xtg")==1?"玄天功   +15 修为 / 2 秒":"修炼   +3 修为 / 4 秒"),161,145,343,GOLD);
        String guide=level>=100?"已至百级，神位在身。":level>=99 && limit==99?"取得神位后，可继续修炼至百级。":
                level>=cap && rings*10>=cap?"完成当前主线与关键首领挑战，突破等级瓶颈。":
                rings==9?"九环齐备，继续历练与神考。":"第 "+(rings+1)+" 魂环需 "+((rings+1)*10)+" 级，吸收后推进主线突破瓶颈。";
        fit(d,guide,161,161,343,level>=cap?RED:DIM);
        section(d,"本命武魂",161,183,342);
        paragraph(d,DouluoUiClient.WUHUN_DESC[spirit],161,199,342,PAPER,2);
        String attack=KeyCaps.name(client.options.attackKey),sneak=KeyCaps.name(client.options.sneakKey);
        fit(d,KeyCaps.label(DouluoUiClient.KEY_WUHUN)+" 召唤武魂    "+attack+" 普攻    "+sneak+" + "+attack+" 重击    "+KeyCaps.label(DouluoUiClient.KEY_WHEEL)+" 魂技栏",161,233,343,GREEN);
        fit(d,level>=40?"双击 "+KeyCaps.name(client.options.jumpKey)+" 起飞，"+sneak+" 下降。禁飞区域内无法起飞。":"达到 40 级可飞行，禁飞区域除外。",161,248,343,DIM);
    }
    private void skills(DrawContext d){
        fit(d,"按键或点选查看招式",161,47,172,GOLD);
        label(d,"魂力",337,47,DIM);label(d,"冷却",383,47,DIM);
        for(int k=1;k<=10;k++){
            int slot=k,y=61+(slot-1)*20;
            boolean open=DouluoUiClient.skillUnlocked(client,k,rings),hot=over(158,y,350,19);
            var s=CombatBook.skill(spirit,slot);
            int cd=score("cd_skill"+slot);
            d.fill(158,y,508,y+19,hot?0xDD28535D:k%2==0?0x60102431:INK);
            if(hot)d.fill(158,y,160,y+19,GREEN);
            fit(d,Integer.toString(slot),172,y+6,17,open?GOLD:MUTED,1,true);
            var binding=KeyCaps.skill(slot);
            fit(d,KeyCaps.label(binding),206,y+6,42,!KeyCaps.active(binding)?RED:open?GREEN:DIM,1,true);
            fit(d,s.name(),231,y+6,102,hot?PAPER:open?GREEN:DIM);
            if(open){
                fit(d,""+s.mp(),337,y+6,39,PAPER);
                fit(d,SpiritJournal.seconds(cd>0?cd:s.cdTicks())+" 秒"+(cd>0?" 后":""),383,y+6,74,cd>0?RED:DIM);
            }else label(d,slot==10?"需九环及神赐环":"需第 "+DouluoUiClient.requiredRings(slot)+" 魂环",337,y+6,DIM);
            label(d,hot?"查看  >":"详情",hot?465:467,y+6,hot?GOLD:DIM);
            click(158,y,350,19,()->client.setScreen(new SkillDetailScreen(spirit,slot,this)));
        }
    }
    private void rings(DrawContext d){
        fit(d,RingInfoUtil.primarySummary(client),161,49,245,GOLD);
        fit(d,"年份加成  +"+score("ring_bonus")+"%",412,49,94,GREEN);
        for(int i=0;i<9;i++){
            int slot=i+1,x=159+i%3*117,y=69+i/3*44;
            boolean hot=over(x,y,114,42),owned=slot<=rings;
            int year=score("ringyr"+slot),sp=score("ringsp"+slot);
            int tier=year>0?RingInfoUtil.tierOfYear(year):score("ring"+slot);
            int tone=owned?RingInfoUtil.tierColor(tier):0x577887;
            d.fill(x,y,x+114,y+42,hot?0xB2245255:INK);
            orbit(d,RING,x+17,y+21,hot?32:28,hot?rotation()*5:0,tone);
            centered(d,""+slot,x+17,y+17,owned?PAPER:DIM);
            fit(d,owned?RingInfoUtil.speciesName(sp):"尚未吸收",x+35,y+9,76,owned?PAPER:DIM);
            String age=year>0?RingInfoUtil.fmtYear(year)+" 年":RingInfoUtil.TIER_NAMES[max(0,min(tier,5))]+"旧环";
            fit(d,owned?age+" "+RingInfoUtil.attrName(RingInfoUtil.attrOfSp(sp)):slot*10+" 级",x+35,y+25,76,owned?tone:MUTED);
        }
        fit(d,"吸收上限    一至三环 9,999 年     四至六环 99,999 年     七环起不限",161,211,343,GOLD);
        String use=KeyCaps.name(client.options.useKey);
        var pick=DouluoUiClient.KEY_PICKUP;
        String follow=KeyCaps.active(pick)?KeyCaps.name(pick):KeyCaps.name(client.options.sneakKey)+"+"+use;
        fit(d,"按 "+follow+" 引导魂环，安全后按 "+(KeyCaps.active(pick)?follow:use)+" 入定。",161,229,343,PAPER);
        fit(d,use+" 可直接收存。超出年限的魂环会退回。",161,245,343,DIM);
    }
}
