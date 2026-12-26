package com.douluo.ui;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Vec3d;
import static com.douluo.ui.CombatEvents.*;

/** A defensive success never receives a hidden debuff, push or second vanilla hit. */
final class BossConsequences {
    static void domain(String id,ServerPlayerEntity p) {
        switch(id) {
            case "hu_lie_na" -> {ElementSystem.weaken(p,.06,40);fx(p,MIST,20);}
            case "gu_rong","tang_chen" -> ElementSystem.weaken(p,.08,40);
            case "yan","bi_dong","azure_bull_python","garden_guardian" -> {
                ElementSystem.wound(p,id.equals("yan")?.10:.12,40); fx(p,id.equals("yan")?BURN:POISON,30);
            }
            case "tang_san","xie_yue","tangmen_trial" -> SkillEffects.slow(p,.1,40);
            default -> SkillEffects.slow(p,.12,40);
        }
    }
    private static void knock(LivingEntity actor,ServerPlayerEntity p,double distance){
        double factor=1-fighter(p).bonus("steady");
        if(factor>0)push(actor,p,distance*factor);
    }
    static void hit(String key,int pass,LivingEntity actor,BossPattern.Zone zone,ServerPlayerEntity p){
        switch(key){
            case "hu_lie_na_1" -> { SkillEffects.slow(p,.15,30);fx(p,MIST,20); }
            case "hu_lie_na_2" -> fx(p,BURN,9);
            case "hu_lie_na_3" -> SkillEffects.slow(p,.20,20);
            case "xie_yue_4" -> {if(pass==1)SkillEffects.slow(p,.20,30);}
            case "yan_1","yan_2","yan_3","yan_4" -> fx(p,BURN,12);
            case "tang_san_1" -> { SkillEffects.root(p,14,0);fx(p,TETHER,14); }
            case "tang_san_2" -> {SkillEffects.slow(p,.15,30);fx(p,POISON,20);}
            case "tang_san_3","titan_ape_1","tangmen_trial_2" -> knock(actor,p,1.5);
            case "tang_san_4" -> {
                Vec3d v=p.getPos().subtract(zone.center());
                if(Math.abs(v.x*zone.axis().z-v.z*zone.axis().x)<.65)
                    SkillEffects.potion(p,StatusEffects.BLINDNESS,10,0);
            }
            case "gu_rong_1" -> SkillEffects.slow(p,.20,40);
            case "gu_rong_2","tang_hao_2","titan_ape_4","deep_sea_whale_2" -> knock(actor,p,2);
            case "gu_rong_3","titan_ape_3" -> {ElementSystem.weaken(p,.10,60);knock(actor,p,key.equals("titan_ape_3")?2:1);}
            case "tang_hao_4","bo_sai_xi_1" -> knock(actor,p,1);
            case "bo_sai_xi_3" -> ElementSystem.weaken(p,.08,40);
            case "bi_dong_1" -> {SkillEffects.root(p,16,0);fx(p,TETHER,16);}
            case "bi_dong_2" -> {if(pass==1)ElementSystem.weaken(p,.10,40);}
            case "bi_dong_5" -> {if(pass==2)SkillEffects.slow(p,.25,40);}
            case "tang_chen_1" -> ElementSystem.wound(p,.10,40);
            case "ice_scorpion_1" -> SkillEffects.slow(p,.25,40);
            case "ice_scorpion_2" -> {if(fighter(p).cleanseUntil<=fighter(p).now()){SkillEffects.root(p,14,0);fx(p,ICE,14);}}
            case "ice_scorpion_3" -> fx(p,SLOW,12);
            case "azure_bull_python_3" -> {if(pass==0)SkillEffects.slow(p,.15,40);fx(p,THUNDER,9);}
            case "azure_bull_python_4","garden_guardian_1" -> fx(p,POISON,15);
            case "deep_sea_whale_1" -> SkillEffects.pull(p,zone.center(),.6);
            case "deep_sea_whale_4" -> SkillEffects.slow(p,.20,40);
            case "tangmen_trial_1" -> SkillEffects.slow(p,.10,20);
            case "trial_07_1" -> knock(actor,p,.45);
            case "trial_12_1" -> knock(actor,p,1);
            case "trial_05_1","trial_17_1" -> fx(p,MIST,11);
            case "trial_18_1" -> fx(p,THUNDER,10);
        }
    }
    private BossConsequences(){}
}
