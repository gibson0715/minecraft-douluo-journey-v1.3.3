package com.douluo.ui;

import java.util.ArrayList;
import static java.lang.Math.*;

/** Small stat rules shared by the ordinary and arena pipelines. Percentages are fractions. */
final class CombatBalance {
    private CombatBalance(){}
    private static double bounded(double v,double cap){return min(cap,max(0,v));}

    static double incomingResistance(double skill,int potionLevels,double dot,boolean periodic){
        double left=(1-bounded(skill,.40))*(1-bounded(potionLevels*.20,.40));
        if(periodic)left*=1-bounded(dot,.4);
        return bounded(1-left,.40);
    }
    static double protection(int levels){return bounded(.0125*levels,.20);}
    static double attack(double skill,int strength,boolean divine){
        // Percentage growth remains independent of the item held before drawing a spirit.
        return (1+bounded(skill+.06*min(2,max(0,strength)),.40))*(divine?1.30:1.);
    }
    static double weakness(double curse,int potion){return max(bounded(curse,.4),bounded(potion*.06,.12));}
    static int shatter(double shield,double hp){
        if(shield<=0 || hp<=0)return 0;
        return max(1,(int)round(16*bounded(shield/(hp*.16),1)));
    }
    static boolean periodic(String name,boolean domain,int pass){
        if(domain)return true;
        return switch(name){
            case "yan_3","azure_bull_python_4","garden_guardian_1","bi_dong_1","ice_scorpion_3",
                    "deep_sea_whale_1","trial_14_1" -> true;
            case "yan_2","tang_san_2" -> pass>0;
            default -> false;
        };
    }
    /** Keep the remaining lifetime of a weaker debuff while a stronger one is present. */
    static final class Debuffs {
        private record Grant(int until,double value){}
        private final ArrayList<Grant> grants=new ArrayList<>(3);
        void apply(int now,int ticks,double strength){
            if(ticks<=0 || !(strength>0))return;
            int end=now+ticks;
            grants.removeIf(g->g.until<=now || g.until<=end && g.value<=strength);
            for(var g:grants)if(g.until>=end && g.value>=strength)return;
            grants.add(new Grant(end,strength));
        }
        boolean expired(int now){
            grants.removeIf(g->g.until<=now);
            return grants.isEmpty();
        }
        double amount(int now){
            double n=0;
            for(var g:grants)if(g.until>now)n=max(n,g.value);
            return min(n,1.);
        }
    }
}
