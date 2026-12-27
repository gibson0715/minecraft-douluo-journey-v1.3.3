package com.douluo.ui.client;

import static java.lang.Math.*;
import static com.douluo.ui.client.CelestialStage.*;
import static com.douluo.ui.client.SpiritSurfaces.Cue;
import static com.douluo.ui.BossBattle.*;

/** Read-only choreography on the attack's original server axis. Red / blue / amber
 * floor warnings stay visible during the wind-up and never depend on these meshes. */
final class EncounterScore {
    private static final int[] SIDES={-1,1};
    private static final double TAU=PI*2;
    private static int kit(Cue c){
        if(c.coup)return 19;
        return switch(c.castName){
            case "bo_sai_xi","deep_sea_whale","ice_scorpion"->21;
            case "tang_hao"->1;
            case "tang_san"->switch(c.action){
                case 1->22;case 2->1;case 3->23;default->7;
            };
            case "tangmen_trial"->23;
            case "garden_guardian"->c.action==1?21:8;
            case "hu_lie_na","xie_yue","yan","gu_rong","tang_chen","bi_dong","titan_ape","azure_bull_python"->20;
            case "trial_08"->23;
            case "trial_18"->2;
            default->c.castName.startsWith("trial_")?(c.castName.compareTo("trial_11")<0?20:21):0;
        };
    }
    static void warm(Cue c){
        prepare(kit(c));
        if(c.castName.equals("deep_sea_whale") || c.castName.equals("bo_sai_xi")){
            prepare(18);prepare(23);
        }
        if(c.castName.equals("ice_scorpion"))prepare(23);
        int companion=extra(c);
        if(companion!=0)prepare(companion);
        if(c.castName.equals("bi_dong"))prepare(11);
        if(c.castName.equals("yan"))prepare(3);
    }
    private static boolean large(Cue c){
        return c.action==SHIFT || c.action==INTRO || c.action==DOMAIN;
    }
    static void play(SceneFrame ctx,Cue c){
        double age=SceneDirector.time()+ctx.tickDelta()-c.at;
        if(age<0 || age>c.duration)return;
        int w=kit(c);
        if(w==0)return;
        var pos=c.point(ctx.tickDelta());
        double distance=ctx.camera().getPos().distanceTo(pos);
        if(distance>(c.hero?54:31))return;
        var book=atlas(w);
        if(book==null)return;
        c.modeled=true;
        double life=c.u(ctx.tickDelta()),t=min(1,max(0,life));
        double wind=c.active==0?1:ramp(-.23,c.active*.96,age);
        double gain=(1-ramp(.393,1,t))*(c.hero?.992:.765)*(.53+.47*ramp(.86,2.88,distance));
        boolean base=c.action==BASIC_HIT;
        boolean major=large(c);
        double scale=base?.744:major?1.361:1.;
        if(!c.coup && c.action>=0)scale*=1+.08*min(3,c.action);
        scale*=(.48+.52*wind)*(.47+.53*ramp(.55,3.82,distance));
        if(!major && !c.coup)gain*=.26+.74*wind;
        if(c.wave>0){gain*=.66;scale*=.83;}
        if(gain<.012)return;
        double yaw=-toRadians(c.yaw);
        var a=new Act(ctx,book,pos,w,1,yaw,age,wind,life,scale,gain,false,c.hero,c.wave);
        a.tint=c.rgb;
        if(c.coup){
            // One descending gilded point, locked to the actual server contact, never the neck of a giant.
            double enter=ramp(.1,1,wind);
            a.tint=0xF29938;
            a.piece(10,0,1.33*(1.-enter)-.37*a.release,0,.94+.21*enter,.04,-.52+.74*enter,.14);
            if(t>0)a.place(5,0,0,.024,1.23+.83*a.release,.811*(1-t),.87,0,0,-.411-.152*t);
            return;
        }
        int action=c.action;
        switch(c.castName){
            case "hu_lie_na"->fox(a,action);
            case "xie_yue"->moons(a,action);
            case "yan"->lava(a,action);
            case "gu_rong"->bone(a,action);
            case "tang_hao"->ancestral(a,action);
            case "tang_san"->grass(a,action);
            case "bi_dong"->empress(a,action);
            case "tang_chen"->asura(a,action);
            case "titan_ape"->ape(a,action);
            case "azure_bull_python"->python(a,action);
            case "bo_sai_xi"->seaPriest(a,action);
            case "ice_scorpion"->polar(a,action);
            case "deep_sea_whale"->whale(a,action,c.changed);
            case "tangmen_trial"->needles(a,action);
            case "garden_guardian"->garden(a,action);
            default->trial(a,c.castName,action);
        }
        int extra=extra(c);
        if(extra==0)return;
        var pair=atlas(extra);
        if(pair==null)return;
        var flare=new Act(ctx,pair,pos,extra,2,yaw,age,wind,life,scale,gain*.898,false,c.hero,c.wave);
        flare.tint=extra==18?0x27AEF5:extra==3?0xF7621F:c.rgb;
        accent(flare,c);
    }
    private static int extra(Cue c){
        return switch(c.castName){
            case "bo_sai_xi"->18;
            case "garden_guardian"->c.action==1?3:0;
            case "azure_bull_python"->switch(c.action){
                case 1->23;
                case 3->8;
                case 2,DOMAIN,INTRO,SHIFT->2;
                default->0;
            };
            case "deep_sea_whale"->c.action>=4 || c.action==SHIFT || c.changed && c.action==BASIC_HIT?23:18;
            case "ice_scorpion"->c.action==1 || c.action==2?23:0;
            case "bi_dong"->c.action==3 || c.action==0 || c.action==SHIFT?11:0;
            case "yan"->c.action==0 || c.action==1 || c.action==3?3:0;
            default->0;
        };
    }

