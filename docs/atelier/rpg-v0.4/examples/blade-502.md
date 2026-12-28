# 流光破锋 · 供对照的 Java 计算代码

[制作顺序与验收](../guides/edge.md) · [分支定位](../01-baseline.md) · [样片与分镜](../screens/README.md)

以下两个代码块是这次试验使用的连续截面函数与弧刃网格算法。保留实际的时间、几何和颜色参数，便于迁移。此文件位于文档目录，不参与编译。它们单独不能替换模组。确认分支里已有渲染器、输入和事件职责后再移植，不依赖拉取非公开的试验树。

## 共同的距离和穿透倍率

本例只描述当前技能。`stepAt` 对非法距离返回 −1，调用方应先排除无效值。公式按浮点计算，扣血阶段再叠加现有的角色和目标修正。

```java
package com.douluo.ui;

/** The server samples the leading edge each tick. The display uses the same curve between ticks. */
public final class SwordFlight {
    private SwordFlight(){}
    public static final int CODE=502;
    public static final int LAST_STEP=3;
    public static final int MAX_TARGETS=5;
    public static double front(double sinceStrike){
        double x=Math.min(4.,Math.max(0.,sinceStrike+1.));
        return Math.min(20.,x*(4.875+.125*x));
    }
    public static double multiplier(int order){
        return switch(order){
            case 0->1.;
            case 1->.75;
            case 2->.5;
            case 3->.375;
            case 4->.25;
            default->0.;
        };
    }
    public static int stepAt(double distance){
        if(!Double.isFinite(distance) || distance<0 || distance>20.+1e-7)return -1;
        for(int i=0;i<=LAST_STEP;i++)if(distance<=front(i)+1e-7)return i;
        return -1;
    }
}
```

## 客户端网格

- `Vec3d` 表示三维向量，`Matrix4f` 是 JOML 变换。`FacetBatch` 仅需要可写的整型 `alpha` 和 `tri(变换, RGB, 三个三维顶点)` 方法。按顶点顺序送入带透明度的三角形批次。启用深度测试，半透明层不写深度，结束后恢复状态。
- `ImpactFootprintShape.Sight` 在本例中只需要 `limit(起点,终点)`，返回沿线到首个实心面之前的可用比例，未受阻为 1。每帧重绘都不查世界。若主分支缺少这个类型，把参数替换为同职责接口。
- 每次出手独立持有一个实例。`bake` 的 `width` 是半宽 1.8。`narrow` 接收该次累计有效目标数和当前最早的停止距离，未知时用正无穷。`respond` 接已确认的接触点和相对于第八刻的时间。`draw` 的 `t` 也用该时间轴。局部命中在 `impact` 独立绘制，不能靠循环调用 `respond` 伪造多个命中。
- 当前取景试验用高档导出。硬甲、弱点和盾的识别属于逻辑端集成。处理这些情况时为 `narrow` 提供实际停止原因与距离，先选择对应材质的碰撞表现。不要依据材质代码推测额外伤害。

