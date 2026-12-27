package com.douluo.ui.client;

import static com.douluo.ui.client.CelestialStage.*;
import static java.lang.Math.*;

/** Phase is taken from the actual cast event, including individual follow-up hits.
 * Distances are in local metres. The Z axis points at the target. */
final class CelestialScore {
    private static final int[] D={-1,1};
    private static final double TAU=2*PI;
    private CelestialScore(){}
    static void ascend(Act a){
        double t=a.age,hover=sin(t*.094),h=.062*hover;
        switch(a.w){
            case 1->{
                double angle=.46+.237*sin(t*.052);
                a.piece(4,.26,h+.19,.04,.94,-.116,angle,-.56);
                a.piece(1,.26,h+.19,.04,.94,-.116,angle,-.56);
            }
            case 2->a.body(-.06,.09+h,0,1.02,-.049,.79+.175*sin(.079*t),-.061*hover);
            case 3->{
                a.body(0,h,0,1.0,.071*sin(t*.122),-.070,.037*hover);
                if(t<35)crown(a,6,1.,0,h,0);
            }
            case 4->a.body(-.158,h,.08,1.18,-.156,.23*sin(.106*t),-.081*hover);
            case 5->a.body(0,h+.371,.0,.929,.06,.20*sin(.112*t),.063*hover);
            case 6->a.body(0,h-.124,0,1.11,.015,.031*hover,0);
            case 7->a.body(.0,h-.11,-.07,.99,.139,.038*t,.043*hover);
            case 8->a.body(-.067,h-.18,.068,.96,.059,.25*sin(.121*t),0);
            case 9->a.body(-.19,h+.02,0,1.12,-.109,.34*sin(.17*t),.098*hover);
            case 10->a.body(0,h+.07,0,1.12,2.676*a.facing-1.338,.13*sin(.09*t),.175*sin(.064*t));
            case 11->a.body(0,h+.022,0,1.01,.38,.216*sin(.144*t),-.067*hover);
            case 12->a.body(.0,h-.06,0,1.11,-.096,-.27*sin(.071*t),.03*hover);
            case 13->a.body(0,h+.34,0,.97,0,.023*t,0);
            case 14->a.body(.0,h+.04,0,1.05,1.541*a.facing-1.035,.31*sin(.071*t),.089*hover);
            case 15->a.body(.0,h+.15,.0,1.,.108,-.046*t,.028*hover);
            case 16->a.body(-.06,h-.114,0,.99,.16,.33+.12*hover,.032*sin(.11*t));
        }
    }
    private static void crown(Act a,int count,double scale,double x,double y,double z){
        // The main head is part of the body. Three pairs emerge in a staggered arc.
        // For the ten-headed release one central, high head rises last.
        for(int i=0;i<count;i++){
            int k=i/2,d=(i&1)==0?1:-1;
            double q=ramp(.55+k*1.82,5.6+k*1.82,a.age);
            if(count==6)q*=1-ramp(23.2,34.18,a.age);
            if(q<.08)continue;
            double roll=-d*(.479+k*.453+.047*sin(.199*a.age+.72*i));
            double yaw=d*(.091+.098*k+.036*cos(.14*a.age+i));
            double pitch=.061+.076*sin(a.age*.246+i);
            double sy=scale*(1.165-.056*k)*q;
            double sx=scale*(.639-.062*k)*q;
            double sz=scale*.754*q;
            if(i==8){roll=0;pitch=-.16;yaw=.041*cos(a.age*.187);sy=1.57*scale*q;}
            // Transform the base of each tapered neck into the same keel.
            double px=-.67*sy*sin(roll),py=.67*sy*cos(roll),pz=.444*sz;
            double ny=py*cos(pitch)-pz*sin(pitch),nz=py*sin(pitch)+pz*cos(pitch);
            a.place(4,x+px*cos(yaw)+nz*sin(yaw),y+.049*scale+ny,
                    z+.29*scale+nz*cos(yaw)-px*sin(yaw),sx,sy,sz,pitch,yaw,roll);
        }
    }
    static void play(Act a){
        if(a.w==18){OceanScore.play(a);return;}
        if(a.basic){normal(a);return;}
        if(a.w==1 || a.w==5 || a.w==6 || a.w==12){RegaliaScore.play(a);return;}
        if(a.w==7 || a.w==10 || a.w>=13 && a.w<=15){GroveScore.play(a);return;}
        switch(a.w){
            case 2->thunder(a);
            case 3->firebird(a);
            case 4->tiger(a);
            case 8->cobra(a);
            case 9->lynx(a);
            case 11->spider(a);
            case 16->hare(a);
        }
    }

