package study;

import java.util.List;
import java.util.OptionalDouble;
import static study.RingGuide.*;
import static study.RingGuide.Path.*;
import static study.RingGuide.Dock.*;
import static study.CombatRingGuide.*;
import static study.CombatRingGuide.Size.*;

public final class CheckCombatRing {
    static final Timeline LINE=new Timeline(30,36,65,100000);
    static final Snapshot SELF=new Snapshot("follow1",Claim.SELF,"follow1",true,true);
    static final Space OPEN=new Space(true,true,true,null);
    static final Space TUNNEL=new Space(false,false,false,null);
    static int n;
    static void test(boolean ok,String title) {
        if(!ok)throw new AssertionError(title);
        System.out.println("PASS  "+title);n++;
    }
    static Plan step(boolean combat,boolean chase,Space space,double metres) {
        return plan(LINE.full(),LINE,SELF,OptionalDouble.of(metres),space,combat,chase,false);
    }
    static Plan other(Snapshot data) {
        return plan(LINE.full(),LINE,data,OptionalDouble.of(26),OPEN,true,true,true);
    }
    public static void main(String[] args) {
        Plan calm=step(false,false,OPEN,0),fight=step(true,false,OPEN,0);
        test(calm.anchor()==BACK && calm.size()==FULL && !calm.guideBeam(),"settled ring has no path light");
        test(fight.anchor()==SMALL && fight.size()==MINI && !fight.guideBeam(),"combat at rest");
        test(step(false,true,OPEN,18).guideBeam(),"peaceful pursuit has guide light");
        for(double distance:new double[]{18,24,24.01,26}){
            Plan x=step(true,true,OPEN,distance);
            Path expected=(distance==18||distance==24)?CONTINUE:FOLD_HOME;
            test(x.path()==expected && x.size()==MINI && !x.guideBeam(),"combat pursuit "+distance);
        }
        List<Point> detour=List.of(new Point(0,0,0),new Point(0,0,7),new Point(12,0,7),new Point(12,0,0));
        test(step(true,true,OPEN,remaining(detour,0,true).orElseThrow()).path()==FOLD_HOME,
             "12 straight but 26 along the wall");
        test(step(true,true,OPEN,remaining(detour,3,true).orElseThrow()).path()==CONTINUE,
             "26 minus 3 before a fold begins");
        Plan midway=plan(LINE.full(),LINE,SELF,OptionalDouble.of(23),OPEN,false,true,true);
        test(midway.path()==FOLD_HOME && !midway.guideBeam(),"finish a previously latched fold only once");
        for(boolean combat:new boolean[]{true,false}) {
            Plan tiny=step(combat,false,TUNNEL,0);
            test(tiny.size()==MINI && tiny.anchor()==SMALL && !tiny.guideBeam(),"narrow space combat="+combat);
        }
        test(step(true,false,OPEN,0).size()==MINI && step(false,false,OPEN,0).size()==FULL,
             "expand only after both constraints end");
        test(step(false,false,new Space(false,false,true,null),0).anchor()==RIGHT,"behind blocked, right side free");
        Plan noRoute=plan(LINE.full(),LINE,SELF,OptionalDouble.empty(),OPEN,true,true,false);
        test(noRoute.path()==WAIT_VALID_TRACE && noRoute.anchor()==null && !noRoute.guideBeam(),
             "missing trace cannot prove distance");
        Plan rising=plan(LINE.full()-.01,LINE,SELF,OptionalDouble.of(26),OPEN,true,true,true);
        test(rising.phase()==Phase.RISE && rising.size()==BASE_SEQUENCE && !rising.guideBeam(),
             "combat does not shorten rise");
        test(other(new Snapshot("a",Claim.SELF,"b",true,true)).phase()==Phase.REQUEST_STOW,"another ring occupies slot");
        test(other(new Snapshot("a",Claim.SELF,null,true,false)).phase()==Phase.REQUEST_STOW,"offline owner");
        test(other(new Snapshot("a",Claim.SELF,null,false,true)).phase()==Phase.HOVER,"permission withdrawn");
        for(Claim c:new Claim[]{Claim.UNASSIGNED,Claim.ASSIGNED_TO_OTHER,Claim.ABSORBED,Claim.IN_STORAGE}){
            Plan x=other(new Snapshot("a",c,null,true,true));
            test(x.phase()!=Phase.FOLLOW && x.anchor()==null && !x.guideBeam(),"stale fold ignored for "+c);
        }
        System.out.println(n+" combat-follow checks passed");
    }
}