    private static void fox(Act a,int skill){
        double w=a.wind,x=a.release,t=a.age;
        a.tint=0xF781AB;
        if(skill==1){
            for(int i=0;i<3;i++){
                double theta=TAU*i/3+.172*t;
                a.place(1,.47*cos(theta),.47*sin(theta),-.38+.94*x,.68,.67,.76,.18*sin(theta),.24*cos(theta),theta);
            }
            return;
        }
        if(skill==2){
            for(int i=-1;i<=1;i++){
                double theta=i*(.267+.777*w+.164*x);
                a.piece(0,1.59*sin(theta),.66-.42*abs(i),-1.14*(1-cos(theta)),.663-.103*abs(i),.06,.46*theta,.21*theta);
            }
            return;
        }
        if(skill==BASIC_HIT){
            a.piece(1,.36-.63*w,.11+.22*x,0,.72,-.16,1.931-1.74*w,.126);
            return;
        }
        a.piece(0,0,.134+.147*sin(.12*t),.12+.34*x,skill==0?.691:.92,-.171*(1-w),.107*cos(.08*t),.046*sin(.13*t));
        if(skill==0)return;
        // All nine brushes turn around a common root, never around their centres.
        for(int j=0;j<9;j++){
            int n=(j+1)/2*(j%2==1?-1:1);
            double phi=n*.331*(.36+.64*w)+.054*sin(.18*t+.92*n);
            double s=.77-.024*abs(n)+.032*cos(.28*t+n*.9);
            double pitch=-1.88-.48*(1-w)+.084*sin(.173*t+.97*n);
            double r=-sin(pitch)*s*1.22;
            a.piece(1,-sin(phi)*r,-.59+cos(phi)*r,-.296+1.22*cos(pitch)*s,s,pitch,0,phi);
        }
    }
    private static void moons(Act a,int skill){
        a.tint=skill>=3 || skill==SHIFT?0xF44559:0xD4B8FF;
        double w=a.wind,b=a.release,t=a.age;
        if(skill==0 || skill==BASIC_HIT){
            a.piece(2,.53*sin(PI*w)-.43*b,.21,.08+.76*b,.84,-.16,.13,-t*.392);
        }else if(skill==1){
            for(int d:SIDES)a.piece(2,d*(1.976-1.92*w-.616*b),d*(.61-.91*b),0,
                    .83,.134,d*(1.14-.79*w),d*(1.37+.86*w+.36*b));
        }else if(skill==2){
            for(int i=0;i<3;i++){
                double rad=t*.16-i*.8;
                a.piece(2,.896*sin(rad),.177-.095*i,.96*cos(rad),.734-.094*i,1.12,rad,-.734+.231*i);
            }
        }else for(int i=0;i<4;i++){
            double ang=TAU*i/4+t*.119;
            double radius=.37+1.1*w+.456*b;
            a.piece(2,sin(ang)*radius,cos(ang)*radius,.247*sin(ang*2),.863,0,.07,-ang+PI);
        }
    }
    private static void lava(Act a,int skill){
        double w=a.wind,b=a.release;
        a.tint=0xFF6631;
        if(skill==0 || skill==BASIC_HIT)a.piece(3,.191*smooth(a),.09,.43*b,.817,-.23+.31*b,.228-.366*w,.61*w);
        else if(skill==1)a.piece(3,0,-.867+1.61*w+.52*b,0,1.29,-1.57,-.34*a.age,.86);
        else if(skill==2){
            for(int i=0;i<5;i++){
                double ang=i*1.256+.21*a.age;
                a.piece(3,(.82+.53*b)*sin(ang),-.273+.251*i,(.82+.53*b)*cos(ang),.69,-.417,ang+1.37,1.43);
            }
        }else for(int d:SIDES)a.piece(3,d*(1.523-.654*w-.35*b),.467+.24*sin(.16*a.age),-.364+.691*w,.922,.224,-.41*d,1.22*d);
    }
    private static void bone(Act a,int skill){
        a.tint=0xC3BE98;
        double w=a.wind,b=a.release,t=a.age;
        if(skill==0){
            for(int i=-1;i<=1;i++)a.place(6,.622*i,-.722+.672*w+.41*b,.229*i,
                    .71,.948-.16*abs(i),.823,0,-.58*i,-.13*i);
        }else if(skill==1){
            for(int i=0;i<6;i++){
                double r=.51+i*.37,u=.442*i+2.58*w-1.64;
                a.piece(6,r*sin(u),-.357+.113*i,r*cos(u),.476+.025*i,.84,u,1.09);
            }
        }else if(skill==3){
            for(int i=0;i<8;i++){
                double phi=TAU*i/8+.43*w,r=1.86-.71*b;
                a.piece(6,r*sin(phi),.41-.79*w,r*cos(phi),.921,1.81+1.16*w-.39*b,phi,0);
            }
        }else{
            a.piece(5,0,.36+.22*sin(t*.16),-.57+.71*w+.46*b,1.036,-.387+.526*w,-.173+.192*b,0);
            if(skill==BASIC_HIT)return;
            for(int d:SIDES)a.piece(6,1.18*d,.15,-.177,.87,-.17,.36*d,-d*.61);
        }
    }
    private static double smooth(Act a){return sin(PI*a.wind);}

