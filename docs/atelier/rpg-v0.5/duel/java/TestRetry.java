package study;
import static study.TestContact.*;
import static study.PivotContact.*;
import static study.PivotContact.Plate.*;

import static study.RiposteLink.Landing.*;
import static study.LastRetry.Phase.*;
import static study.LastRetry.Request.*;

public final class TestRetry {
    // 100 counter, 101 first return, 102 retry, 103 next tap.
    static PivotContact.Result result(long id, Plate p){
        return new Swing(id,RiposteLink.Step.RETURN,80,140).finish(id,p);
    }
    static LastRetry ready(){
        var s=new LastRetry(100,101,5);
        if(!s.confirmFirstReturn(101,result(101,HARD)))throw new AssertionError();
        return s;
    }
    static LastRetry launched(){
        var s=ready();
        if(!s.begin(77)||!s.tap(6)||!s.land(77,SIDE)||s.take(102)!=RETRY_RETURN)throw new AssertionError();
        return s;
    }
    public static void main(String[] args){
        var s=new LastRetry(100,101,5);
        ok(s.rebounds()==1&&!s.begin(77),"only initial counter bounced so far");
        ok(!s.confirmFirstReturn(100,result(100,HARD)),"old counter cannot count twice");
        ok(s.confirmFirstReturn(101,result(101,HARD)) && s.rebounds()==2,"two distinct rebounds");
        ok(!s.confirmFirstReturn(101,result(101,HARD)) && s.rebounds()==2,"duplicate contact ignored");
        ok(!s.tap(5)&&s.begin(77),"prior tap not reused");
        ok(s.tap(6)&&!s.tap(7)&&s.take(102)==LastRetry.Request.NONE,"only one queued, never during air");
        ok(!s.land(78,SIDE)&&s.land(77,SIDE)&&!s.land(77,FRONT),"one actual landing");
        ok(s.take(102)==RETRY_RETURN&&!s.begin(91),"one retry only");
        ok(!s.finish(101,result(101,OPEN_CRACK)),"old crack receipt ignored");
        ok(s.tap(8)&&s.finish(102,result(102,HARD)),"third rebound");
        ok(s.rebounds()==3&&s.phase()==ENDED,"chain ended");
        ok(!s.finish(102,result(102,HARD))&&!s.tap(9)&&!s.begin(92),"cannot self-renew");
        ok(s.take(103)==LastRetry.Request.NONE,"no forced next attack");
        s=launched();
        var exposed=result(102,OPEN_CRACK);
        ok(exposed.damage()==182 && s.finish(102,exposed),"retry directly hit crack");
        ok(!s.finish(102,result(102,COAT))&&!s.tap(6),"no delayed downgrade or input replay");
        ok(s.take(103)==LastRetry.Request.NONE&&s.phase()==NEXT,"no automatic moon");
        ok(s.tap(7)&&s.take(103)==CUT_MOON,"fresh tap follows crack");
        ok(s.take(104)==LastRetry.Request.NONE&&s.phase()==ENDED,"single finisher");
        s=launched();
        var coat=result(102,COAT);
        ok(coat.damage()==56&&s.finish(102,coat),"plate damage kept");
        ok(!s.finish(102,exposed)&&s.tap(7)&&s.take(103)==LastRetry.Request.PLAIN,"crack elsewhere cannot upgrade");
        s=ready();
        ok(s.begin(77)&&s.tap(6)&&s.land(77,FRONT)&&s.take(102)==LastRetry.Request.PLAIN,"blocked sidestep resets");
        s=ready();
        ok(s.tap(6)&&s.take(102)==LastRetry.Request.PLAIN,"stationary next is plain");
        s=ready();
        ok(s.begin(77)&&s.land(77,SIDE)&&s.take(102)==LastRetry.Request.NONE,"move by itself does nothing");
        ok(s.tap(6)&&s.take(102)==RETRY_RETURN,"tap after landing");
        ok(s.finish(102,result(102,MISS))&&s.phase()==ENDED,"whiff never earns moon");
        s=launched();s.cancel();
        ok(!s.finish(102,exposed)&&!s.tap(7),"interrupted link cannot revive");
        s=ready();
        ok(s.begin(77)&&s.tap(6)&&!s.land(77,INVALID)&&s.take(102)==LastRetry.Request.NONE,"invalid movement clears queue");
        s=new LastRetry(100,101,5);
        ok(!s.confirmFirstReturn(101,result(101,COAT))&&s.phase()==ENDED,"unrelated attacks stay on original path");
        System.out.println("TOTAL "+count);
    }
}
