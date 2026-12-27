package com.douluo.ui.client;

import com.douluo.ui.SpiritStyle;
import com.douluo.ui.CombatBook;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.List;

import static com.douluo.ui.client.PlayerBones.*;
import static java.lang.Math.*;

/** Short, depth-tested traces of the rendered contact surfaces. SpiritSurfaces
 * owns the projectile, target impact and area effects, including in first person. */
final class BasicTrails {
    private static final List<Trail> LIVE=new ArrayList<>();
    private static final int HISTORY=24;
    // Lifetimes are in ticks. Keep the speed of a jab legible without painting
    // its entire return trip. Heavy cuts leave a wider, slower-decaying wake.
    enum Brush {
        MASS(3.25,.155,.34), RIM(2.48,.079,.23), CRUSH(2.13,.204,.37),
        EDGE(2.87,.068,.39), SHEAR(3.61,.099,.38), THRUST(1.31,.044,.37),
        BASH(1.61,.129,.35), TALON(2.23,.049,.31), BARB(1.86,.037,.18),
        FEATHER(2.86,.111,.25), ARC(3.21,.089,.30), KICK(2.22,.097,.34),
        THREAD(3.22,.043,.29), SNAP(1.67,.061,.34), SHADE(2.84,.143,.22),
        PETAL(2.63,.091,.30), FACET(2.31,.063,.27), EMBER(2.12,.106,.30),
        CATCH(1.69,.089,.24);
        final double life,width,strength;
        Brush(double life,double width,double strength){
            this.life=life;this.width=width;this.strength=strength;
        }
    }
    // Local points on the spirit meshes. The claws fan out along the palm's
    // own X, the hammer faces are opposite each other along the haft's X.
    enum Tip {
        HAMMER_A(WEAPON,-.518,0,.88), HAMMER_B(WEAPON,.430,0,.88), CROWN(WEAPON,-.022,.0083,1.14),
        SWORD(WEAPON,0,0,1.57), ANGEL(WEAPON,0,0,1.23),
        RIGHT(RHAND,.0024,-.151,.149), LEFT(LHAND,-.0024,-.151,.149),
        DRAGON_R(RHAND,0,-.410,.154), DRAGON_L(LHAND,0,-.410,.154),
        TIGER_R(RHAND,0,-.299,.094), TIGER_L(LHAND,0,-.299,.094),
        CAT_R(RHAND,0,-.480,.237), CAT_L(LHAND,0,-.480,.237),
        BROW(HEAD,0,.389,.316), SHOULDER(RARM,-.12,.081,.170), ELBOW(LELBOW,.163,-.029,.122),
        TOE_R(RFOOT,0,-.080,.21), TOE_L(LFOOT,0,-.080,.21), HEEL(RFOOT,-.119,-.12,-.172),
        TAIL(HIP,-.055,.1445,-.145),
        FIRE_R(CHEST,-1.196,.712,-.312), FIRE_L(CHEST,1.196,.712,-.312),
        HALO_R(CHEST,-1.14,.993,-.281), HALO_L(CHEST,1.14,.993,-.281),
        BLOOM(LHAND,.0444,.120,.330), SPIRE(LHAND,0,.792,0),
        HEART(LHAND,.0454,.178,.267), PLATE(LHAND,-.024,.133,.227);

        final int bone;
        final double x,y,z;
        Tip(int bone,double x,double y,double z){this.bone=bone;this.x=x;this.y=y;this.z=z;}