    private static void ancestral(Act a,int skill){
        double t=a.age,w=a.wind,p=a.release;
        a.tint=0xFFAF49;
        if(skill==2){
            for(int i=0;i<5;i++){
                double u=TAU*i/5-.124*t;
                a.place(2,1.14*sin(u),-.33,1.14*cos(u),.64,1.11,.67,-.46,u,0);
            }
        }else if(skill==0){
            double q=.7+.31*a.wave+.37*t;
            a.piece(0,.73*sin(q),.14+.209*sin(.31*t),.72*cos(q),1.17,.56,q,1.17);
        }else if(skill==3){
            a.piece(4,0,1.38-1.627*w+.29*p,.54,1.34,1.32+.873*w,-.07,.15);
            if(w>.78)a.place(3,0,-.667,0,1+p,.79,1+p,0,.17*t,0);
        }else{
            boolean big=skill==1 || skill==SHIFT;
            a.piece(big?4:0,-.26+.57*w,1.33-.911*w,-.18+.34*p,big?1.48:.99,
                    -.41+1.91*w+.317*p,.34-.16*w,.45-.44*w);
            if(big)a.piece(1,-.26+.57*w,1.33-.911*w,-.18+.34*p,1.48,-.41+1.91*w+.317*p,.34-.16*w,.45-.44*w);
        }
    }
    private static void grass(Act a,int skill){
        if(skill==2){ancestral(a,0);return;}
        if(skill==1){
            a.tint=0x9670FF;
            for(int d:SIDES)for(int j=0;j<4;j++){
                double angle=.747-.467*j+.061*sin(.232*a.age+.77*j);
                double pinch=.65-.71*a.wind-.517*a.release;
                a.place(4,.176*d,.416-.21*j,-.59,.962*d,.92,.961,-.117,d*pinch,angle*d);
            }
        }else if(skill==3){
            a.tint=0xBF6BFF;
            a.place(1,0,.514-.29*a.wind,0,1.04,.489+.633*a.wind,.51+.96*a.wind,0,0,-.075*sin(a.age*.27));
        }else if(skill==0){
            a.tint=0x428FFF;
            for(int d:SIDES)a.piece(4,0,-.19,-.391*d*(1-a.wind),1.17,
                    d*(.769-.73*a.wind),d>0?0:PI,0);
        }else{
            a.tint=0x5BADFF;
            if(skill==BASIC_HIT)a.piece(5,.13,.03,0,.79,1.44,0,a.age*.118);
            else a.body(0,.31+.079*sin(a.age*.16),0,1,-.287,a.age*.043,0);
        }
    }
    private static void empress(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=0xD759D9;
        if(skill==0){
            for(int d:SIDES)a.place(4,.929*d*(1-w),.32,.311*d,.664*d,.629,.55,.23,0,d*(1.096-.867*w));
        }else if(skill==1 || skill==BASIC_HIT){
            a.piece(4,1.21-2.17*w-.33*p,.943-.92*w,.15+.59*p,1.063,.158,1.147-1.688*w,.58-1.846*w);
        }else if(skill==2){
            for(int d:SIDES)a.place(4,d*(1.39-1.288*w+.813*p),.14,.331*d,d*.968,1.06,1.048,
                    .19*d,.094*d,d*(1.99-1.15*w));
        }else if(skill==4){
            for(int i=0;i<5;i++){
                double ang=i*TAU/5-.091*t;
                a.piece(4,1.271*sin(ang),1.95-1.86*w-.81*p,1.271*cos(ang),.852,PI-.35*w,ang,.063*t);
            }
        }else for(int d:SIDES)a.place(4,1.167*d,.21,-.76,d,1.,1.,-.06,-.31*d,-d*(.55+.286*w+.056*cos(.2*t)));
    }
    private static void asura(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=0xFF3C52;
        if(skill==1){
            for(int i=0;i<8;i++){
                double u=i*TAU/8+t*.041,r=1.13+.879*w;
                a.piece(7,r*sin(u),.65-.51*w,r*cos(u),.755,1.16,u,-.73);
            }
        }else if(skill==3 || skill==SHIFT || skill==INTRO){
            a.piece(7,0,-.34+1.73*w+.22*p,0,1.316,-1.563,0,.11*t);
        }else{
            double d=(a.wave&1)==0?1:-1;
            a.piece(7,d*(-1.57+2.49*w+.81*p),.797-.551*w-.356*p,.286,1.32,
                    -.54+1.138*w,d*(1.35-2.12*w-.82*p),.91*d+.29*t);
        }
    }

