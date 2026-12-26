package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Vec3d;
import java.util.Map;
import static com.douluo.ui.CombatEvents.*;

/** A second life always spends the remaining entry budget. No terrain is written to the world. */
public record EncounterPhase(Rite rite,String first,String second,String prompt,String task,int pct,int color,int ticks) {
    public enum Rite { TIDE, VINES, COCOON, SEAL }
    public static final Map<String,EncounterPhase> LIST=Map.of(
        "deep_sea_whale",new EncounterPhase(Rite.TIDE,"魔鲸海域","紫晶化形","鲸身归海，双锤出渊",
                "踩亮退潮后留下的潮眼，获得临时血",50,0xB09CFF,74),
        "tang_san",new EncounterPhase(Rite.VINES,"蓝银囚阵","昊天锤阵","蓝银退去，重锤落地",
                "把昊天锤引到藤心，击断藤根可让他失衡",55,0x82C8FF,52),
        "bi_dong",new EncounterPhase(Rite.COCOON,"死亡蛛皇","噬魂蛛皇","蛛丝反结，噬魂苏醒",
                "近身对准紫色蛛茧普攻，斩丝削弱蛛甲",48,0xDA82FF,64),
        "tang_chen",new EncounterPhase(Rite.SEAL,"血色囚牢","修罗剑意","血雾散去，修罗剑鸣",
                "在祭印内守住或闪开一击，唤醒清明并回魂",54,0xF66B5D,56)
    );
    public int firstHp(int whole){return Math.round(whole*pct/100f);}
    public Vec3d point(Vec3d base,int i) {
        double a=i*Math.PI*2/3+.4;
        double r=rite==Rite.VINES?4.8:6.3;
        return base.add(Math.cos(a)*r,.08,Math.sin(a)*r);
    }
    /** Optional benefits only. A missed interaction never forces a restart or the loss of loot. */
    int interact(int spent,Vec3d center,LivingEntity boss,ServerPlayerEntity p,Vec3d hit,String move,
                 boolean attacked,boolean defended) {
        int mask=spent;
        for(int i=0;i<3;i++){
            if((mask&(1<<i))!=0)continue;
            Vec3d node=point(center,i);
            boolean inside=p.getPos().squaredDistanceTo(node)<2.15*2.15;
            Fighter f=fighter(p);
            if(rite==Rite.TIDE && inside && !attacked && !defended) {
                f.shield(.14,100);
                feedback(f,0x8CEFFF,"潮眼护身  ·  获得临时生命",8);
            }else if(rite==Rite.VINES && hit!=null && "tang_san_3".equals(move) && hit.squaredDistanceTo(node)<3.5*3.5){
                BossBattle.poise(boss,42);
                fx(boss,SHATTER,10);
                feedback(f,0xA8F3E0,"藤心破碎  ·  失衡",8);
            }else if(rite==Rite.COCOON && attacked && p.squaredDistanceTo(node)<5*5 &&
                    node.add(0,1,0).subtract(p.getEyePos()).normalize().dotProduct(p.getRotationVec(1))>.83 &&
                    StrikeArea.visible(p,p.getEyePos(),node.add(0,1,0))){
                BossBattle.poise(boss,25);
                f.apply("attack",.13,100);
                feedback(f,color,"断丝  ·  对蛛皇增伤 5 秒",8);
            }else if(rite==Rite.SEAL && defended && inside) {
                f.surgeUntil=Math.max(f.surgeUntil,f.now()+101);
                BossBattle.poise(boss,28);
                feedback(f,0xFFCE93,"祭印净化  ·  回复翻倍",8);
            }else continue;
            mask|=1<<i;
            break;
        }
        return mask;
    }
}
