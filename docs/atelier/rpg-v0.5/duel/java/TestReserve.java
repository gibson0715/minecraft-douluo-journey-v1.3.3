package study;
import static study.TestContact.*;
import static study.TestRetry.launched;
import static study.TestRetry.result;
import static study.PivotContact.Plate.*;
import static study.LastRetry.Phase.*;
import static study.LastRetry.Request.*;

public final class TestReserve {
    public static void main(String[] args){
        var before=new LastRetry(100,101,5);
        ok(!before.confirmFirstReturn(101,result(100,HARD)),"stale receipt carrying live wrapper id is not a second bounce");
        var s=launched();
        ok(!s.finish(102,result(101,OPEN_CRACK))&&s.phase()==SWING,"previous contact cannot masquerade as active retry");
        ok(!s.tap(6)&&s.tap(7),"new tap required after landing");
        ok(!s.tap(7)&&!s.tap(8),"same or extra edge cannot stack a second request");
        ok(s.take(103)==NONE&&s.phase()==SWING,"unresolved blade path cannot start an attack");
        ok(!s.finish(101,result(101,COAT))&&!s.finish(102,null),"stale and absent receipts cannot choose a branch");
        ok(s.finish(102,result(102,OPEN_CRACK))&&s.phase()==NEXT,"crack chooses finisher");
        ok(!s.tap(9)&&s.take(102)==NONE,"no double reserve or reused action id");
        ok(s.take(103)==CUT_MOON&&s.take(104)==NONE,"finisher exactly once");
        s=launched();
        ok(s.tap(7)&&s.finish(102,result(102,COAT)),"same input, different contact");
        ok(!s.finish(102,result(102,OPEN_CRACK))&&s.take(103)==PLAIN,"no upgrade from a late crack");
        ok(s.take(104)==NONE&&!s.tap(8),"plain only once");
        s=launched();
        ok(s.tap(7)&&s.finish(102,result(102,HARD)),"queued tap before third bounce");
        ok(s.phase()==ENDED && s.rebounds()==3&&s.take(103)==NONE,"hard clears reservation");
        ok(!s.finish(102,result(102,COAT))&&!s.tap(8),"hard cannot be downgraded");
        s=launched();
        ok(s.tap(7)&&s.take(103)==NONE,"no hit so far does not mean a final miss");
        ok(s.finish(102,result(102,MISS))&&s.phase()==ENDED,"final empty sweep ends retry");
        ok(s.rebounds()==2&&s.take(103)==NONE,"no third bounce and no stale stab on miss");
        ok(!s.tap(7)&&!s.tap(8)&&!s.finish(102,result(102,OPEN_CRACK)),"ended branch cannot spend old or new input");
        s=launched();
        ok(s.tap(7),"reserve before interrupted context");
        s.cancel();
        ok(!s.finish(102,result(102,OPEN_CRACK))&&s.take(103)==NONE,"no leaking tap after cancel");
        s=launched();
        ok(s.finish(102,result(102,COAT))&&s.take(103)==NONE,"no automatic follow-up on hit");
        ok(s.tap(7)&&s.take(103)==PLAIN,"late press still works when no reserve present");
        System.out.println("TOTAL "+count);
    }
}