    private static void ape(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=0xE99139;
        if(skill==0 || skill==BASIC_HIT){
            double lead=.417+.843*w;
            a.piece(8,-.64+.49*w,.37-.5*w,-.664+.89*w+.53*p,lead,-.22+.48*w,.197,1.35*w);
        }else if(skill==1){
            a.piece(8,0,1.372-1.67*w+.26*p,.33,1.52,PI*.493,.192,2.216);
        }else if(skill==2){
            for(int d:SIDES)a.piece(8,1.38*d,-.316+.82*abs(sin(t*.315+d*.71)),0,.961,-.369,-1.172*d,-1.04*d);
        }else for(int d:SIDES)a.piece(8,d*(.76+.41*p),1.791-1.934*w+.29*p,
                -.522+.826*w,1.161,-1.57+2.935*w,-d*.189,-.81*d);
    }
    private static void python(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=skill==3?0x6DD44A:0x64BDFF;
        if(skill==1){
            a.opacity=(1.-ramp(.27,.84,w))*.7;
            a.piece(9,.528,.526,-.79,.928,-.06,.433-1.36*w,-.21*w);
            return;
        }
        a.piece(9,0,.42+.37*smooth(a),.117+.71*p,skill==0?1.31:1.07,
                (skill==0?.48:-.53)*(1-w)-.14*p,.268*sin(.177*t),.044*cos(.083*t));
    }