        // Child transforms follow MartialRig.equip. Keep these local to the
        // few attacks that actually use feathers, a tail or a hovering prop.
        Matrix4f basis(PlayerBones pose,float age,Matrix4f tmp){
            Matrix4f m=pose.bind[bone];
            switch(this){
                case BLOOM,SPIRE,HEART,PLATE -> {
                    tmp.translation(m.m30(),m.m31()+.154f+.024f*(float)sin(age*.16),m.m32()+.123f);
                    if(this==PLATE)return tmp.translate(.073f,.163f,.017f);
                    if(this==SPIRE)tmp.translate(.051f,.143f,.031f);
                    else tmp.translate(.048f,.166f,.031f);
                    return tmp.rotateY(age*.053f);
                }
                case FIRE_R,FIRE_L,HALO_R,HALO_L -> {
                    float side=x<0?-1:1,spread=pose.wingSpread;
                    return tmp.set(m).translate(side*.141f,.618f,-.231f)
                            .rotateZ(side*((float)sin(age*.16)*.09f*(1-spread)+spread*pose.wingBeat*.51f))
                            .rotateY(side*(.30f*(1-spread)+spread*(.16f+.18f*pose.wingBeat)+.12f*side*pose.bank))
                            .rotateX(-spread*.24f);
                }
                case TAIL -> {
                    tmp.set(m);
                    for(int i=0;i<TAIL_X.length;i++){
                        tmp.translate(TAIL_X[i],i==0?.096f:-.191f+i*.042f,i==0?-.16f:-.167f+i*.008f)
                                .rotateY((float)sin(age*.15-(11+i)*.26)*.17f);
                    }
                    return tmp;
                }
                default -> {return m;}
            }
        }
        private static final float[] TAIL_X={0,0,.03404f,.04694f,.03069f,-.00462f,-.03706f};
    }