```java
package com.douluo.ui.client;

import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import static java.lang.Math.*;

/** Skill 502. Geometry only. Collision probes run on the two existing footprint bakes. */
final class BladeWind {
    // The two outside lanes are faint air, the inner lanes are the actual skill width.
    private static final int HALF=8, SECTIONS=2*HALF+2;
    private final double[] reach=new double[SECTIONS+1], floor=new double[22];
    private final Matrix4f m=new Matrix4f();
    private double len,radius,fx,fy,fz,xx,xz,yx,yy,yz,cx,cy,cz;
    private int ground;
    private int passed;
    private double stopAt=Double.POSITIVE_INFINITY;
    void narrow(int confirmed,double cap){passed=min(5,confirmed);stopAt=min(stopAt,cap);}
    void bake(Vec3d eye,Vec3d cap,double width,ImpactFootprintShape.Sight trace,int tier){
        Vec3d ray=cap.subtract(eye);
        ground=0;len=ray.length();radius=width;
        if(!Double.isFinite(len+radius) || len<.5 || radius<=0){len=0;return;}
        Vec3d f=ray.multiply(1/len);
        double horizontal=f.horizontalLength();
        Vec3d side=horizontal<.0001?new Vec3d(1,0,0):new Vec3d(f.z/horizontal,0,-f.x/horizontal);
        Vec3d up=f.crossProduct(side).normalize();
        cx=eye.x;cy=eye.y;cz=eye.z;
        fx=f.x;fy=f.y;fz=f.z;xx=side.x;xz=side.z;
        yx=up.x;yy=up.y;yz=up.z;
        // Check the sight line from the true cast point as well as each offset lane.
        for(int i=0;i<=SECTIONS;i++){
            double x=lateral(i);
            Vec3d p=eye.add(side.multiply(x)).add(up.multiply(height(x)));
            Vec3d q=p.add(ray);
            reach[i]=trace.limit(eye,p)<.998?0:len*min(trace.limit(p,q),trace.limit(eye,q));
        }
        if(horizontal<.9)return;
        double l=min(len,reach[HALF+1]);
        if(l<1.05)return;
        ground=min(21,min(8+5*tier,1+(int)ceil(l/1.27)));
        for(int i=0;i<ground;i++){
            double z=.57+(l-.61)*i/(ground-1);
            Vec3d p=eye.add(f.multiply(z));
            double down=trace.limit(p,p.add(0,-2.76,0));
            floor[i]=down>=1 || down<.055?Double.NaN:p.y-2.76*down+.012;
        }
    }
    private double lateral(int i){
        int j=i-(HALF+1);
        return abs(j)<=HALF?radius*j/HALF:copySign(radius*1.27,j);
    }
    private double height(double x){
        // The server uses a round beam. Pull the fold to the centre at both extremities.
        return (-.372+1.004*(x/radius)+.28*x*x/(radius*radius))*sqrt(max(0,1-(x*x)/(radius*radius)));
    }
    private static double smooth(double t){t=max(0,min(1,t));return t*t*(3-2*t);}
    private void strip(FacetBatch batch,int rgb,int a,double x0,double y0,double z0,double x1,double y1,double z1,
                       double bx,double by,double bz,double dx,double dy,double dz){
        if(a<=1)return;
        batch.alpha=min(224,a);
        batch.tri(m,rgb,x0,y0,z0,x1,y1,z1,bx,by,bz);
        batch.tri(m,rgb,x1,y1,z1,dx,dy,dz,bx,by,bz);
    }
    // A cue is client-local and dies with this attack. Only accepted contacts set the pivot.
    private double struckAt=-100., pivot, rise, cutAt;
    void respond(Vec3d contact,double post){
        if(contact==null || !Double.isFinite(post) || radius<=.001)return;
        double ax=contact.x-cx,ay=contact.y-cy,az=contact.z-cz;
        double forward=ax*fx+ay*fy+az*fz;
        if(!Double.isFinite(forward) || forward<-.1 || forward>len+.1 || post<struckAt)return;
        if(post==struckAt && forward<cutAt)return; // lead the wake with the foremost contact
        pivot=max(-radius,min(radius,ax*xx+az*xz));
        rise=max(-.87,min(.87,ax*yx+ay*yy+az*yz));
        cutAt=max(0.,min(len,forward));
        struckAt=post;
    }

    // A moving bevel glint, two tapering slivers aligned to its tangent, and one cross-stroke.
    // Keep the whole highlight behind the leading plane so it cannot leak past a wall.
    private void light(FacetBatch b,double t,double front,double bow,double width,double twist,
                       double begin,double power,double contact,int lod,boolean first) {
        if(lod==0 || power<.02 || width<.46 || front-begin<1.02)return;
        double progress=smooth((t+.81)/1.84);
        double hit=smooth((contact+.17)/.36)*(1.-smooth((contact-.34)/1.11));
        double pull=max(hit,1.-smooth((contact-.08)/.84));
        double u=(-.82+1.58*progress)*(1.-pull)+
                pull*(.48*pivot/radius-.61+.98*smooth((contact+.13)/1.03));
        u=max(-.73,min(.71,u));
        double gain=power*(.14+.82*sin(progress*PI)+.81*hit)*(first?.64:1.);
        if(gain<.1)return;
        double x=radius*u*width;
        double y=sqrt(1-u*u)*width*(-.372+1.024*u*twist+.28*u*u);
        int lane=1+(int)((1.+u)*HALF);
        double tip=min(front-bow*u*u*(1.-.26*u),min(reach[HALF+1],min(reach[lane],reach[lane+1])));
        if(tip<begin+.65)return;
        // Four pointed halves share a small specular core, never a whole-screen flash.
        double room=max(.02,radius-hypot(x,y)-.024);
        double a1=.59+.25*sin(3.6*t+.36);
        for(int axis=0;axis<2;axis++){
            double co=cos(a1+axis*1.54),si=sin(a1+axis*1.54);
            for(int sign=-1;sign<=1;sign+=2){
                double span=min(room*.85,(axis==0?.78:.35)*min(1.,gain)*(.92+.12*sign));
                double lastZ=max(begin,tip-(axis==0?.48:.21)*span);
                for(int band=lod==2?0:1;band<3;band++){
                    double w=min(.28*room,(band==0?.129:band==1?.055:.019)*(axis==0?1.:.72));
                    b.alpha=(int)min(235,(band==0?41:band==1?112:227)*gain);
                    b.tri(m,band==0?0x638aff:band==1?0xffd88d:0xfffef6,
                        x+si*w,y-co*w,tip-.012,x-si*w,y+co*w,tip-.012,
                        x+co*sign*span,y+si*sign*span,lastZ);
                }
            }
        }
    }

    void draw(FacetBatch batch,Vec3d eye,double t,boolean first,boolean own,int lod,boolean glow){
        if(!(len>.49) || t< -1.99 || t>=5.78)return;
        double open=smooth((t+2.0)*.66),fade=1-smooth((t-.03)/5.63);
        double amp=(own?1:.57)*(glow?1:.77)*fade;
        if(amp<.019 || open<.001)return;
        m.set((float)xx,0,(float)xz,0,(float)yx,(float)yy,(float)yz,0,
            (float)fx,(float)fy,(float)fz,0,(float)(cx-eye.x),(float)(cy-eye.y),(float)(cz-eye.z),1);
// A high-contrast calligraphic edge and seven tapered pressure cuts. No device in flight.
        double front=min(stopAt,min(len,com.douluo.ui.SwordFlight.front(t)));
        double begin=first?.59:.22;
        if(front<=begin+.08)return;
        double width=.065+.935*smooth((t+.928)/.875);
        double thin=max(.44,1.-.098*passed), fired=1.-smooth((t+.02)/1.08);
        double at=com.douluo.ui.SwordFlight.stepAt(min(20.,min(stopAt,len)));
        double vanish=1.-smooth((t-at)/(passed==5?.97:1.54));
        double power=(own?1.:.64)*(glow?1.:.82)*vanish*open;
        double bow=min(1.975,.65*(front-begin))*width;
        double size=min(1.,max(0.,(front-begin)*.341))*thin;
        double elapsed=t-struckAt;
        double press=elapsed>=0?1.-smooth(elapsed/.69):0.;
        double flare=elapsed>=0?smooth((elapsed-.064)/.635)*(1.-smooth((elapsed-.70)/1.08)):0.;
        double charge=glow?1.:.67;
        double ignite=(1.-smooth((t+.21)/.94))*smooth((t+.81)/.48);
        double ring=min(1.,ignite+.92*flare);
        // Keep the logical front and width intact. Only the pressure ridges breathe.
        bow*=1.-.14*press+.073*flare;
        size*=1.-.124*press+.081*flare;
        double twist=.98+.084*sin(1.28*t+.38);
        int subdivisions=lod==0?1:lod==1?2:3;
        int N=HALF*2*subdivisions;
        // Back to front. Thin edge accents slide in local coordinates, never in camera space.
        for(int layer=lod>0?0:1;layer<5 && power>.006;layer++)
        for(int i=0;i<N;i++){
            int lane=1+i/subdivisions;
            double permitted=min(reach[HALF+1],min(reach[lane],reach[lane+1]));
            double u=2.*i/N-1.,v=2.*(i+1)/N-1.;
            double fu=max(0.,1-u*u),fv=max(0.,1-v*v);
            double au=sqrt(fu),av=sqrt(fv);
            double x=radius*width*u,X=radius*width*v;
            double y=width*au*(-.372+1.024*u*twist+.28*u*u);
            double Y=width*av*(-.372+1.024*v*twist+.28*v*v);
            double z=min(permitted,front-bow*u*u*(1.-.26*u));
            double Z=min(permitted,front-bow*v*v*(1.-.26*v));
            if(min(z,Z)<begin+.015)continue;
            double d=min(z-begin,size*au*(.677+.166*u)),D=min(Z-begin,size*av*(.677+.166*v));
            double h=.184*thin*au*width,H=.184*thin*av*width;
            double spec=.36+.64*pow(max(0.,cos(8.51*u-2.63*t+.28)),6.);
            double a=power*(first && abs(u+v)<.52?.66:1.);
            double sweep=-.84+1.70*smooth((t+.81)/1.84);
            if(elapsed>=0 && elapsed<1.34)sweep=.46*pivot/radius-.73+1.57*smooth((elapsed+.184)/1.58);
            double edge=exp(-22.*(u-sweep)*(u-sweep))*(.16+.82*ring+.64*press)*charge;
            double brush=.82+.19*sin(8.6*u-1.07*t)+.115*sin(22.6*u+3.2*t);
            double Brush=.82+.19*sin(8.6*v-1.07*t)+.115*sin(22.6*v+3.2*t);
            double b=max(begin,z-d*brush),B=max(begin,Z-D*Brush);
            if(layer==0){
                strip(batch,0x718cff,(int)(48*a),x,y+.91*h,z,X,Y+.91*H,Z,x,y-.90*h,z-.46*d,X,Y-.90*H,Z-.46*D);
                strip(batch,0x8fc5ff,(int)(56*a),x,y+.52*h,z,X,Y+.52*H,Z,x,y-.48*h,z-.36*d,X,Y-.48*H,Z-.36*D);
                // Use a narrow cobalt shoulder and a white inner core. Leave air around both.
                double g1=(.87+ring*.52)*h,g2=(.87+ring*.52)*H;
                strip(batch,0x5987ff,(int)(a*(23+64*edge)),x,y+g1,z,X,Y+g2,Z,x,y-g1,z-.28*d,X,Y-g2,Z-.28*D);
                strip(batch,0xbbe1ff,(int)(a*(30+72*edge)),x,y+g1*.48,z,X,Y+g2*.48,Z,x,y-g1*.48,z-.23*d,X,Y-g2*.48,Z-.23*D);
                // A thin indigo after-image, broken up into long gaps.
                double l0=max(begin,z-d*(2.18+.43*sin(u*10.4+1.72*t)));
                double l1=max(begin,Z-D*(2.18+.43*sin(v*10.4+1.72*t)));
                strip(batch,0x539eea,(int)(a*(17+9*spec)),x,y+h*1.51,z,X,Y+H*1.51,Z,x*.97,y-h*1.14,l0,X*.97,Y-H*1.14,l1);
                strip(batch,0x3949c2,(int)(a*(33+38*spec)),x,y+h*.62,z,X,Y+H*.62,Z,x*.98,y-h*.50,b,X*.98,Y-H*.50,B);
                // A second slice separates at launch before being reeled back through the spine.
                double gap=.74+.83*fired+.38*sin(4.47*u+t);
                double Gap=.74+.83*fired+.38*sin(4.47*v+t);
                double rz=max(begin,z-d*(1.04+gap*.70)),RZ=max(begin,Z-D*(1.04+Gap*.70));
                double weight=pow(max(0.,sin(6.3*u-1.41*t+.78)),.53);
                strip(batch,0xd8edff,(int)(a*(27+124*weight)),x*.98,y+.87*h*gap,rz,X*.98,Y+.87*H*Gap,RZ,
                      x*.98,y+.78*h*gap,max(begin,rz-.036*d),X*.98,Y+.78*H*Gap,max(begin,RZ-.036*D));
            }
            if(layer==1){
                // Almost black notch just behind the bright edge.
                strip(batch,0x080c1e,(int)(231*a),x,y-.39*h,z-.055*d,X,Y-.39*H,Z-.055*D,
                      x,y+.42*h,b,X,Y+.42*H,B);
                strip(batch,0x0b1434,(int)(191*a),x,y-.39*h,z-.055*d,X,Y-.39*H,Z-.055*D,
                      x,y-.72*h,b,X,Y-.72*H,B);
            }
            if(layer==2){
                strip(batch,0x314c97,(int)((103+90*spec)*a),x,y-.364*h,z-.147*d,X,Y-.364*H,Z-.147*D,
                      x,y+.29*h,b,X,Y+.29*H,B);
                strip(batch,0x497aff,(int)((92+75*spec)*a),x,y+.26*h,z-.127*d,X,Y+.26*H,Z-.127*D,
                      x,y+.095*h,z-.45*d,X,Y+.095*H,Z-.45*D);
                // Calligraphic split along the back. Its edge changes length, not the damage width.
                if(lod>0){
                    strip(batch,0x9cbaff,(int)(a*178*spec),x,y+.43*h,b,X,Y+.43*H,B,
                          x,y+.35*h,b+.07*(z-b),X,Y+.35*H,B+.07*(Z-B));
                    double q0=.56+.058*sin(8.4*u+2.1*t),q1=.56+.058*sin(8.4*v+2.1*t);
                    strip(batch,0xb4caff,(int)(a*(54+93*spec)),x,y+.032*h,z-q0*d,X,Y+.032*H,Z-q1*D,
                          x,y-.012*h,z-(q0-.028)*d,X,Y-.012*H,Z-(q1-.028)*D);
                }
            }
            if(layer==3){
                // Steel lip. A visibly dark underside makes the arc readable even in snow.
                strip(batch,0x689eff,(int)(211*a),x,y,z,X,Y,Z,
                      x,y-.39*h,z-.27*d,X,Y-.39*H,Z-.27*D);
                strip(batch,0xa9caff,(int)(213*a),x,y+.18*h,z,X,Y+.18*H,Z,
                      x,y-.06*h,z-.203*d,X,Y-.06*H,Z-.203*D);
                strip(batch,0xfaffff,(int)(258*a),x,y+.182*h,z,X,Y+.182*H,Z,
                      x,y-.091*h,z-.114*d,X,Y-.091*H,Z-.114*D);
            }
            if(layer==4 && lod>0){
                // Two off-axis narrow highlights lift the steel, no transparent full disc.
                double f0=.306+.147*sin(7.08*u+1.87*t),f1=.306+.147*sin(7.08*v+1.87*t);
                strip(batch,0xd9eeff,(int)(a*(71+124*spec)),x,y+.14*h,z-f0*d,X,Y+.14*H,Z-f1*D,
                       x,y+.074*h,z-(f0-.038)*d,X,Y+.074*H,Z-(f1-.038)*D);

                strip(batch,0xffdb89,(int)(a*(23+194*edge)),x,y+.035*h,z-.34*d,X,Y+.035*H,Z-.34*D,
                    x,y-.052*h,z-.425*d,X,Y-.052*H,Z-.425*D);
                // Specular hot spot runs *along* the blade. Sparse amber echoes the guard.
                double hot=pow(max(0.,cos(5.16*u-2.17*t-.53)),13.);
                strip(batch,0xffe9ad,(int)(a*hot*219),x,y+.27*h,z,X,Y+.27*H,Z,
                    x,y-.18*h,z-.095*d,X,Y-.18*H,Z-.095*D);
                strip(batch,0xffffff,(int)(a*(132+108*spec)),x,y+.11*h,z,X,Y+.11*H,Z,
                     x,y+.01*h,z-.037*d,X,Y+.01*H,Z-.037*D);
            }
        }
        if(lod>0 && power>.01){
            // Thin sweep-scratches. A second line offsets just a few sections to leave gaps.
            for(int r=0;r<(lod==2?9:5);r++){
                double seed=4.173*r;
                double theta=-.97+.96*(r%2)+.078*sin(1.14*t+seed);
                double span=.62+.376*cos(seed+.92*t);
                double zlag=(.46+.175*r+.20*sin(1.91*t+seed))*size;
                double x=0,y=0,z=0,w=0;
                for(int p=0;p<=12;p++){
                    double f=p/12.,a=theta+span*f;
                    a=max(-.987,min(.987,a));
                    double s=sqrt(1.-a*a);
                    double X=radius*a*width*(.912+.06*sin(2.38*f+seed));
                    double Y=width*s*(-.372+1.024*a*twist+.28*a*a+.23*sin(4.9*f+seed)+.10*cos(t+seed));
                    int lane=max(1,min(SECTIONS-2,1+(int)((1.+a)*HALF)));
                    double lim=min(reach[HALF+1],min(reach[lane],reach[lane+1]));
                    double Z=min(lim,front-bow*a*a*(1.-.26*a)-zlag*(1.+.72*f));
                    double W=(.018+.011*cos(seed))*sin(PI*f)*size;
                    if(p>0 && min(z,Z)>begin+.02){
                        int color=r==3||r==4?0xffdb9b:r%2==0?0x87b3ff:0xe1f8ff;
                        double light=power*(first?.60:1.)*(1.-r*.061);
                        strip(batch,color,(int)(197*light),x,y,z,X,Y,Z,x,y-w,z-w,X,Y-W,Z-W);
                    }
                    x=X;y=Y;z=Z;w=W;
                }
            }
        }
        if(power>.01){
            // Seven gashed strokes, trailing backwards under tension. Each has a different
            // taper, twist and length. Endpoints follow the same cap and stay inside the beam.
            int steps=lod==2?11:lod==1?8:5;
            for(int j=-3;j<=3;j++){
                if(lod==0 && abs(j)%2==0)continue;
                double u=j*.298+.026*sin(j*5.3);
                double a=sqrt(1-u*u),angle=j*3.57;
                double start=front-bow*u*u*(1.-.26*u);
                int ii=max(1,min(SECTIONS-2,1+(int)((1+u)*HALF)));
                start=min(start,min(reach[HALF+1],min(reach[ii],reach[ii+1])));
                double rd=min(start-begin,size*a*(.677+.166*u));
                start-=.61*rd;
                if(start<begin+.14)continue;
                double length=min(start-begin,(1.56+.29*abs(j)+.55*cos(angle)+.35*sin(2.46*t+angle))*size*(1.02+.19*fired));
                double p0=u*radius*width,h0=width*a*(-.372+1.024*u*twist+.28*u*u);
                double side=j==0?.0:signum(j);
                double phi=1.56*t+.79*j;
                double lift=.29*sin(angle+1.11)+.105*sin(phi);
                double g=power*(first && j==0?.28:.98);
                double px=p0,py=h0,pz=start,th=.003;
                for(int z=1;z<=steps;z++){
                    double v=(double)z/steps,arc=sin(PI*v);
                    double x=p0*(1.-.426*v*v)-side*.107*arc+.275*arc-.395*v;
                    double y=h0+v*lift+.17*arc*sin(3.18*v+phi);
                    double taper=smooth((v-.012)/.85);
                    double squeeze=press*.91*taper;
                    double dx=((j&1)==0?.24:-.14)*arc*flare;
                    double dy=.326*arc*flare*sin(j*1.81+.56);
                    x+=dx+squeeze*(pivot-x);
                    y+=dy+squeeze*(rise-y);
                    double dist=hypot(x,y);
                    double limit=radius-.176*size;
                    if(dist>limit){x*=limit/dist;y*=limit/dist;}
                    double tip=start-length*v;
                    double toward=max(begin,min(start-.007,cutAt));
                    tip+=(toward-tip)*squeeze;
                    tip=max(begin,tip-(.39+.25*abs(j))*(ignite+flare)*v);
                    double w=(.065+.031*flare+.012*ignite)*(.75+.28*cos(angle))*pow(max(0.,arc),.59)*(1.-v*.84)*size;
                    double str=g*(1.-.67*v)*(.92+.45*flare+.21*ignite);
                    strip(batch,0x182579,(int)(145*str),px+th*.73,py+1.2*th,pz,x+w*.73,y+1.2*w,tip,
                          px-th*.81,py-1.61*th,pz,x-w*.81,y-1.61*w,tip);
                    strip(batch,0x6395f2,(int)(174*str),px+th*.64,py+1.1*th,pz,x+w*.64,y+1.1*w,tip,
                          px,py,pz,x,y,tip);
                    strip(batch,abs(j)==2?0xffdb87:0xeafaff,(int)(221*str),px+th*.64,py+1.1*th,pz,x+w*.64,y+1.1*w,tip,
                          px+.17*th,py+.25*th,pz,x+.17*w,y+.25*w,tip);
                    if(lod==2)strip(batch,0x97c6ff,(int)(188*str),px-th*.81,py-1.61*th,pz,x-w*.81,y-1.61*w,tip,
                          px-th*.65,py-1.41*th,pz,x-w*.65,y-1.41*w,tip);
                    px=x;py=y;pz=tip;th=w;
                }
            }
        }
        if(elapsed>=0 || struckAt< -1.5)light(batch,t,front,bow,width,twist,begin,power*charge,elapsed,lod,first);
        for(int sign=-1;sign<=1 && power>.01;sign+=2){
            double bound=min(reach[HALF+1],reach[HALF+1+sign*HALF]);
            double tip=min(front-bow*(1.-.13*sign),bound);
            if(tip<begin+.18)continue;
            int steps=lod==0?6:12;
            for(int j=0;j<steps;j++){
                double u=(double)j/steps,v=(j+1.)/steps;
                double l=min(tip-begin,3.21+.43*sign);
                double z0=tip-u*l,z1=tip-v*l;
                for(int line=0;line<=(lod==2?2:0);line++){
                    double x0=sign*radius*width*(1.-(.49+.127*line)*u*u);
                    double x1=sign*radius*width*(1.-(.49+.127*line)*v*v);
                    double y0=(.19*sign-.21+.098*line)*sin(PI*u)-.154*u;
                    double y1=(.19*sign-.21+.098*line)*sin(PI*v)-.154*v;
                    double edge0=(.064+.043*line)*sin(PI*u),edge1=(.064+.043*line)*sin(PI*v);
                    double light=power*(1.-u)*(line==0?1.:.63);
                    strip(batch,0x365dcd,(int)(98*light),x0,y0,z0,x1,y1,z1,
                          x0*.97,y0-edge0,z0,x1*.97,y1-edge1,z1);
                    strip(batch,0xb6d0ff,(int)(153*light),x0,y0,z0,x1,y1,z1,
                          x0*.993,y0+edge0*.29,z0,x1*.993,y1+edge1*.29,z1);
                }
                if(lod>0){
                    double r=radius*width*sign;
                    double p0=sin(PI*u)*.247,p1=sin(PI*v)*.247;
                    double a0=sin(PI*u)*sign*.23,a1=sin(PI*v)*sign*.23;
                    strip(batch,0x8adfff,(int)(30*power*(1.-u)),r*(1+p0),a0,z0,r*(1+p1),a1,z1,
                        r*(1+.36*p0),a0-.116*p0,z0,r*(1+.36*p1),a1-.116*p1,z1);
                }
            }
        }

        // A short, interrupted mark on actual solid support. Never place blocks or spawn entities.
        if(t<-.43 || ground<2)return;
        double maxZ=min(len,reach[HALF+1]);
        for(int i=1;i<ground;i++){
            double a=.57+(maxZ-.61)*(i-1)/(ground-1),b=.57+(maxZ-.61)*i/(ground-1);
            if(!Double.isFinite(floor[i-1]+floor[i]) || abs(floor[i]-floor[i-1])>.29 || b>front+.01)continue;
            double y0=(floor[i-1]-cy-fy*a)/yy,y1=(floor[i]-cy-fy*b)/yy;
            double x0=.087*sin(i*5.77),x1=.087*sin((i+1)*5.77);
            int dark=(int)(amp*178);
            strip(batch,0x071935,dark,x0-.07,y0,a,x1-.05,y1,b,x0+.117,y0,a,x1+.09,y1,b);
            strip(batch,0x84deff,(int)(dark*.9*fade),x0,y0+.007,a,x1,y1+.007,b,
                    x0+.044,y0+.007,a,x1+.023,y1+.007,b);
        }
    }
    // Invoked only after an actual server contact. Pose is in the local surface plane.
    static void impact(FacetBatch batch,Matrix4f contact,double age,double alpha,int lod){
        if(age<0 || age>4.2)return;
        // A sharp diagonal cut, then an offset counter stroke and short shards in the slice plane.
        double k=alpha*(1.-smooth((age-1.04)/2.62));
        if(k<.01)return;
        for(int arc=0;arc<(lod==0?1:3);arc++){
            double t=age-.215*arc;
            if(t<-.01 || t>3.5)continue;
            double q=smooth((t+.16)/.88),r=1.-smooth((t-.69)/2.43);
            double size=(.79+1.03*q)*(.29+.71*r)*(1-.16*arc);
            double angle=arc==0?.48:arc==1?.57:-.94;
            double off=arc==0?0:arc==1?.127:-.081,co=cos(angle),si=sin(angle);
            double intensity=k*(arc==0?1.:arc==1?.66:.73);
            double x=0,y=0,z=0,l=0;
            int n=lod==2?20:10;
            for(int i=0;i<=n;i++){
                double u=2.*i/n-1.;
                double a=size*u,b=off-.234*(1.-u*u)*q+.086*u*u*u;
                double X=co*a-si*b,Y=si*a+co*b;
                double Z=.22-.56*u*u+.43*q;
                double w=(.099-.024*arc)*(1.-u*u)*r;
                if(i>0){
                    batch.alpha=(int)(185*intensity);
                    batch.tri(contact,0x06091f,x,y-l*1.76,z,X,Y-w*1.76,Z,x,y+l*1.64,z);
                    batch.tri(contact,0x172853,x,y+l*1.64,z,X,Y-w*1.76,Z,X,Y+w*1.64,Z);
                    batch.alpha=(int)(224*intensity);
                    batch.tri(contact,0x517aff,x,y-l,z,X,Y-w,Z,x,y+l,z);
                    batch.tri(contact,0x91bbff,x,y+l,z,X,Y-w,Z,X,Y+w,Z);
                    int color=arc==2?0xffe7b0:0xffffff;
                    batch.alpha=(int)(min(250,284*intensity));
                    batch.tri(contact,color,x,y-l*.30,z+.011,X,Y-w*.30,Z+.011,x,y+l*.49,z+.011);
                    batch.tri(contact,color,x,y+l*.49,z+.011,X,Y-w*.30,Z+.011,X,Y+w*.49,Z+.011);
                }
                x=X;y=Y;z=Z;l=w;
            }
        }
        // The cleave opens in two different planes. The ribbons grow *from* contact,
        // then the roots catch up to the tips. There is no independent travelling second blade.
        if(lod>0 && age<3.11){
            for(int layer=0;layer<(lod==2?5:3);layer++){
                double dt=age-.115*layer;
                if(dt<-.001)continue;
                double in=smooth((dt+.068)/.991);
                double root=smooth((dt-.58)/1.24);
                double decay=1.-smooth((dt-.74)/1.59);
                double gain=alpha*decay;
                if(gain<.009)continue;
                double side=(layer&1)==0?1.:-1.;
                double ex=layer==0?.51:layer==1?.42:layer==2?-.57:layer==3?.87:-.72;
                double co=cos(ex),si=sin(ex);
                double ax=0,ay=0,az=0,w0=0;
                for(int p=0;p<=12;p++){
                    double v=p/12., s=root*.86+(1.-root*.86)*v;
                    double sweep=(1.89-.147*layer)*(.29+.71*in)*s;
                    double kx=side*(sweep-.083),ky=(.25+.05*layer)*sin(PI*s)-.09;
                    double bx=co*kx-si*ky,by=si*kx+co*ky;
                    double bz=.21+.39*dt-(.61+.035*layer)*sweep*sweep;
                    double w=(.136-.019*layer)*sin(PI*v)*(.66+.34*in)*decay;
                    if(p>0){
                        for(int h=0;h<3;h++){
                            double thickness=h==0?1.72:h==1?.86:.215;
                            double a=w0*thickness,b=w*thickness;
                            int color=h==0?0x3f66f5:h==1?(layer==2?0xffc976:0x90bfff):0xfffef7;
                            batch.alpha=(int)min(245,gain*(h==0?56:h==1?166:259));
                            batch.tri(contact,color,ax,ay+a,az+a,bx,by+b,bz+b,ax,ay-a,az-a);
                            batch.tri(contact,color,ax,ay-a,az-a,bx,by+b,bz+b,bx,by-b,bz-b);
                        }
                    }
                    ax=bx;ay=by;az=bz;w0=w;
                }
            }
        }

        if(age>2.9)return;
        // Project a sheaf of chipped strokes along the cut instead of an evenly spaced flower.
        int rays=lod>0?13:5;
        double progress=smooth((age+.14)/1.64),gain=k*(1.-smooth((age-.52)/2.31));
        for(int i=0;i<rays;i++){
            double angle=.49+.45*sin(i*5.71)+PI*(i&1);
            if(i%5==3)angle-=1.16;
            double c=cos(angle),s=sin(angle),height=.91+.48*sin(i*2.12);
            double inner=.042+.63*progress*height;
            double outer=inner+(.68+.47*progress)*height;
            double x=c*inner,y=s*inner-.11,z=.41*sin(1.47*i)+.54;
            double tipX=outer*c,tipY=outer*s-.084;
            double w=(.021+.031*height)*(1-.66*progress);
            batch.alpha=(int)(179*gain);
            batch.tri(contact,0x121935,x-s*w*2,y+c*w*2,z,x+s*w*2.5,y-c*w*2.5,z,tipX,tipY,.13);
            batch.alpha=(int)(235*gain);
            batch.tri(contact,i%4==0?0xffd283:0x7ba3ff,x-s*w,y+c*w,z,x+s*w,y-c*w,z,tipX,tipY,.13);
            batch.alpha=(int)(240*gain);
            batch.tri(contact,0xffffff,x-s*w*.41,y+c*w*.41,z,x+s*w*.31,y-c*w*.31,z,tipX,tipY,.14);
        }
    }
}
```
