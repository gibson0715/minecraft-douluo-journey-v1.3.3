package com.douluo.ui.client;

import static java.lang.Math.*;
import static com.douluo.ui.client.CelestialStage.*;

/** Collision-free free surfaces. The sample uses a held beat between two impulses. */
final class OceanScore {
    private static final double TAU=2*PI;
    private OceanScore(){}
    static void play(Act a){
        if(a.slot==1){sample(a);return;}
        double w=a.wind,u=a.t,spin=.11*a.age,p=a.release;
        double foam=.613+.33*w;
        switch(a.slot){
            case 2->{
                a.place(5,0,-.21,-.422+.682*p,foam,.416+.408*w,.886,.12,.086*sin(spin),0);
                a.piece(2,0,-.299,0,1.042+.713*p,.014,-spin,.021);
            }
            case 3->{
                a.piece(6,0,-.234,0,1.164*foam,.01,spin*1.6,.028);
                for(int i=0;i<3;i++){
                    double ang=TAU*i/3+spin;
                    a.piece(7,.813*sin(ang),.654,.813*cos(ang),.773,-1.07,ang+1.423,.419*i);
                }
            }
            case 4->{
                a.piece(7,0,.117,.643*p,1.16,-.035,.061,.37*a.age);
                a.piece(1,0,.042,-.42,.64,.12,spin,.126);
            }
            case 5->{
                a.piece(4,0,-.27,0,.836+.614*p,.033,spin,0);
                a.place(3,0,-.254,0,1.04,.216+.56*w*(1.-.64*u),.986,.073,-spin*2.1,0);
            }
            case 6->{
                for(int i=0;i<3;i++){
                    double ang=i*TAU/3+.64*spin;
                    a.piece(5,.73*sin(ang),-.31,.73*cos(ang),.84+.156*p,.124,ang,.07);
                }
            }
        }
    }
    private static void sample(Act a){
        double age=a.age,u=a.t;
        double dissolve=ramp(44.2,55.7,age),drop=ramp(39.9,54.,age);
        double floor=-.838;
        if(age<56){
            double charge=ramp(-1.3,17.6,age);
            double y=.368+.088*sin(age*.24)-1.184*drop;
            double r=(.176+.384*charge)*(1.-dissolve);
            double flatten=.116*sin(age*.317)-.72*drop;
            double x=.137*sin(age*.131)*(1.-drop);
            a.opacity=charge;
            a.place(0,x,y,0,r*(1.+.896*drop),r*(1.+flatten),r*(1.+.558*drop),.073*age,-.141*age,.03);
            a.opacity=charge*(1.-ramp(46.,54.,age));
            double spin=age*.135;
            // Twin ribbons fold into a pair of luminous crescents, then pinch off.
            double b=.61+.291*charge;
            for(int d=-1;d<=1;d+=2){
                double turn=spin+(d>0?0:PI);
                a.place(1,x,y-.068,0,b*(1.+.23*drop),.883*b*(1.-.673*drop),b,
                        .143*d+.173*cos(age*.21),turn,d*.224);
            }
        }
        if(age>49.5){
            double narrow=ramp(.027,.273,u);
            double radius=.23+1.191*ramp(49.5,58.,age)-.528*narrow+1.45*ramp(.4,.733,u);
            a.opacity=ramp(49.5,54.,age)*(1.-ramp(.821,.971,u));
            a.place(2,0,floor,.01,radius,.81,radius,0,.077*age,0);
        }
        if(u>.233){
            double launch=ramp(.237,.373,u),recoil=ramp(.746,.908,u);
            double mass=ramp(.337,.564,u)*(1-ramp(.705,.838,u));
            double h=launch*(1.-recoil);
            double r=.128+.121*h+.92*mass;
            double s=.122+.47*launch+.459*mass;
            a.opacity=ramp(.233,.288,u)*(1.-ramp(.781,.939,u));
            a.place(3,0,floor,0,r,h,r,.017,.182*age,.024);
            a.place(4,0,floor,.0,s,.073+1.06*h,s,.006,-.094*age,.017);
            if(u>.293 && u<.813){
                double v=1.213+ramp(.291,.672,u)*1.44;
                a.opacity*=.54*mass;
                a.place(2,0,floor+.026,0,v,.324,v,.0,-.073*age,.0);
            }
        }
    }
}
