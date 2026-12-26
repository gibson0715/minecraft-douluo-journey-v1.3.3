package com.douluo.ui.client;

import com.douluo.ui.*;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import static java.lang.Math.*;
import static com.douluo.ui.client.BossStage.*;

/** Generates visible boundaries from the exact same boss zone that the server resolves. */
final class BossTelegraph {
    private static final double TAU=2*PI;
    static BossPattern.Zone zone(State s,int pass){
        return BossPattern.zone(s.spec,s.action,pass,s.from,s.axis,s.target,s.length);
    }
    private static boolean containsPath(BossPattern.Zone z,BossPattern.Zone other) {
        return z.center().squaredDistanceTo(other.center())<1e-4 && z.axis().dotProduct(other.axis())>.9999 &&
                z.inner()==other.inner() && z.radius()==other.radius();
    }
    private static int current(State s,double t){
        return min(s.hits()-1,max(s.pass,(int)floor((t-s.wind)/max(1,s.interval()))+1));
    }
    static void fill(FacetBatch m,State s,float delta){
        if(!s.striking() || s.hits()<=0)return;
        double t=s.t(delta);
        int pass=current(s,t);
        int color=GuardRules.COLOR[s.kind()];
        double dt=s.wind+s.interval()*pass-t;
        if(dt< -2)return;
        BossPattern.Zone z=zone(s,pass);
        Matrix4f mat=m.basis(z.center().add(0,.045,0),z.axis(),1);
        m.alpha=(int)(31+29*ease(8,0,dt));
        if(z.line()){
            double w=z.width(),d=z.length();
            m.tri(mat,color,-w,0,0,-w,0,d,w,0,d);
            m.tri(mat,color,-w,0,0,w,0,d,w,0,0);
        }else if(z.gaps()>=2){
            // Cut straight safe corridors out of the disk instead of tinting the unhurt area.
            int steps=96;
            for(int j=0;j<steps;j++){
                double a=z.radius()*(2.*j/steps-1),b=z.radius()*(2.*(j+1)/steps-1);
                double r=sqrt(max(0,z.radius()*z.radius()-max(a*a,b*b)));
                if(z.gaps()==2){
                    strip(m,mat,a,b,-r,-1.25,color);strip(m,mat,a,b,1.25,r,color);
                }else{
                    double half=abs(.5*(a+b));
                    strip(m,mat,a,b,abs(half-3.3)<1.5?0:-r,r,color);
                }
            }
        }else{
            double r=z.radius(),l=z.inner();
            int steps=max(12,6*(int)ceil(z.degrees()/23));
            double rad=toRadians(z.degrees());
            for(int i=0;i<steps;i++){
                double a=rad*(i/(double)steps-.5),d=a+rad/steps;
                if(!z.local(.5*(l+r)*sin((a+d)/2),.5*(l+r)*cos((a+d)/2)))continue;
                double x=r*sin(a),y=r*cos(a),u=r*sin(d),v=r*cos(d);
                m.tri(mat,color,l*sin(a),0,l*cos(a),x,0,y,u,0,v);
                if(l>0)m.tri(mat,color,l*sin(a),0,l*cos(a),u,0,v,l*sin(d),0,l*cos(d));
            }
        }
        m.alpha=255;
    }
    private static void strip(FacetBatch b,Matrix4f m,double a,double d,double lo,double hi,int color){
        if(hi<=lo)return;
        b.tri(m,color,a,0,lo,a,0,hi,d,0,hi);
        b.tri(m,color,a,0,lo,d,0,hi,d,0,lo);
    }
    private static Vec3d p(BossPattern.Zone z,double x,double y){return z.at(x,y).add(0,.098,0);}
    private static void stroke(LightBatch b,Vec3d a,Vec3d d,int color,double gain){
        b.ray(a,d,.106,color,gain);b.ray(a,d,.031,0xFFEFE1,.68*gain);
    }
    private static void outline(LightBatch b,BossPattern.Zone z,int color,double gain,double progress){
        double w=z.width(),d=z.length(),r=z.radius(),l=z.inner();
        if(z.line()){
            if(d<.01)return;
            for(int s=-1;s<=1;s+=2){
                stroke(b,p(z,w*s,0),p(z,w*s,d),color,gain);
                stroke(b,p(z,-w,s==1?d:0),p(z,w,s==1?d:0),color,gain);
            }
            if(progress>0){
                double k=progress*d;
                stroke(b,p(z,-w,k),p(z,w,k),color,gain);
                for(double q=1;q<d;q+=2){
                    b.ray(p(z,-w*.59,q-.4),p(z,0,q),.072,color,gain*.65);
                    b.ray(p(z,w*.59,q-.4),p(z,0,q),.072,color,gain*.65);
                }
            }
            return;
        }
        double a=toRadians(z.degrees()*.5);
        int n=max(12,(int)ceil(a*23));
        for(int i=0;i<n;i++){
            double lo=(i*2./n-1)*a,hi=lo+2*a/n,m=(lo+hi)*.5;
            for(int q=0;q<3;q++){
                double rad=q==0?r:q==1?l:l+(r-l)*progress;
                if(rad<=.02 || q==2 && progress<=0 || !z.local(sin(m)*rad,cos(m)*rad))continue;
                Vec3d x=p(z,sin(lo)*rad,cos(lo)*rad),y=p(z,sin(hi)*rad,cos(hi)*rad);
                if(q==2)b.ray(x,y,.077,color,gain*.52);
                else stroke(b,x,y,color,gain);
            }
        }
        for(int j=-1;j<=1;j+=2){
            if(z.degrees()<360)stroke(b,p(z,sin(a*j)*l,cos(a*j)*l),p(z,sin(a*j)*r,cos(a*j)*r),color,gain);
            if(z.gaps()==1){
                for(int side=-1;side<=1;side+=2)stroke(b,p(z,0,0),p(z,.8660254*j*r,.5*side*r),color,gain);
            }else if(z.gaps()==2){
                double x=sqrt(max(0,r*r-1.25*1.25));
                stroke(b,p(z,-x,1.25*j),p(z,x,1.25*j),color,gain);
            }else if(z.gaps()==3){
                for(double x:new double[]{1.8,4.8})stroke(b,p(z,j*x,0),p(z,j*x,-sqrt(max(0,r*r-x*x))),color,gain);
                stroke(b,p(z,1.8*j,0),p(z,4.8*j,0),color,gain);
            }
        }
    }
    static void draw(LightBatch b,State s,float delta){
        if(!s.striking() || s.hits()==0)return;
        float t=s.t(delta);
        int k=s.kind(),color=GuardRules.COLOR[k];
        int index=current(s,t);
        double left=s.wind+index*s.interval()-t;
        if(left< -2)return;
        double progress=1-min(1,max(0,left)/max(1,index==0?s.wind:s.interval()));
        double gain=.67+.24*progress+.07*sin(t*.71);
        var z=zone(s,index);
        outline(b,z,color,gain,progress);
        if(index+1<s.hits() && b.left()>1200){
            var next=zone(s,index+1);
            if(!containsPath(z,next))outline(b,next,color,.27,0);
        }
        Vec3d center=s.pos(delta).add(0,.78*s.height(),0).add(s.axis.multiply(.39));
        Vec3d f=center.subtract(b.camera).multiply(1,0,1).normalize();
        Vec3d across=new Vec3d(-f.z,0,f.x);
        center=center.subtract(f.multiply(.34*s.height()+.22));
        double r=.21+.15*ease(6,1,left);
        if(k!=GuardRules.NORMAL){
            int sides=k==GuardRules.RED?3:k==GuardRules.BLUE?4:6;
            for(int q=0;q<sides;q++){
                double a=TAU*q/sides,d=a+TAU/sides;
                var pa=center.add(across.multiply(sin(a)*r)).add(0,cos(a)*r,0);
                var pb=center.add(across.multiply(sin(d)*r)).add(0,cos(d)*r,0);
                stroke(b,pa,pb,color,gain);
            }
        }
        b.dot(center,.57,color,.58);
        if(left<5 && left>=0){
            b.dot(center,r*1.41,0xFFFFFF,.85);
            b.ray(center.add(across.multiply(-.73)),center.add(across.multiply(.73)),.045,color,.9);
        }
    }
    private BossTelegraph(){}
}
