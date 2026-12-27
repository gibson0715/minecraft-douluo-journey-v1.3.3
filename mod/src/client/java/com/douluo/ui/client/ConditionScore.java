package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.LivingEntity;
import net.minecraft.util.math.Vec3d;

import static com.douluo.ui.CombatEvents.*;
import static com.douluo.ui.client.CelestialStage.*;
import static java.lang.Math.*;

/** Lifetimes come from the authoritative status, including refreshes and cleanse.
 * Local highlights follow the anatomy and leave the camera-facing side open. */
final class ConditionScore {
    private static final int[] COLORS={0x77CCFF,0xACEBFF,0x68E749,0xFF6925,0xF9AF48,
            0x63D6FF,0xEF9E3B,0xBB6CD9,0x30E0AC,0xFFCD42,0xE8952A,0xFFBC42};
    static int part(int kind){
        return switch(kind){
            case ICE->0;case SLOW->1;case POISON->2;case BURN->3;case GUARD->4;
            case PARRY->5;case SHATTER->6;case TETHER->7;case HEAL->8;
            case STUN->9;case EXECUTE->10;case HIT->11;default->-1;
        };
    }
    static boolean accent(int kind){return kind==PARRY || kind==EXECUTE || kind==GUARD;}
    static boolean play(SceneFrame frame,FacetArchive.Book book,LivingEntity actor,Vec3d feet,
            int kind,double age,double remaining){
        int id=part(kind);
        if(id<0 || age<0 || remaining<=0)return false;
        var camera=frame.camera();
        Vec3d eye=camera.getPos();
        if(eye.squaredDistanceTo(feet)>36*36)return false;
        boolean local=actor!=null && actor==MinecraftClient.getInstance().player;
        boolean tight=local && !camera.isThirdPerson();
        double h=actor==null?1.8:min(4.7,max(.66,actor.getHeight()));
        double r=actor==null?1.:min(2.86,.36+actor.getWidth()*1.06);
        double yaw=actor==null?atan2(eye.x-feet.x,eye.z-feet.z):-toRadians(actor.getYaw(frame.tickDelta()));
        double fraction=age/max(1,age+remaining);
        double drop=ramp(0,kind<=STUN?1.9:3.,remaining);
        double grow=ramp(-.65,kind==PARRY || kind==HIT?1.18:3.85,age);
        // A held character never swells on each periodic server update.
        double cycle=kind<=STUN?min(.41,age/18.):fraction;
        double gain=drop*(.28+.72*grow);
        if(tight && (id==0 || id==3 || id==8 || id==7))gain*=.47;
        if(id==0 || id==8)gain*=.91;
        Vec3d at=feet;
        if(id==4 || id==5){
            double reach=tight?1.12:.92;
            Vec3d v=actor==null?new Vec3d(sin(yaw),0,cos(yaw)):actor.getRotationVec(frame.tickDelta());
            at=feet.add(0,tight?actor.getStandingEyeHeight()-.29:h*.61,0).add(v.multiply(reach));
            if(tight && id==4)at=at.add(-.41*cos(yaw),-.145,.41*sin(yaw));
        }
        if(id==5 || id==11 || id==6 || id==10)yaw=atan2(eye.x-at.x,eye.z-at.z);
        var a=new Act(frame,book,at,19,id,yaw,age,grow,cycle,1,gain,false,local,0);
        a.tint=COLORS[id];
        double pulse=sin(.18*age);
        switch(id){
            case 0->{
                double size=h*.54*(.37+.63*grow);
                a.place(0,0,size+.02,0,r,size,r,0,0,0);
            }
            case 1->{
                double size=(.67+.33*grow)*r;
                a.place(1,0,.021,0,size,.79*grow,size,0,.24*(1-grow)+.04*pulse,0);
            }
            case 2->{
                double u=age*.115;
                double size=.74+.07*pulse;
                if(!tight)a.place(13,0,.007,0,r,h,r,0,.074*age,0);
                a.piece(2,.515*r*cos(u),h*(.638+.09*sin(u*2)),.48*r*sin(u),size,0,-u,.085*pulse);
            }
            case 3->{
                if(actor!=null && actor.isTouchingWater())return true;
                if(!tight){
                    a.place(12,0,.009,0,r,h*(.88+.12*grow),r,0,.055*pulse,0);
                }
                if(tight || !a.drew()){
                    double span=tight?.24:.42;
                    for(int i=0;i<2;i++){
                        double side=2*i-1;
                        double y=(span+.073*cos(.48*age+2*i))*h;
                        a.place(3,side*.31*r,.014,.18*r*side,r*.58,y,r*.55,-.04,side*1.2+.31*sin(age*.23),-.08*side);
                    }
                }
            }
            case 4->{
                double size=(tight?.42:.873)*(.86+.14*grow);
                a.piece(4,0,0,0,size,0,0,.185*(1-grow));
            }
            case 5->{
                double width=(tight?.55:1.04)*(.5+.62*a.release);
                a.place(5,0,0,0,width,.87*width*(1-.64*a.t),width,0,0,.14+.37*a.t);
            }
            case 6->a.piece(6,0,h*.53+.26*fraction-.28*fraction*fraction,0,
                    min(r,1.35)*(.57+1.21*a.release),-.13*a.t,.32*a.t,-.18*a.release);
            case 7->{
                double turn=1.31*(1-grow)+.035*pulse;
                a.place(7,.08*r,h*.42,.26*r,.778,.778,.655*r,.28,-PI*.5+turn,-.12);
                a.place(7,-.09*r,h*.60,-.26*r,.778,.778,.655*r,-.28,PI*.5+turn,.12);
            }
            case 8->a.place(8,0,.037,0,r,h*.56*(.44+.56*grow),r,0,age*.047,0);
            case 9->a.piece(9,0,h+.39+.07*sin(.35*age),0,.71*min(1.4,r),0,age*.137,0);
            case 10->a.piece(10,0,h*(.32+.8*(1-a.release)),0,1.12,-.08,age*.094,-.14);
            case 11->{
                double turn=actor==null?.31:actor.getId()*2.4;
                double v=tight?.49:.86;
                a.piece(11,.107*cos(turn),h*.57+.13*sin(turn),.29*r,
                        v*(.35+a.release),0,.38*sin(turn),turn+.26*a.t);
            }
        }
        return a.drew() || gain<.025;
    }
    private ConditionScore(){}
}
