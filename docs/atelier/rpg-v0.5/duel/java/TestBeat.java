package study;

import static study.SecondBeat.Outcome.*;
import static study.SecondBeat.DrawOut.Mark.*;
import static com.douluo.ui.GuardRules.*;
import static com.douluo.ui.GuardRules.Result.*;
import static study.ContactFeedback.Material.*;
import static study.TestContact.*;

public final class TestBeat {
 static SecondBeat example(boolean heavy){
    SecondBeat gate=new SecondBeat();
    if(!gate.crossed(4,100,PARRY,BLUE,heavy,false))throw new AssertionError();
    return gate;
 }
 static SecondBeat.Outcome at(int time,boolean heavy){
    return example(heavy).input(4,1,time,true,true,false,true,true);
 }
 public static void main(String[] args){
    SecondBeat s=example(true);
    ok(s.input(4,1,100,true,true,false,true,true)==WAIT,"contact press is discarded");
    ok(s.input(4,2,103,true,true,false,true,true)==IGNORE,"held through separation");
    ok(s.input(4,3,104,false,false,false,true,true)==IGNORE,"release is not attack");
    ok(s.input(4,4,104,true,false,true,true,true)==RIGHT,"new press selects current side");
    ok(s.input(4,5,105,true,true,false,true,true)==IGNORE,"no second riposte");
    ok(!s.crossed(4,110,PARRY,BLUE,true,false),"contact replay cannot reopen");
    ok(s.crossed(5,110,PARRY,BLUE,false,true),"new parry while attack held");
    ok(s.input(5,6,112,true,true,false,true,true)==IGNORE,"held before contact");
    s.input(5,7,112,false,false,false,true,true);
    ok(s.input(5,7,113,true,true,false,true,true)==IGNORE,"reject sequence replay");
    ok(s.input(4,8,113,true,false,true,true,true)==IGNORE,"reject wrong epoch");
    ok(s.input(5,8,113,true,true,false,true,true)==LEFT,"valid side press");
    ok(at(101,false)==WAIT && at(102,false)==LEFT,"light marker");
    ok(at(102,true)==WAIT && at(103,true)==LEFT,"heavy marker");
    ok(at(117,true)==LEFT && at(118,true)==FRONT,"flank original end");
    ok(at(131,true)==FRONT && at(132,true)==EXPIRED,"front original end");
    ok(example(true).input(4,1,104,true,false,true,true,false)==FRONT,"obstruction fallback");
    ok(example(true).input(4,1,104,true,true,true,true,true)==FRONT,"opposing sides cancel");
    s=example(false);
    ok(s.input(4,1,105,true,false,true,false,true)==WAIT,"busy does not buffer");
    ok(s.input(4,2,106,true,false,true,true,true)==IGNORE,"becoming free does not reissue");
    s.close();
    ok(s.input(4,3,106,true,false,true,true,true)==IGNORE,"world change clears window");
    ok(!s.crossed(6,106,BLOCK,BLUE,true,false) && !s.crossed(7,107,DODGE,RED,true,false),"ordinary guard and red slip are separate");
    ok(s.crossed(8,109,PARRY,YELLOW,false,false) && s.input(8,4,111,true,true,false,true,true)==FRONT,"no new yellow flank");
    var cue=new SecondBeat.DrawOut();
    var hit=r(5,HIT,FLESH,true,0);
    ok(cue.begin(r(5,PARRY,WEAPON,true,0),true,false,false,false,true)==NONE,"no blood on bind");
    ok(cue.begin(r(5,HIT,ARMOR,true,0),true,false,false,false,true)==NONE,"armour has no wound");
    ok(cue.begin(hit,true,false,false,false,false)==NONE,"blood disabled");
    ok(cue.begin(hit,true,true,false,false,true)==NONE && cue.begin(hit,true,false,true,false,true)==NONE,"keep critical and break paths");
    ok(cue.begin(hit,true,false,false,true,true)==NONE && cue.begin(hit,false,false,false,false,true)==NONE,"other contacts use their own profiles");
    ok(cue.begin(hit,true,false,false,false,true)==INGRESS,"single accepted entry");
    ok(cue.begin(hit,true,false,false,false,true)==NONE,"replayed contact ignored");
    ok(cue.sample(key(6),false,true)==NONE && cue.sample(key(5),true,true)==NONE,"foreign receipt and continued overlap");
    ok(cue.sample(key(5),false,true)==LEAVE,"first leave only");
    ok(cue.sample(key(5),true,true)==NONE && cue.sample(key(5),false,true)==NONE,"glancing recross has no second release");
    var c=new SecondBeat.DrawOut(); c.begin(hit,true,false,false,false,true);
    ok(c.sample(key(5),false,false)==NONE && c.sample(key(5),false,true)==NONE,"cancel clears without a detached arc");
    System.out.println("TOTAL "+count);
 }
}
