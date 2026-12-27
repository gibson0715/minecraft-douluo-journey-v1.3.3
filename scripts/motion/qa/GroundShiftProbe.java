package com.douluo.ui;

import static com.douluo.ui.GroundShift.*;

/** Standalone geometry and saved-kind checks. No world, registries or graphics needed. */
public final class GroundShiftProbe {
    private static int checks;
    private static void check(boolean ok){if(!ok)throw new AssertionError(checks);checks++;}
    public static void main(String[] args){
        check(saved("")==PIT);
        check(saved("FOREIGN")==null);
        for(var a:values()){
            check(saved(a.name())==a);
            for(var b:values()){
                check(a.overlap(b,false)==(a==b || a.coating() && b.coating()?b:null));
                check(a.overlap(b,true)==(a==b?a:null));
            }
        }
        check(hero(1)==RIM && hero(3)==CHAR && hero(7)==ROOT && hero(5)==PIT);
        check(boss("yan",0)==CHAR && boss("titan_ape",0)==RIM);
        check(boss("ice_scorpion",0)==FROST && boss("deep_sea_whale",5)==FROST);
        check(boss("deep_sea_whale",2)==PIT);
        check(expired(100,100) && !expired(220,100) && expired(221,100));
        for(double r:new double[]{1.64,1.68,2.24,3.16,4.54,5.9,6.8,8.25}){
            for(int theta=0;theta<360;theta+=7){
                double a=Math.toRadians(theta),cs=Math.cos(a),sn=Math.sin(a);
                int raised=0,pits=0;
                for(int x=-9;x<=9;x++)for(int z=-9;z<=9;z++){
                    double side=cs*x-sn*z,along=sn*x+cs*z;
                    var p=RIM.pattern(side,along,r,true,false);
                    if(p==RIM){raised++;check(Math.hypot(x,z)>.60*r);}
                    if(p==PIT){pits++;check(Math.hypot(x,z)<.62*r);}
                    if(Math.hypot(x,z)>r+.0001)check(p==null);
                    check(FROST.pattern(side,along,r,false,true)==(Math.hypot(x,z)<=r?FROST:null));
                }
                check(raised>0 && pits>0);
            }
        }
        System.out.println("PASS "+checks+" terrain pattern / overlap checks");
    }
}