    private static void seaPriest(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=0x70CEFF;
        if(skill==0 || skill==BASIC_HIT)a.piece(0,.383-.52*w,.2+.08*p,-.31+.91*w+.59*p,1.01,
                -.16+1.61*w+.24*p,-.18+.21*w,.356*(1-w));
        else if(skill==1){
            a.piece(0,.16,1.73-1.92*w+.31*p,0,.89,PI-.44*(1-w),-.334*t,.26-.186*w);
        }else if(skill==2){
            a.piece(9,0,.76+.37*w+.44*p,0,.84,.061,.164*t,0);
            a.piece(0,0,.106+.47*w,0,.881,0,.126*t,.041);
        }else{
            a.piece(0,0,.47+.35*w,.17,1.073,-.077,w*PI,.027);
            for(int i=0;i<7;i++){
                double ang=i*TAU/7+.046*t;
                a.piece(7,1.67*sin(ang),-.24+.198*cos(ang*2),1.67*cos(ang),.561,-.072,ang,0);
            }
        }
    }
    private static void polar(Act a,int skill){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=0x4DF6D9;
        if(skill==0)a.piece(5,.12*sin(.4*t),.643-.759*w,-.767+1.631*w+.597*p,1.194,
                -1.127+1.269*w+.227*p,.14,.18);
        else if(skill==1 || skill==BASIC_HIT){
            for(int d:SIDES)a.place(4,d*(1.14-.598*w+.31*p),.139,.61*w,.863*d,.88,.963,.606-.53*w,-.611*d*w,.21*d);
        }else if(skill==2){
            for(int i=0;i<6;i++){
                double u=i*TAU/6+.19*t;
                a.piece(6,1.342*sin(u),.274+.623*cos(u*2),1.342*cos(u),.863,.386*cos(u),u+1.24,.244*t);
            }
        }else{
            a.piece(8,0,.138,.21,.929+.21*w,0,.068*t,-.08);
            if(skill!=3)a.piece(5,0,1.13,-.619,.952,.79-.031*sin(.22*t),.41*cos(.237*t),.73);
        }
    }
    private static void whale(Act a,int skill,boolean second){
        double w=a.wind,p=a.release,t=a.age;
        a.tint=second?0xA66BFA:0x36AEFF;
        if(skill==SHIFT){
            // A fluke plunges behind the crest as the old body gives way to the crowned fighter.
            a.opacity=1-ramp(.13,.82,w);
            a.piece(2,0,.92-1.34*w,-.482,1.54,-.785+1.68*w,.22,0);
            a.opacity=ramp(.39,.882,w);
            a.piece(9,0,-.351+1.57*w+.21*p,0,.896,.06,t*.093,.018);
        }else if(skill==1 || skill==BASIC_HIT && !second){
            a.piece(2,-1.081+1.462*w+.326*p,.925-.851*w,.33+.23*p,1.511,.517*w,-1.64+2.11*w,.691-.93*w);
        }else if(skill==2){
            a.piece(2,0,-.61+.92*w-.81*p,-.66,1.642,1.342*w,-.13,-.071);
        }else if(skill==4 || skill==7 || skill==BASIC_HIT && second){
            a.piece(9,0,.968*(1-w),-.698,.722,-.15,.08*t,0);
        }else if(skill==5){
            for(int i=0;i<4;i++){
                double u=i*TAU/4+.33*w;
                a.piece(6,1.271*sin(u),.853-w*.89,1.271*cos(u),.85,PI*.5+.22,u,.197*t);
            }
        }else{
            a.piece(1,0,.43+.139*sin(.22*t),-.52+.91*w,skill==3?1.426:1.014,
                    skill==0?-1.57:0,skill==0?.22*t:.203*cos(.19*t),-.094);
            if(second)a.piece(9,0,1.26+.112*sin(.122*t),0,.847,0,-.059*t,.12);
        }
    }

