package study;
import static study.RingGuide.*;
import static study.RingGuide.Claim.*;
import static study.RingGuide.Phase.*;
import static study.RingGuide.Path.*;
import static study.RingGuide.Dock.*;
import java.util.*;

public final class CheckRing {
    static int count;
    static void ok(boolean b,String label) {
        if(!b)throw new AssertionError(label);
        System.out.println("PASS  "+label); count++;
    }
    static final Timeline T=new Timeline(30,36,65,100000);
    static final Space CLEAR=new Space(true,true,true,null);
    static final Snapshot MINE=new Snapshot("r1",SELF,null,true,true);
    static final OptionalDouble DIST=OptionalDouble.of(12);
    static final double END=T.full();
    static List<Point> trace(double side) {
        return List.of(new Point(0,64,0),new Point(0,64,side),
                       new Point(12,64,side),new Point(12,64,0));
    }
    static Phase at(double t,Snapshot s){return view(t,T,s,DIST,CLEAR).phase();}
    static void verify(double side,double gone,boolean far) {
        var d=remaining(trace(side),gone,true);
        ok(Math.abs(d.orElseThrow()-(12+2*side-gone))<1e-9&&
           view(END,T,MINE,d,CLEAR).path()==(far?FOLD_HOME:CONTINUE),
           "12 direct, walked via "+side+", used "+gone+", fold "+far);
    }
    public static void main(String...args){
        ok(Math.abs(looseTicks(100000)-57.6)<1e-8,"100000 years, 57.6 ticks, no tint input");
        ok(looseTicks(100)>looseTicks(99)&&looseTicks(2000000)>looseTicks(1000000),
            "monotone past tier and beyond one million");
        ok(view(0,null,MINE,DIST,CLEAR).phase()==Phase.NONE,"no ordinary drop");
        ok(at(29.999,MINE)==Phase.NONE,"body still present");
        ok(at(30,MINE)==LAST_ASH,"final ash before inner band");
        ok(at(36,MINE)==INNER&&at(50,MINE)==WEAVE&&at(63,MINE)==CLOSE,
           "sample three successive glyph states before lifting");
        ok(at(65,MINE)==RISE&&at(END-.001,MINE)==RISE,"do not follow until fully raised");
        ok(at(END,MINE)==FOLLOW,"start following at completion if assigned");
        ok(at(END,new Snapshot("r1",UNASSIGNED,null,true,true))==HOVER,"pending roll");
        ok(at(END,new Snapshot("r1",ASSIGNED_TO_OTHER,null,true,true))==HOVER,"not mine");
        ok(at(END,new Snapshot("r1",SELF,null,false,true))==HOVER,"not cleared yet");
        ok(at(END,new Snapshot("r1",SELF,"r1",true,true))==FOLLOW,"resume the same slot");
        ok(at(END,new Snapshot("r1",SELF,"r2",true,true))==REQUEST_STOW,"do not evict older ring");
        ok(at(30,new Snapshot("r1",SELF,null,true,false))==REQUEST_STOW,"offline owner");
        for(Claim c:List.of(ABSORBED,IN_STORAGE))
            ok(at(END,new Snapshot("r1",c,null,true,true))==Phase.NONE,"no replay "+c);
        verify(5.995,0,false);verify(6,0,false);verify(6.005,0,true);verify(7,0,true);
        verify(7,2,false);verify(7,3,false);
        ok(remaining(List.of(new Point(0,64,0),new Point(3,68,0)),0,true).orElseThrow()==5,
           "reference distance uses 3D segments");
        ok(remaining(trace(7),0,false).isEmpty(),"dimension mismatch never forces teleport");
        ok(remaining(trace(7),27,true).isEmpty(),"invalid progress must not fake a path");
        ok(remaining(List.of(),0,true).isEmpty(),"empty trail");
        ok(view(END,T,MINE,OptionalDouble.empty(),CLEAR).path()==WAIT_VALID_TRACE,"do not guess infinity");
        ok(preferred(new Space(false,true,true,RIGHT))==RIGHT,"stable right when both still safe");
        ok(preferred(new Space(false,true,false,null))==LEFT,"left free");
        ok(preferred(new Space(false,false,true,null))==RIGHT,"right free");
        ok(preferred(CLEAR)==BACK,"reacquire back when path opens");
        var plan=view(END,T,MINE,OptionalDouble.of(26),new Space(false,false,false,LEFT));
        ok(plan.path()==FOLD_HOME&&plan.dock()==SMALL,"distant fold into one-block corridor");
        System.out.println("TOTAL "+count);
    }
}