    static final class Stroke {
        final Tip tip;
        final Brush brush;
        final double x,y;
        final Vec3d[] points=new Vec3d[HISTORY];
        Stroke(Tip tip,Brush brush,int tine){
            this.tip=tip;this.brush=brush;
            x=tip.x+tine*.130;y=tip.y+(tine==0?0:.042);
        }
    }
    private static Stroke line(Tip tip,Brush brush){return new Stroke(tip,brush,0);}
    private static Stroke[] rake(Tip tip){
        return new Stroke[]{line(tip,Brush.TALON),new Stroke(tip,Brush.BARB,-1),new Stroke(tip,Brush.BARB,1)};
    }
    private static Stroke[] pair(Tip a,Brush lead,Tip b,Brush follow){
        return new Stroke[]{line(a,lead),line(b,follow)};
    }
    private static Stroke[] single(Tip tip,Brush brush){return new Stroke[]{line(tip,brush)};}
    // Match the lead limb at the contact key of each basic, including cross-body
    // releases. The free hand never inherits a blade or a hovering focus.
    static Stroke[] score(int w,int step){
        return switch(w*10+step){
            // 昊天锤  拦腰抡 / 横步挑 / 旋身砸 / 叠浪崩
            case 11 -> pair(Tip.HAMMER_A,Brush.MASS,Tip.HAMMER_B,Brush.RIM);
            case 12 -> pair(Tip.HAMMER_B,Brush.MASS,Tip.CROWN,Brush.EDGE);
            case 13 -> pair(Tip.CROWN,Brush.ARC,Tip.HAMMER_A,Brush.MASS);
            case 14 -> pair(Tip.HAMMER_B,Brush.CRUSH,Tip.HAMMER_A,Brush.CRUSH);

            // 蓝电霸王龙  探爪 / 双臂绞 / 龙首撞 / 逆鳞引雷
            case 21 -> rake(Tip.DRAGON_R);
            case 22 -> pair(Tip.DRAGON_L,Brush.TALON,Tip.DRAGON_R,Brush.TALON);
            case 23 -> single(Tip.BROW,Brush.BASH);
            case 24 -> pair(Tip.DRAGON_R,Brush.BASH,Tip.DRAGON_L,Brush.ARC);

            // 邪火凤凰  振翅 / 掷羽 / 双羽剪 / 涅槃回焰
            case 31 -> new Stroke[]{line(Tip.FIRE_R,Brush.FEATHER),line(Tip.FIRE_L,Brush.FEATHER),
                    line(Tip.RIGHT,Brush.EMBER),line(Tip.LEFT,Brush.EMBER)};
            case 32 -> single(Tip.LEFT,Brush.SNAP);
            case 33 -> pair(Tip.RIGHT,Brush.EDGE,Tip.LEFT,Brush.EDGE);
            case 34 -> new Stroke[]{line(Tip.RIGHT,Brush.ARC),line(Tip.LEFT,Brush.ARC),
                    line(Tip.FIRE_R,Brush.FEATHER),line(Tip.FIRE_L,Brush.FEATHER)};

            // 白虎  左拳 / 沉肩 / 虎尾摆 / 白虎镇岳
            case 41 -> single(Tip.TIGER_L,Brush.BASH);
            case 42 -> single(Tip.SHOULDER,Brush.BASH);
            case 43 -> pair(Tip.TAIL,Brush.ARC,Tip.TIGER_R,Brush.TALON);
            case 44 -> pair(Tip.TIGER_R,Brush.CRUSH,Tip.TIGER_L,Brush.CRUSH);

            // 七杀剑  平刺 / 返撩 / 截月 / 一线天
            case 51 -> single(Tip.SWORD,Brush.THRUST);
            case 52 -> single(Tip.SWORD,Brush.EDGE);
            case 53 -> single(Tip.SWORD,Brush.SHEAR);
            case 54 -> single(Tip.SWORD,Brush.MASS);
            // 六翼天使  举锋 / 展翼 / 裁落 / 羽轮庇护
            case 61 -> single(Tip.ANGEL,Brush.EDGE);
            case 62,64 -> new Stroke[]{line(Tip.ANGEL,step==2?Brush.ARC:Brush.SHEAR),
                    line(Tip.HALO_R,Brush.FEATHER),line(Tip.HALO_L,Brush.FEATHER)};
            case 63 -> single(Tip.ANGEL,Brush.MASS);

            // 蓝银皇  抽藤 / 绞腕 / 藤刺 / 千藤回扣
            case 71 -> single(Tip.RIGHT,Brush.ARC);
            case 72 -> pair(Tip.LEFT,Brush.THREAD,Tip.RIGHT,Brush.CATCH);
            case 73 -> single(Tip.RIGHT,Brush.SNAP);
            case 74 -> pair(Tip.RIGHT,Brush.THREAD,Tip.LEFT,Brush.THREAD);
            // 碧磷蛇皇  探信 / 投毒 / 毒牙合 / 凝碧
            case 81 -> single(Tip.RIGHT,Brush.SNAP);
            case 82 -> single(Tip.LEFT,Brush.EMBER);
            case 83 -> pair(Tip.RIGHT,Brush.SNAP,Tip.LEFT,Brush.TALON);
            case 84 -> pair(Tip.RIGHT,Brush.THREAD,Tip.LEFT,Brush.EMBER);

            // 幽冥灵猫  低掠 / 反挠 / 双爪穿 / 影袭折返
            case 91 -> rake(Tip.CAT_R);
            case 92 -> rake(Tip.CAT_L);
            case 93 -> pair(Tip.CAT_R,Brush.SNAP,Tip.CAT_L,Brush.SNAP);
            case 94 -> pair(Tip.CAT_R,Brush.SHEAR,Tip.CAT_L,Brush.SHEAR);

            // 奇茸通天菊  拈花 / 回旋瓣 / 散金 / 万蕊归心
            case 101 -> pair(Tip.RIGHT,Brush.SNAP,Tip.BLOOM,Brush.PETAL);
            case 102 -> pair(Tip.BLOOM,Brush.PETAL,Tip.RIGHT,Brush.ARC);
            case 103 -> pair(Tip.RIGHT,Brush.PETAL,Tip.BLOOM,Brush.CATCH);
            case 104 -> pair(Tip.BLOOM,Brush.ARC,Tip.RIGHT,Brush.THREAD);
            // 死亡蛛皇  投丝 / 交织 / 毒针 / 噬魂结网
            case 111 -> single(Tip.RIGHT,Brush.THREAD);
            case 112 -> pair(Tip.LEFT,Brush.THREAD,Tip.RIGHT,Brush.THREAD);
            case 113 -> single(Tip.RIGHT,Brush.SNAP);
            case 114 -> pair(Tip.RIGHT,Brush.THREAD,Tip.LEFT,Brush.CATCH);
            // 鬼魅  掠影 / 肘击 / 抹喉 / 幽门换位
            case 121 -> single(Tip.RIGHT,Brush.SHADE);
            case 122 -> single(Tip.ELBOW,Brush.BASH);
            case 123 -> single(Tip.RIGHT,Brush.EDGE);
            case 124 -> pair(Tip.LEFT,Brush.SHADE,Tip.RIGHT,Brush.CATCH);

            // 七宝琉璃塔  折光 / 分棱 / 合塔 / 宝光折射
            case 131 -> pair(Tip.RIGHT,Brush.FACET,Tip.SPIRE,Brush.CATCH);
            case 132 -> pair(Tip.SPIRE,Brush.FACET,Tip.RIGHT,Brush.EDGE);
            case 133 -> pair(Tip.RIGHT,Brush.THREAD,Tip.SPIRE,Brush.FACET);
            case 134 -> pair(Tip.SPIRE,Brush.ARC,Tip.RIGHT,Brush.FACET);
            // 九心海棠  启蕊 / 引露 / 芳华 / 九心归露
            case 141 -> pair(Tip.RIGHT,Brush.PETAL,Tip.HEART,Brush.CATCH);
            case 142 -> pair(Tip.HEART,Brush.PETAL,Tip.RIGHT,Brush.THREAD);
            case 143 -> pair(Tip.RIGHT,Brush.ARC,Tip.HEART,Brush.PETAL);
            case 144 -> pair(Tip.HEART,Brush.ARC,Tip.RIGHT,Brush.PETAL);
            // 香肠  抛掷 / 弹挑 / 回旋抛 / 开席
            case 151 -> pair(Tip.RIGHT,Brush.SNAP,Tip.PLATE,Brush.CATCH);
            case 152 -> pair(Tip.RIGHT,Brush.EMBER,Tip.PLATE,Brush.SNAP);
            case 153 -> pair(Tip.RIGHT,Brush.ARC,Tip.PLATE,Brush.CATCH);
            case 154 -> pair(Tip.RIGHT,Brush.EMBER,Tip.PLATE,Brush.ARC);

            // 柔骨兔  垫步踢 / 回旋蹬 / 倒钩 / 柔骨摔
            case 161 -> single(Tip.TOE_R,Brush.KICK);
            case 162 -> single(Tip.TOE_L,Brush.ARC);
            case 163 -> pair(Tip.HEEL,Brush.KICK,Tip.TOE_R,Brush.RIM);
            case 164 -> pair(Tip.RIGHT,Brush.BASH,Tip.LEFT,Brush.BASH);
            default -> throw new IllegalArgumentException("Invalid basic "+w+"/"+step);
        };
    }