    private static void needles(Act a,int skill){
        double w=a.wind,p=a.release;
        a.tint=0x91F2FD;
        if(skill==BASIC_HIT || skill==0){
            a.piece(2,0,.086,-.81-.31*p,.892,-.07,.017,a.age*.182);
            if(w>.443)a.piece(3,0,.09,.072+1.116*p,.977,.07,0,.071*a.age);
        }else for(int i=0;i<3;i++){
            double u=i*TAU/3+.086*a.age;
            a.piece(2,.86*sin(u),.034,.86*cos(u),.874,.31-.417*w,u,.31*a.age);
        }
    }
    private static void garden(Act a,int skill){
        if(skill==1){
            a.tint=0x95ECFF;
            a.piece(8,-.39,.27,0,.99,-.18,a.age*.07,.62);
        }else{
            a.tint=0x89D950;
            if(skill==0)a.piece(3,0,.011,.135,.91+.631*a.release,0,.07*a.age,-.04);
            else a.piece(2,0,.123,.28,.857,.177,.046,a.age*.206);
        }
    }
    private static void trial(Act a,String name,int skill){
        double w=a.wind,p=a.release,t=a.age;
        if(a.w==2){
            a.tint=0x7BE2FF;
            a.piece(4,0,.37+.571*smooth(a),-.78+1.016*w,1.252,.24-.47*w,.186-.288*w,-.11);
            if(skill!=BASIC_HIT && w>.33)for(int d:SIDES)
                a.place(3,d*(.92-.52*w),-.026,1.29*p+.43,.76,.64,.51+.43*w,-.071,d*(.27-.39*w),d*.196*t);
            return;
        }
        if(skill==BASIC_HIT){
            if(a.w==20)a.piece(7,-.69+1.14*w,.13,.32*p,.748,.19,.67-.89*w,.57);
            else a.piece(3,.179,.12,.58*p,.743,-.094,.26-.33*w,.24*t);
            return;
        }
        switch(name){
            case "trial_01"->a.piece(7,1.38-2.376*w,.329,.32+.37*p,.891,.07,-1.38+2.33*w,.18);
            case "trial_02"->a.piece(7,.18,.031,-.63+1.72*w+.65*p,1.216,.046,.13-.18*w,.347*t);
            case "trial_03"->a.piece(7,0,1.62-1.727*w,.93*w,1.434,-1.55+1.977*w,0,1.42);
            case "trial_04"->{
                for(int d:SIDES)a.piece(2,d*(1.68-1.91*w-.57*p),.231*d,0,.93,0,.19*d,d*(.23+.79*w));
            }
            case "trial_05"->{
                for(int j=0;j<6;j++){
                    double phi=TAU*j/6+.074*t;
                    a.piece(7,1.11*sin(phi),-.67+1.02*w-.417*p,1.11*cos(phi),.694,-1.2,phi,0);
                }
            }
            case "trial_06"->a.piece(4,0,.378,-.31+.58*w,1.15,.267,0,.74+.166*t);
            case "trial_07"->a.piece(2,.931*sin(PI*w),.18,.37-.61*p,1.11,1.117,0,.426*t);
            case "trial_08"->a.piece(1,0,.127-.39*w,0,1.29,PI*-.5,.46*w,-.17*t);
            case "trial_09"->{
                for(int d:SIDES)a.piece(7,d*(1.04-.66*w),.92-1.14*w,.38,1.44,-1.441+2.09*w,-.316*d,d*PI*.52);
            }
            case "trial_10"->{
                a.piece(5,0,.123,.716*p,1.241,.386-.64*w,-.114,.086);
                for(int d:SIDES)a.piece(4,1.1*d,.19,-.67,.851,-.71,-.219*d,d*(1.08-.76*w));
            }
            case "trial_11"->a.piece(2,.371*sin(.213*t),.226+.74*smooth(a),.91*w,1.18,1.11*w,.083*t,-.14);
            case "trial_12"->a.piece(7,0,-.87+1.184*w,.15,1.068,.044,.149*t,.013);
            case "trial_13"->{
                for(int i=0;i<5;i++){
                    double u=i*TAU/5+.31*w;
                    a.piece(3,.754*sin(u),1.069-1.427*w,.754*cos(u),.661,0,u,.161*t);
                }
            }
            case "trial_14"->{
                for(int i=0;i<3;i++)a.place(9,0,.127+.168*i,.152+(.41+.63*p)*i,1.07+.19*i,.813,.991,.77,.085*t,0);
            }
            case "trial_15"->a.piece(1,0,-.63+.627*w,.818*p,.865,-.826*(1-w),.046*t,0);
            case "trial_16"->a.piece(3,-.49+.46*w,.476-.581*w,1.031*p,1.244,.039,-.065,-.31*t);
            case "trial_17"->{
                for(int d=-1;d<=1;d++)a.piece(1,d*(.66+.67*w),.26*abs(d),-.886*abs(d),.681+.131*cos(.24*t+d),.27,-d*.36,.116*d);
            }
            case "trial_19"->seaPriest(a,0);
            case "trial_20"->whale(a,2,false);
        }
    }

