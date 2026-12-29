package study;

import static study.TestContact.*;
import static study.RiposteLink.Step.*;
import static study.RiposteLink.Contact.*;
import static study.RiposteLink.Landing.*;
import static study.SecondBeat.Outcome.FRONT;
import study.RiposteLink.Landing;
import static study.FlankTrace.Point;

public final class TestDeflect {
    static final long EVENT=30;
    static RiposteLink counter(){return TestLink.next(REBOUNDED);}
    static RiposteLink air(){
        var c=counter();
        if(!c.beginLateral(EVENT,88,108))throw new AssertionError();
        return c;
    }
    static Landing loc(double x,double z,int d) {
        return FlankTrace.end(new Point(0,0),new Point(0,-2),new Point(x,z),d,true,true,1,.62);
    }
    public static void main(String[] args){
        var c=counter();
        ok(c.take(EVENT,111,true)==NONE,"hard hit does not auto attack");
        ok(c.edge(EVENT,5,111,true)&&c.take(EVENT,111,true)==PLAIN,"one tenth damage alone grants only thrust");
        ok(!c.beginLateral(EVENT,88,112),"slot already spent");
        c=air();
        ok(c.edge(EVENT,5,108,true),"tap accepted at move start");
        ok(!c.edge(EVENT,5,108,true),"duplicate input rejected");
        c.edge(EVENT,6,109,false);
        ok(!c.edge(EVENT,7,110,true),"second tap not queued");
        ok(c.take(EVENT,112,true)==NONE,"no attack while still moving even after lockout");
        ok(!c.finishLateral(EVENT,89,112,Landing.FRONT),"wrong movement ignored");
        ok(!c.finishLateral(29,88,112,Landing.FRONT),"wrong counter ignored");
        ok(!c.beginLateral(EVENT,89,112),"repeated move never renews counter");
        ok(c.finishLateral(EVENT,88,113,loc(2,0,1)),"confirmed left landing");
        ok(!c.finishLateral(EVENT,88,113,Landing.FRONT),"late duplicate cannot rewrite landing");
        ok(c.take(EVENT,113,true)==RETURN,"one buffered press, rising cut");
        ok(c.take(EVENT,114,true)==NONE,"single consumption");
        c=air();
        c.edge(EVENT,5,109,true);
        ok(c.finishLateral(EVENT,88,113,loc(.19,-1.99,1)),"wall settled in front");
        ok(c.take(EVENT,113,true)==PLAIN,"same input now selects first step");
        ok(c.take(EVENT,114,true)==NONE,"no third sword on wall");
        c=air();
        ok(c.finishLateral(EVENT,88,113,loc(-2,0,-1)),"right flank mirrored");
        ok(c.take(EVENT,113,true)==NONE,"no click no followup");
        ok(c.edge(EVENT,5,113,true)&&c.take(EVENT,113,true)==RETURN,"tap after landing in same tick");
        c=air();c.edge(EVENT,5,109,true);
        ok(c.finishLateral(EVENT,88,110,SIDE)&&c.take(EVENT,110,true)==NONE,"early landing respects normal lockout");
        ok(c.take(EVENT,111,true)==RETURN,"consume at actual unlock");
        c=air();c.edge(EVENT,5,109,true);
        ok(!c.finishLateral(EVENT,88,113,INVALID)&&c.take(EVENT,113,true)==NONE,"lost target is cancellation not a wall");
        c=air();c.edge(EVENT,5,109,true);
        ok(!c.finishLateral(EVENT,88,117,SIDE)&&c.take(EVENT,117,true)==NONE,"no time extension from flight");
        c=air();c.edge(EVENT,5,109,true);
        ok(c.take(EVENT,110,false)==NONE&&!c.finishLateral(EVENT,88,113,SIDE),"cancelled by cutscene");
        c=air();c.edge(EVENT,5,109,true);c.cancel();
        ok(!c.finishLateral(EVENT,88,113,SIDE)&&c.take(EVENT,113,true)==NONE,"guard cancellation clears queued press");
        c=air();c.edge(EVENT,5,109,true);
        ok(c.begin(31,FRONT,true,110,6,false),"new counter supersedes old dash");
        ok(!c.finishLateral(EVENT,88,113,SIDE),"stale landing does not revive queued tap");
        ok(c.resolve(31,MISSED,114,114,126)&&c.take(31,114,true)==NONE,"no leaked input");
        ok(!TestLink.next(ACCEPTED).beginLateral(EVENT,89,108),"soft hit keeps old branch");
        ok(!TestLink.next(MISSED).beginLateral(EVENT,89,108),"whiff cannot unlock angle");
        ok(loc(0,-2,1)==Landing.FRONT,"no movement");
        ok(loc(-2,0,1)==Landing.FRONT,"opposite displacement alone insufficient");
        ok(loc(1,-.03,1)==Landing.FRONT,"test travel boundary");
        ok(loc(1.2,-2.8,1)==Landing.FRONT,"moved but still in front");
        ok(loc(Double.NaN,0,1)==INVALID,"invalid coordinates cancelled");
        ok(loc(0,0,-1)==INVALID,"undefined face cancelled");
        ok(FlankTrace.end(new Point(0,0),new Point(0,-2),new Point(2,0),1,false,true,1,.62)==INVALID,"different target");
        ok(FlankTrace.end(new Point(3,3),new Point(5,3),new Point(3,5),1,true,true,1,.62)==SIDE,"rotated translated anchor");
        System.out.println("TOTAL "+count);
    }
}
