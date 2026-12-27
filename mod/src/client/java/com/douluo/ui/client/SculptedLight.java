package com.douluo.ui.client;

import net.minecraft.util.math.Vec3d;
import static java.lang.Math.*;
import static com.douluo.ui.client.SpiritSurfaces.*;

/**
 * A different silhouette, edge, plane change and debris field for each action.
 * All four have a cheap path even when Photon or screen refraction is unavailable.
 * No world mutations, entity scans, spawned objects or texture sheets.
 */
final class SculptedLight {
    private static final double TAU=2*PI;
    private static final int WHITE=0xF7FCFF;
    private static final int[] EDGE={3,13,14,4,5,11,6,0,7,1,9,12,10,15};
    private static final String TIPS="FSLIEAHPQWNKVT";
    private static double sat(double a){return max(0,min(1,a));}
    private static double ramp(double a,double b,double v){double u=sat((v-a)/(b-a));return u*u*(3-2*u);}
    private static double hash(int n){double a=sin(n*13.139+71.01)*4375.938;return a-floor(a);}
    private static int pearl(int rgb){
        return ((rgb>>16&255)+331)/3<<16|((rgb>>8&255)+393)/3<<8|((rgb&255)+441)/3;
    }
    static void sheets(VeilBatch b,Cue c,Vec3d p,double age,double raw,double u,double r,double amp,double yaw){
        if(c.key.equals("status/water") || b.left()==0 || amp<=.01)return;
        String profile=c.score;
        int material=EDGE[TIPS.indexOf(profile.charAt(1))];
        char section=profile.charAt(2);
        double sign=(c.mark&1)==0?-1:1;
        double opening=1-pow(1-u,3),phase=ramp(-.22,.14,raw),turn=sign*(.41*phase+.39*opening);
        double incline=switch(section){
            case 'G'->PI*.5;case 'X'->1.25;case 'H'->.7;case 'V'->.055;
            case 'R'->.68+.63*u;case 'S'->.38*sign+u;
            case 'B'->.36;case 'C'->.97;case 'T'->.25;
            case 'W'->1.2-.72*opening;default->.5+.73*opening;
        };
        double a=switch(section){
            case 'G','X'->-.07;case 'V'->1.48;case 'H'->.49;
            case 'B'->.84;case 'R'->age*.092*sign;
            case 'S'->-.56;case 'W'->.04+.36*sign*u;
            case 'T'->1.23;case 'C'->.98;default->-age*.038;
        };
        boolean narrow=material==14 || material==3 || material==12;
        double width=r*(section=='U'?1.39-.94*opening:section=='T'?.79+.84*phase:.71+opening*.97);
        double split=r*phase*(.28+.26*opening);
        double y=r*(section=='G'?-.53:section=='C'?.32:0);
        int col=pearl(c.rgb);
        double e=amp*(c.hero?.83:.7);
        // First plane stays readable as seen from the player's camera. The second occupies world space.
        b.face(p,width,width*(narrow?.63:1),a+turn,col,e*(.54+.37*ramp(-.3,0,raw)),material,u);
        if(raw<-.42 && c.active>9)return;
        double s=sin(yaw),z=cos(yaw);
        double dx=section=='B'||section=='S'?split:0;
        double dy=section=='G'?0:section=='W'?split*1.38:split*.38;
        double bias=section=='T'?split*.87:.058*r;
        Vec3d near=p.add(dx*z-s*bias,y+dy,dx*s+z*bias);
        b.plane(near,width*1.13,width*(narrow?.61:.93),yaw+turn+.42,incline,c.rgb,e*.76,material,u);
        if(raw<-.17 || b.left()<1)return;
        Vec3d far=p.add(-dx*z+s*bias,y-dy,-dx*s-z*bias);
        int echo=switch(section){
            case 'G'->15;case 'W'->1;case 'H','S','B'->3;case 'V','T'->14;
            case 'C','R'->8;case 'U'->6;default->material;
        };
        b.plane(far,width*(section=='C'?1.42:.87),width*(narrow?.61:.91),yaw-.58-turn,
                section=='G'?1.54:1.28-incline*.69,c.rgb,.58*e,echo,u);
        if(FrameBudget.full() && raw>.08 && b.left()>=3){
            double d=.38+opening*1.09;
            for(int i=0;i<3;i++){
                double az=a+TAU*(i/3.)+u*sign,rr=width*(.165+.04*i);
                var q=p.add(cos(az)*d*r,r*(.12+.21*i-.57*u*u),sin(az)*d*r);
                b.face(q,rr*(narrow?1.63:1),rr,az+u, i==2?col:c.rgb,e*.81,material,u);
            }
        }
    }
    /** A reusable pen for the render thread. Its local frame is never shared with hit detection. */
    private static final class Pen {
        double px,py,pz,c,s,r,roll,co,si,x,y,z;
        void begin(Vec3d at,double yaw,double radius,double angle){
            px=at.x;py=at.y;pz=at.z;c=cos(yaw);s=sin(yaw);r=radius;
            roll=angle;co=cos(angle);si=sin(angle);
        }
        void place(double a,double b,double d){
            double ax=(co*a-si*b)*r;
            x=px+c*ax-s*d*r;y=py+(si*a+co*b)*r;z=pz+s*ax+c*d*r;
        }
        void stroke(LightBatch b,double a,double h,double d,double width,int color,double amount){
            double xx=x,yy=y,zz=z;place(a,h,d);
            b.ray(xx,yy,zz,x,y,z,width*r,color,amount);
        }
    }
    private static final Pen pen=new Pen();
    static void traces(LightBatch b,Cue c,float dt,int allowance){
        if(allowance<32 || c.key.equals("status/water"))return;
        double age=SceneDirector.time()+dt-c.at;
        if(age<0)return;
        double raw=c.u(dt),u=sat(raw);
        double rise=c.active==0?1:ramp(0,c.active,age);
        double energy=(1-ramp(.40,.99,u))*(c.hero || c.boss!=null?1:.72);
        if(energy<.05)return;
        var center=c.point(dt);
        double depth=center.squaredDistanceTo(b.camera);
        if(depth>34*34 || depth<.09)return;
        energy*=.45+.55*ramp(.52,4.4,depth);
        double roll=switch(c.score.charAt(2)){
            case 'G','X'->0;case 'V','T'->.044;case 'S'->-.59;
            case 'B'->.02;case 'H'->.59;case 'R'->age*.076;default->.095*sin(age*.41);
        };
        char f=c.score.charAt(0);
        int n=switch(f){
            case 'B','F','H','E','N','D','Q','M','Z'->4;
            case 'K','O','S','L','G','T'->3;
            case 'P','Y','C','W','I','U'->6;
            default->5;
        };
        boolean crisp=FrameBudget.full() && depth<18*18;
        double yaw=toRadians(c.yaw);
        int limit=b.left()-min(b.left(),allowance);
        double sign=(c.mark&1)==0?-1:1;
        if(raw<.72 || c.active==0){
            double r=c.radius*(.40+.65*rise)*(1+.19*u);
            double gain=energy*(.19+.79*rise)*(1-ramp(.11,.74,u));
            double spin=age*(.123+.012*(c.mark%4))*sign;
            int cap=raw<0?allowance:allowance*3/5;
            int strokes=max(4,min(crisp?38:21,(cap-6)/n));
            pen.begin(center,yaw,r,roll);
            int light=pearl(c.rgb);
            for(int k=0;k<n && b.left()>limit+3;k++){
                int col=k%3==1?light:c.rgb;
                double phi=TAU*k/n,side=k%2==0?1:-1;
                double a0=side*spin+phi,drift=u*(.38+.28*k/n);
                for(int j=0;j<=strokes && b.left()>limit;j++){
                    double t=(double)j/strokes,l=t*2-1,arch=sin(t*PI),a=t*TAU+phi;
                    double x=0,y=0,z=0;
                    switch(f){
                        case 'H' -> { // chamfered hammer end-caps and the striking face
                            double h=.6+.11*(k/2),s=PI*.25+PI*2*t;
                            x=side*h*(1+.15*arch);
                            y=.33*max(-1,min(1,1.35*sin(s)))+.19-.4*u;
                            z=(k>1?.33:.56)*max(-1,min(1,1.35*cos(s)))+drift;
                        }
                        case 'C' -> {
                            double angle=phi+.54*l+.17*spin,rad=.54+.30*arch;
                            x=cos(angle)*rad;y=.76*arch-.34;z=sin(angle)*rad;
                        }
                        case 'D' -> {
                            double theta=phi+PI*3.4*t+spin,h=.42+.17*sin(a*2);
                            x=h*cos(theta);y=l*.87;z=h*sin(theta);
                        }
                        case 'T' -> { // a pair of horns and a segmented spine
                            if(k<2){
                                x=side*(.12+.31*t+.13*arch);y=.22+.74*t*t-.19*arch;
                                z=.6-.88*t+.13*sin(PI*4*t);
                            }else{
                                x=.33*sin(2.3*PI*t+spin);y=-.66+.93*t+.12*sin(8*PI*t);
                                z=1.75*l;
                            }
                        }
                        case 'L' -> {
                            double step=floor(t*12);
                            double bend=.15*sin(step*9.2+k+floor(age*1.7))+.11*sin(step*28.);
                            x=cos(phi)*(.17+arch*.49)+bend;
                            y=1.35*l;z=sin(phi)*(.24+arch*.31)+bend*.71;
                        }
                        case 'F' -> {
                            double flap=sin(age*.24);
                            x=side*(.04+t*1.32);y=.26*arch+t*(.59+.28*flap-k/2*.64);
                            z=-.54*t*t+.21*arch*sin(t*30+spin)-.07*k;
                        }
                        case 'S' -> {
                            double theta=t*TAU+spin/(k+1);
                            double d=.49+.18*k+.068*sin(theta*(7+2*k)+age*.3);
                            x=cos(theta)*d;y=sin(theta)*d;z=.19*sin(3*a+spin);
                        }
                        case 'K' -> {
                            x=l*.84+.18*(k-1);
                            y=.36*(k-1)+.25*arch-.57*l*l+.31*l;
                            z=.88*arch-.26+drift;
                        }
                        case 'B' -> {
                            double sharp=arch*(1-t)*.49;
                            if(k<2){x=side*sharp;y=.39*l;z=l*1.52;}
                            else{x=l*.62;y=-.24-.12*arch+.09*side;z=-.84+.26*l*l;}
                        }
                        case 'A' -> {
                            double angle=(k-2)*.49;
                            x=sin(angle)*t*1.14;y=.53*arch+.16*t;z=cos(angle)*t*1.4;
                        }
                        case 'I' -> {
                            double rad=.87-.105*k,corner=floor(t*8)*PI*.25+.17*spin;
                            double a1=corner+PI*.25,local=t*8-floor(t*8);
                            double x0=cos(corner),z0=sin(corner);
                            x=(x0+(cos(a1)-x0)*local)*rad;z=(z0+(sin(a1)-z0)*local)*rad;
                            y=-.61+k*.274-.12*sin(PI*local);
                        }
                        case 'R' -> {
                            double tilt=phi+spin*.21,theta=t*TAU+spin;
                            x=cos(theta)*.88;y=sin(theta)*cos(tilt)*.88;z=sin(theta)*sin(tilt)*.88;
                        }
                        case 'V' -> {
                            double rad=.21+.62*(1-t)+.04*sin(t*6*PI);
                            double theta=phi+t*3.2+spin*.48;
                            x=cos(theta)*rad;y=-.79+1.57*t+.12*sin(t*5*PI);z=sin(theta)*rad;
                        }
                        case 'P' -> {
                            double angle=phi+.26*sin(TAU*t)+spin*.13;
                            double d=arch*(.93+.077*sin(age*.39+k));
                            x=cos(angle)*d;y=-.33+d*(.23+.49*t)+.11*sin(a+spin);
                            z=sin(angle)*d;
                        }
                        case 'E' -> {
                            double theta=TAU*1.14*t+spin*.39,rad=.74-.34*t;
                            x=side*cos(theta)*rad+(k<2?0:.12);y=-.82+1.57*t;
                            z=side*sin(theta)*rad+(k<2?0:.21);
                        }
                        case 'W' -> {
                            if(k<3){x=cos(phi)*l;y=sin(phi)*l;z=.27*(1-l*l);}
                            else{
                                double d=.33*(k-2)-.072*abs(sin(a*3));
                                x=d*cos(a);y=d*sin(a);z=.24-.08*k;
                            }
                        }
                        case 'G' -> {
                            x=side*(.19+.41*t)+.09*sin(3*t+spin);
                            y=-.75+1.82*t-.42*pow(t,7);
                            z=-.47+.46*k+.39*pow(t,6);
                        }
                        case 'N' -> {
                            double theta=spin*side+TAU*t+phi,d=.47+.111*k;
                            double tilt=age*.086+phi;
                            x=d*cos(theta);y=d*sin(theta)*sin(tilt)+.2*sin(2*theta+spin);
                            z=d*sin(theta)*cos(tilt);
                        }
                        case 'U' -> {
                            double rad=.18+.81*t;
                            x=rad*cos(phi);y=rad*sin(phi);z=.094*sin(3*PI*t)+t*.34;
                            if(t>.72){double ax=.149*sin((t-.72)*PI/.28);
                                x+=ax*sin(phi);y-=ax*cos(phi);}
                        }
                        case 'Y' -> {
                            double theta=a0+t*PI*.97,d=.46+.25*sin(2*a+spin*.31);
                            x=d*cos(theta);z=d*sin(theta);y=.68*sin(a0+t*1.58+spin*.38);
                        }
                        case 'M' -> {
                            x=side*(.116+arch*(k<2?.75:.53)+.34*u);
                            y=l*.85;z=.14*l+side*sin(a0)*.19;
                        }
                        case 'Z' -> {
                            double d=.58*(1-t);x=d*cos(a0+4*t);
                            y=.68-l*.74+.38*arch;z=.66*l+d*sin(a0+4*t);
                        }
                        case 'O' -> {
                            double theta=t*TAU+spin;
                            x=cos(theta)*(.57+.21*k);y=.22*(k-1)+.24*sin(theta*2+spin*.56);
                            z=sin(theta)*(.57+.21*k);
                        }
                        case 'Q' -> {
                            double theta=l*(2.11+.12*(k/2));
                            x=.89*cos(theta)-.38-arch*(k%2)*.22;
                            y=.82*sin(theta);z=side*.25*arch;
                        }
                    }
                    double z1=z+drift;
                    if(j==0){pen.place(x,y,z1);continue;}
                    double weight=.29+.43*t+.30*arch;
                    pen.stroke(b,x,y,z1,.011+.021*weight,col,weight*gain);
                }
                if(b.left()>limit)b.dot(pen.x,pen.y,pen.z,.067*r,WHITE,.67*gain);
            }
        }
        if(raw<0 || b.left()<limit+2)return;
        residue(b,c,center,yaw,u,energy,b.left()-limit,crisp);
    }
    private static void residue(LightBatch b,Cue c,Vec3d center,double yaw,double u,double gain,int budget,boolean full){
        char f=c.score.charAt(3);
        double pulse=1-pow(1-u,3);
        int n=min(budget*4/5,full?107:46),shine=pearl(c.rgb);
        pen.begin(center,yaw,c.radius,0);
        for(int k=0;k<n;k++){
            double a=k*2.399963+.73*c.mark;
            double h=hash(k+c.mark*61),k1=hash(k*7+161),q=hash(k*13+73);
            double rad=.21+.34*h+pulse*(.45+1.02*k1);
            double dy=2.85*(.51+q)*u-4*u*u;
            double px=cos(a)*rad,py=.76*(h-.5)+dy,pz=sin(a)*rad;
            double vx=.068*px,vy=.04*(2.85*(.51+q)-8*u),vz=.068*pz;
            switch(f){
                case 'D'->{py-=u*.67;vy-=.041;px*=.88;pz*=.88;}
                case 'P'->{py+=.29*cos(a+u*6);vy+=.039*sin(a+u*6);}
                case 'F'->{px+=.33*sin(a+u*7);py=.77*(h-.5)+.89*pulse-1.29*u*u;vx=.13*cos(a+u*7);vy=.038-.1*u;}
                case 'L'->{py=.77*(q-.52)-.16*u*u;pz=.35*sin(a)+pulse*(.38+1.59*k1);px*=.74;vz=.25;vy=.015;}
                case 'R'->{rad=(.77+.75*k1)*(1-.95*u);px=cos(a+u*3.8)*rad;pz=sin(a+u*3.8)*rad;py=(h-.27)*.86+u*.78;
                    vx=(-px-pz)*.093;vz=(px-pz)*.093;vy=.041;}
                case 'C'->{py=.3*(h-.5)+1.21*pulse*q-1.63*u*u;vy=.08-.2*u;vx*=1.15;}
                case 'A'->{double step=floor(u*9);px+=.22*sin(step+a);py=.54*sin(a)*rad+.39*cos(a+step);vy=.15*cos(a*21+step);vz=.18*sin(step*5+a);}
                case 'T'->{py=.93+q*1.18-u*u*3.73;vx=-.049;vy=-.27;vz=.043;}
                case 'W'->{double kx=px;px+=.39*pz;py=.32*(q-.5)+.41*u;vx=.19*pz;vy=.018;vz=-.19*kx;}
                case 'U'->{px*=.55;pz*=.55;py=-.4+.43*q+u*(1.6+1.39*k1);vx=.018;vy=.093;vz=.02;}
                case 'B'->{py=.53*(h-.5)+pulse*(.32+.71*q);vx=.15*pz;vy=.06;vz=-.15*px;}
                case 'S'->{px*=.7;pz*=.56;py=1.39*(q-.55)+.83*u;vx=.046;vy=.13;vz=-.089;}
            }
            double w=(.013+.027*h)*(f=='D'?1.26:1);
            pen.place(px,py,pz);
            pen.stroke(b,px-vx,py-vy,pz-vz,w,k%4==0?shine:c.rgb,gain*(.41+.51*k1));
            if(k%5==0)b.dot(pen.x,pen.y,pen.z,.071*c.radius,WHITE,gain*(.2+.46*q));
        }
    }
    private SculptedLight(){}
}