    private static void accent(Act a,Cue c){
        double t=a.age,w=a.wind,x=a.release;
        int skill=c.action;
        if(a.w==2){
            a.tint=0x66CBFF;
            for(int d:SIDES){
                double gap=.621*(1-w)+.283+.32*x;
                a.place(3,d*gap,.132+.17*sin(t*.46),.883+1.52*x,.751,.682,.671+.662*w,
                        .587*(1-w),d*(.12-.32*w),d*t*.149);
            }
        }else if(a.w==8){
            a.tint=0x83DB39;
            for(int i=0;i<3;i++){
                double angle=TAU*i/3+.128*t;
                a.place(3,(.43+.71*x)*sin(angle),-.16+.21*sin(.13*t+i),(.63+.72*x)*cos(angle),
                        1.34,.68+.43*w,1.264,.24,angle+1.571,-.61+.736*x);
            }
        }else if(a.w==23){
            if(c.castName.equals("azure_bull_python")){
                a.tint=0x50E1FA;
                a.piece(7,0,-.394+.49*sin(PI*w),0,1.268,-.203+.233*x,-1.84+2.67*w+.72*x,.436-.762*w);
            }else if(c.castName.equals("ice_scorpion")){
                for(int i=0;i<6;i++){
                    double phi=TAU*i/6+.33;
                    double u=ramp(i*.061,.687+i*.06,w);
                    a.place(5,1.18*sin(phi),-.61,1.18*cos(phi),.59,.82*u,.643,.32,phi,0);
                }
            }else if(skill==5 || skill==6){
                if(skill==6)a.piece(4,0,-.092,.16,1.184+.41*x,-.64,.123*t,.104);
                for(int i=0;i<5;i++){
                    double phi=i*TAU/5+.04*t;
                    if(skill==5)a.piece(5,1.273*sin(phi),-.59,1.273*cos(phi),.916,.04,phi,0);
                    else a.piece(6,(1.31+x)*sin(phi),-.46,(1.31+x)*cos(phi),1.077,.15,phi,0);
                }
            }else{
                boolean hurl=skill==4 || skill==BASIC_HIT;
                if(skill==SHIFT){
                    a.opacity=1-ramp(.42,.89,w);
                    a.piece(4,0,.46,.12,1.02,.18,.08*t,.13);
                    a.opacity=ramp(.56,.96,w);
                }
                for(int d:SIDES){
                    double u=skill==SHIFT?ramp(.51,.99,w):w;
                    double gap=skill==SHIFT?1.316*u:hurl?1.55-.89*u-.32*x:1.09-.39*u;
                    a.piece(0,d*gap,.51+(hurl?.44*sin(t*.283+d):1.094-1.237*u),.441*u+.43*x,
                            hurl?.941:1.173,skill==SHIFT?.13:hurl?t*.298*d:2.36*u-.311,
                            -.281*d,d*(.39-.662*u));
                }
            }
        }else if(a.w==18){
            boolean surge=c.castName.equals("deep_sea_whale");
            if(surge && skill==0 || !surge && skill==DOMAIN){
                a.piece(6,0,-.357,0,1.243+.63*x,.03,-.134*t,0);
                a.piece(2,0,-.57,0,1.204+.91*x,0,.17*t,0);
            }else if(!surge && skill==2 || surge && skill==3){
                a.place(3,0,-.47,0,.91,.23+.71*w,.91,.06,-.16*t,0);
                a.piece(4,0,-.49,0,.81+.98*x,0,.08*t,0);
            }else if(skill==BASIC_HIT)a.piece(7,0,.121,.857*x,.976,-.04,.079,.31*t);
            else{
                int count=skill==1 || skill==2?3:1;
                for(int i=0;i<count;i++){
                    double j=i-.5*(count-1);
                    a.place(5,j*1.37,-.53,-.51*abs(j)+.421*w+.576*x,.943,.36+.557*w,1.,.02,.42*j,.064*j);
                }
            }
        }else if(a.w==11){
            if(skill==0)a.piece(4,0,-.341,0,1.133+.31*x,.17,.062*t,0);
            else a.body(0,.462,-.914,1.11+smooth(a)*.122,.096,-.127,.074);
        }else if(a.w==3){
            if(c.castName.equals("garden_guardian")){
                a.piece(5,.62,.116+.231*w,-.06,1.21,.142,-1.1+w,-.51);
                a.place(3,.993+.52*x,.381,-.124,1.033,.856,.821,.08,t*.219,.714-.46*w);
            }else if(skill==0)a.piece(5,0,0,.104,.97,.11,.74*w,.13);
            else for(int d:SIDES)a.place(3,d*1.06,.43,-.561,d*1.051,.813,.964,.187,.082*t*d,-.57*d*w);
        }
    }
    private EncounterScore(){}
}
