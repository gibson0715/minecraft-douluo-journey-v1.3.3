package com.douluo.ui.client;

import static java.lang.Math.*;
import static com.douluo.ui.client.CelestialStage.*;

/** Supports keep the ally's chest and enemy cast telegraphs visible. */
final class GroveScore {
    private static final int[] D={-1,1};
    private static final double TAU=PI*2;
    static void play(Act a){
        switch(a.w){
            case 7->vine(a);
            case 10->anthem(a);
            case 13->tower(a);
            case 14->flower(a);
            case 15->banquet(a);
        }
    }
    private static void vine(Act a){
        double w=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->a.piece(11,0,.039,0,1.182-.18*w,0.,.227*t,0.);
            case 2->{
                for(int d:D)a.piece(4,0,.274+.411*w,-d*.52*(1.-w),1.071,
                        d*(.69-.626*w),d>0?0:PI,0);
            }
            case 3->{
                a.place(2,0,.127,.476*p,1.,1.,1.251,-.06+.064*w,.015,.374*t);
                for(int d:D)a.piece(3,d*.192,.214*d,-.552,.81,.26*d,-.172*d,.273*t);
            }
            case 4->a.piece(10,0,.175+.14*p,0,1.153,-1.187,.018*t,0);
            case 5->{
                for(int i=0;i<8;i++){
                    double ang=TAU*i/8;
                    double rise=ramp(.065*i,.602+.049*i,w);
                    a.piece(5,1.046*sin(ang),-.391+.928*rise+.13*p,1.046*cos(ang),
                            .71+.058*sin(2.33*i),-1.78+.11*p,ang,.117*t+i);
                }
            }
            case 6->{
                for(int d:D){
                    a.place(6,.464*d,.343,.018,.79,.80,1.011,1.467,d*.51,d*.234);
                    a.piece(3,d*.732,.45,.73+p,.921,.154,d*.296,t*.234);
                }
            }
            case 7->a.piece(7,0,.07+.217*w,0,.757+.436*w+.569*p,.043,.328+.047*t,0);
            case 8->{
                a.piece(8,0,.14,.081,1.24,-.09,.213-.223*w,.091*sin(t*.237));
                for(int i=0;i<7;i++){
                    double ang=i*.953+.287*t;
                    a.piece(3,.412*cos(ang),.19+.411*sin(ang),-1.34+.384*i,
                            .52+.059*i,-.481*cos(ang),-.552*sin(ang),ang);
                }
            }
            case 9->{
                a.piece(9,0,.642,0,1.109,.037,.273*t,.015);
                for(int j=0;j<3;j++){
                    double ang=-.26*t+j*2.094;
                    a.piece(3,1.216*cos(ang),.621+.397*sin(ang),1.216*sin(ang),1.322,.49,-ang,ang);
                }
            }
            case 10->{
                a.body(0,.51-.18*p,0,1.026,.182,-.08*t,0);
                for(int i=0;i<9;i++){
                    double ang=TAU*i/9+.093*t,r=1.141+.47*p;
                    a.piece(3,r*sin(ang),-.216+.21*sin(ang*2),r*cos(ang),1.015,-.867,ang,.131*t);
                }
            }
        }
    }

    private static void anthem(Act a){
        double w=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->{
                for(int j=-1;j<=1;j++)
                    a.piece(2,.153*j,-.137*abs(j),.627*p-.277*abs(j),.862-.126*abs(j),
                            .073*j,.098*j,t*.293+.46*j);
            }
            case 2->{
                a.piece(4,0,.12,0,.846,-.199,.19*t,.144);
                for(int d:D)a.piece(3,.573*d,.037,.091,.91,-1.12,d*.629,d*.279);
            }
            case 3->{
                for(int i=0;i<5;i++){
                    double ang=i*TAU/5+.78*w;
                    a.piece(4,.832*cos(ang),.218,.832*sin(ang),.489,-.14,-ang,.186);
                    a.piece(2,.832*cos(ang),.76,.832*sin(ang),.661,-1.566,ang,t*.217);
                }
            }
            case 4->{
                a.body(0,-.318+.343*w,0,.72+.141*p,.132,t*.173,.06);
                for(int i=0;i<7;i++){
                    double angle=i*TAU/7,r=.71+.494*p;
                    a.piece(3,r*sin(angle),.28,r*cos(angle),.81,-.095,angle,.117*t);
                }
            }
            case 5->{
                a.piece(4,0,.371,.0,1.38,.151,.087*t,-.141);
                for(int j=0;j<8;j++){
                    double ang=j*TAU/8+.811*w,r=1.613-.823*w-.299*p;
                    a.piece(2,r*cos(ang),.148+.236*cos(j*PI),r*sin(ang),.691,-.263,-ang-1.57,.423*j);
                }
            }
            case 6->{
                for(int j=-3;j<=3;j++){
                    double ang=.267*j;
                    a.piece(3,.441*j,.159*sin(1.274*j)+.17,.274+.793*p-.091*abs(j),.897,
                            -.197*sin(ang*2),ang,t*.39+j);
                }
            }
            case 7->{
                a.piece(4,0,.338,.216,.88-.434*p,.38,.22*t,0);
                for(int d:D)a.piece(3,.527*d,.061,.331,.82,-.74,.66*d,.71*d);
            }
            case 8->{
                if(a.wave==0 && a.t<.48){
                    a.opacity=1.-ramp(.011,.412,a.t);
                    a.body(0,1.576,0,.862,-.097,-.27*t,.214);
                    a.opacity=1;
                }
                // The severed petals become rotating crescent blades in a falling vortex.
                for(int i=0;i<17;i++){
                    double k=i/16.,ang=i*.927+.31*t+.813*a.wave;
                    double r=.313+.618*k+.62*p;
                    a.piece(3,r*cos(ang),.154+1.63*k+1.14*(1-w)-.53*p,r*sin(ang),
                            .438+.244*k,.473,-ang,ang*.711+.36*t);
                }
            }
            case 9->{
                a.piece(4,.0,.56,.0,.872,.39,.83*w,0);
                for(int j=0;j<8;j++){
                    double angle=j*PI*.25+.921*w;
                    a.piece(3,1.19*cos(angle),.071+.381*cos(j*PI),1.19*sin(angle),
                            .729,-.147,-angle,.11*w+.2*j);
                }
            }
            case 10->{
                a.body(0,1.653+.28*w,0,1.03,.136,.174*t,.061);
                for(int j=0;j<10;j++){
                    double ang=j*TAU/10,r=1.37-.644*p;
                    a.piece(2,r*sin(ang),.92+1.051*(1.-w)+.33*cos(j*PI)-.41*p,r*cos(ang),
                            .816,1.24,PI+ang,.37*t+j);
                }
            }
        }
    }
    private static void tower(Act a){
        double w=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(2,.01,.516-.392*w,.13,.941,.646,.021,.19*t);
                a.piece(3,.31,.711,.213,.466,-.363,.234,-.144);
            }
            case 2->{
                for(int d:D)for(int j=0;j<2;j++)
                    a.piece(2,(.412+.18*j)*d,-.647+.241*j,.526*p-.48*j,.741,.012,d*.266,.119*t+.541*d);
            }
            case 3->{
                for(int j=0;j<3;j++){
                    double a0=j*2.094+.137*t;
                    a.piece(3,.63*sin(a0),-.149,.63*cos(a0),.63,-.074,a0,.13);
                }
            }
            case 4->{
                a.piece(0,0,.381+.531*w,0,.619,0,.183*t,0);
                for(int j=0;j<5;j++){
                    double ang=j*TAU/5+.183*t;
                    a.piece(3,.948*sin(ang),-.388,.948*cos(ang),.47,.278,ang,-.31);
                }
            }
            case 5->{
                for(int j=-2;j<=2;j++)
                    a.piece(2,.238*j,.375+.121*abs(j),.69*p-.141*abs(j),.742,-.438,.346*j,.29*t+j);
            }
            case 6->{
                for(int k=0;k<6;k++){
                    double v=k/5.,angle=1.047*k-.123*t;
                    a.piece(2,.729*cos(angle),-.721+1.51*v,.729*sin(angle),.634,-1.078,-angle,.37*t);
                }
            }
            case 7->{
                for(int k=0;k<7;k++){
                    double v=k/6.,angle=.8976*k+.174*t;
                    a.piece(3,.883*cos(angle),-.749+1.136*v,.883*sin(angle),.415,-1.311,-angle,.12*t);
                }
            }
            case 8->{
                a.piece(4,0,.927+.289*w,0,.66,0,.104*t,0);
                a.piece(3,0,-.48,0,.871,-1.53,.139*t,0);
            }
            case 9->{
                a.piece(4,0,1.16,0,.791,0,-.083*t,0);
                for(int j=0;j<9;j++){
                    double r=.467+.422*w,ang=j*TAU/9+.09*t;
                    a.piece(2,r*sin(ang),.332,r*cos(ang),.847,1.619,ang,.257*t);
                }
            }
            case 10->{
                a.body(0,.813,0,.947,0,.087*t,0);
                for(int j=0;j<7;j++){
                    double r=1.181+.425*p,ang=j*TAU/7-.136*t;
                    a.piece(3,r*sin(ang),-.114+.083*cos(t*.3+j),r*cos(ang),.561,-.778,ang,.18*t);
                    a.piece(2,r*sin(ang),.941,r*cos(ang),.964,-1.311,ang,-.443);
                }
            }
        }
    }
    private static void flower(Act a){
        double p=a.release,w=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                for(int i=0;i<5;i++){
                    double ang=i*2.399+.13*t,r=.47+.14*sin(.29*t+i);
                    a.piece(3,r*cos(ang),.99+.213*i-1.628*(w*.54+p*.46),r*sin(ang),
                            .445+.047*i,1.007+.26*sin(t*.33+i),ang,.146*t+i);
                }
            }
            case 2->{
                a.piece(4,0,-.613+.761*p,0,.901,.153,.11*t,.07);
                for(int d:D)a.piece(2,.413*d,.051,.012,.583,-1.42,.526*d,.077*t);
            }
            case 3->{
                for(int i=0;i<3;i++){
                    double ang=2.094*i+.226*t;
                    a.piece(3,.463*cos(ang),-.386+.379*i+.451*p,.463*sin(ang),.687,-.661,-ang,.14*t);
                }
            }
            case 4->{
                for(int j=0;j<7;j++){
                    double ang=j*TAU/7+.073*t;
                    a.piece(2,.877*sin(ang),-.116,.877*cos(ang),.637,-1.113,ang,.317*j);
                }
            }
            case 5->{
                a.piece(4,0,.89,0,.69,.136,.377*w,.09);
                for(int j=0;j<4;j++){
                    double ang=j*1.571+.139*t;
                    a.piece(3,.761*sin(ang),.076,.761*cos(ang),.774,1.015,ang,.174*t);
                }
            }
            case 6->{
                a.body(0,.232+.181*p,0,.719,-.122,.064*t,.081);
                for(int j=0;j<6;j++){
                    double ang=j*TAU/6-.13*t,r=.73+.4*p;
                    a.piece(3,r*cos(ang),.081+.117*cos(.181*t+j),r*sin(ang),.57,.218,-ang,0);
                }
            }
            case 7->{
                for(int i=0;i<5;i++){
                    double angle=i*TAU/5+.18*t;
                    a.piece(3,.474*cos(angle),-.809+.674*w+.112*i,.474*sin(angle),.56,-.614,-angle,.216*t);
                }
            }
            case 8->{
                for(int j=0;j<9;j++){
                    double ang=j*2.399,r=j==0?.0:.449+.118*j;
                    a.piece(4,r*cos(ang),.038+.277*w,r*sin(ang),
                            .322+.066*(j%3),.123*cos(j),-ang,.154*sin(j));
                }
            }
            case 9->{
                a.body(0,.819,0,.886,.265,.093*t,.135);
                for(int j=0;j<9;j++){
                    double r=1.268-.448*p,ang=j*TAU/9-.084*t;
                    a.piece(3,r*cos(ang),-.418+.125*j,r*sin(ang),.734,-.86,-ang,.111*t);
                }
            }
            case 10->{
                a.body(0,1.116,0,1.069,-.034,.065*t,0);
                for(int j=0;j<5;j++){
                    double ang=j*TAU/5+.812*w,r=1.155+.276*p;
                    a.piece(2,r*sin(ang),.367,r*cos(ang),.914,-1.823,ang,.29*t+j);
                    a.piece(3,r*sin(ang),1.348+.131*cos(.29*t+j),r*cos(ang),.581,-.46,ang,.317*t);
                }
            }
        }
    }
    private static void banquet(Act a){
        double p=a.release,w=a.wind,t=a.age;
        switch(a.slot){
            case 1->a.piece(2,.39-.261*w,.29+.316*sin(PI*w)-.39*p,.318,.799,.076,1.568+.487*p,.121);
            case 2->{
                a.piece(3,0,.197+.499*w-.487*p,.072,.829,-.491,1.153-.26*w,.03);
                for(int d:D)a.piece(3,d*.604,-.141+.19*p,.09,.38,.112,d*.91,.51*d);
            }
            case 3->a.piece(4,0,.021+.586*w,.125,.883,-.772,1.431+.41*p,.096*t);
            case 4->{
                a.piece(0,.0,.513,0,.632,.085,.091*t,.067);
                for(int j=0;j<3;j++){
                    double ang=j*2.094-.192*t;
                    a.piece(j+2,.674*cos(ang),.791+.137*sin(ang),.674*sin(ang),.443,-.121,-ang,0);
                }
            }
            case 5->{
                // The large outline folds into the hand. The bite and six wings
                // play on the actual recipient and survive a mid-air refresh.
                double bite=ramp(.0,.34,a.t);
                a.opacity=1.-bite;
                a.piece(5,0,.344-.208*bite,.263,.72-.49*bite,-.017,.78+.537*w,.176*sin(.312*t));
                a.opacity=1;
            }
            case 6->{
                for(int j=0;j<3;j++){
                    double ang=j*2.094+.293*t;
                    a.piece(6,.548*cos(ang),-.276+.391*j,.548*sin(ang),.543,-.716,-ang,.21);
                }
            }
            case 7->{
                for(int d:D)a.place(7,d*(.234+.346*w),.137,.62,.613,.613,d*.613,
                        -.33,d*.136+.221,1.28*d);
            }
            case 8->a.piece(8,.719*cos(.257*t),.521+.18*sin(.447*t),.576*sin(.257*t),.761,
                    -.261,.166*t,.263*cos(.17*t));
            case 9->{
                a.piece(9,0,.637,.313,.844,.02,1.227,t*.154);
                for(int d:D)a.piece(9,d*.63,.043,.17,.482,-.783,.71*d,.329*d);
            }
            case 10->{
                a.body(0,.37,0,.819,.078,.093*t,.033);
                for(int j=0;j<8;j++){
                    double ang=TAU*j/8-.11*t,r=1.11+.131*cos(t*.4+j);
                    a.piece(10-j,r*cos(ang),.343+.296*sin(.263*t+j),r*sin(ang),.416,-.112,-ang,.047*t);
                }
            }
        }
    }
    private GroveScore(){}
}