    private static void normal(Act a){
        // The handed edge is already attached to BasicTrails. These are the contact
        // impressions, never a second trail starting at the player.
        int step=a.slot;
        int d=(step&1)==1?1:-1;
        double q=a.wind,p=a.release,turn=q+p*.61;
        double advance=.48*p-.13*(1-q);
        double f=.47+.074*step;
        a.opacity=(step==4?.98:.89)*ramp(.28,.94,q)*(1.-ramp(.384,.78,a.t));
        if(a.first && a.self)a.opacity*=.82;
        switch(a.w){
            case 1->{
                double angle=step==4?1.46:step==3?-.61:1.08*d;
                a.piece(2,-.19*d,-.29+.206*p,advance,f*.73,.211*q,angle,.34*d-.53*p);
            }
            case 2->{
                if(step==4)a.piece(3,0,.037,advance,.88,-.13,.26,turn*2.);
                else a.piece(2,.207*d*(.61-p),-.179+p*.37,advance,f,.65-.726*q,1.19*d*(1-turn),d*(1.2-turn*.77));
            }
            case 3->{
                for(int i=0;i<(step==4?3:1);i++)
                    a.piece(2,(i-1)*.32*p,.146*d,.46*p,f,.13*d-.166*i,.61*d*(q-1.04),i*.74+d*turn*1.65);
            }
            case 4->a.piece(step==2?3:2,.147*d,-.36+.14*step+.183*p,advance,f,.34-.51*turn,d*(step*.305-q*.73),-.194*step);
            case 5->a.piece(2,.076*d,.22-.37*p,advance,f,.56-.29*step,1.13*d*(1.-turn),step==3?1.44:.23*d);
            case 6->a.piece(3,.186*d,.59-.61*turn,advance,f,.16*d+.33*(1.-q),.44*d,step*.19+turn*1.71);
            case 7->a.piece(step==4?2:3,-d*.28,.31*sin(turn*2.39),advance,f,.238*d,1.21*d*(.94-q),.61*turn);
            case 8->a.piece(step==3?3:2,.213*d,.2*cos(turn*1.53),advance,f,.73-.436*turn,.24*d-.236*p,1.02*step);
            case 9->{
                for(int i=0;i<(step==4?4:step==1?1:2);i++)
                    a.piece(3,(i-.91)*.157,.32-.262*i,.41*p,.684-.046*i,1.06-.213*i,d*(.88-1.08*turn),1.32*d+.112*i);
            }
            case 10->a.piece(step==4?2:3,-.332+.671*q,.203*d,.439*p,f,.31*d,.41*step-.97*q,turn*1.528);
            case 11->a.piece(step==2?3:2,d*(.24-.211*p),-.21+.417*q,.59*p,f,.69-.19*step,1.149*d*(1-turn),d*.816);
            case 12->a.piece(step==3?3:2,-.12*d,-.372+.43*turn,.317*p,f,.332*d-.49*p,.23*step,-1.19*d*q);
            case 13->a.piece(2,.167*d,.38-.524*q,advance,f,.082*step,.5*d,turn*1.42+step);
            case 14->a.piece(3,.21*sin(a.age*.65),.229*d,.327*p,f,.39*d+.287*q,.381*d,turn*1.17+step*.64);
            case 15->a.piece(step==4?3:2,.174*d,.238*d-.217*p,advance,f,.518*d,.634*d-turn*.357,.792*step);
            case 16->a.piece(step==3?3:2,.164*d,.391*sin(2.944*q)+step*.127-.511,.418*p,f,.441-.91*q,.35*d,d*turn*1.659);
        }
    }
    private static void thunder(Act a){
        double p=a.release,t=a.age,q=a.wind,h=a.t;
        switch(a.slot){
            case 1->{
                a.piece(2,1.19-1.37*q-.62*p,.62-.433*q-.455*p,.46*p,.914,.146-.58*p,1.29-1.52*q-.41*p,-.914+.88*p);
                for(int i=0;i<3;i++)
                    a.place(3,.53-.38*p-.33*i,.51-.21*i-.27*p,-.51+.42*p,.36,.51,.63,.29,.78-.22*i,.73);
            }
            case 2->{
                for(int i=0;i<4;i++){
                    double r=.26+.23*i,ang=1.57*i+.79*q+.54*p;
                    a.place(3,r*cos(ang),.177*sin(ang*3.5),r*sin(ang),.373,.536,1.12,.27-.134*i,ang,2.*q+i);
                }
            }
            case 3->{
                a.piece(4,.08,.645+.291*q-.336*p,.344-.467*q,1.151,-.253+.15*p,.27*sin(.23*t),.098);
                for(int d:D)a.place(3,d*.984,.79,0,.66,.66,1.36,1.79,.47*d,.34);
            }
            case 4->{
                for(int d:D)a.piece(2,.655*d,.138+.171*q,.044,.91,-.65+.143*p,-.29*d,1.29*d);
                a.piece(1,0,.14,.12,.84,.3,-.15,.03);
            }
            case 5->{
                // Heading of the snout matches the axis of the server's swept hit.
                a.body(.01,-.27+.32*q,-.719,.756,.093,.097,.072);
                a.piece(3,-.087,-.258,.75+.982*p,.67,.053,.04,t*.256);
            }
            case 6->{
                a.piece(4,0,.65,-.91,.831,.229-.153*p,.07,.0);
                for(int i=-2;i<=2;i++)
                    a.place(3,.42*i,.081-.083*abs(i),.57+.627*p,.487,.652,1.06,.11-.14*p,.293*i,1.4*i+t*.23);
            }
            case 7->{
                // Keep a clear plane in front of the muzzle during deployment.
                a.opacity=.78-.48*p;
                a.piece(1,-.121,.028+.442*q,-.927,.968,-.12,.91*q+.47*p,.03);
                for(int d:D)a.place(3,d*(.74+.81*q),.17+.124*p,-.426,.63,.57,.72,-.85,.367*d,-.49*d);
            }
            case 8->{
                int beam=a.wave==0?4:2;
                for(int i=0;i<beam;i++){
                    double l=1.84*i+1.61*a.wave,r=i==0?0:.84+.062*i;
                    a.place(3,r*sin(l),1.65+(1-q)*1.379+.481*i-.93*p,r*cos(l),.67,.71,1.74,
                            PI*.5+.118*cos(l),l,.136*t);
                }
                if(a.wave==0)a.piece(4,.114,.837+.64*q,-.427,.811,.99,.3,0);
            }
            case 9->{
                a.body(.14*sin(t*.214),.29*.7,-1.098,1.323,.21-.23*p,.047,.38*q-.12);
                for(int d:D)a.piece(2,.77*d,.14,1.22,.89,-.522,.35*d,.714*d);
            }
            case 10->{
                a.body(.96*cos(.233*t),1.46+.58*q-.79*p,0,1.516,.46,.89*q-.7*p,.085*t);
                for(int i=-2;i<=2;i++)
                    a.place(3,.691*i,1.937-.684*q+.311*abs(i),.616*sin(i*5.),.8,.8,1.711,
                            1.57+.157*i,.147*i,.352*t+i);
            }
        }
    }
    private static void firebird(Act a){
        double q=a.wind,p=a.release,t=a.age;
        switch(a.slot){
            case 1->{
                a.place(3,.02,.024,.26,.78,.78,1.+.25*p,-.061,.045*sin(.41*t),.197*t);
                a.piece(5,0,.021,1.034*q,.419,.12,0,.41*t);
            }
            case 2->{
                a.piece(5,0,.15+1.04*p,0,1.34,-1.5,.035,.13*t);
                for(int i=0;i<6;i++){
                    double ang=i*TAU/6-.135*t;
                    a.piece(3,.537*cos(ang),1.233*q+.431*p,.537*sin(ang),.61+.061*i,-1.31,ang,.117*i);
                }
            }
            case 3->{
                for(int i=0;i<6;i++){
                    double ang=TAU*i/6-.156*t,r=.36+.4*q-.343*p;
                    a.piece(2,cos(ang)*r,-.343+.51*q+.31*p,sin(ang)*r,.79,-1.17,.51*PI-ang,.31*i);
                }
                a.piece(5,0,.31+p*.35,0,.86,-1.38,.03,t*.165);
            }
            case 4->{
                for(int i=0;i<7;i++){
                    double ang=TAU*i/7+.781*q+1.14*p,r=.51+.441*q+.684*p;
                    a.place(3,r*cos(ang),-.268+.207*sin(ang*3.),r*sin(ang),
                            .61,.714,.441,-.087,-ang,.2*t);
                }
            }
            case 5->{
                for(int i=0;i<(a.wave==0?6:3);i++){
                    double ang=i*2.399+.483*a.wave,r=i==0?.0:(.68+.117*i);
                    double y=1.91*(1.-q)+.27+.381*i-.813*p;
                    a.piece(2,r*cos(ang),y,r*sin(ang),.82,1.13+.12*sin(i),.17*i,.38*t+.43*i);
                    a.piece(3,r*cos(ang),y+.917,r*sin(ang)-.437,.46,1.172,.162*i,.269*t);
                }
            }
            case 6->{
                a.body(.0,.199-.28*q,-.22,.78,.196-.518*p,.03,-.68+.741*q+.34*p);
                for(int d:D)a.piece(2,d*.712,.214-.33*p,-.17,.82,-.193,-d*.47,.312*d);
            }
            case 7->{
                // The animal itself is the persistent form. Only the first beat opens
                // the keel; later beats keep the camera's centre clear.
                for(int d:D)for(int i=0;i<4;i++){
                    double fan=.39+.32*i+.28*p;
                    a.piece(2,d*(.143+.512*q)*sin(fan),.118+cos(fan),-.317,.93,
                            -1.49+fan,.78*d+.331*d*p,.611*d);
                }
                if(a.age<9)a.piece(5,.023,.23,0,.72,-1.476,.22,.196*t);
            }
            case 8->{
                a.body(0,1.113,-.423,1.18,0,0,0);
                crown(a,9,1.18,0,1.113,-.423);
                for(int d:D)a.place(3,.51*d,.432,.962,.68,.43,1.116,.379,.357*d,.322*t);
            }
            case 9->{
                double ang=.074*t;
                a.body(1.26*cos(ang),.638+.61*sin(.14*t),1.26*sin(ang),.93,-.18,-ang,.48);
                for(int i=0;i<7;i++){
                    double r=1.066+.47*q+.276*p,u=ang+i*TAU/7;
                    a.piece(5,r*sin(u),-.379+.11*sin(t*.195+u),r*cos(u),.733,-1.23,u,.141*t);
                }
            }
            case 10->{
                a.body(0,.363+.79*q+1.08*p,-.591,1.45,-.54+.472*q,.236,-.104);
                for(int i=0;i<8;i++){
                    double angle=TAU*i/8+.124*t,r=1.02+1.048*p;
                    a.place(i%2==0?3:5,r*cos(angle),.258+.34*q,r*sin(angle),
                            .91,.863,1.27,-1.19+.936*p,PI*.5-angle,.183*t);
                }
            }
        }
    }
    private static void tiger(Act a){
        double p=a.release,u=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(4,0,.14,-.16,.926,-.094,.013,.018);
                for(int d:D)a.place(3,.14*d,.007,.432+p,.37,.51,1.09,0,-.18*d,.21*t+d);
            }
            case 2->{
                for(int j=-2;j<=2;j++)
                    a.piece(3,.441*j,-.114,.537-.146*abs(j),.831,-1.52,.338*j,.128*j);
            }
            case 3->{
                for(int d:D)a.piece(2,(.631+.151*p)*d,.274-.39*p,.127,.91,.878,-.22*d,-.42*d);
                a.piece(4,.036,.63+.39*u,-.141,.77,-.147,.09,.03);
            }
            case 4->{
                for(int i=0;i<4;i++){
                    double angle=i*2.41+a.wave*1.3;
                    a.place(3,1.031*cos(angle),.67+.34*i+.93*(1-u)-.61*p,sin(angle),
                            .58,.46,1.01,1.316,-.344,.31*t+i);
                }
            }
            case 5->{
                a.body(-.11,.31+.43*u,-.33,1.23,-.106-.293*u,.58-.35*p,-.17);
                for(int i=0;i<4;i++)a.piece(3,-.816+i*.49,.363,0,.78,.73,.13+.234*i,-.61+i*.36);
            }
            case 6->{
                a.piece(2,.77-1.24*u,.179,.24+p,.997,.11,-1.1+.69*p,.26-.521*u);
                for(int j=-1;j<=1;j++)a.piece(3,.183*j,.139*j,.414,.924,.473,.44-1.491*p,-.672);
            }
            case 7->{
                for(int d:D)a.piece(2,d*(.22+.56*u),-.327+.43*p,.091,.718,.42,.411*d,.91*d);
                a.piece(4,0,.566,.067,.813,-.058,.031,.126-.24*p);
            }
            case 8->{
                for(int i=0;i<4;i++){
                    double ang=i*.5*PI+.174*t;
                    a.piece(4,1.12*sin(ang),.081+.122*sin(t*.4+i),1.12*cos(ang),.586,-.174,ang,0.);
                }
            }
            case 9->{
                a.piece(4,.014,.563-.372*u,.273,1.53,.106,-.143+.242*p,.032);
                for(int i=-2;i<=2;i++)a.place(3,.581*i,.117+.237*cos(i),.36+.324*p,.358,.722,.725,.035,.499*i,.13*i);
            }
            case 10->{
                a.body(-.17,.75-.412*p,-.71,1.43,-.248+.276*u,.268-.26*p,.079);
                for(int i=0;i<9;i++){
                    double ang=i*TAU/9,r=.47+.856*u+1.119*p;
                    a.piece(3,r*sin(ang),-.431+.17*sin(i),r*cos(ang),.846,-.356,ang,.23*t);
                }
            }
        }
    }
    private static void cobra(Act a){
        double p=a.release,u=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                for(int d:D)a.piece(2,.29*d,.389-.473*u,.23+.375*p,.81,.726,-.25*d,.338*d);
            }
            case 2->{
                for(int j=0;j<5;j++){
                    double ang=.113*t+1.256*j;
                    a.piece(3,.823*cos(ang),.233+.272*j,.823*sin(ang),.731,-.53,-ang,.716*j);
                }
            }
            case 3->{
                a.piece(5,0,.627+.37*u,.128,1.39,-.083,.046,.086*sin(.41*t));
                for(int d:D)a.piece(4,d*.958,-.072,.04,.68,.134,-.439*d,.238*d);
            }
            case 4->{
                for(int i=0;i<6;i++){
                    double ang=i*TAU/6+.16*t,r=.42+.797*u+.42*p;
                    a.piece(3,r*cos(ang),-.25+.273*sin(2*ang),r*sin(ang),.737,.076,-ang,.5*i);
                }
            }
            case 5->{
                a.piece(4,.0,.61,.0,1.04,-.23,.01,0);
                for(int d:D)a.place(3,.47*d,.081,.42,.87,1.372,.82,.18,.537*d,1.22*d);
            }
            case 6->{
                for(int j=0;j<4;j++){
                    double ang=j*1.571+.381*sin(.143*t);
                    a.piece(5,1.141*sin(ang),.44+.342*cos(j*PI),1.141*cos(ang),.574,-.21,ang,.157*sin(.16*t+j));
                }
            }
            case 7->{
                a.piece(4,0,.472,-.059,.861,.17,.39*sin(.211*t),.09);
                for(int d:D)a.place(3,d*.97,.0,.21,1.19,.827,.953,-.014,-.75*d,.317*t);
            }
            case 8->{
                a.piece(5,0,.61,.65,1.192,.03,.05,.181-.198*u);
                for(int i=0;i<7;i++){
                    double ang=i*TAU/7+.847*u;
                    a.piece(2,1.083*cos(ang),.38+1.083*sin(ang),0,.478,.154,-.13,ang);
                }
            }
            case 9->{
                a.piece(4,.013,.267,-.953,.914,.34,.06,.13);
                for(int i=-1;i<=1;i++)a.place(2,.193*i,.058,.279,.41,.69,1.59,.077,.116*i,i*2.094+.4*t);
            }
            case 10->{
                a.body(.134,.31,-.374,1.129,.084,-.343+.743*u,.039);
                for(int i=0;i<5;i++){
                    double angle=i*TAU/5+.073*t;
                    a.piece(4,1.643*cos(angle),.419+.276*sin(angle*3.),1.643*sin(angle),.718,.34,-angle-.944,.22);
                }
            }
        }
    }
    private static void lynx(Act a){
        double p=a.release,q=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(2,-.27,.238,.83*p,.81,-.111,.048,.61-.38*q);
                a.place(3,-.18,.037,.56,.46,.57,1.36,.028,.04,.7*t);
            }
            case 2->{
                for(int j=0;j<6;j++){
                    int d=j%2==0?1:-1;
                    a.piece(3,d*(.73-.64*q-.466*p),.476-.19*j,.361+.201*sin(j),.847,.08*j,
                            d*(1.1-1.77*q),d*(.87-.066*j));
                }
            }
            case 3->{
                for(int d:D)a.place(3,.238*d,.05,.184,1.01,.827,1.13,.426*d,-.52*d,1.18*d);
            }
            case 4->{
                a.body(-.07,.26-.19*p,.3,.82,.118,-.311+.4*q,.27-.36*p);
                a.opacity*=.51;
                a.piece(0,.421,.21,-1.096,.693,-.19,.34,-.37);
            }
            case 5->{
                for(int d:D)a.body(d*(1.061-.64*p),.27+.126*d,-.171,.861,.231,-d*.78,d*.24);
            }
            case 6->{
                for(int i=0;i<3;i++){
                    double ang=i*2.094+.26*t,r=.967-.691*p;
                    a.piece(4,r*cos(ang),.376*i-.11,r*sin(ang),.678,.16,-ang-1.57,.538);
                }
            }
            case 7->{
                for(int d:D)a.piece(3,.562*d,.053,.769,.89,-.37,.52*d,.16*t);
                a.piece(4,-.197,.21,.321,.82,.24,-.16,.271-.393*p);
            }
            case 8->{
                double ang=.238*t;
                a.piece(0,1.12*sin(ang),.312,1.12*cos(ang),.846,-.11,ang+1.57,-.41);
                for(int i=0;i<6;i++){
                    double k=ang-i*.671;
                    a.piece(3,1.24*sin(k),.891-.261*i,1.24*cos(k),.481,.233,k+1.428,.97);
                }
            }
            case 9->{
                for(int i=0;i<9;i++){
                    double theta=i*TAU/9+2.21*q-.349*p,r=1.698-.83*q-.622*p;
                    double phi=i*.617;
                    a.piece(3,r*sin(theta),sin(phi)*.971,r*cos(theta),.726,.69*sin(phi),PI+theta,phi);
                }
            }
            case 10->{
                a.piece(0,-.251,.621,.412,1.51,.117,.04,-.226+.59*p);
                for(int d:D){
                    a.piece(2,.873*d,.318,.934,.968,.31,.227*d,1.186*d);
                    a.place(3,.62*d,-.164+.5*q,1.,.95,.837,1.567,.45,.59*d,-.83*d);
                }
            }
        }
    }
    private static void spider(Act a){
        double p=a.release,u=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(3,0,.04,.611,1.13,.03,0,.51*t);
                a.piece(4,0,0,.198,.19+.88*(u+p*.23),1.536,0,.153*t);
            }
            case 2->{
                for(int d:D)a.piece(2,.51*d*(1.41-u),.32*p,.411,.816,.431,-.379*d,d*1.39);
            }
            case 3->{
                a.piece(4,0,.206,0,1.29+.37*p,.063,.431*u,.014);
                for(int i=0;i<4;i++){
                    double ang=i*1.57+.49;
                    a.piece(2,1.167*sin(ang),.674*u,1.167*cos(ang),.83,-1.704,ang,.09);
                }
            }
            case 4->{
                for(int d:D)for(int j=0;j<3;j++)
                    a.piece(2,d*(.458+j*.089),-.17+.327*j,-.287,.746,-.36-.213*j,d*.65,d*(.448+.28*j));
            }
            case 5->{
                a.piece(4,0,.11,0,1.14,.01,-.06*t,.01);
                for(int i=0;i<6;i++){
                    double ang=i*TAU/6+.184*t;
                    a.piece(3,.741*sin(ang),.139*cos(ang)+.132+.089*i,.741*cos(ang),.89,-.44,ang+.65,.314*i);
                }
            }
            case 6->{
                a.piece(0,0,.272+.31*sin(PI*u),-.68,.88,.226,-.19+.364*u,.161);
                for(int d:D)a.piece(2,.53*d,.413-.459*p,.97,.81,.525,-.48*d,1.29*d);
            }
            case 7->{
                for(int i=0;i<8;i++){
                    double ang=i*TAU/8,r=.42+.37*u+.268*p;
                    a.piece(2,r*sin(ang),.157+.367*cos(2*ang),r*cos(ang),.817,-.759+.271*i,ang,.139*t+i);
                }
            }
            case 8->{
                for(int d:D)a.body(d*(.281+.825*u),.281+.221*d,.322*d,.69,.316,-.464*d,.17*d);
            }
            case 9->{
                for(int d:D)a.piece(4,.173*d,.13,.141,.86,1.26,d*.9,.263*d);
                for(int i=0;i<5;i++){
                    double ang=t*.108+1.257*i;
                    a.piece(3,.548*sin(ang),.18,.548*cos(ang),.885,-1.08,ang,.18*i);
                }
            }
            case 10->{
                a.place(2,.14-.42*p,.934-1.09*p,.724,1.731,2.41,1.716,.625,
                        1.47-2.22*u-.616*p,.061+.96*u);
                for(int i=0;i<3;i++)
                    a.piece(3,.434*i,.663-.332*i,.36,.813,.311,.74-.33*i,.184*t);
            }
        }
    }
    private static void hare(Act a){
        double p=a.release,u=a.wind,t=a.age;
        switch(a.slot){
            case 1->{
                a.piece(2,.106,.16+.698*p,.438,.74,.91-1.92*u,-.084,.18);
                a.piece(3,-.334,.254,.212,.931,.26-1.236*p,-.46,.57);
            }
            case 2->{
                a.piece(4,0,.16,.0,.87,.148,.081,.496-.46*u);
                for(int d:D)a.piece(3,.558*d,.28,.12,.528,-.72,.37*d,.45*d);
            }
            case 3->{
                double r=a.wave*.763+.27*t;
                a.piece(2,.719*cos(r),.651*sin(r),.237,.764,-.32,.44,r);
                a.piece(3,-.231*cos(r),.381*sin(r),.026,1.074,-.237+.574*p,r+.7,r*2);
            }
            case 4->{
                double angle=.331*t;
                for(int j=0;j<4;j++){
                    double r=angle+j*PI/2;
                    a.piece(j==0?2:3,1.1*cos(r),.118+.147*j,1.1*sin(r),.788,-.19,-r,.517);
                }
            }
            case 5->{
                for(int d:D)a.piece(3,.443*d,.171,.438*d,.63,.17,.16*d,t*.451*d);
                a.piece(0,.027,.52-.497*p,-.216,.537,.371,.42,-.26);
            }
            case 6->{
                a.piece(4,.12,.293,-.27,.947,.222,.13,.086*t);
                for(int d:D)a.piece(3,.531*d,.071,.216,.69,-1.128,-.211*d,.367*d);
            }
            case 7->{
                for(int j=0;j<4;j++){
                    double ang=j*PI*.5+.121*t;
                    a.piece(3,.627*sin(ang),.03+.29*j,.627*cos(ang),.713,-.371,ang+1.54,ang);
                }
                a.piece(2,0,.189,.55,.61,.681,-.079,.22);
            }
            case 8->{
                double theta=.177*t+a.wave*PI;
                a.piece(0,.53*cos(theta),1.036-.827*p,.247,.697,1.22-.97*u,.826*sin(theta),.73-.29*p);
                for(int d:D)a.piece(2,.32*d,.286+.52*d*sin(theta),.662,.75,.676*d,.49*d,theta);
            }
            case 9->{
                a.piece(4,0,1.047+.346*u,0,1.414,-.119,.173,.52-.47*u-.177*p);
                for(int i=0;i<3;i++)
                    a.piece(3,-.53+i*.55,.319+.24*i,.083,.687,-.618,.44*sin(t*.37+i),.262*i);
            }
            case 10->{
                a.piece(4,0,1.419,0,1.084,-.377,.11,.181*t);
                for(int j=0;j<8;j++){
                    double ang=j*TAU/8+1.41*u,r=1.593-.665*p;
                    a.piece(3,r*sin(ang),.54-.34*cos(j*PI),r*cos(ang),1.126,-1.13,ang-.79,.861*j);
                }
            }
        }
    }
}