    private static double unit(double t){
        t=max(0,min(1,t));
        return t*t*(3-2*t);
    }

    static final class Trail {
        final int id,wid,step,wind,begin,rgb,shade;
        final boolean charged;
        final Stroke[] strokes;
        final Matrix4f tmp=new Matrix4f();
        final double[] ages=new double[HISTORY];
        final double load,release;
        Vec3d base,blade;
        int head=-1,size;
        Trail(int id,int wid,int step,int wind,int begin,boolean charged){
            this.id=id;this.wid=wid;this.step=step;this.wind=wind;this.begin=begin;this.charged=charged;
            strokes=score(wid,step);
            rgb=SpiritStyle.of(wid).accent();
            int tint=CombatBook.weapon(wid).colors()[0];
            shade=((tint>>16&255)*(rgb>>16&255)/255)<<16
                    | ((tint>>8&255)*(rgb>>8&255)/255)<<8 | (tint&255)*(rgb&255)/255;
            var clip=MartialScore.get(wid,-step);
            // Start the spinning wind-ups early enough to see the far side of
            // the pivot. Other attacks only trace from the loaded posture.
            load=(wid==1 || wid==4) && step==3?clip.beats[0]*wind/clip.contact:clip.beats[1]*wind/clip.contact;
            release=wind+clip.beats[3]-clip.contact;
        }
        private static Vec3d world(Vec3d origin,double c,double s,Matrix4f m,double x,double y,double z){
            double a=m.m30()+m.m00()*x+m.m10()*y+m.m20()*z;
            double b=m.m31()+m.m01()*x+m.m11()*y+m.m21()*z;
            double d=m.m32()+m.m02()*x+m.m12()*y+m.m22()*z;
            return origin.add(c*a-s*d,b,s*a+c*d);
        }
        void sample(double t,Vec3d origin,PlayerBones pose,float yaw){
            if(t<0 || t>release+1 || size>0 && t<ages[head])return;
            if(size>0 && (t-ages[head]>1.6 || origin.squaredDistanceTo(base)>4))size=0;
            // Preserve a previous sample at high FPS. Overwrite only the newest
            // end of a short interval, never bridge culling gaps or teleports.
            if(size<2 || t-ages[(head+HISTORY-1)%HISTORY]>=.38){
                head=(head+1)%HISTORY;
                size=min(HISTORY,size+1);
            }
            ages[head]=t;base=origin;
            double c=cos(toRadians(yaw)),s=sin(toRadians(yaw));
            for(var stroke:strokes){
                var tip=stroke.tip;
                Matrix4f m=tip.basis(pose,(float)(begin+t),tmp);
                stroke.points[head]=world(origin,c,s,m,stroke.x,stroke.y,tip.z);
                if(stroke.brush==Brush.THRUST)
                    blade=world(origin,c,s,m,0,0,tip.z-.41);
            }
        }

