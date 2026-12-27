package com.douluo.ui.client;

import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import static java.lang.Math.*;

/** Procedural water ribbons, short-lived spray, prismatic spikes and moving hammer sockets. */
final class AbyssFX {
    static final int DARK=0x482ABB,VIOLET=0x9F69FF,PLUM=0xD986FF,COLD=0x249FED,ICE=0x5DE6FF,PEARL=0xD3FFFF;
    static final double TAU=PI*2;
    static double fade(double a,double b,double v){
        double k=max(0,min(1,(v-a)/(b-a)));return k*k*(3-2*k);
    }
    static double period(double t){return t-floor(t);}
    static double hash(int i){return period(sin(i*127.076+4.255)*3409.2949);}
    static Vec3d local(Vec3d origin,Vec3d f,double x,double y,double z){
        return origin.add(x*f.z+z*f.x,y,z*f.z-x*f.x);
    }
    static Vec3d at(Vec3d p,double r,double a,double dy){return p.add(r*cos(a),dy,r*sin(a));}
    static void light(LightBatch b,Vec3d p,double r,int c,double brightness){
        b.dot(p,r*1.9,c,brightness*.28);b.dot(p,r*.61,c,brightness*.83);b.dot(p,r*.25,PEARL,brightness);
    }
    static void water(LightBatch b,Vec3d p,double radius,double y,double t,int color,double gain,int count){
        Vec3d last=null;
        for(int i=0;i<=count;i++){
            double a=i*TAU/count;
            Vec3d pos=at(p,radius+.042*sin(7*a-.13*t),a,y+.037*sin(4*a+.12*t)+.062*cos(7*a+.08*t));
            if(last!=null){
                b.ray(last,pos,.12,color,gain*.61);
                if(i%6<4)b.ray(last,pos,.035,PEARL,gain*.91);
            }
            last=pos;
        }
    }
    static void shade(FacetBatch m,Vec3d p,Vec3d f,double rx,double rz,double amount){
        Matrix4f mat=m.basis(p.add(0,.023,0),f,1);
        for(int j=0;j<5;j++){
            double s=1-j*.167;
            m.alpha=(int)(40*amount);
            for(int i=0;i<32;i++){
                double a=TAU*i/32,h=a+TAU/32;
                m.tri(mat,0x0D1027,0,0,0,s*rx*cos(a),0,s*rz*sin(a),s*rx*cos(h),0,s*rz*sin(h));
            }
        }
        m.alpha=255;
    }
    static Vec3d node(Vec3d center,int i){
        if(i==4)return center;
        return center.add(i<2?-3:3,0,i%2==0?3:-3);
    }
    static void needle(FacetBatch m,Vec3d p,Vec3d f,double height,double radius,double dir,int color){
        if(height<.01)return;
        Matrix4f core=m.basis(p,f,1).rotateY((float)dir).rotateZ(.21f);
        m.alpha=174;
        m.plate(core,color,0,height*.37,0,radius,height*.37,radius*.82,.8,6);
        m.plate(core,0xBAC0FF,0,height*.863,0,radius*.8,height*.137,radius*.64,.001,6);
        m.alpha=219;
        m.tri(core,PEARL,-.03,0,radius*.79,.039,height*.73,radius*.65,0,height,0);
        m.alpha=255;
    }
    static void surfaces(FacetBatch m,Vec3d p,BossStage.State state,float delta){
        Vec3d f=state.shownAxis(delta);
        int action=state.action;
        float t=state.shownAge(delta);
        double lift=action==7?fade(9,19,t)*(1-fade(19,32,t))+.68*fade(35,44,t)*(1-fade(44,51,t)):0;
        shade(m,p,f,1.26,.82,1-lift*.72);
        for(int s:new int[]{1,-1})shade(m,local(p,f,.385*s,.001,.06),f,.265,.37,.87*(1-lift));
        if(action==5 || action==7){
            int n=action==5?5:2;
            for(int j=0;j<n;j++){
                float a=state.t(delta)-(action==5?24+7*j:32+19*j);
                if(a<0 || a>15)continue;
                Vec3d c=action==5?node(state.target,j):state.target.add(state.axis.multiply(5*j));
                double size=(action==5?1.95:2.6)*fade(-.4,2,a)*(1-fade(6,15,a));
                for(int i=0;i<(action==5?6:12);i++){
                    double dir=i*TAU/(action==5?6:12);
                    double r=action==5?1.36:2.46;
                    needle(m,at(c,r+.42*hash(i),dir,0),f,size*(.52+.75*hash(i+3)),.16+.11*hash(i+55),-dir+PI,
                            i%2==0?0x8546ED:0x278AE4);
                }
            }
        }
    }
    /** The stage vortex leaves the back, rises over the crown and collapses inside the sternum. */
    static void ascend(LightBatch b,Vec3d p,Vec3d f,float t,float duration,double gain){
        double u=t/duration,k=fade(.33,.92,u),r=(.42+2.86*fade(0,.37,u))*(1-fade(.61,.92,u));
        double y=1.43+2.04*fade(0,.57,u)+.74*sin(k*PI)-1.27*fade(.61,.94,u);
        Vec3d focus=local(p,f,0,y,-1.64+2.19*k);
        if(r>.025){
            for(int j=0;j<7;j++){
                Vec3d prev=null;
                for(int i=0;i<=57;i++){
                    double m=(i+1)/58.,a=j*TAU/7+1.32*PI*m-.118*t+.13*cos(j*3.51+8*m+t*.036);
                    Vec3d v=local(focus,f,r*m*cos(a),r*m*sin(a)*(.79+.15*hash(j)),-.55*r*(1-m)+.18*sin(17*m+t*.24));
                    double intensity=gain*(1-fade(.69,1,m));
                    if(prev!=null){
                        b.ray(prev,v,r*.17,DARK,intensity*.32);
                        b.ray(prev,v,r*.066,VIOLET,intensity*.64);
                        b.ray(prev,v,r*.018,j%2==0?ICE:PLUM,intensity*.87);
                    }
                    prev=v;
                }
            }
            for(int j=0;j<18;j++){
                double s=period(hash(j+27)+t*.015),a=hash(j)*TAU+.07*t,theta=.38+1.12*hash(j*23);
                Vec3d last=null;
                for(int i=0;i<13;i++){
                    double q=i/12.,angle=a+q*theta;
                    double radius=r*(.52+hash(61*j)*.81+.09*q);
                    Vec3d v=local(focus,f,radius*cos(angle),.79*radius*sin(angle),.38*cos(q+5*s));
                    if(last!=null)b.ray(last,v,r*.029,j%3==0?PLUM:ICE,.63*gain*sin(s*PI)*sin(q*PI));
                    last=v;
                }
            }
            for(int j=0;j<435;j++){
                double m=period(hash(j+13)-t*.015),a=(j*2.4+10*m)-t*.18;
                Vec3d pos=local(focus,f,r*1.32*m*cos(a),r*m*sin(a),(hash(j)-.5)*1.31);
                b.dot(pos,.021+.127*hash(j),j%2==0?PEARL:VIOLET,gain*(1-m*.75));
            }
        }
        for(int j=0;j<5;j++){
            double z=period(u*1.9+j*.2);
            water(b,p,.66+z*6,.116,t+j*4,j%2==0?VIOLET:COLD,(1-z)*gain,64);
        }
        light(b,focus,.76,PLUM,gain);
    }
    static void shock(LightBatch b,Vec3d p,int seed,double age,double radius,int tone,double gain){
        if(age<0 || age>=19)return;
        double v=age/19,r=radius*(1-pow(1-v,3.4)),g=gain*(1-fade(.39,1,v));
        light(b,p.add(0,.29,0),(1-v)*1.58,tone,g);
        water(b,p,r,.13+.17*sin(v*PI),age,tone,g,62);
        water(b,p,.78*r,.086,age+3,ICE,g*.55,58);
        for(int i=0;i<116;i++){
            double a=hash(i+seed*11)*TAU,vel=.31+.69*hash(i*4+8),e=.57+hash(i*2+56);
            double d=r*vel,h=(.88+radius*.39)*max(0,4*v*(e-v));
            Vec3d q=at(p,d,a,h);
            if(i%5==0)b.ray(q,at(p,d*.91,a-.009,h*.94),.077,tone,g*.74);
            b.dot(q,.026+.112*hash(i+48),i%3==0?PEARL:tone,g*min(1,h*3));
        }
        for(int i=0;i<26;i++){
            double a=i*2.39996+.02*age;
            double amp=(.54+hash(1+i)*.95),e=(.44+radius*.22)*sin(PI*min(1,v*1.43));
            Vec3d prev=null;
            for(int j=0;j<10;j++){
                double q=j/9.,m=e*amp*(1.7*q-q*q);
                Vec3d q1=at(p,r*(.77+.3*q),a+.11*q,m+.02);
                if(prev!=null)b.ray(prev,q1,.031+.058*(1-q),i%4==0?PEARL:COLD,.87*g*(1-q));
                if(j>5)b.dot(q1.add((hash(i*10+j)-.5)*.43,j*.021,0),.045,PEARL,.81*g);
                prev=q1;
            }
        }
        for(int i=0;i<13;i++){
            double a=i*2.39996,d=r*(.18+.27*hash(i));
            Vec3d x=at(p,d,a,.054),y=at(p,d+.13,a,(1-v)*(.58+2.23*hash(i+11)));
            b.ray(x,y,.128,tone,g*.46);b.ray(x,y,.036,PEARL,g*.77);
        }
    }
    static void shine(LightBatch b,MartialRig rig,Vec3d p,BossStage.State state,float delta,float time){
        int action=state.action;
        float age=state.shownAge(delta),speed=state.shownSpeed(delta);
        Vec3d f=state.shownAxis(delta);
        double size=state.shownSize(delta);
        float duration=state.duration;
        double range=p.squaredDistanceTo(b.camera);
        if(size<.1 || range>54*54)return;
        Vec3d chest=rig.socket("core",p,f,action,age,duration,size,speed,.035);
        Vec3d eye=rig.socket("pupil",p,f,action,age,duration,size,speed,.004);
        double k=action>=4?.68:.31;
        light(b,chest,.46,VIOLET,k+.08*sin(time*.17));
        Vec3d iris=eye;
        b.dot(iris,.115,0xFF9F37,.57);
        if(range<14*14)b.ray(local(iris,f,-.14,0,0),local(iris,f,.16,.006,0),.012,0xFFA345,.26);
        for(int s=-1;s<=1;s+=2){
            String socket=s==1?"socket1":"socket-1";
            var a=rig.socket(socket,p,f,action,age,duration,size,speed,.031);
            light(b,a,.47,ICE,.57*k);
            if(action>=4 || action==-1){
                // Interpolating bind transforms keeps the trails attached under slow motion and high frame rates.
                Vec3d last=a;
                int n=range<20*20?20:10;
                for(int i=1;i<=n;i++){
                    double j=i/(double)n;
                    Vec3d v=rig.socket(socket,p,f,action,(float)max(0,age-4.2*j),duration,size,speed,.031);
                    double vel=min(1,v.distanceTo(last)*n*.24);
                    double weight=(1-j)*(1-j)*vel;
                    if(weight>.011){
                        b.ray(last,v,.36*(1-.75*j),s>0?VIOLET:COLD,weight*.89);
                        b.ray(last,v,.083*(1-.4*j),PEARL,weight);
                        for(int d=0;d<3;d++){
                            b.dot(v.add((hash(i+d*33)-.5)*.57,j*.66*hash(i+17*d),.03*d),.067,ICE,weight*.87);
                        }
                    }
                    last=v;
                }
            }
        }
        if(range>29*29)return;
        for(int i=0;i<38;i++){
            double h=period(hash(i)-time*.0088),a=i*2.51+time*.024;
            b.dot(at(p,1.28+.58*sin(i*.29),a,h*3.96),.028+.058*hash(i+25),i%3==0?VIOLET:ICE,sin(PI*h)*.58);
        }
        for(int i=0;i<2;i++){
            double h=period(time*.021+i*.5);
            water(b,p,1.1+h*1.62,.073,time+i*31,i==0?COLD:VIOLET,(1-h)*.36,42);
        }
        // Zone impacts stay on the encounter clock, including after a packet correction.
        float hitAge=state.t(delta);
        Vec3d target=state.target;
        if(action==4){
            for(int j=0;j<2;j++){
                double a=hitAge-(20+j*14);
                if(a< -5 || a>9)continue;
                for(int i=0;i<3;i++){
                    double q=fade(-5,3,a-i*.53),r=.32+.52*q;
                    Vec3d center=local(p,f,(j==0?1:-1),1.57,21*q);
                    Vec3d prev=null;
                    for(int n=0;n<=28;n++){
                        double t=TAU*n/28;
                        var v=local(center,f,r*cos(t),r*sin(t),0);
                        if(prev!=null)b.ray(prev,v,.072,i==0?PEARL:COLD,.8*(1-fade(1,6,a)));
                        prev=v;
                    }
                }
            }
        }else if(action==5){
            for(int j=0;j<5;j++){
                Vec3d c=node(target,j);
                double a=hitAge-24-7*j;
                if(a> -23 && a<1){
                    double progress=fade(-23,-4,a),angle=j*TAU/5+1.15*progress;
                    Vec3d start=local(p,f,cos(angle)*2.47,4.2+sin(angle)*.93,.25);
                    Vec3d orb=start.lerp(c.add(0,5,0),progress).lerp(c,fade(-5,0,a));
                    light(b,orb,.72,PLUM,fade(-23,-15,a));
                    for(int d=0;d<23;d++)b.dot(at(orb,.326,d*2.14+time*.08,.24*sin(d*2.4+time*.07)),.064,ICE,.64);
                    if(a>-7)b.ray(c,orb,.095,ICE,.57);
                }
                shock(b,c,j,a,2.6,PLUM,1);
            }
        }else if(action==6){
            if(hitAge<42){
                int pass=hitAge>29?1:0;
                for(int i=0;i<76;i++){
                    double a=i*2.4+tMod(time),d=period(hash(i+7)-time*.035);
                    double r=d*(pass==0?4:5.5);
                    var q=at(chest,r,a,r*.28*sin(i*.51));
                    b.ray(q,q.lerp(chest,.14),.066,VIOLET,(1-d)*.96);
                }
            }
            shock(b,p,1,hitAge-24,4,ICE,1);shock(b,p,2,hitAge-40,9,VIOLET,1);
        }else if(action==7){
            for(int j=0;j<2;j++){
                double a=hitAge-32-j*19;
                Vec3d goal=target.add(state.axis.multiply(j*5));
                if(a> -15 && a<2){
                    double energy=fade(-15,-4,a)*(1-fade(0,2,a));
                    for(int i=0;i<7;i++){
                        Vec3d prev=null;
                        for(int h=0;h<19;h++){
                            double u=h/18.,theta=i*TAU/7+u*4+time*.136;
                            Vec3d v=at(goal,(.13+1.83*u)*max(.1,-a/15),theta,8*u);
                            if(prev!=null)b.ray(prev,v,.15,u>.47?VIOLET:ICE,energy*(1-u));
                            prev=v;
                        }
                    }
                }
                shock(b,goal,j+3,a,4.7,j==1?PLUM:ICE,1.17);
            }
        }
    }
    private static double tMod(float t){return t*.036;}
    private AbyssFX(){}
}
