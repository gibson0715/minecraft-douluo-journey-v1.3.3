package com.douluo.ui;

import java.util.*;
import net.minecraft.util.math.*;
import static java.lang.Math.*;

public final class CombatChecks {
    static int checks;
    static void check(boolean ok,String msg){if(!ok)throw new AssertionError(msg);checks++;}
    static final Vec3d ORIGIN=Vec3d.ZERO,FORWARD=new Vec3d(0,0,1),EYE=new Vec3d(0,1.62,0);
    static final UUID ONE=new UUID(811,2);
    static boolean test(CombatBook.Area g,Box b){
        return StrikeArea.touches(g,ORIGIN,EYE,new Vec3d(0,.67,g.length()),FORWARD,ONE,ONE,b);
    }
    static Box foot(double x,double y,double z){return new Box(x-.3,y,z-.3,x+.3,y+1.8,z+.3);}
    static void beams(){
        var beam=CombatBook.skill(2,5).geometry();
        check(beam.line() && beam.length()==16 && beam.halfWidth()==2,"雷霆龙首尺寸");
        for(double z:new double[]{.3,.7,2,4,8,12,15.9,16.25}){
            for(double x:new double[]{-2.29,-1.9,0,2.29})check(test(beam,foot(x,0,z)),"应在光束内");
            check(!test(beam,foot(2.31,0,z)),"擦线外");
        }
        check(!test(beam,foot(0,0,16.31)),"末端外");
        check(!test(beam,foot(0,0,-1)),"身后");
        check(!test(beam,foot(0,4,5)),"过高");
        check(DragonSweep.contact(EYE,FORWARD,1.99,foot(0,0,2.31))==null,"被墙截断");
        check(DragonSweep.contact(EYE,FORWARD,2.01,foot(0,0,2.3))!=null,"墙前");
        var dir=new Vec3d(0,.6,.8);
        check(DragonSweep.contact(EYE,dir,16,foot(0,7.21,8.1))!=null,"仰射");
        check(DragonSweep.contact(EYE,FORWARD,0,foot(0,0,0))==null,"零长度");
        for(int yaw=0;yaw<360;yaw+=3){
            var f=StrikeArea.flatFromYaw(yaw);
            var mid=EYE.add(f.multiply(13));
            check(DragonSweep.contact(EYE,f,16,Box.of(mid,.2,.2,.2))!=null,"旋转光束");
            check(DragonSweep.contact(EYE,f,16,Box.of(mid.add(f.z*2.5,0,-f.x*2.5),.2,.2,.2))==null,"旋转范围外");
        }
    }
    static void edges(){
        check(Fighter.nextChain(23,1,2,0)==1,"第二个不同技能立即生效");
        check(Fighter.nextChain(80,5,7,3)==3,"第四层开始封顶");
        check(Fighter.nextChain(81,5,7,3)==0,"超时清除");
        check(Fighter.nextChain(59,3,3,1)==0,"重复技能不吃连携");
        check(Fighter.nextChain(0,0,1,0)==0,"没有前招");
        var dir=new Vec3d(1,0,1).normalize();
        var box=new Box(5.8,-.3,4,6.8,.3,6);
        check(DragonSweep.contact(ORIGIN,dir,sqrt(50),1,box)==null,"斜射平头外的角不应蹭伤");
        var ok=DragonSweep.contact(ORIGIN,dir,sqrt(50),sqrt(1.28),box);
        check(ok!=null && abs(ok.x-5.8)<1.e-6 && abs(ok.z-4.2)<1.e-6,"斜射平头相切");
        var behind=new Box(-1.4,-.2,-.5,-.8,.2,1.1);
        check(DragonSweep.contact(ORIGIN,dir,16,1,behind)==null,"发射端外的角");
        check(DragonSweep.contact(ORIGIN,dir,16,1.14,behind)!=null,"贴身反斜侧切");
        check(DragonSweep.contact(ORIGIN,ORIGIN,16,1,foot(0,0,0))==null,"方向为零");
        check(DragonSweep.contact(ORIGIN,FORWARD,16,-1,foot(0,0,0))==null,"负宽度");
        check(StrikeArea.sector(ORIGIN,FORWARD,5,90,new Box(2.2,0,1,3,1,2.2),.5)!=null,"扇边压角");
        check(StrikeArea.sector(ORIGIN,FORWARD,5,90,new Box(2.21,0,1,3,1,2.2),.5)==null,"扇边之外");
        check(StrikeArea.sector(ORIGIN,FORWARD,3,90,new Box(2.2,0,1,3,1,2.2),.5)==null,"端点离开扇边半径");
        check(StrikeArea.sector(ORIGIN,FORWARD,6,88,new Box(3.2,0,-1,3.6,1,3.5),.5)!=null,"细长武器碰撞盒探入扇区");
        check(StrikeArea.sector(ORIGIN,FORWARD,6,270,foot(0,0,-3),.5)==null,"大扇背后未覆盖");
        check(StrikeArea.sector(ORIGIN,FORWARD,6,360,foot(0,0,-3),.5)!=null,"全圆背后");
        var fuzz=new Random(981204);
        for(int i=0;i<5000;i++){
            var f=new Vec3d(fuzz.nextDouble()*2-1,fuzz.nextDouble()*2-1,fuzz.nextDouble()*2-1).normalize();
            double length=1+fuzz.nextDouble()*16, r=.3+fuzz.nextDouble()*2.7;
            var mid=f.multiply((length+4)*fuzz.nextDouble()-2)
                .add(fuzz.nextDouble()*6-3,fuzz.nextDouble()*6-3,fuzz.nextDouble()*6-3);
            var b=Box.of(mid,.2+fuzz.nextDouble()*2,.2+fuzz.nextDouble()*4,.2+fuzz.nextDouble()*1.6);
            var q=DragonSweep.contact(ORIGIN,f,length,r,b);
            if(q!=null){
                double z=f.dotProduct(q);
                check(z>=-1.e-6 && z<=length+1.e-6 && b.expand(1.e-6).contains(q)
                    && q.squaredDistanceTo(f.multiply(z))<=r*r+1.e-6,"光束接触点必须同时落在盒与有界柱内");
            }else{
                // Any single valid witness disproves a rejection.
                boolean found=false;
                for(int a=0;a<27;a++){
                    var v=new Vec3d(b.minX+b.getXLength()*(a%3)/2,b.minY+b.getYLength()*(a/3%3)/2,b.minZ+b.getZLength()*(a/9)/2);
                    double z=f.dotProduct(v);
                    if(z>=0 && z<=length && v.squaredDistanceTo(f.multiply(z))<r*r-1.e-6)found=true;
                }
                check(!found,"倾斜光束不能漏掉盒内确定命中点");
            }
        }
    }
    static void geometry(){
        Set<String> shapes=new HashSet<>();
        for(int w=1;w<=16;w++)for(int i=1;i<=10;i++){
            var s=CombatBook.skill(w,i);
            var g=s.geometry();shapes.add(g.shape());
            check(s.mp()>0 && s.cdTicks()>0 && s.startupTicks()>0 && s.targetCap()>0,s.id());
            if(s.damage().hits()<=0)continue;
            check(s.damage().perHit()>0 && s.damage().full()>=s.damage().perHit(),s.id()+" damage");
            check(!Set.of("自","群","友").contains(g.shape()),s.id()+" no enemy shape");
            if(g.line())check(test(g,foot(0,0,.56)),s.id()+" short");
            if(g.shape().equals("扇")){
                check(test(g,foot(0,0,g.radius())),s.id()+" arc end");
                check(!test(g,foot(0,0,-g.radius()-1)),s.id()+" behind");
            }
        }
        check(shapes.size()==10,"shape count");
        int total=0;
        var keys=new TreeSet<>(BossPattern.IDENTITIES.keySet());
        var indices=new HashSet<Integer>();
        for(var t:CombatBook.trials()){
            check(keys.add(t.key()),"trial keys");
            check(t.scene().number()>15 && t.scene().number()<=35,"trial numbers");
            check(t.survival()==t.key().equals("trial_19"),"survival mode");
            check(t.scene().number()==BossPattern.identity(t.key()).number(),"trial index");
        }
        check(keys.size()==35,"encounter count");
        for(var k:keys){
            int number=BossPattern.identity(k).number();
            check(indices.add(number),"duplicate index");
            check(number>0 && number<=35,"invalid entry");
            var e=CombatBook.enemy(k);
            check(e!=null && e.moves().length==BossPattern.identity(k).colors().length(),k);
            check(CombatBook.bossHp(e,e.refLevel(),1,0)==e.hp(),k+" solo entry");
            check(CombatBook.bossHp(e,e.refLevel(),2,1)>e.hp(),k+" party");
            var phase=EncounterPhase.LIST.get(k);
            if(phase!=null)check(phase.firstHp(e.hp())<e.hp() && phase.firstHp(e.hp())>0,k+" bars");
            for(int i=0;i<e.moves().length;i++){
                total++;
                var m=e.moves()[i];
                check(m.totalTicks()>=m.lockTicks()+max(0,m.hits()-1)*m.intervalTicks(),m.key()+" timing");
                for(int n=0;n<m.hits();n++){
                    var zone=BossPattern.zone(e,i,n,ORIGIN,FORWARD,new Vec3d(0,0,7),m.geom().length());
                    check(!zone.contains(zone.center().add(0,3,0)),m.key()+" above");
                    check(!zone.contains(zone.center().add(0,0,100)),m.key()+" far");
                    boolean any=false;
                    for(int a=-12;a<=12;a++)for(int b=-12;b<=12;b++){
                        var pos=zone.at(a*.7,b*.7);
                        boolean inside=zone.contains(pos);
                        if(inside)any=true;
                        check(inside==zone.local(a*.7,b*.7),m.key()+" basis");
                    }
                    check(any,m.key()+" never hits");
                }
            }
            for(int form=0;form<(phase==null?1:2);form++){
                String model=k+(form==1?"_2":"");var rig=BodyRig.get(model);
                check(rig!=null,model+" missing");
                for(int move=-7;move<e.moves().length;move++){
                    int end=move>=0?e.moves()[move].totalTicks():80;
                    for(int t:new int[]{0,end/4,end/2,end*3/4,end}){
                        var parts=rig.frame(ORIGIN,FORWARD,move,t,end);
                        check(!parts.isEmpty() && parts.size()<=30,model+" count");
                        for(Box v:parts)check(v.getAverageSideLength()>0 && v.getCenter().length()<16,model+" bad body");
                    }
                }
            }
        }
        check(total==81,"encounters "+total);
        var swirl=BossPattern.zone(CombatBook.enemy("trial_11"),-2,0,ORIGIN,FORWARD,FORWARD,0);
        check(!swirl.contains(FORWARD.multiply(2.49)) && swirl.contains(FORWARD.multiply(2.50)),"虎鲸内圈");
        var whale=CombatBook.enemy("deep_sea_whale");
        for(int i=0;i<=1;i++){
            var sea=BossPattern.zone(whale,2,i,ORIGIN,FORWARD,FORWARD,26);
            check(!sea.contains(new Vec3d(1.49,0,8))&&!sea.contains(new Vec3d(-1.49,0,8)),"水道");
            check(sea.contains(new Vec3d(i==0?-1.5:1.5,0,8)),"海啸内界");
        }
        var ice=BossPattern.zone(CombatBook.enemy("ice_scorpion"),1,0,ORIGIN,FORWARD,FORWARD,0);
        check(!ice.contains(new Vec3d(1.5,0,1.22))&&ice.contains(new Vec3d(1.5,0,1.28)),"冰缝");
    }
    static void ageClocks(){
        double lastGround=0,lastBody=0,lastPull=0;
        for(int y=1;y<=1000000;y++){
            double g=RingTiming.loose(y),b=RingTiming.worn(y,false),p=RingTiming.pull(y,false);
            if(g<=lastGround || b<=lastBody || p<=lastPull)throw new AssertionError("non-monotone clock at "+y);
            lastGround=g;lastBody=b;lastPull=p;
        }
        check(RingTiming.worn(Integer.MAX_VALUE,false)<RingTiming.worn(0,true),"神赐亮环最慢");
        check(RingTiming.pull(Integer.MAX_VALUE,false)<RingTiming.pull(0,true),"神赐牵引最慢");
        check(RingTiming.loose(98987)>RingTiming.loose(10254),"同阶年份渐变");
        double[] onset=new double[10],travel=new double[10];
        int[] yrs={9769,8769,9569,56791,98651,67531,98531};
        double end=RingTiming.plan(yrs,7,false,onset,travel);
        check(end>73.8 && end<74,"七杀剑七环实际时长");
        for(int variant=0;variant<512;variant++){
            int[] custom=new int[9];
            for(int i=0;i<9;i++)custom[i]=(variant&(1<<i))==0?1:Integer.MAX_VALUE;
            double duration=RingTiming.plan(custom,10,true,onset,travel);
            check(duration<154,"自定义年份上限");
            int[] standard=custom.clone();
            for(int i=0;i<9;i++)standard[i]=Math.min(standard[i],1_000_000);
            check(RingTiming.plan(standard,10,true,new double[10],new double[10])<144,"百万年内含神赐时长上限");
            for(int i=1;i<10;i++){
                check(onset[i]>onset[i-1] && onset[i]+travel[i]>onset[i-1]+travel[i-1]+2.49,"不得超越前环");
                if(i<9 && custom[i]==custom[i-1])check(travel[i]==travel[i-1],"同年同速");
            }
        }
        for(int tick=0;tick<=72;tick++)for(int slot=0;slot<10;slot++){
            double t=tick+.23;
            double base=RingTiming.plane(0,t,140,11,t+24,-1,false,false,0);
            double rest=RingTiming.plane(slot,t,40,35,t+24,-1,false,false,0);
            check(base==rest,"每枚被动环必须同高");
            check(Math.abs(RingTiming.plane(slot,t,-21,35,-80,t+5,false,true,0)-.068)<1e-8,"打断起势不遮预警");
            check(RingTiming.plane(slot,t,41,35,70,61,false,true,1)<.30,"战中只抬施法环");
            check(RingTiming.plane(slot,t,44,35,64,53,true,true,1)<=.100001,"第一人称上限");
        }
        check(RingTiming.height(64.06,65.02,4,98000)==64.06,"魂兽原地聚光");
        check(Math.abs(RingTiming.height(64.06,65.02,100,98000)-65.02)<1e-6,"魂兽升起高度");
    }
    static void mixedFields(){
        Vec3d point=new Vec3d(0,0,15);
        for(int code:new int[]{1301,1305,1308,1309,1401,1402,1405,1501,1505,1508}){
            var g=CombatBook.skill(code/100,code%100).geometry();
            var lock=new StrikeArea(g,ORIGIN,EYE,point,FORWARD,ONE);
            check(lock.inBenefitArea(code,ONE,point.add(1.75,0,0),foot(1.75,0,15)),"follow moving ally "+code);
            check(!lock.inBenefitArea(code,ONE,new Vec3d(0,0,g.reach()+1),foot(0,0,g.reach()+1)),"no out-of-reach assist "+code);
            if(g.radius()==0)check(!lock.inBenefitArea(code,new UUID(2,3),point,foot(0,0,15)),"single recipient "+code);
        }
        for(int code:new int[]{603,709,1010,1406,1408,1610}){
            var area=CombatBook.skill(code/100,code%100).geometry();
            var path=new StrikeArea(area,ORIGIN,EYE,point,FORWARD,null);
            check(StrikeArea.supportsAtImpact(code) && area.ground(),"impact support "+code);
            check(point.equals(path.benefitCenter()),"ground center "+code);
            check(path.inBenefitArea(code,ONE,point,foot(0,0,15)),"ally at target "+code);
            check(path.inBenefitArea(code,ONE,point.add(area.radius()+.24,0,0),foot(area.radius()+.24,0,15)),"ally at rim "+code);
            check(!path.inBenefitArea(code,ONE,ORIGIN,foot(0,0,0)),"no free heal at cast origin "+code);
            check(!path.inBenefitArea(code,ONE,point.add(0,6,0),foot(0,6,15)),"no heal one floor above "+code);
        }
        var g=CombatBook.skill(6,10).geometry();
        var path=new StrikeArea(g,ORIGIN,EYE,point,FORWARD,null);
        check(path.inBenefitArea(610,ONE,new Vec3d(16,0,0),foot(16,0,0)),"beam team cleanse off-axis");
        check(!path.inBenefitArea(610,ONE,new Vec3d(27,0,0),foot(27,0,0)),"beam cleanse limited to 26");
        var ids=new HashSet<ElementSystem.PulseKey>();
        for(int source:new int[]{ElementSystem.RING_SOURCE,ElementSystem.BASIC_SOURCE,309,301})
            ids.add(new ElementSystem.PulseKey(ONE,new UUID(154,3),CombatEvents.BURN,source));
        check(ids.size()==4,"ring, combo and independent skill burns coexist");
    }