        private int tint(double energy){
            int k=(int)(energy*255),l=255-k;
            return ((rgb>>16&255)*k+(shade>>16&255)*l)/255<<16
                    | ((rgb>>8&255)*k+(shade>>8&255)*l)/255<<8 | ((rgb&255)*k+(shade&255)*l)/255;
        }
        // Subdivide long corners using the preceding rendered point. Discard
        // acceleration along the chord so a stop cannot overshoot either end.
        private Vec3d bend(Stroke stroke,int older,double dt,Vec3d a,Vec3d b,double length){
            int prev=(older+HISTORY-1)%HISTORY;
            double ratio=(ages[older]-ages[prev])/dt;
            if(ratio<.4 || ratio>2.5)return null;
            Vec3d chord=b.subtract(a);
            Vec3d v=b.subtract(stroke.points[prev]);
            Vec3d normal=v.subtract(chord.multiply(v.dotProduct(chord)/(length*length)));
            double d=normal.length();
            if(d<.04)return null;
            return a.lerp(b,.5).add(normal.multiply(min(.08*length/d,.25/(ratio*(1+ratio)))));
        }
        void draw(LightBatch batch,Vector3f forward,boolean first,int cameraId,double t){
            if(first && cameraId==id){size=0;return;}
            if(size<2 || t<load || t>release+4 || batch.camera.squaredDistanceTo(base)>38*38)return;
            double power=(charged?1.1:1)*unit(1-(t-ages[head])/2);
            if(power<.03)return;
            for(var stroke:strokes){
                var brush=stroke.brush;
                int newer=head;
                double age=ages[newer];
                // A straight thrust gains a short glint on the live blade at
                // extension. Never project a line beyond the tip to a target.
                if(batch.left()<=12)break;
                if(brush==Brush.THRUST && abs(age-wind)<1.05)
                    ink(batch,forward,first,blade,stroke.points[newer],.065,rgb,
                            .32*power*unit(1-abs(age-wind)/1.05));
                // Short, foreshortened contacts (especially the lowered brow
                // and lead shoulder) read as a single beat on the surface.
                double radius=switch(brush){
                    case BASH,CRUSH -> .175;
                    case PETAL,EMBER,SHADE -> .132;
                    case SNAP,FACET -> .095;
                    default -> 0;
                };
                if(radius>0 && abs(age-wind)<.76){
                    Vec3d p=stroke.points[newer];
                    ink(batch,forward,first,p,p,radius,tint(.72),.22*power*unit(1-abs(age-wind)/.76));
                }
                for(int j=1;j<size && batch.left()>12;j++){
                    int older=(newer+HISTORY-1)%HISTORY;
                    double at=ages[older],dt=age-at;
                    if(age<=load-.32 || t-age>=brush.life)break;
                    Vec3d a=stroke.points[newer],b=stroke.points[older];
                    double length=a.distanceTo(b);
                    if(dt>0 && length>max(.008,dt*.052) && length<2.8){
                        double mid=(at+age)*.5;
                        double pressure=unit((mid-load+.32)/max(.5,(wind-load)*.78))
                                *unit((release+.35-mid)/max(.5,release+.35-wind));
                        double taper=unit(1-(t-mid)/brush.life);
                        double speed=min(1,length/(dt*.34));
                        double g=power*brush.strength*taper*speed*pressure;
                        double width=brush.width*(.27+.73*sqrt(taper*pressure))*(charged?1.12:1);
                        Vec3d corner=null;
                        if(brush==Brush.PETAL || brush==Brush.FACET || brush==Brush.EMBER){
                            // Brief dabs instead of a second continuous beam.
                            double drop=brush==Brush.FACET?.64:brush==Brush.EMBER?.46:.29;
                            b=a.lerp(b,drop);
                        }else if(length>.24 && g>.03 && brush!=Brush.THRUST && j+1<size && batch.left()>13)
                            corner=bend(stroke,older,dt,a,b,length);
                        if(g>.01){
                            int color=tint(taper*pressure);
                            if(corner!=null){
                                ink(batch,forward,first,a,corner,width,color,g*.86);
                                ink(batch,forward,first,corner,b,width*.92,color,g*.78);
                            }else ink(batch,forward,first,a,b,width,color,g);
                        }
                    }
                    newer=older;age=at;
                }
            }
        }
    }

