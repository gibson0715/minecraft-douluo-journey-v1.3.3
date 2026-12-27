package com.douluo.ui.client;

import com.douluo.ui.*;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Util;
import org.lwjgl.glfw.GLFW;

import static com.douluo.ui.GuardRules.*;
import static java.lang.Math.*;

/** Optional story lesson, rehearsal, catalogue and collection. No packet is sent by a practice action. */
final class SpiritJournal extends JournalPanel {
    private static final String[] TABS={"问路","武魂","试手","首领","留念"};
    private static final String[] TOPICS={"如何起手","如何防守","我上次输在哪","真身与魂环","再来一轮"};
    private static final String[] MARKS={"初入魂途","见招拆招","第七环亮起","十三战记"};
    private static final int[] EXTRAS={0,16,17,18};
    private static final int[] DRILL={NORMAL,BLUE,GuardRules.RED,YELLOW,BLUE,BLUE,GuardRules.RED};
    private static long earned;
    private static int lastBoss=5;
    private final String mistake;
    private int page,weapon,slot=1,enemy,selection,move,lesson,clock0,resultUntil,evade=-500,streak,attempts,hits;
    private int kind=BLUE,frame,period=47,markAt=32;
    private int lastTick=-1,buttonUntil;
    private Window guard=new Window();
    private String verdict="盯着中央菱形。两侧光标合拢时出手。";
    private int verdictColor=GOLD;
    private long start;
    private boolean pressed;
    private boolean once;
    static void initHonors(){
        ClientPlayNetworking.registerGlobalReceiver(SpiritHonors.CHANNEL,(c,h,b,r)->{
            long flags=b.readLong();c.execute(()->earned=flags);
        });
    }
    static void reset(){earned=0;lastBoss=5;}
    static void encounter(int n){if(n>0&&n<=SpiritHonors.ENCOUNTERS)lastBoss=n;}
    private static boolean lit(int bit){return (earned&(1L<<bit))!=0;}
    SpiritJournal(int spirit,String last){
        super("魂师手札");
        weapon=spirit<1||spirit>16?5:spirit;enemy=lastBoss;mistake=last==null?"":last;
        lesson=mistake.isEmpty()?0:2;start=Util.getMeasuringTimeMs();
    }
    private int lessonTime(){return (int)((Util.getMeasuringTimeMs()-start)/50);}
    private static String key(KeyBinding k,String fallback){return CombatInput.label(k,fallback);}
    private CombatBook.Enemy spec(){return CombatBook.enemy(SpiritHonors.encounter(enemy));}
    private void tab(int target){
        clearHits();page=Math.floorMod(target,TABS.length);
        selection=0;
        start=Util.getMeasuringTimeMs();
        if(page==2){kind=BLUE;resetRound();}
    }
    private void next(int delta){
        clearHits();
        if(page==0)choose(Math.floorMod(lesson+delta,4));
        else if(page==1){weapon=1+Math.floorMod(weapon-1+delta,16);slot=1;}
        else if(page==2){selection=0;kind=Math.floorMod(kind+delta,4);resetRound();}
        else {enemy=1+Math.floorMod(enemy-1+delta,SpiritHonors.ENCOUNTERS);move=0;}
    }
    private void choose(int n){if(n==4){tab(2);return;}lesson=n;start=Util.getMeasuringTimeMs();}
    private void resetRound(){
        pressed=false;guard=new Window();clock0=lessonTime();evade=-500;lastTick=-1;once=false;
        buttonUntil=0;resultUntil=0;attempts=0;streak=0;hits=0;
        verdict="在光标合拢的一刻按键，按住可以持续格挡。";verdictColor=PAPER;
    }
    @Override public boolean shouldPause(){return true;}
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        header(d,"魂 师 手 札","");
        for(int i=0;i<TABS.length;i++){
            int n=i;tab(d,121+66*i,17,61,TABS[i],page==i,()->tab(n));
        }
        switch(page){case 0->conversation(d);case 1->spirit(d);case 2->training(d);case 3->boss(d);default->honors(d);}
        d.fill(13,H-29,W-13,H-28,0xff354849);
        fit(d,"左右方向键切换条目     Tab 翻页     Esc 合上",16,282,248,DIM);
        String footer=client!=null && !client.isInSingleplayer()?"联机中  ·  世界仍在运行":"单人手札  ·  练习不消耗魂力";
        fit(d,footer,396,282,218,GREEN,.93f,true);
        finish(d);
    }
    private void conversation(DrawContext d){
        cliffs(d,15,47,170,217,lessonTime()*.05);
        label(d,"渡口  /  月夜",26,59,GOLD);
        txt(d,"引路人   沈砚",100,239,0xffecbf,1.11f,true);
        var style=SpiritStyle.of(weapon);
        String w=CombatBook.weapon(weapon).name();
        String g=key(CombatInput.block,"左 Alt"),r=key(CombatInput.dodge,"V"),i=key(CombatInput.focus,"I");
        String message=switch(lesson){
            case 1->"迎着来招按住 "+g+"。红光要用 "+r+" 闪开，蓝、黄都能挡。临近命中再按一次，借势回魂。早了就继续守。";
            case 2->(mistake.isBlank()?"先看脚下，再看招式。":mistake+"。")+"对上"+spec().name()+"，"+BossPattern.identity(spec().id()).counters();
            case 3->"即使魂力到了八十级，第七魂环没吸收也开不了真身。拿到第七环再发动，十五秒内攻击增幅二成。";
            default->(CombatInput.wid==0?"先在村里觉醒武魂。拿"+w+"举例，":"以"+w+"为例。")+"按 "+KeyCaps.label(DouluoUiClient.KEY_WUHUN)+" 开武魂，"+i+" 锁定，"+KeyCaps.name(client.options.attackKey)+" 普攻三段。"+style.lesson();
        };
        int amount=(int)min(message.length(),1+(Util.getMeasuringTimeMs()-start)/27);
        d.fill(196,47,509,143,0xff0c1d29);border(d,196,47,313,96,0xff385253);
        label(d,"沈砚",207,56,GOLD);
        txt(d,"第 "+(lesson+1)+" 札",475,57,DIM,.82f,true);
        paragraph(d,message.substring(0,amount),207,75,292,PAPER,5);
        click(196,47,313,96,()->start-=10000);
        for(int n=0;n<4;n++){
            int a=n;
            button(d,196+158*(n%2),151+30*(n/2),155,25,(n+1)+"    "+TOPICS[n],lesson==n,()->choose(a));
        }
        button(d,196,217,155,32,"去试手",true,()->tab(2));
        button(d,354,217,155,32,lesson==2?"看首领招式":"翻开 "+w,false,()->tab(lesson==2?3:1));
        if(lesson==2 && !mistake.isEmpty())txt(d,"沿用最近一次受击提示，可随时换首领查看。",202,255,DIM,.81f,false);
    }
    private void spirit(DrawContext d){
        var book=CombatBook.weapon(weapon);var style=SpiritStyle.of(weapon);
        for(int i=1;i<=16;i++){
            int n=i,x=14+(i-1)%4*44,y=46+(i-1)/4*55;
            boolean hot=over(x,y,43,53);
            if(hot || i==weapon){
                d.fillGradient(x,y,x+43,y+53,0x73193E45,0xDA255459);
                border(d,x,y,43,53,hot?GREEN:GOLD);
            }
            portrait(d,i,x+7,y+5,28);
            fit(d,CombatBook.weapon(i).name(),x+21,y+39,40,i==weapon?GOLD:hot?PAPER:DIM,.94f,true);
            if(lit(18+i))gem(d,x+35,y+6,2,GREEN);
            click(x,y,43,53,()->{weapon=n;slot=1;});
        }
        int x=201;
        fit(d,book.name(),x,49,97,style.accent(),1.35f,false);
        fit(d,AwakenScreen.school(weapon)+"    "+style.meter()+" "+style.limit()+" 层    "+(lit(18+weapon)?"已见证":"待见证"),307,51,200,DIM);
        String chain=style.first()+"   >   "+style.second()+"   >   "+style.third()+"   /   "+KeyCaps.name(client.options.sneakKey)+"+"+KeyCaps.name(client.options.attackKey)+"   "+style.finisher();
        fit(d,chain,x,72,306,GOLD);
        paragraph(d,style.lesson(),x,88,306,PAPER,2);
        fit(d,"起手 "+style.wind()+" 刻     距离 "+book.basic().reach()+" 格     普攻间隔 "+book.basic().ticks()+" 刻",x,117,306,DIM);
        for(int i=1;i<=10;i++){
            int n=i;
            button(d,x+(i-1)*31,134,28,21,i==7?"真":Integer.toString(i),slot==i,()->slot=n);
        }
        var skill=CombatBook.skill(weapon,slot);var budget=skill.damage();
        fit(d,"["+KeyCaps.label(KeyCaps.skill(slot))+"] "+skill.name(),x,165,122,GREEN);
        fit(d,"魂力 "+skill.mp()+"   冷却 "+seconds(skill.cdTicks())+" 秒   前摇 "+skill.startupTicks()+" 刻",329,165,178,PAPER);
        fit(d,"直伤  "+budget.perHit()+" × "+budget.hits()+"      持续  "+budget.dotPerSecond()+" × "+budget.dotSeconds()+" 秒     追击  "+skill.echo(),x,184,306,PAPER);
        fit(d,area(skill.geometry())+"     至多 "+skill.targetCap()+" 目标     次目标 "+skill.secondaryPct()+"%",x,203,306,DIM);
        paragraph(d,skill.effects(),x,221,306,0xb0d7cd,3);
    }
    static String seconds(int t){return t%20==0?Integer.toString(t/20):Float.toString(t/20f);}
    static String area(CombatBook.Area g){
        return switch(g.shape()){
            case "线","突" -> (g.shape().equals("线")?"直线":"突进")+"  长 "+g.length()+"  宽 "+(g.halfWidth()*2);
            case "点" -> "落点 "+g.reach()+" 格内   半径 "+g.radius();
            case "扇" -> "扇形 "+g.angleDeg()+"°   半径 "+g.radius();
            case "友" -> "友方 "+g.reach()+" 格内";
            case "链" -> "连锁 "+g.reach()+" 格   跳距 "+g.jumpRadius();
            case "锁" -> "锁定 "+g.reach()+" 格内";
            case "自" -> "自身";
            default -> (g.shape().equals("群")?"队伍":"周身")+" 半径 "+g.radius();
        };
    }
    private void updateDrill(){
        int now=lessonTime(),target=clock0+markAt;
        if(now<lastTick){resetRound();return;}
        if(pressed)guard.hold(now);
        if(buttonUntil>0 && now>=buttonUntil){guard.release(now);pressed=false;buttonUntil=0;}
        if(!once && now>=target){
            once=true;attempts++;
            var res=guard.resolve(target,kind,evade<=target && evade+EVADE_TICKS>target,true,false);
            boolean good=res!=Result.HIT;
            if(good){hits++;streak++;}else streak=0;
            verdict=res==Result.DODGE && preciseEvade(target-evade,kind)?"红招擦身  ·  实战可侧移反击":GuardRules.feedback(res,kind);
            verdictColor=good?GREEN:0xff9783;resultUntil=now+24;
        }
        if(now-clock0>=period){
            clock0=now;once=false;
            if(selection==1)kind=DRILL[attempts%DRILL.length];
        }
        frame=now-clock0;lastTick=now;
    }
    private void press(boolean dodge,boolean byMouse){
        updateDrill();
        int t=lessonTime();
        if(dodge){evade=t;guard.cancel();pressed=false;buttonUntil=0;}
        else if(!pressed){guard.press(t);pressed=true;if(byMouse)buttonUntil=t+4;}
    }
    private void training(DrawContext d){
        updateDrill();
        for(int i=0;i<4;i++){
            int n=i;
            button(d,17+99*i,49,93,23,LABEL[i],kind==i && selection==0,()->{kind=n;selection=0;resetRound();});
        }
        button(d,413,49,94,23,"混合试炼",selection==1,()->{selection=1;kind=DRILL[0];resetRound();});
        d.fillGradient(17,81,507,203,0xff081724,0xff162e36);
        int col=COLOR[kind];
        fit(d,"第 "+(attempts+(once?0:1))+" 招    "+(pressed?"持续格挡":lessonTime()-evade<EVADE_TICKS?"闪避中":"准备"),27,91,150,DIM);
        txt(d,"化解  "+hits+" / "+attempts+"    连续  "+streak,439,91,GREEN,.93f,true);
        int m=262;
        double v=max(0,(markAt-frame)/(double)markAt);
        int off=(int)(184*v);
        orbit(d,HALO,m,133,48,rotation(),0xFFFFFF);orbit(d,RING,m,133,52+(int)(v*42),-rotation(),col);
        for(int s=-1;s<=1;s+=2){
            d.fill(m+s*27,133,m+s*201,134,0xff45626a);
            d.fill(m+s*6,152,m+s*24,155,0xff3f9286);
            gem(d,m+s*off,133,5,col);
            d.fill(m+s*off-1,125,m+s*off+1,141,0xff000000|col);
        }
        BossRibbon.sign(d,m,133,kind,frame);
        txt(d,BossRibbon.advice(kind),m,164,col,1f,true);
        fit(d,verdict,m,184,460,lessonTime()<resultUntil?verdictColor:PAPER,1,true);
        String g=key(CombatInput.block,"左 Alt"),r=key(CombatInput.dodge,"V");
        button(d,19,211,155,24,"["+g+"]  防御 / 弹刀",pressed,()->press(false,true));
        button(d,185,211,154,24,"["+r+"]  闪避",lessonTime()-evade<6,()->press(true,true));
        button(d,350,211,155,24,"重来",false,this::resetRound);
        fit(d,"绿线为最后 4 刻。长按持续挡，松开再按可接下一刀。这里使用演练计时，实战由世界判定。",21,249,484,DIM);
    }
    private static boolean collected(int i){return lit(SpiritHonors.medalBit(i));}
    private int shelf(){return (enemy-1)/15;}
    private void turnShelf(int delta){enemy=1+15*Math.floorMod(shelf()+delta,3);move=0;}
    private void paging(DrawContext d,int x,int y){
        button(d,x,y,24,19,"‹",false,()->turnShelf(-1));
        txt(d,(shelf()+1)+" / 3",x+50,y+6,DIM,.93f,true);
        button(d,x+77,y,24,19,"›",false,()->turnShelf(1));
    }
    private void foeMenu(DrawContext d){
        int first=1+15*shelf();
        for(int i=first;i<first+15 && i<=SpiritHonors.ENCOUNTERS;i++){
            int n=i;int x=15+(i-first)%2*82,y=45+(i-first)/2*25;
            button(d,x,y,79,22,CombatBook.enemy(SpiritHonors.encounter(i)).name(),i==enemy,()->{enemy=n;move=0;});
            if(collected(i))gem(d,x+72,y+4,2,GOLD);
        }
        paging(d,44,247);
    }
    private void boss(DrawContext d){
        foeMenu(d);
        var e=spec();var identity=BossPattern.identity(e.id());var rite=EncounterPhase.LIST.get(e.id());
        int x=191;
        var image=PortraitLibrary.resolve(e.name(),e.name());
        if(image!=null)image(d,image,x,46,28,23);
        else orbit(d,SEAL,x+14,57,26,rotation(),identity.tint());
        fit(d,e.name(),x+33,51,103,identity.tint(),1.25f,false);
        var trial=CombatBook.trial(e.id());
        fit(d,trial!=null && trial.survival()?"生存 60 秒   ·   不可击杀":"参考 "+e.refLevel()+" 级    单人总生命 "+e.hp(),332,53,174,PAPER);
        paragraph(d,identity.counters(),x,74,314,DIM,2);
        if(rite!=null)fit(d,rite.first()+" / "+rite.second()+"   "+rite.task(),x,104,313,GOLD);
        else if(e.domainRadius()<=0)fit(d,identity.title()+"    普攻距离 "+e.reach()+"    基准 "+e.basicPct()+"%",x,104,311,GOLD);
        else fit(d,"普攻距离 "+e.reach()+"    领域  "+e.domainName()+"   半径 "+e.domainRadius(),x,104,311,GOLD);
        for(int i=0;i<e.moves().length;i++){
            int n=i;
            int width=min(53,314/e.moves().length);
            button(d,x+i*width,124,width-4,22,Integer.toString(i+1),i==move,()->move=n);
        }
        var skill=e.moves()[move];int kind=BossPattern.kind(e.id(),move);
        BossRibbon.sign(d,x+6,164,kind,0);
        fit(d,skill.name(),x+20,160,147,PAPER);
        fit(d,skill.hits()==0?"护体":BossRibbon.advice(kind),436,160,139,COLOR[kind],1,true);
        fit(d,area(skill.geom())+"    前摇 "+skill.lockTicks()+" 刻    "+skill.hits()+" 段    后摇 "+skill.endLagTicks()+" 刻",x,183,310,DIM);
        fit(d,"基准生命占比 "+skill.pct()+"%    冷却 "+seconds(skill.cdTicks())+" 秒  "+(skill.rageOnly()?"狂暴后":"")+"",x,202,312,DIM);
        paragraph(d,trial==null?skill.effects():"任务由副本判定。"+(trial.survival()?"存活通关留念，不触发处决。":"首胜可收藏纪念摆件，正常掉落保留。"),x,221,308,GREEN,3);
    }
    private void honors(DrawContext d){
        int badges=Long.bitCount(earned & 65534L)+Long.bitCount(earned>>>35);
        txt(d,"过 关 留 念",20,52,GOLD,1.3f,false);
        label(d,badges+" / 35",111,54,PAPER);paging(d,159,48);
        fit(d,"手札  "+Long.bitCount(earned)+" / 55   ·   首胜留念，正常掉落照旧",273,53,233,GREEN);
        int first=1+shelf()*15;
        for(int i=first;i<first+15 && i<=SpiritHonors.ENCOUNTERS;i++){
            int x=19+(i-first)%5*58,y=77+(i-first)/5*49,n=i;
            int hue=BossPattern.identity(SpiritHonors.encounter(i)).tint();
            boolean hot=over(x,y,53,44);
            d.fill(x,y,x+53,y+44,hot?0xF72A555A:collected(i)?0xff1d3740:INK);
            border(d,x,y,53,44,hot?GREEN:i==enemy?GOLD:LINE);
            if(collected(i)||i==enemy||hot)d.drawItem(new ItemStack(SpiritHonors.MEDALS[i]),x+19,y+6);
            else orbit(d,RING,x+26,y+14,22,0,0x41626C);
            String foe=CombatBook.enemy(SpiritHonors.encounter(i)).name();
            txt(d,foe,x+26,y+29,collected(i)?hue:DIM,min(.72f,49f/max(1,textRenderer.getWidth(foe))),true);
            click(x,y,53,44,()->{enemy=n;move=0;});
        }
        var item=new ItemStack(SpiritHonors.MEDALS[enemy]);
        d.fill(315,77,506,219,0xff10232d);border(d,315,77,191,142,0xff4c5c55);
        orbit(d,HALO,410,111,68,rotation(),0xFFFFFF);
        var m=d.getMatrices();m.push();m.translate(394,95,0);m.scale(2,2,1);d.drawItem(item,0,0);m.pop();
        String title=item.getName().getString();
        txt(d,title,410,147,GOLD,min(1.07f,180f/max(1,textRenderer.getWidth(title))),true);
        fit(d,(collected(enemy)?"已获得  ·  ":"未获得  ·  ")+spec().name(),410,166,180,collected(enemy)?GREEN:DIM,1,true);
        button(d,331,187,160,23,"查看招式",false,()->tab(3));
        for(int i=0;i<4;i++){
            int x=23+i*75;gem(d,x,237,3,lit(EXTRAS[i])?GOLD:0x556267);txt(d,MARKS[i],x+7,233,DIM,.8f,false);
        }
        for(int i=1;i<=16;i++){
            int x=19+(i-1)*30;
            button(d,x,247,27,18,lit(18+i)?"✓":Integer.toString(i),lit(18+i),selectWeapon(i));
        }
        txt(d,"武魂见证  "+Long.bitCount((earned>>>19)&65535L)+" / 16",410,233,DIM,.9f,true);
    }
    @Override public boolean mouseScrolled(double x,double y,double amount){
        clearHits();
        if(page>=3)turnShelf(amount>0?-1:1);else next(amount>0?-1:1);
        return true;
    }
    private Runnable selectWeapon(int n){return ()->{weapon=n;slot=1;tab(1);};}
    private boolean matches(KeyBinding key,int code,int scan,int fallback){return KeyCaps.keyboard(key,code,scan);}
    @Override public boolean keyPressed(int code,int scan,int mods){
        if(code==GLFW.GLFW_KEY_ESCAPE){close();return true;}
        if(page==2){
            if(matches(CombatInput.block,code,scan,GLFW.GLFW_KEY_LEFT_ALT)){press(false,false);return true;}
            if(matches(CombatInput.dodge,code,scan,GLFW.GLFW_KEY_V)){press(true,false);return true;}
        }
        if(code==GLFW.GLFW_KEY_TAB){tab(page+(hasShiftDown()?-1:1));return true;}
        if(code==GLFW.GLFW_KEY_LEFT || code==GLFW.GLFW_KEY_RIGHT){next(code==GLFW.GLFW_KEY_LEFT?-1:1);return true;}
        if(code>=GLFW.GLFW_KEY_1 && code<=GLFW.GLFW_KEY_4 && page==0){choose(code-GLFW.GLFW_KEY_1);return true;}
        if(code==GLFW.GLFW_KEY_ENTER && page==0){tab(2);return true;}
        if(matches(CombatInput.lesson,code,scan,GLFW.GLFW_KEY_H)){CombatInput.consumeJournalKey();close();return true;}
        return super.keyPressed(code,scan,mods);
    }
    @Override public boolean mouseClicked(double x,double y,int button){
        // Primary clicks belong to buttons. Outside a button the drill can also use them.
        if(page==2 && (button>=2 || !overControl(x,y,button))){
            if(KeyCaps.mouse(CombatInput.block,button)){press(false,false);return true;}
            if(KeyCaps.mouse(CombatInput.dodge,button)){press(true,false);return true;}
        }
        if(button>=2 && KeyCaps.mouse(CombatInput.lesson,button)){CombatInput.consumeJournalKey();close();return true;}
        return super.mouseClicked(x,y,button);
    }
    @Override public boolean mouseReleased(double x,double y,int button){
        if(page==2 && pressed && KeyCaps.mouse(CombatInput.block,button)){
            updateDrill();pressed=false;guard.release(lessonTime());return true;
        }
        return super.mouseReleased(x,y,button);
    }
    @Override public boolean keyReleased(int code,int scan,int mods){
        if(page==2 && matches(CombatInput.block,code,scan,GLFW.GLFW_KEY_LEFT_ALT)){
            updateDrill();pressed=false;guard.release(lessonTime());return true;
        }
        return super.keyReleased(code,scan,mods);
    }
}
