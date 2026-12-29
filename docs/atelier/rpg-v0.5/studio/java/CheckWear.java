package study;
import static study.WearGuide.*;
import static study.WearGuide.Form.*;
public final class CheckWear {
 static int checks=0;
 static void expect(boolean ok,String label){
    if(!ok)throw new AssertionError(label);
    System.out.println("PASS  "+label);checks++;
 }
 public static void main(String[] args){
    Link ring=new Link("p1","drop1",1);
    Frame idle=new Frame(true,false,false,false,false);
    Frame away=new Frame(false,false,false,true,false);
    Frame combo=new Frame(true,true,false,true,false);
    Frame bridge=new Frame(true,false,true,true,false);
    Frame tunnel=new Frame(true,false,false,false,true);
    Input k=new Input(ring,false,0);
    WearGuide g=new WearGuide(ring);
    expect(g.settle(idle).form()==FOLLOW,"default follows");
    Request first=k.poll(true,false);
    expect(g.accept("p1",first),"tap");
    int repeat=0;
    for(int t=0;t<100;t++)if(k.poll(true,false)!=null)repeat++;
    expect(repeat==0,"hold produces no more changes");
    expect(k.poll(false,false)==null,"release ignored");
    expect(!g.accept("p1",first),"duplicate request");
    expect(g.settle(away).waitFor()==Pending.ARRIVAL,"wait along route");
    expect(g.settle(away).form()==MINI,"combat mini until arrival");
    expect(g.settle(combo).waitFor()==Pending.RECOVERY,"arrived while stabbing");
    expect(g.settle(bridge).form()==MINI,"next clip accepted while hand briefly idle");
    expect(g.settle(combo).form()==MINI,"second slash");
    expect(g.settle(bridge).form()==MINI,"second transition");
    expect(g.settle(combo).form()==MINI,"final slash");
    expect(g.settle(idle).form()==WRIST,"ready after recovery");
    expect(g.settle(combo).form()==WRIST,"new attack leaves worn ring alone");
    expect(g.settle(tunnel).form()==WRIST,"already worn in tunnel");
    Request back=k.poll(true,false);k.poll(false,false);
    expect(g.accept("p1",back)&&g.settle(tunnel).form()==MINI,"switch off in tunnel");
    expect(g.settle(idle).form()==FOLLOW,"room for full ring");
    expect(k.poll(true,true)==null&&k.poll(true,false)==null,"closing chat while held");
    k.poll(false,false);
    Request on=k.poll(true,false);k.poll(false,false);
    Request off=k.poll(true,false);k.poll(false,false);
    expect(!g.accept("p2",on),"wrong sender rejected");
    expect(g.accept("p1",off)&&!g.accept("p1",on)&&g.settle(idle).form()==FOLLOW,"out of order cancel wins");
    g.accept("p1",k.poll(true,false));k.poll(false,false);g.settle(away);
    g.accept("p1",k.poll(true,false));k.poll(false,false);
    expect(g.settle(idle).form()==FOLLOW,"cancel while chasing");
    g.accept("p1",k.poll(true,false));k.poll(false,false);g.settle(combo);
    g.accept("p1",k.poll(true,false));k.poll(false,false);
    expect(g.settle(idle).form()==FOLLOW,"cancel while waiting for recovery");
    Request late=k.poll(true,false);g.close();
    expect(!g.accept("p1",late)&&g.settle(idle).form()==NONE,"closed session");
    WearGuide next=new WearGuide(new Link("p1","drop1",2));
    expect(!next.accept("p1",late)&&next.settle(idle).form()==FOLLOW,"stale request after reconnect");
    expect(!next.accept("p1",new Request(new Link("p1","drop2",2),999,true)),"other ring");
    System.out.println("TOTAL "+checks);
 }
}