    static void mitigation(){
        var slow=new CombatBalance.Debuffs();
        slow.apply(10,80,.32);slow.apply(36,96,.09);
        check(slow.amount(50)==.32,"a weak application does not erase a strong one");
        check(!slow.expired(90) && slow.amount(90)==.09,"the surviving effect resumes");
        check(slow.expired(132) && slow.amount(132)==0,"no lingering effect");
        check(CombatBalance.shatter(0,62)==0 && CombatBalance.shatter(4.96,62)==8 &&
                CombatBalance.shatter(16,62)==16,"ward conversion brackets");
        check(Math.abs(CombatBalance.attack(.20,0,true)/CombatBalance.attack(.20,0,false)-1.30)<1.e-6,"divine");
        check(CombatBalance.weakness(.11,1)==.11 && CombatBalance.weakness(.07,2)==.12,"weakness cap");
        check(CombatBalance.protection(0)==0 && CombatBalance.protection(16)==.20,"protection cap");
        for(int level:new int[]{1,20,40,60,80,99}){
            for(int armor:new int[]{0,8,16,28,40}){
                double previous=10000;
                for(int i=0;i<=20;i++){
                    double skill=CombatBalance.incomingResistance(i*.01,1,.2,false);
                    double dot=CombatBalance.incomingResistance(i*.01,1,.2,true);
                    double damage=CombatBook.incoming(level,14,3,armor,skill)*(1-CombatBalance.protection(i));
                    check(damage>0 && damage<=previous,"armor monotonic");
                    check(dot>=skill && dot<=.40,"periodic mitigation cap");
                    previous=damage;
                }
            }
        }
    }
    public static void main(String[] args){
        mitigation();
        check(RingTiming.tapped(true,false,false),"快点后同一帧松开也触发");
        check(RingTiming.tapped(false,true,false),"按下时无需等待长按");
        check(!RingTiming.tapped(true,true,true),"长按时系统重复信号不能入定");
        check(!RingTiming.tapped(false,true,true),"停稳后不能把旧的按住算作确认");
        check(!RingTiming.tapped(false,false,true),"松开不会结束跟随");
        check(!RingTiming.tapped(false,false,false),"闲置不自动入定");
        check(RingTiming.tapped(true,true,false),"松开后再点才确认");
        check(!CombatBook.unlocked(10,9,4,0),"nine rings are not a divine skill");
        check(CombatBook.unlocked(10,9,4,1),"completed ritual opens the tenth slot");
        check(!CombatBook.unlocked(7,8,0,0),"missing seventh ring");
        check(CombatBook.unlocked(7,7,4,0),"seventh ring enables the form");
        check(ArenaParty.matches(true,5,5) && !ArenaParty.matches(true,4,5)
            && !ArenaParty.matches(false,5,5) && !ArenaParty.matches(true,0,0),"party round continuity");
        check(ArenaParty.needsLift(26,118) && !ArenaParty.needsLift(118,118)
            && !ArenaParty.needsLift(26,26),"restore only a missed transition");
        ageClocks();
        beams();edges();geometry();mixedFields();
        System.out.println("PASS "+checks+" combat assertions across 160 skills, 81 boss moves & 39 rigs");
    }
}
