package com.douluo.ui.client;

import com.douluo.ui.*;
import net.minecraft.util.math.Vec3d;
import static com.douluo.ui.BossBattle.*;
import static com.douluo.ui.client.BossStage.*;
import static com.douluo.ui.client.AbyssFX.*;
import static java.lang.Math.*;

/** Identity-specific magical flourishes. The actual contact boundary is always drawn before detail. */
final class BossArt {
    static final String[] ENDINGS={"锤落山倾","雷池天断","凤火归烬","白虎裂阵","一剑归鞘","圣翼裁决","蓝银缚心","碧鳞穿心",
            "幽冥瞬狩","万瓣归一","蛛丝绞月","鬼影无踪","九色镇魂","海棠谢幕","烈焰炙击","八段终摔"};
    private static final Vec3d FRONT=new Vec3d(0,0,1);
    static void nodes(FacetBatch m,State s,float time){
        if(s.rite==null)return;
        int c=s.rite.color();
        for(int i=0;i<3;i++){
            if((s.spent&(1<<i))!=0)continue;
            Vec3d p=s.rite.point(s.center,i);
            var mat=m.basis(p,BossPattern.turn(FRONT,i*120+time*1.8),1);
            double h=.91+.11*sin(time*.097+i);
            switch(s.rite.rite()){
                case COCOON -> {
                    m.gem(mat,0x421F61,0,.99,0,.61,.99,.61);
                    m.gem(mat,0xDCACEB,0,1,0,.37,1.12,.37);
                    for(int n=0;n<11;n++){
                        double a=n*TAU/11;
                        m.rod(mat,n%2==0?0xF4D8FF:0xBD71E8,.36*cos(a),.48,.36*sin(a),.39*cos(a+.8),1.58,.39*sin(a+.8),.055,.015);
                    }
                }
                case VINES -> {
                    for(int n=0;n<6;n++){
                        double a=n*TAU/6;
                        m.rod(mat,n%2==0?0x21748D:0x3FBCBA,cos(a)*1.3,0,sin(a)*1.3,cos(a+.45)*.16,.74,sin(a+.45)*.16,.036,.144);
                    }
                    m.gem(mat,0x87FFE1,0,.93,0,.21,.39,.21);
                }
                case SEAL -> {
                    m.plate(mat,0x513446,0,.04,0,.69,.07,.69,.94,6);
                    m.gem(mat,0xB81D41,0,h,0,.163,.56,.16);
                    m.gem(mat,0xFFDE99,0,h,0,.22,.095,.22);
                }
                case TIDE -> {
                    for(int n=0;n<5;n++){
                        double a=n*TAU/5;
                        m.gem(mat,n%2==0?0x276CBA:0x6ED1F9,cos(a)*.47,h+.15*sin(time*.18+n),sin(a)*.47,.072,.18,.085);
                    }
                    m.gem(mat,0xB5EDFF,0,h,0,.21,.347,.21);
                }
            }
        }
    }
    static void floor(FacetBatch mesh,State s,float delta){
        BossTelegraph.fill(mesh,s,delta);
        float age=s.action==IDLE?SceneDirector.time()+delta:s.t(delta);
        boolean whale=s.key.equals("deep_sea_whale");
        var p=s.pos(delta);
        if(s.second && s.action!=SHIFT && whale)surfaces(mesh,p,s.axis,s.action,age,s.target);
        else if(s.action!=DEATH)shade(mesh,p,s.axis,s.height()*(whale?.61:.36),s.height()*(whale?.83:.277),.84);
        if(s.second && s.rite!=null && s.action!=DEATH){
            var m=mesh.basis(s.center.add(0,.019,0),FRONT,1);
            mesh.alpha=28;
            int color=s.rite.color();
            double r=s.action==SHIFT?10*ease(.04,.61,s.pct(delta)):10;
            if(r>.1)for(int i=0;i<56;i++){
                double a=i*TAU/56,b=(i+1)*TAU/56;
                mesh.tri(m,color,0,0,0,r*cos(a),0,r*sin(a),r*cos(b),0,r*sin(b));
            }
            mesh.alpha=255;
        }
    }
    private static void rite(LightBatch b,State s,Vec3d p,float now,float delta){
        if(!s.second || s.rite==null)return;
        int col=s.rite.color();boolean change=s.action==SHIFT;
        double k=change?s.pct(delta):1;
        if(change){
            if(s.rite.rite()==EncounterPhase.Rite.TIDE)ascend(b,p,s.axis,s.t(delta),s.duration,1);
            else{
                for(int i=0;i<6;i++){
                    double u=period(1.47*k+i/6.);
                    double radius=s.rite.rite()==EncounterPhase.Rite.VINES?(1-u)*8.5:u*8.5;
                    b.ring(s.center.add(0,.08,0),radius,.19,col,.68*sin(PI*u),48);
                }
                for(int j=0;j<18;j++){
                    Vec3d prev=null;
                    for(int i=0;i<=13;i++){
                        double a=TAU*j/18+now*.074+i*.13,u=i/13.;
                        Vec3d x=at(p,(.21+u*2.5)*sin(PI*k),a,3.41*u);
                        if(prev!=null)b.ray(x,prev,.09,j%2==0?col:0xffeded,.71*sin(k*PI));
                        prev=x;
                    }
                }
            }
        }
        if(k<.39)return;
        if(s.rite.rite()==EncounterPhase.Rite.TIDE){
            for(int i=0;i<3;i++)water(b,s.center,5.4+4*period(now*.007+i/3.),.09,now+i*17,COLD,.26,72);
        }else if(s.rite.rite()==EncounterPhase.Rite.COCOON){
            for(int i=0;i<12;i++){
                double a=i*TAU/12;
                b.ray(s.center,at(s.center,9.6,a,.02),.065,col,.35);
                for(int j=2;j<10;j+=2)b.ray(at(s.center,j,a,.02),at(s.center,j,a+TAU/12,.02),.059,col,.32);
            }
        }else if(s.rite.rite()==EncounterPhase.Rite.SEAL){
            b.ring(s.center,7.54,.19,col,.42,60);
            b.ring(s.center,7.87,.047,0xffbc82,.73,60);
            for(int i=0;i<6;i++)b.ray(at(s.center,7.54,i*PI/3,.04),at(s.center,7.54,(i+2)*PI/3,.04),.076,col,.33);
        }
        for(int i=0;i<3;i++){
            if((s.spent&(1<<i))!=0)continue;
            Vec3d q=s.rite.point(s.center,i);
            double size=s.rite.rite()==EncounterPhase.Rite.COCOON?.74:2.15;
            int color=s.rite.rite()==EncounterPhase.Rite.TIDE?0x51F0D3:col;
            b.ring(q,size,.09,color,.73,40);
            b.arc(q,size-.16,.123,0xffffff,.68,12,now*.051,1.46);
            light(b,q.add(0,1,0),.65,color,.61);
            if(s.rite.rite()==EncounterPhase.Rite.VINES){
                for(int z=-1;z<=1;z+=2){
                    Vec3d old=s.center;
                    for(int n=1;n<=27;n++){
                        double u=n/27.;
                        Vec3d next=s.center.lerp(q,u).add(.29*z*cos(11*u),.19+.16*sin(18*u),z*.36*sin(14*u));
                        b.ray(old,next,.096,color,.59);old=next;
                    }
                }
            }
        }
    }
    static void draw(LightBatch b,State s,float delta){
        float age=s.action==IDLE?SceneDirector.time()+delta:s.t(delta);
        float now=SceneDirector.time()+delta;
        int hue=s.id.tint(),num=s.id.number();
        var p=s.pos(delta);double h=s.height();
        if(s.action==DEATH){execution(b,s,p,delta);return;}
        BossTelegraph.draw(b,s,delta);
        if(b.left()<256)return;
        rite(b,s,p,now,delta);
        double k=s.pct(delta);
        if(num==4 && s.second){
            var rig=MartialRig.model(s.rig());
            if(rig!=null)shine(b,rig,p,s.axis,s.action,age,s.duration,s.action==SHIFT?ease(.42,.71,k):1,now,s.target);
        }
        if(s.action==INTRO || s.action==SHIFT){
            double g=sin(k*PI);
            if(num==4 && s.action==SHIFT)return;
            int n=switch(num){case 1->5;case 2->2;case 3,9->6;case 4->7;case 5->9;case 6->2;case 7->5;case 8->12;case 10->3;case 11->8;case 12->8;case 13->9;default->4;};
            for(int j=0;j<n;j++){
                double a=j*TAU/n+age*.029;
                Vec3d prev=null;
                for(int i=0;i<=22;i++){
                    double v=i/22.,e=a+v*PI;Vec3d at;
                    switch(num){
                        case 1,13 -> at=at(p,(.45+g)*(.42+j*.372),a+v*TAU,.11+v*j*.019);
                        case 2 -> at=at(p,h*(.59-.19*v),e+age*.061,h*v);
                        case 3 -> at=at(p,.94+v*h,a,.19+v*v*h*.64);
                        case 4 -> at=at(p,1.9+j*.55,e-.066*age,.13+.14*cos(6*e));
                        case 5 -> at=local(p,s.axis,(j-4)*.63*v,.41+h*v*(1.61-.048*abs(j-4))+.23*sin(a+v),-1.24*v+.45*sin(PI*v));
                        case 6 -> at=local(p,s.axis,2.25*cos(e),h*.61+1.83*sin(e),-.91);
                        case 7 -> at=at(p,1.9+v*.71,e+.27*sin(33*v),h*1.6*v);
                        case 8 -> at=local(p,s.axis,cos(a)*(1+v)*1.78,h*.38+(1+v)*sin(a),-1.61+v*.54);
                        case 9 -> at=local(p,s.axis,(j-2.5)*.58*cos(e),h*.6+2.17*sin(e),-1.04);
                        case 10 -> at=local(p,s.axis,(j-1)*(1.1+v*.53),4.14*v,-.47-v);
                        case 11 -> at=at(p,.91+v*2.65,a+.34*sin(PI*v),.14+1.51*sin(v*PI*1.4));
                        default -> at=at(p,3.58*v,a,.04+h*.81*(1-v));
                    }
                    if(prev!=null)b.ray(prev,at,.016+.112*sin(v*PI),hue,g*.58);
                    if(i%3==1)b.dot(at,.146,0xffe2cb,g*.57);
                    prev=at;
                }
            }
            if(num==12)for(int i=0;i<5;i++)b.ring(p.add(0,.09+i*.12,0),.92+i*.77,.07,hue,g*.46,8);
        }else if(s.action==DOWN){
            b.arc(p.add(0,h*.74,0),h*.43,.104,0xffd67c,.83,32,now*.047,TAU*(1-k));
        }else if(s.striking()){
            if(s.hits()==0){
                b.ring(p.add(0,h*.52,0),1.1,.13,hue,.74,28);
                return;
            }
            for(int i=0;i<s.hits();i++){
                double since=age-s.wind-s.interval()*i;
                if(since< -7 || since>11)continue;
                if(num==4 && s.second)continue;
                var z=BossTelegraph.zone(s,i);
                Vec3d q=z.center().add(0,.123,0);
                double v=max(0,since/11),e=(1-v)*ease(-7,0,since);
                if(z.line()){
                    for(int d=0;d<3;d++){
                        Vec3d old=null;
                        for(int step=0;step<32;step++){
                            double u=step/31.,a=d*TAU/3+u*10+.27*age;
                            Vec3d point=z.at(cos(a)*z.width()*.53,u*z.length()).add(0,.86+.54*sin(a),0);
                            if(old!=null)b.ray(old,point,.061+e*.12,hue,e);
                            old=point;
                        }
                    }
                }else{
                    double r=z.inner()+(z.radius()-z.inner())*sqrt(v);
                    for(int j=0;j<64;j++){
                        double a=TAU*j/64,x=r*cos(a),y=r*sin(a);
                        if(!z.local(x,y))continue;
                        Vec3d pos=z.at(x,y).add(0,.09,0);
                        double dy=(.18+hash(j)*min(2.41,z.radius()*.424))*sin(v*PI);
                        b.ray(pos,pos.add(0,dy,0),.059+.086*hash(j),hue,e*.57);
                        b.dot(pos.add(0,dy,0),.112,j%3==0?0xffffeb:hue,e);
                    }
                }
                light(b,q.add(0,.52,0),.81,hue,e);
            }
        }
    }
    private static void execution(LightBatch b,State s,Vec3d p,float delta){
        double t=s.t(delta),u=t/20.,k=ease(.16,.48,u),a=1-ease(.68,1,u);
        int w=s.wid>=1 && s.wid<=16?s.wid:5;
        int[] colors=CombatBook.weapon(w).colors();
        Vec3d f=s.axis;
        Vec3d target=p.add(0,s.height()*.53,0);
        if(s.target.distanceTo(p)<18)b.ray(s.target.add(0,1,0),target,.41,colors[0],.52*k*a);
        int cuts=switch(w){case 1,2,5,14->1;case 6,8,13->6;case 3,10->12;case 9,11,16->8;default->4;};
        for(int j=0;j<cuts;j++){
            double q=j*TAU/cuts+w*.293;
            Vec3d prev=null;
            for(int i=0;i<=38;i++){
                double h=i/38.,v=2.*h-1;
                if(h>k+.025 || h<max(0,(u-.42)*1.77))continue;
                double x=4.1*v,y=.26*sin(PI*h),z=0;
                switch(w){
                    case 1 -> {x=0;y=6.7-10*h;}
                    case 2 -> {x=.21*sin(h*47);y=5-8*h;z=.28*cos(h*66);}
                    case 3 -> {x=v*3.3;y=1+sin(PI*h)*2.31;z=1.7*sin(q+h);}
                    case 4 -> {x=v*3.46;y=j*.28-.31;}
                    case 5 -> {x=v*6.71;y=0;}
                    case 6 -> {x=2.1*cos(q);y=4.67-6.43*h;z=2.1*sin(q);}
                    case 7 -> {x=(1-h)*4.2*sin(q+h*8);y=4.3*h-2;z=cos(q+h*8)*3.12*(1-h);}
                    case 8 -> {x=cos(q+h*9)*1.28;y=4.06*h-2;z=sin(q+h*9)*1.28;}
                    case 9 -> {x=v*2.6;y=sin(PI*h)*.74;z=sin(q)*1.31;}
                    case 10,14 -> {x=sin(PI*h)*2.65;y=v*1.33;z=cos(q)*1.53;}
                    case 11 -> {x=v*3.15;y=sin(PI*h)*.22;z=cos(q)*h;}
                    case 12 -> {x=v*3.5;y=sin(v*PI);z=cos(q)*1.71;}
                    case 13 -> {x=(1.5+v)*cos(q+h*TAU);y=v*2.34;z=(1.5+v)*sin(q+h*TAU);}
                    case 15 -> {x=2.12*cos(q+h*PI);y=v*1.94;z=2.12*sin(q+h*PI);}
                    case 16 -> {x=v*2.61;y=sin(PI*h)*1.33;z=sin(q)*2;}
                }
                double ang=switch(w){case 1,2,6,7,8,13,15->0;case 5->.125;case 4->-.76;default->q;};
                Vec3d vtx=local(target,f,x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang),z);
                if(prev!=null){
                    b.ray(prev,vtx,.31,colors[j%2],a*.63);b.ray(prev,vtx,.067,0xfffbe6,a*.91);
                }
                prev=vtx;
            }
        }
        if(u>.41)shock(b,p,w,(u-.41)*30,4.24,colors[1],a);
        light(b,target,1.53,colors[0],sin(PI*k)*a);
        for(int j=0;j<125;j++){
            double h=hash(j+2),r=(1-k)*3.1+max(0,u-.46)*7;
            Vec3d point=at(target,r*h,j*2.4+h*PI*u,r*(hash(j+18)-.37));
            b.dot(point,.036+.139*h,j%3==0?0xfff8ea:colors[j%2],a);
        }
    }
    private BossArt(){}
}
