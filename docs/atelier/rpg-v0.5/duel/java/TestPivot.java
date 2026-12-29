package study;

import static study.TestContact.*;
import static study.PivotContact.*;
import static study.PivotContact.Plate.*;
import static study.RiposteLink.Landing.*;
import static study.RiposteLink.Step.*;
import study.FlankTrace.Point;

public final class TestPivot {
    static Point p(double x,double z){return new Point(x,z);}
    static Pose pose(double x,double z,double a,double b){return new Pose(p(x,z),p(a,b));}
    static RiposteLink.Landing at(Pose pose,Point player,double travel){
        return landing(pose,player,travel,true,true,1,.62);
    }
    public static void main(String[] args) {
        var player=p(2,0);
        var start=pose(0,0,0,-1);
        var turned=pose(0,0,1,0);
        ok(at(start,player,2)==SIDE,"same endpoint, no turn");
        ok(at(turned,player,2)==FRONT,"turned by landing");
        ok(at(pose(0,0,-4,0),p(-2,0),2)==FRONT,"mirrored landing, normalize forward");
        ok(at(pose(2,3,0,-1),p(2,1),2)==FRONT,"translated center evaluated now");
        ok(at(pose(2,3,0,-1),p(4,3),2)==SIDE,"translated flank");
        ok(at(start,player,0)==FRONT,"passive rotation is not a sidestep");
        ok(at(start,p(.05,-2),.05)==FRONT,"wall");
        ok(at(start,player,1)==FRONT,"strict travel bound in example only");
        ok(at(start,player,-2)==FRONT,"opposite displacement");
        ok(at(start,p(0,0),2)==INVALID,"zero separation");
        ok(at(pose(0,0,0,0),player,2)==INVALID,"missing forward");
        ok(at(start,p(Double.NaN,0),2)==INVALID,"bad player position");
        ok(landing(start,player,2,false,true,1,.62)==INVALID,"different live part");
        ok(landing(start,player,2,true,false,1,.62)==INVALID,"cancelled movement");
        var c=TestDeflect.air();
        ok(c.edge(30,5,109,true)&&c.take(30,111,true)==NONE,"single input in air");
        ok(c.finishLateral(30,88,114,at(turned,player,2)),"front at landing");
        ok(c.take(30,114,true)==PLAIN,"earlier turn starts plain");
        var p1=new Swing(501,PLAIN,80,140);
        ok(p1.finish(501,HARD).damage()==8,"plain uses 80 before plate");
        c=TestDeflect.air();
        ok(c.edge(30,5,109,true)&&c.finishLateral(30,88,114,at(start,player,2)),"side at landing");
        var s=c.take(30,114,true);
        ok(s==RETURN,"return selected once");
        ok(!c.finishLateral(30,88,115,at(turned,player,2))&&c.take(30,115,true)==NONE,"no reselection");
        var late=new Swing(502,s,80,140);
        ok(late.finish(501,HARD)==null,"old event ignored");
        var rebound=late.finish(502,HARD);
        ok(rebound.step()==RETURN && rebound.recoil() && rebound.damage()==14,"return vs hard uses 140");
        ok(late.finish(502,HARD)==null && late.finish(502,COAT)==null,"no second surface");
        var flank=new Swing(503,s,80,140).finish(503,COAT);
        ok(flank.step()==RETURN&&!flank.recoil()&&flank.damage()==56,"same return vs coat");
        ok(new Swing(504,s,80,140).finish(504,OPEN_CRACK).damage()==182,"crack independent");
        var miss=new Swing(505,s,80,140).finish(505,MISS);
        ok(miss.damage()==0&&!miss.recoil()&&miss.step()==RETURN,"miss keeps animation only");
        c=TestDeflect.air();
        ok(c.finishLateral(30,88,114,FRONT)&&c.take(30,114,true)==NONE,"no input no attack");
        System.out.println("TOTAL "+count);
    }
}