    // Test the closest point of the whole projected segment, not just its
    // ends. Expand the protected cone to include the shader's rounded caps.
    private static void ink(LightBatch batch,Vector3f n,boolean first,Vec3d a,Vec3d b,
                            double width,int rgb,double gain){
        double x=a.x-batch.camera.x,y=a.y-batch.camera.y,z=a.z-batch.camera.z;
        double dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z;
        double near=x*n.x+y*n.y+z*n.z,along=dx*n.x+dy*n.y+dz*n.z;
        double far=max(near,near+along);
        if(min(near,near+along)<.38)return;
        x-=n.x*near;y-=n.y*near;z-=n.z*near;
        dx-=n.x*along;dy-=n.y*along;dz-=n.z*along;
        double span=dx*dx+dy*dy+dz*dz;
        width=max(width,far*.0025);
        double u=min(1,max(0,-(x*dx+y*dy+z*dz)/max(span,1.e-10)));
        x+=u*dx;y+=u*dy;z+=u*dz;
        double safe=.042*far+1.42*width;
        double clearance=(x*x+y*y+z*z)/(safe*safe);
        if(clearance<1){
            if(first || far<1.35)return;
            gain*=.32+.68*unit(clearance);
        }
        // Suppress additive pile-up on foreshortened strokes and hit-stop.
        double exposure=a==b?1:min(1,sqrt(span)/width);
        batch.ray(a,b,width,rgb,gain*exposure);
    }

    static void reset(){LIVE.clear();}
    static void tick(){LIVE.removeIf(t->SceneDirector.time()>t.begin+t.release+4);}
    static void start(AbstractClientPlayerEntity player,int wid,int step,boolean charged,int wind,Vec3d from,Vec3d end,float yaw){
        boolean local=player==MinecraftClient.getInstance().player;
        SpiritSurfaces.basic(wid,step,charged,wind,from,end,yaw,local);
        SkillAnimPlayer.action(player,wid,step,local && SceneOptions.current.arms);
        PlayerStage.basicTiming(player,wind,charged);
        int id=player.getId();
        LIVE.removeIf(t->t.id==id);
        if(SceneOptions.current.skeleton){
            if(LIVE.size()>=36)LIVE.remove(0);
            LIVE.add(new Trail(id,wid,step,MathHelper.clamp(wind,1,40),SceneDirector.time(),charged));
        }
        if(charged && local)CameraMotion.kick(wind,.46,step-3,false);
    }
    static void trace(AbstractClientPlayerEntity p,int w,int step,int begin,float dt,PlayerBones bones,float yaw){
        for(int i=LIVE.size()-1;i>=0;i--){
            var t=LIVE.get(i);
            if(t.id!=p.getId() || t.wid!=w || t.step!=step || t.begin!=begin)continue;
            // Same interpolated renderer origin and Y rotation as PlayerStage.
            Vec3d origin=new Vec3d(MathHelper.lerp(dt,p.lastRenderX,p.getX()),
                    MathHelper.lerp(dt,p.lastRenderY,p.getY()),MathHelper.lerp(dt,p.lastRenderZ,p.getZ()));
            t.sample(SceneDirector.time()-begin+(double)dt,origin,bones,yaw);
            break;
        }
    }
    static void draw(LightBatch batch,float delta){
        if(LIVE.isEmpty() || !SceneOptions.current.skeleton)return;
        var mc=MinecraftClient.getInstance();
        var camera=mc.gameRenderer.getCamera();
        var viewer=mc.getCameraEntity();
        var direction=new Vector3f(0,0,1).rotate(camera.getRotation());
        boolean first=!camera.isThirdPerson();
        int id=viewer==null?-1:viewer.getId();
        for(int i=LIVE.size()-1;i>=0 && batch.left()>12;i--){
            var trail=LIVE.get(i);
            trail.draw(batch,direction,first,id,SceneDirector.time()-trail.begin+(double)delta);
        }
    }
}
