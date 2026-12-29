package study;

import static study.TestContact.*;
import static study.RiposteLink.Step.*;
import static study.RiposteLink.Contact.*;
import static study.SecondBeat.Outcome.*;
import static com.douluo.ui.GuardRules.*;
import static com.douluo.ui.GuardRules.Result.*;

public final class TestLink {
    static RiposteLink make() {
        var gate=new SecondBeat();
        if(!gate.crossed(30,100,PARRY,BLUE,true,false))throw new AssertionError();
        if(gate.input(30,1,100,true,false,false,true,true)!=WAIT)throw new AssertionError();
        gate.input(30,2,102,false,false,false,true,true);
        var front=gate.input(30,3,103,true,false,false,true,true);
        var c=new RiposteLink();
        if(!c.begin(30,front,true,103,3,true))throw new AssertionError();
        return c;
    }
    static RiposteLink next(RiposteLink.Contact result) {
        var c=make();
        c.edge(30,4,104,false);
        if(!c.resolve(30,result,107,111,117))throw new AssertionError();
        return c;
    }
    public static void main(String[] args) {
        var c=next(ACCEPTED);
        ok(c.take(30,107,true)==NONE,"no click never chains");
        ok(c.edge(30,5,108,true),"a new press may buffer after hit");
        ok(!c.edge(30,5,108,true),"duplicate sequence ignored");
        ok(!c.edge(30,6,109,true),"hold not another click");
        ok(!c.edge(30,7,109,false),"release not attack");
        ok(!c.edge(30,8,110,true),"only one reserved action");
        ok(c.take(30,110,true)==NONE,"recovery respected");
        ok(c.take(30,111,true)==RETURN&&RETURN.number==2,"hit goes to rising cut");
        ok(c.take(30,112,true)==NONE,"cannot consume twice");
        ok(!c.resolve(30,MISSED,113,113,116),"late duplicate result ignored");
        c=next(MISSED);
        ok(c.edge(30,5,111,true),"a fresh press after a miss");
        ok(c.take(30,111,true)==PLAIN&&PLAIN.number==1,"miss starts fresh thrust");
        c=make();
        ok(c.resolve(30,ACCEPTED,107,111,117),"hit resolved");
        ok(!c.edge(30,4,107,true),"original counter key still held");
        ok(c.take(30,111,true)==NONE,"no implicit rising cut");
        c=next(ACCEPTED);
        ok(!c.edge(29,91,108,true),"old swing input dropped");
        ok(c.edge(30,5,108,true),"old swing cannot consume new slot");
        ok(c.take(30,111,false)==NONE&&c.take(30,112,true)==NONE,"invalid state cancels entry");
        c=next(ACCEPTED);
        c.edge(30,5,115,true);
        ok(c.take(30,117,true)==NONE,"expiry is exclusive");
        c=next(MISSED);
        ok(!c.edge(30,5,117,true),"no stale reset on expiry");
        c=make();
        ok(!c.resolve(30,CANCELLED,108,110,118),"abort is not a whiff");
        ok(!c.edge(30,5,111,true)&&c.take(30,112,true)==NONE,"cancelled attack does not start a thrust");
        c=make();
        c.edge(30,4,104,false);
        ok(!c.edge(30,5,105,true),"unconfirmed hit not used for a decision");
        ok(c.resolve(30,ACCEPTED,107,111,117)&&!c.edge(30,6,108,true),"press cannot carry across confirmation");
        c.edge(30,7,109,false);
        ok(c.edge(30,8,110,true)&&c.take(30,111,true)==RETURN,"release then fresh press works");
        c=make();
        ok(!c.begin(31,LEFT,true,105,4,false),"flank counter excluded");
        ok(!c.begin(31,FRONT,false,105,4,false),"different spirit excluded");
        ok(c.begin(31,FRONT,true,106,6,true),"newer front attack supersedes old");
        ok(!c.resolve(30,ACCEPTED,108,111,117),"ignore old verdict");
        ok(!c.resolve(31,ACCEPTED,108,119,117),"invalid window closed");
        System.out.println("TOTAL "+count);
    }
}