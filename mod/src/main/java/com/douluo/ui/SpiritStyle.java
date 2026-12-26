package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Vec3d;
import java.util.Comparator;

import static com.douluo.ui.CombatEvents.*;

/** Per-spirit left-click grammar. A finisher requires a confirmed hit and a full meter. */
public record SpiritStyle(String meter,int limit,String first,String second,String third,String finisher,
                          String lesson,int wind,int arc,int accent) {
    private static final SpiritStyle[] STYLES={null,
        new SpiritStyle("锤势",3,"拦腰抡","横步挑","旋身砸","叠浪崩","抡锤命中积势。满势重砸震地，圈内破韧，侧敌承受半伤。",7,116,0xE9A548),
        new SpiritStyle("电荷",3,"探爪","双臂绞","龙首撞","逆鳞引雷","前爪挂电，追打带电目标充能更快。满电重击借敌人再跳两次。",4,64,0x46BBFF),
        new SpiritStyle("火羽",4,"振翅","掷羽","双羽剪","涅槃回焰","隔空放羽，追打燃烧目标多得一羽。重击引燃周围并回收生命。",4,0,0xFF6224),
        new SpiritStyle("虎魄",4,"左拳","沉肩","虎尾摆","白虎镇岳","正面架住攻击也积虎魄。满魄重击取得临时血，吸引近敌。",5,96,0xFFE1A2),
        new SpiritStyle("剑意",3,"平刺","返撩","截月","一线天","刺中刻印，返撩收势。满剑意重击穿线破韧，完美弹刀直接蓄满。",4,58,0x95E3FF),
        new SpiritStyle("圣辉",3,"举锋","展翼","裁落","羽轮庇护","普攻与净化蓄光。蓄满挥出光轮，净化身边队友并赋予临时血。",5,92,0xFFDA65),
        new SpiritStyle("藤结",3,"抽藤","绞腕","藤刺","千藤回扣","甩藤给敌人打结。重击收拢缠藤的小怪，根须不移动首领。",5,0,0x57EFB4),
        new SpiritStyle("毒囊",3,"探信","投毒","毒牙合","凝碧","先挂毒再追击。满囊重击消耗毒标，凝固小怪并削弱敌方输出。",4,0,0x97EB49),
        new SpiritStyle("影爪",3,"低掠","反挠","双爪穿","影袭折返","背击额外积爪。重击后借力侧退并短暂加速，绕背换位。",3,75,0xB689FF),
        new SpiritStyle("花瓣",5,"拈花","回旋瓣","散金","万蕊归心","飞瓣连续命中逐次绽放。满瓣重击聚怪，花心回一小段魂力。",4,0,0xFFCC43),
        new SpiritStyle("蛛丝",3,"投丝","交织","毒针","噬魂结网","第一针牵丝，第三针回血。重击抽取带印目标生命并封住行动。",5,0,0xC08AFF),
        new SpiritStyle("鬼步",3,"掠影","肘击","抹喉","幽门换位","擦过攻击可蓄鬼步。重击使近敌短暂失去索敌，再安全地侧移。",3,70,0x84A6E5),
        new SpiritStyle("棱光",3,"折光","分棱","合塔","宝光折射","旋塔攻击积棱光。重击把折射光送给附近同伴，短时增伤。",4,0,0x75E7F4),
        new SpiritStyle("心蕊",3,"启蕊","引露","芳华","九心归露","放花针，第三针治疗最低血量的队友。重击开花群疗。",4,0,0xFF95BE),
        new SpiritStyle("食气",3,"抛掷","弹挑","回旋抛","开席","远掷积食气。满层重击给队友补蓝并让全队回魂两秒。",4,0,0xFF9C56),
        new SpiritStyle("腾势",4,"垫步踢","回旋蹬","倒钩","柔骨摔","膝撞接腾空倒钩。满势重击挑起小怪，对首领转成破韧。",3,80,0xFF9AC9)
    };
    public static SpiritStyle of(int wid){ return STYLES[wid]; }
    public String action(int step){return switch(step){case 1->first;case 2->second;case 3->third;default->finisher;};}
    static void defend(Fighter f,boolean perfect,boolean evaded){
        if(f.wid<1 || f.wid>16)return;
        if(perfect)f.charge(f.wid==5?3:f.wid==1||f.wid==4?2:1);
        else if(evaded && (f.wid==9 || f.wid==12 || f.wid==16))f.charge(1);
        else if(!evaded && f.wid==4)f.charge(1);
        if(perfect && f.wid==6)SkillEffects.cleanse(f.player,1);
        if(perfect && f.wid==13)f.addMana(3);
    }
    static double reach(int wid,boolean form,boolean charged) {
        if(wid==5 && (charged || form))return form?8:6;
        if(wid==16 && form)return 6;
        return CombatBook.weapon(wid).basic().reach();
    }
    static double ratio(int w,int step,boolean heavy,boolean full) {
        if(full)return switch(w) {case 1,5,16->1.88;case 2,7,10->1.38;case 13,14,15->1.24;default->1.67;};
        if(heavy)return 1.32;
        double accent=switch(w){case 1,3,4,16 ->.24;case 2,8,9,11,12->.11;default->.16;};
        return step==3?1+accent:1-accent*.5;
    }
    static void confirmed(Fighter f,LivingEntity enemy,int step,boolean charged,double damage) {
        ServerPlayerEntity p=f.player;
        boolean marked=ElementSystem.marked(p,enemy,f.wid);
        boolean form=inForm(p);
        if(!charged)f.charge(1);
        switch(f.wid){
            case 1 -> {
                if(charged){ cleave(p,enemy,4.6,damage*.5); push(p,enemy,1.6); }
                BossBattle.poise(enemy,charged?26:step==3?7:3);
            }
            case 2 -> {
                if(marked && !charged)f.charge(1);
                ElementSystem.mark(p,enemy,2,form?200:120);
                if(charged)ElementSystem.chain(p,enemy,damage*.5,form?3:2);
            }
            case 3 -> {
                if(!charged && ElementSystem.affected(enemy,BURN))f.charge(1);
                if(charged){
                    ElementSystem.periodic(p,enemy,damage*.11,3,BURN);
                    for(LivingEntity other:near(p,enemy,3.5,3))ElementSystem.periodic(p,other,damage*.1,3,BURN);
                    heal(p,.05);
                }
            }
            case 4 -> {
                if(f.bonus("claw")>0)BossBattle.poise(enemy,4);
                if(charged){ f.shield(.12,70); SkillEffects.taunt(p,enemy,60); f.surgeUntil=Math.max(f.surgeUntil,f.now()+40); }
            }
            case 5 -> {
                if(step==1 || form)ElementSystem.mark(p,enemy,5,form?200:120);
                if(charged){BossBattle.poise(enemy,marked?28:18);f.addMana(3);}
            }
            case 6 -> {
                if(charged)for(ServerPlayerEntity a:party(p,7)){
                    SkillEffects.cleanse(a,1); fighter(a).shield(.08,60);
                }
            }
            case 7 -> {
                ElementSystem.mark(p,enemy,7,120);
                if(charged)for(LivingEntity e:nearIncluding(p,enemy,4.5,5)){
                    SkillEffects.pull(e,enemy.getPos(),1.2);
                    SkillEffects.root(e,16,13);
                }
            }
            case 8 -> {
                if(charged){
                    if(marked)SkillEffects.root(enemy,20,18);
                    ElementSystem.weaken(enemy,.12,80); ElementSystem.clearMark(p,enemy,8);
                }else ElementSystem.mark(p,enemy,8,120);
                if(form && marked)BossBattle.poise(enemy,3);
            }
            case 9 -> {
                if(SkillEffects.behind(p,enemy)){
                    if(!charged)f.charge(1);if(form)BossBattle.poise(enemy,6);
                }
                if(charged){ SkillEffects.step(p,-1.6,1.45);SkillEffects.speed(p,.24,40); }
            }
            case 10 -> {
                if(!charged && step==3)f.charge(1);
                ElementSystem.mark(p,enemy,10,form?200:120);
                if(charged){
                    for(LivingEntity e:near(p,enemy,5,5))SkillEffects.pull(e,enemy.getPos(),2);
                    f.addMana(5);
                }
            }
            case 11 -> {
                if(marked && charged){ heal(p,.07);SkillEffects.root(enemy,18,17); }
                if(step==1 || form)ElementSystem.mark(p,enemy,11,120);
                if(step==3)heal(p,.013);
            }
            case 12 -> {
                if(charged){
                    if(enemy instanceof MobEntity m && !BossBattle.isBoss(enemy))m.setTarget(null);
                    SkillEffects.step(p,.4,-2.4);
                    SkillEffects.potion(p,StatusEffects.INVISIBILITY,24,0);
                    f.apply("veil",1,24);
                }
            }
            case 13 -> {
                if(charged)for(ServerPlayerEntity a:party(p,10))fighter(a).apply("attack",.10,80);
            }
            case 14 -> {
                if(charged)for(ServerPlayerEntity a:party(p,10))heal(a,.055);
                else if(step==3)party(p,10).stream().min(Comparator.comparingDouble(a->a.getHealth()/a.getMaxHealth()))
                        .ifPresent(a->heal(a,.026));
            }
            case 15 -> {
                if(charged)for(ServerPlayerEntity a:party(p,10)){
                    Fighter ally=fighter(a);ally.surgeUntil=Math.max(ally.surgeUntil,ally.now()+40);
                    if(a!=p)ally.addMana(6);
                }
            }
            case 16 -> {
                if(charged)SkillEffects.lift(enemy,14,24);
                else if(step==3)SkillEffects.lift(enemy,6,5);
            }
        }
        if(charged)f.charge(-limitFor(f));
    }
    private static int limitFor(Fighter f){ return of(f.wid).limit; }
    private static void cleave(ServerPlayerEntity p,LivingEntity e,double r,double amount){
        for(LivingEntity other:near(p,e,r,4))hit(p,other,amount,1);
    }
}
