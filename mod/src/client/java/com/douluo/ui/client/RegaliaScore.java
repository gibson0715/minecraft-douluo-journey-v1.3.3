package com.douluo.ui.client;

import static com.douluo.ui.client.CelestialStage.*;
import static java.lang.Math.*;

/** Metal has weight: draw, accelerate, bite into the world and rebound. */
final class RegaliaScore {
    private static final double TAU=2*PI;
    private static final int[] D={-1,1};
    static void play(Act a){
        switch(a.w){
            case 1->hammer(a);
            case 5->sword(a);
            case 6->seraph(a);
            case 12->gate(a);
        }
    }
    private static void hammer(Act a){
        double w=a.wind,p=a.release,t=a.age;
        double drive=ramp(.22,1,w);
        double bounce=.207*sin(4.41*p)*exp(-1.36*p);
        switch(a.slot){
            case 1->{
                a.piece(0,-.326+.33*w,1.52-1.011*drive+bounce,-.679+.92*drive,.914,
                        -.83+2.434*drive+.214*p,-.56+.483*drive,.144-.221*drive);
                if(w>.74)a.piece(2,.038,-.86+.27*p,.33,.81,-.34+.17*p,.114,.016);
            }
            case 2->{
                for(int i=0;i<5;i++){
                    double angle=i*TAU/5+.158*t;
                    a.place(2,.784*sin(angle),-.577,.784*cos(angle),.541,1.21,.746,-.441,angle,.184);
                }
            }
            case 3->{
                double r=-1.71+2.11*w+1.87*p+PI*(a.wave%2);
                a.body(.535*sin(r),.083+.32*sin(t*.374),.535*cos(r),.824,1.33,r+1.57,.381-.372*p);
                a.place(3,.512*cos(r),-.34,-.34*sin(r),.664,.462,.867,.073,r,.219*t);
            }
            case 4->{
                a.piece(4,0,.79-1.15*drive+.28*p,-.143,1.254,.34+1.39*drive,.333-.47*w,.31);
                if(w>.49)for(int i=0;i<8;i++){
                    double ang=i*PI*.25,r=.31+1.649*p;
                    a.piece(3,r*sin(ang),-.178+.379*sin(PI*p),r*cos(ang),.736,-.62+.613*p,ang,.16*i);
                }
            }
            case 5->{
                for(int i=-1;i<=1;i++){
                    a.place(2,i*.465,.018+i*.044,1.22*p-.714*abs(i),.81,1.134-.271*abs(i),.981,
                            -.467+.531*p,.24*i,-.189*i);
                    a.piece(3,.433*i,.034,.647*p-.322,.817,.061,.321*i,.326*i);
                }
            }
            case 6->{
                double phase=(a.wave%3)*.423;
                a.piece(0,-.14,.514-.364*drive,.741*p,.912,1.05+drive*.33+phase,.853-1.118*w,.068+t*.192);
                a.piece(3,.029,-.269,.891,.81,.171,.319-.377*p,.413*t);
            }
            case 7->{
                for(int i=0;i<6;i++){
                    double ang=TAU*i/6+.314*w;
                    a.piece(2,1.041*sin(ang),-.992+.43*p,1.041*cos(ang),.781,-.293,ang,0);
                }
                a.piece(3,0,-.634,0,.881,-1.43,.367*t,.017);
            }
            case 8->{
                a.piece(4,0,2.82-2.297*drive+bounce,.371,1.43,.23+1.767*drive,-.71+.743*drive,.117);
                if(w>.737)for(int i=0;i<6;i++){
                    double x=.69*cos(i*1.047),z=.69*sin(i*1.047);
                    a.place(2,x*(1+p),.167+.38*sin(p*PI),z*(1+p),.83,1.24,.76,-.333+.36*p,-1.047*i,.05);
                }
            }
            case 9->{
                a.piece(4,.12,.6+.512*drive,.437*p,.96,1.781-2.43*drive,.17,.631-.352*p);
                for(int i=-1;i<=1;i++)
                    a.place(3,i*.369,.071+.51*p,.887,.69,1.124,1.492,-.612-.115*i,.181*i,-.362*i);
            }
            case 10->{
                a.piece(4,0,3.23-2.382*drive+bounce,0,1.676,-.39+2.063*drive,.623-.59*drive,.163);
                a.piece(1,0,3.23-2.382*drive+bounce,0,1.676,-.39+2.063*drive,.623-.59*drive,.163);
                if(w>.65)for(int i=0;i<9;i++){
                    double ang=TAU*i/9+.36,r=.86+1.032*p+.151*sin(i*4.28);
                    a.piece(2,r*sin(ang),.12-.184*cos(i),r*cos(ang),.912,-.616,ang,.364*sin(i));
                    a.piece(3,.71*r*sin(ang),.163,.71*r*cos(ang),.733,.169,ang,.06);
                }
            }
        }
    }
    private static void sword(Act a){
        double w=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->{
                double yaw=1.196-1.543*w-.814*p;
                a.place(2,.578-.817*w,.123-.228*p,.13+.198*p,1.268,.941,.867,.19,yaw,.536-.355*p);
                a.piece(3,.491-.613*w,.078,.172,.79,.171,yaw+.44,.264);
            }
            case 2->{
                a.place(3,0,.014,.617*p,.918,.831,1.393,-.028,.032,.682*w+1.133*p);
                for(int d:D)a.place(2,.527*d,.04-.384*d,-.29,.693,.651,.634,.113,.274*d,1.33*d);
            }
            case 3->{
                a.body(0,.168-.143*p,-.211,.787,.774+.791*w,.027,t*.131);
                for(int i=0;i<3;i++){
                    double angle=t*.396+i*2.094;
                    a.place(3,cos(angle)*.29,sin(angle)*.29,.238,.71,.62,1.19,0,0,angle);
                }
            }
            case 4->{
                // Seven seals lock down in clockwise order, then tilt inwards.
                for(int j=0;j<7;j++){
                    double ang=j*TAU/7+1.137*w-.22*p;
                    double r=.674+.612*w-.223*p;
                    double strike=ramp(.012*j,.723+.029*j,w);
                    a.place(3,r*sin(ang),.184+1.343*(1-strike)+.046*sin(t*.24+j),r*cos(ang),
                            .847,.934,.874,1.092+.662*strike+.17*p,ang,.147);
                    if(w>.78)a.place(2,r*sin(ang),-.39,r*cos(ang),.38,.396,.293,-.046,ang,.087);
                }
            }
            case 5->{
                for(int i=0;i<4;i++){
                    double ang=i*PI*.5,r=.333+.71*w+.82*p;
                    a.piece(2,r*sin(ang),-.057+.079*sin(ang),r*cos(ang),.847,-.093,ang,.262-.471*p);
                    a.piece(3,r*sin(ang),.073,r*cos(ang),.766,.062,ang,.78*t);
                }
            }
            case 6->{
                int count=a.wave==0?16:8;
                for(int j=0;j<count;j++){
                    double ang=j*2.39996+.79*a.wave;
                    double strike=ramp(.028*j,.618+.022*j,w);
                    double slope=.213+.48*(j%5)*.25;
                    double r=(2.01-.16*(j%4))*(1.-.568*strike-.314*p);
                    a.piece(3,r*sin(ang),2.26-.196*(j%3)-1.43*strike-.39*p,
                            r*cos(ang),.463+.097*(j%3),1.57-slope,PI+ang,.417*j+.124*t);
                }
                if(a.wave==0)a.place(3,0,.786+2.05*(1-w),0,1.11,1.091,1.312,PI*.5,.01,.234*t);
            }
            case 7->{
                a.place(3,0,.078,.52*p,.83,.791,1.83,.018,.022,t*.197);
                for(int i=-1;i<=1;i+=2)
                    a.place(2,.336*i,.27*i,.257,1.,.687,.722,.219*i,.396*i,i*1.095);
            }
            case 8->{
                double a0=.826-1.351*w-.631*p;
                a.place(2,.051,.367,0,2.049,1.41,1.331,.247,a0,.091+.31*p);
                for(int j=-2;j<=2;j++)
                    a.piece(3,.521*j,-.067+.04*j,.368-.137*abs(j),.86,-.161,.381*j,.816+.087*j);
            }
            case 9->{
                for(int d:D){
                    double f=d==1?w:ramp(.27,.99,w);
                    a.tint=d==1?0x93EAFF:0x4836DB;
                    a.place(2,(.75-.89*f)*d,.247*d,.324*p,1.473,.92,1.216,.12*d,d*(1.-1.19*f),.84*d);
                    a.piece(3,-.354*d,.063,.553,1.029,-.032,.628*d*(1.-f),.814*d);
                }
            }
            case 10->{
                // Independent axes radiate from the sword master, then relay their edge
                // towards the central blade. No solid cylinder across the line of sight.
                double twist=.81*w+1.347*p;
                a.piece(0,0,.583+.431*(1-w),0,1.047,.214-.214*w,twist,0);
                for(int j=0;j<7;j++){
                    double ang=j*TAU/7+twist;
                    double r=1.091+.427*w-.371*p;
                    a.piece(3,r*sin(ang),.237+.195*sin(2*ang),r*cos(ang),.862,-1.518+.466*(1.-p),ang,.166*t);
                    a.place(2,r*sin(ang),-.231,r*cos(ang),.561,.49,.441,.02,ang+.535,-.159);
                }
            }
        }
    }
    private static void seraph(Act a){
        double w=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(2,.643-.85*w,.81-.924*w,.293,.91,-.689+1.048*w,.923-1.386*w,.857);
                for(int d:D)a.piece(3,.428*d,.229*d,.42,.653,.417*d,-.381*d,.927*d);
            }
            case 2->{
                for(int j=0;j<6;j++){
                    int d=j%2==0?1:-1;
                    double v=(j/2)*.5;
                    a.piece(3,d*(.391+.367*v),.138+.591*v,-.23,.819+.143*v,-.13-.719*v,.476*d,-.873*d);
                }
            }
            case 3->{
                for(int i=0;i<8;i++){
                    double ang=i*TAU/8+.106*t;
                    a.piece(3,.976*cos(ang),.94+1.767*(1-w)-.636*p,.976*sin(ang),.882,1.354,-ang-1.57,.31*t);
                }
                a.piece(4,0,.59,0,.531,.067,-.14*t,.039);
            }
            case 4->{
                a.piece(4,0,.031,.315,1.091,.19-.133*w,.049,.012);
                for(int d:D)a.piece(3,.514*d,.246,-.068,.633,-.86,.476*d,.42*d);
            }
            case 5->{
                a.place(2,0,.213,.879*p,1.12,1.286,1.51,.132-.144*w,0,.314*t);
                for(int d:D)a.piece(3,.314*d,.092,.811*p-.117,.96,.081,-.144*d,.878*d);
            }
            case 6->{
                a.piece(0,0,.448,-.81,.84,.417,-.23+.517*w,0);
                for(int j=-2;j<=2;j++)a.piece(3,.61*j,.156,.379+p,.832,.082,.317*j,.368*j);
            }
            case 7->{
                a.piece(4,0,.183,.196,.661,.139,.272-.32*w,.033);
                for(int d:D)a.piece(2,.832*d,.419,.104,.576,-1.492,d*.471,d*1.26);
            }
            case 8->{
                for(int i=0;i<6;i++){
                    double ang=i*TAU/6+.102*t;
                    a.piece(4,1.195*sin(ang),.017+.28*sin(.21*t+ang),1.195*cos(ang),.672,.155,ang,.127);
                    a.piece(3,1.237*sin(ang),1.149,1.237*cos(ang),.498,-1.084,ang,.4);
                }
            }
            case 9->{
                for(int i=0;i<6;i++){
                    double ang=i*TAU/6+.41;
                    a.piece(2,.833*cos(ang),1.594+1.661*(1-w)-1.117*p,.833*sin(ang),
                            .842,1.326,-ang-1.57,.238*t+.169*i);
                }
                a.piece(0,0,2.207,0,.861,.483,0,0);
            }
            case 10->{
                a.body(0,.91,-1.21,1.03,-.073,0,0);
                a.piece(4,0,.612,-.25,.974,-.038,0,0);
                a.place(2,0,.38,.853,1.352,1.234,1.476,-.785+.857*w,.024,t*.169);
                for(int d:D)a.piece(3,1.14*d,.934,.511,.898,.055,-.332*d,d*.81);
            }
        }
    }
    private static void gate(Act a){
        double p=a.release,w=a.wind,t=a.age;
        switch(a.slot){
            case 1->a.piece(2,.724-1.049*w,.118-.277*p,.314,1.13,-.327+.37*w,.867-1.37*w,.631);
            case 2->{
                for(int d:D)a.piece(3,.406*d,.08,-.523,.81,.169,-.363*d,.32*d+.214*t);
            }
            case 3->{
                for(int j=-1;j<=1;j++)
                    a.piece(3,.427*j,.336*sin(j+.41*t),.84*p-.247*abs(j),1.172-.313*abs(j),.087,.143*j,.081*t+j*.35);
            }
            case 4->{
                for(int j=0;j<4;j++){
                    double ang=j*1.571+.209*t;
                    a.piece(3,.864*cos(ang),.043+.042*j,.864*sin(ang),.926,-1.261,-ang,.29);
                }
            }
            case 5->a.place(2,.061,.617+.521*w+.274*p,.013,1.673,1.641,1.666,-1.35,.39-.313*w,.176*t);
            case 6->{
                a.piece(4,.01,.713+.821*w,0,1.029,-.015,.13*sin(t*.174),.0);
                for(int d:D)a.piece(3,.358*d,.491+.219*d,.63+.82*p,.627,.12,.24*d,.37*d);
            }
            case 7->{
                for(int d:D)a.place(2,.691*d,-.68+.317*w+.471*p,.213,d*.794,.794,.794,-1.12,.29*d,-.921*d);
            }
            case 8->{
                for(int j=0;j<5;j++){
                    double ang=j*1.257+.214*t;
                    a.piece(3,.85*sin(ang),.42*cos(ang*2),.85*cos(ang),.731,.41*sin(ang),ang+1.57,ang*1.29);
                }
            }
            case 9->{
                a.piece(4,0,1.361,0,1.19,.08,-.131,.08);
                for(int j=0;j<6;j++){
                    double ang=j*TAU/6;
                    a.piece(2,1.33*sin(ang),.557+.321*sin(.477*t+j),1.33*cos(ang),.716,-.791,ang+PI,.478*j);
                }
            }
            case 10->{
                a.body(0,.383,-.36,1.098,.183,.16,.096);
                for(int j=0;j<7;j++){
                    double ang=j*TAU/7+.249*t,r=1.491-.817*w+.234*p;
                    a.piece(3,r*sin(ang),.269+.727*cos(ang),r*cos(ang),.688,-.774,ang+1.519,.813);
                }
            }
        }
    }
    private RegaliaScore(){}
}
