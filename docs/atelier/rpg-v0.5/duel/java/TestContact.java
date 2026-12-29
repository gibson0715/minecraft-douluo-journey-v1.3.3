package study;
import com.douluo.ui.GuardRules;
import com.douluo.ui.GuardRules.Window;
import static com.douluo.ui.GuardRules.*;
import static com.douluo.ui.GuardRules.Result.*;
import static study.ContactFeedback.*;
import static study.ContactFeedback.Material.*;
import java.util.UUID;

public final class TestContact {
 static int count;
 static void ok(boolean yes,String label){if(!yes)throw new AssertionError(label);System.out.println("PASS "+label);count++;}
 static final UUID team=new UUID(0,10),p=new UUID(0,4),enemy=new UUID(0,5);
 static final V origin=new V(0,0,0),fallback=new V(0,1,.62);
 static Key key(int pulse){return new Key(team,enemy,7,pulse,p);}
 static Receipt r(int pulse,GuardRules.Result result,Material material,boolean direct,int motion){
  return new Receipt(key(pulse),30,result,direct,material,motion,fallback);
 }
 public static void main(String[] args){
  Window w=new Window();w.press(7);
  ok(w.resolve(11,BLUE,false,true,false)==BLOCK,"held four ticks before contact gives a normal block");
  ok(w.waitTicks(11)==8,"early press keeps original 12 tick rearm");
  w=new Window();w.press(8);w.release(9);
  ok(w.resolve(11,BLUE,false,true,false)==PARRY,"three ticks lead and a tap can parry");
  ok(w.waitTicks(11)==2,"successful parry re-arms after two ticks");
  ok(w.resolve(11,BLUE,false,true,false)!=PARRY,"one press cannot parry two contacts");
  w.press(20);ok(w.resolve(22,BLUE,false,true,false)==PARRY,"rearm is sufficient for second strike");
  w.hold(23);w.hold(29);ok(w.resolve(37,BLUE,false,true,false)==BLOCK,"held key does not chain parries");
  w=new Window();boolean three=true;
  for(int t:new int[]{11,22,37}){w.press(t-2);w.release(t-1);three&=w.resolve(t,BLUE,false,true,false)==PARRY;}
  ok(three,"three independent taps in the sample");
  ok(decide(RED,false,true,true,true)==HIT,"red cannot be parried");
  ok(decide(BLUE,false,false,true,true)==HIT,"no automatic parry from behind");
  ok(decide(YELLOW,true,true,true,true)==DODGE,"dodge takes priority");
  ok(fraction(BLOCK,YELLOW)==.12 && fraction(BLOCK,BLUE)==.20,"existing ordinary block fractions");
  ok(fraction(PARRY,BLUE)==0 && fraction(HIT,RED)==1,"existing parry and hit fractions");
  Segment a=new Segment(new V(-1,0,0),new V(1,0,0)),b=new Segment(new V(0,-1,0),new V(0,1,0));
  Segment far=new Segment(new V(2,0,0),new V(2,1,0)),point=new Segment(origin,origin);
  ok(cross(a,b,.09).orElseThrow().equals(origin),"crossing segments anchor at contact");
  ok(cross(a,far,.09).isEmpty(),"crossing infinite lines outside blade range");
  ok(cross(a,point,.09).isEmpty(),"zero length socket safely falls back");
  ok(cross(a,new Segment(new V(.1,.09,0),new V(.9,.09,0)),.09).isPresent(),"parallel blades at tolerance");
  ok(cross(a,new Segment(new V(.1,.091,0),new V(.9,.091,0)),.09).isEmpty(),"parallel blades outside tolerance");
  ok(cue(r(1,DODGE,WEAPON,true,0),a,b).isEmpty(),"overlap during dodge stays silent");
  ok(cue(r(1,HIT,FLESH,false,0),a,b).isEmpty(),"no real contact no impact sound");
  ok(cue(r(1,PARRY,OTHER,true,0),a,b).isEmpty(),"no metal clash on an unrelated element");
  ok(cue(r(1,HIT,FLESH,true,0),a,b).orElseThrow().sample().equals("flesh1"),"thrust into flesh");
  ok(cue(r(1,HIT,ARMOR,true,2),a,b).orElseThrow().sample().equals("iron3"),"chop on solid plate");
  ok(cue(r(1,BLOCK,WEAPON,true,1),a,b).orElseThrow().sample().equals("catch2"),"guard does not ring like parry");
  ok(cue(r(1,PARRY,WEAPON,true,2),a,b).orElseThrow().at().equals(origin),"perfect at intersection");
  ok(cue(r(1,PARRY,WEAPON,true,2),a,far).orElseThrow().at().equals(fallback),"missing pose uses trusted event point");
  Inbox box=new Inbox(); Receipt q=r(1,PARRY,WEAPON,true,2);
  ok(box.accept(q,30,a,b).isPresent()&&box.accept(q,31,a,b).isEmpty(),"packet replay is silent");
  ok(box.accept(r(2,PARRY,WEAPON,true,2),31,a,b).isPresent(),"independent pulse remains visible");
  ok(box.accept(q,51,a,b).isEmpty(),"stale packet suppressed after dedup expiry");
  box.clear();ok(box.accept(q,30,a,b).isPresent(),"new connection starts clean");
  boolean monotonic=true;
  for(double hold:new double[]{55,70,90,100}){
   double old=0;
   for(int i=0;i<=315;i++){
    double v=poseTimeMs(i,hold,315,.035);monotonic&=v>=old-1e-9 && v<=i+1e-9;old=v;
   }
   monotonic&=Math.abs(old-315)<1e-6;
  }
  ok(monotonic,"pose clock never reverses and rejoins before next swing");
  System.out.println("TOTAL "+count);
 }
}