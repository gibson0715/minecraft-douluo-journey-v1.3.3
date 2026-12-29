package study;
import java.util.*;
import static study.FinishGuide.*;
import static study.FinishGuide.Route.*;
import static study.FinishGuide.Form.*;
import static study.FinishGuide.Contact.*;
import static study.FinishGuide.Result.*;
import static study.FinishGuide.Victim.*;

public final class CheckFinish {
    static int passed;
    static void check(boolean ok,String msg) {
        if(!ok)throw new AssertionError(msg);
        System.out.println("PASS  "+msg); passed++;
    }
    static final Life A=new Life("deer",1),B=new Life("other",1);
    static final Action blade=new Action("p",12,"w5_s6");
    static final Options both=new Options(true,true);
    static Receipt hit(long n, Life life, Action a, int pass, Result result) {
        return new Receipt(n,life,a,pass,BODY,FLESH,result,EDGE,false,false,false,false,false);
    }
    static Plan one(Form kind,Victim mat,boolean crit,boolean poise,Options opts){
        return new FinishGuide().accept(new Receipt(1,A,blade,0,BODY,mat,KILL,kind,crit,poise,false,false,false),opts);
    }
    public static void main(String[] args) {
        var f=new FinishGuide();
        var z=f.accept(hit(1,A,blade,1,KILL),both);
        check(z.shape()==Shape.TWO_MASSES && z.mist()==Mist.WISP,"one real pass out of six");
        for(int j=1;j<6;j++)f.accept(hit(j,B,blade,j,CONTINUE),both);
        var six=f.accept(hit(6,B,blade,6,KILL),both);
        check(six.shape()==Shape.CROSS_CUT && six.cutPasses().equals(List.of(1,2,3,4,5,6)),"same cast, second life, six actual passes");
        check(f.accept(hit(6,B,blade,6,KILL),both).route()==NONE,"network repeat");
        check(f.accept(hit(7,B,blade,7,KILL),both).route()==NONE,"no extra pass after death");
        check(f.accept(hit(8,new Life("other",2),blade,1,KILL),both).shape()==Shape.TWO_MASSES,"new incarnation");
        for(int i=1;i<4;i++){
            Plan s=one(EDGE,FLESH,(i&1)>0,(i&2)>0,both);
            check(s.shape()==Shape.TWO_WITH_CHIPS&&s.mist()==Mist.PLUME&&
                 s.rhythm()==new Rhythm[]{Rhythm.BASE,Rhythm.SNAP,Rhythm.COMPRESS,Rhythm.SNAP_THEN_BREAK}[i],"critical or break, one plume case "+i);
        }
        check(one(EDGE,FLESH,true,true,new Options(true,false)).shape()==Shape.INTACT,"no split");
        check(one(EDGE,FLESH,true,false,new Options(false,true)).mist()==Mist.OFF&&
              one(EDGE,FLESH,true,false,new Options(false,true)).shape()==Shape.TWO_WITH_CHIPS,"no blood, keep chips");
        check(one(EDGE,FLESH,true,true,new Options(false,false)).ash()==Ash.CUT_EDGE,"preserve non-red ash");
        check(one(EDGE,ROCK,true,true,both).mist()==Mist.OFF,"no blood on stone");
        check(one(STRIKE,PLAYER,true,true,both).route()==KEEP_BODY,"no ordinary split on player");
        check(one(HAMMER,FLESH,true,false,both).ash()==Ash.AFTER_BOUNCE,"hammer after landing");
        f.endEncounter();
        f.accept(new Receipt(1,A,blade,1,BODY,FLESH,CONTINUE,EDGE,true,true,false,true,false),both);
        var extra=f.accept(new Receipt(2,A,new Action("p",12,"secondary.arc"),0,BODY,FLESH,KILL,ARC,false,false,false,false,true),both);
        check(extra.ash()==Ash.CHARRED&&extra.rhythm()==Rhythm.BASE&&extra.mist()==Mist.SECONDARY&&extra.cutPasses().isEmpty(),"independent electricity drops old crit, break and blade counts");
        var attached=f.accept(new Receipt(3,B,blade,1,BODY,FLESH,KILL,EDGE,false,false,false,true,false),both);
        check(attached.accentArc()&&attached.shape()==Shape.TWO_MASSES,"enchanted slash remains a slash");
        f.endEncounter();
        var drop=new Receipt(5,A,blade,1,BODY,FLESH,KILL,EDGE,true,false,true,false,false);
        check(f.accept(drop,both).route()==CARRY,"fatal downstroke waits for ground");
        f.retire(blade);
        check(f.land(B,5,both).isEmpty()&&f.land(A,4,both).isEmpty(),"reject unrelated landing");
        var release=f.land(A,5,new Options(false,true)).orElseThrow();
        check(release.shape()==Shape.TWO_WITH_CHIPS&&release.mist()==Mist.OFF&&f.land(A,5,both).isEmpty(),"one landing, use current options");
        f.endEncounter();f.accept(drop,both);f.endEncounter();
        check(f.land(A,5,both).isEmpty(),"discard after scene unload");
        for(var cs:List.of(MISS,SHIELD_ONLY,ARMOR_ONLY)){
            f.endEncounter();
            var v=f.accept(new Receipt(1,A,blade,1,cs,FLESH,CONTINUE,EDGE,true,true,false,false,false),both);
            check(v.route()==(cs==MISS?NONE:SURFACE)&&f.accept(hit(2,A,blade,2,KILL),both).cutPasses().equals(List.of(2)),"not a body pass "+cs);
        }
        f.endEncounter();
        f.accept(hit(1,A,blade,1,CONTINUE),both);
        f.accept(hit(2,A,blade,1,CONTINUE),both);
        check(f.accept(hit(3,A,blade,2,KILL),both).cutPasses().equals(List.of(1,2)),"do not count two marks from the same blade pass");
        f.endEncounter();
        f.accept(hit(1,A,blade,1,CONTINUE),both);
        check(f.accept(hit(2,A,new Action("ally",12,"w5_s6"),2,KILL),both).shape()==Shape.TWO_MASSES,"per caster");
        for(var v:List.of(RETREAT,BOSS_END,PHASE,SAVED,DOWN)){
            f.endEncounter();
            var expected=v==RETREAT?WARD_CG:v==BOSS_END?EXECUTION:v==PHASE?PHASE_CHANGE:KEEP_BODY;
            var p=f.accept(new Receipt(1,A,blade,0,v==RETREAT?SHIELD_ONLY:BODY,FLESH,v,EDGE,true,true,false,false,false),both);
            check(p.route()==expected&&p.shape()==Shape.INTACT&&p.mist()==Mist.OFF,"state priority "+v);
        }
        var ids=FinishGuide.detailed(List.of(new View("close",1,.01,true), new View("other",3,.8,true),
            new View("aim",12,-.08,true), new View("close",1,0,true),new View("blocked",.1,0,false),
            new View("far",15,.99,true),new View("fifth",4,.097,true),new View("sixth",11,.21,true)));
        check(ids.equals(List.of("close","aim")),"two distinct visible, includes closest, invisible excluded");
        System.out.println("TOTAL "+passed);
    }
}
