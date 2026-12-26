package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.douluo.ui.SpiritStyle;
import net.minecraft.util.math.MathHelper;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import static com.douluo.ui.client.PlayerBones.*;
import static java.lang.Math.*;

/** A two-link solve on top of authored torso, hip, wrist and foot keys.
 * Targets are actor-local. They never move the entity or widen the server hit. */
final class GripSolver {
    private final Vector3f goal=new Vector3f(),axis=new Vector3f(),normal=new Vector3f();
    private final Vector3f pole=new Vector3f(),origin=new Vector3f(),elbow=new Vector3f();
    private final Vector3f from=new Vector3f(),to=new Vector3f(),pivot=new Vector3f();
    private final Quaternionf rot=new Quaternionf(),step=new Quaternionf();
    private static float fade(float x){x=MathHelper.clamp(x,0,1);return x*x*(3-2*x);}
    private void point(Matrix4f m,Vector3f destination,int col,float amount){
        if(amount<=.001f || destination.lengthSquared()<1.e-8f)return;
        if(col==2)from.set(m.m20(),m.m21(),m.m22());
        else from.set(-m.m10(),-m.m11(),-m.m12());
        to.set(destination).normalize();
        m.getTranslation(pivot);
        rot.rotationTo(from,to);
        if(amount<.999f)step.identity().slerp(rot,amount);
        m.rotateLocal(amount<.999f?step:rot).setTranslation(pivot);
    }
    private void arm(Matrix4f[] b,int side,float[] key,float weight){
        if(weight<=.001f)return;
        int offset=side==0?RARM:LARM;
        Matrix4f upper=b[offset],lower=b[offset+1],hand=b[offset+2];
        upper.getTranslation(origin);
        normal.set(goal).sub(origin);
        float raw=normal.length();
        if(raw<.002f)return;
        normal.div(raw);
        float reach=MathHelper.clamp(raw,.14f,.620f);
        float half=.5f*reach;
        // Project an outward/downward pole onto the bend plane. Both links are five pixels.
        pole.set(side==0?-.77f:.77f,-1,-.04f);
        pole.fma(-normal.dot(pole),normal);
        if(pole.lengthSquared()<1.e-5f)pole.set(0,0,-1).fma(normal.z,normal);
        pole.normalize((float)sqrt(max(0,25f/256f-half*half)));
        elbow.set(normal).mul(half).add(pole);
        point(upper,elbow,1,weight);
        lower.set(upper).translate(0,-5*UNIT,0).rotateX(-key[24+side]*DEG);
        elbow.set(normal).mul(half).sub(pole);
        point(lower,elbow,1,weight);
        hand.set(lower).translate(0,-4*UNIT,0).rotateY(key[28+side]*DEG);
        int k=30+side*3;
        b[side==0?WEAPON:OFF].set(hand).translate(0,-UNIT,0)
                .rotateYXZ(key[k+1]*DEG,(key[k]+90)*DEG,key[k+2]*DEG);
    }
    private static float peak(int w,int action){
        if(action>0)return CombatBook.skill(w,action).startupTicks();
        int a=-action;
        return SpiritStyle.of(w).wind()+(a==4?4:a==3?1:0);
    }
    private static char cut(int w,int action){
        if(action==0 || action==-10 || action==-11)return 'i';
        if(action==-5 || action==-6)return 'g';
        if(action< -4)return 0;
        String set=switch(w){
            case 1 -> action<0?"hrmD":"hgmDdruDhD";
            case 5 -> action<0?"tcrf":"ctgudstfru";
            default -> action<0?"rcts":"rsugtcusdD";
        };
        return set.charAt(abs(action)-1);
    }
    private void weapon(Matrix4f[] b,int w,int action,float time,float pitch,boolean first,float[] key){
        char kind=cut(w,action);
        var blade=b[WEAPON];
        float active=peak(w,action),d=time-active;
        float wind=kind=='D'?6:kind=='t'?2.9f:4.5f;
        float amount=fade(1+d/wind)*fade(1-d/(first?4:5.5f));
        float u=MathHelper.clamp(d/3.35f,-1,1);
        float lower=MathHelper.clamp(pitch/78f,-.69f,.65f);
        if(kind=='g')amount=action==-5?fade(time/1.85f):fade(1-time/8);
        if(kind=='i')amount=1;
        if(kind==0)amount=0;
        float limit=w==1?1.14f:w==5?1.57f:1.23f;
        switch(kind){
            case 'i' -> {
                if(w==1){
                    goal.set(-.44f,1.53f,.35f);
                    axis.set(-.24f,.48f,-.87f);
                }else if(w==5){
                    goal.set(-.51f,1.01f,.24f);
                    axis.set(-.52f,-.38f,.80f);
                }else{
                    goal.set(-.31f,1.14f,.48f);
                    axis.set(.25f,.69f,.88f);
                }
                amount=action==-11?.62f:.84f;
            }
            case 'g' -> {
                goal.set(-.43f,1.30f,.45f);
                axis.set(.82f,.48f,.24f);
            }
            case 'h','D','d' -> {
                float a=kind=='D'?1:kind=='d'?.45f:.74f;
                goal.set(-.22f+.26f*u,1.13f-.42f*u,.69f-.33f*u*u);
                axis.set((kind=='h'?.74f:.17f)*u,-a-1.6f*u,.90f-.51f*u*u);
            }
            case 'm','c','f' -> {
                float side=kind=='f'?-1:1;
                goal.set(-.08f+side*.58f*u,1.28f-(kind=='m'?.04f:.29f)*u,.72f-.39f*u*u);
                axis.set(side*1.56f*u,-.11f-(kind=='m'?.08f:.79f)*u,1-.76f*u*u);
            }
            case 'r' -> {
                goal.set(-.25f-.39f*u,1.20f+.66f*u,.56f-.2f*u*u);
                axis.set(-.16f-1.16f*u,.18f+1.53f*u,.9f-.62f*u*u);
            }
            case 't' -> {
                goal.set(-.12f,1.39f-.15f*u,.83f-.45f*u*u);
                axis.set(.085f,-.05f-.15f*u,1);
            }
            case 's' -> {
                goal.set(-.48f,1.57f+.35f*u,.37f);
                axis.set(.38f,.97f,.25f-u*.4f);
            }
            case 'u' -> {
                goal.set(-.14f,1.89f-.24f*u*u,.31f);
                axis.set(.06f,1,.11f+.28f*u);
            }
        }
        if(first){
            // The hand projection uses a different FOV. Keep steel alongside the reticle.
            float mix=kind=='i'?0:amount;
            goal.set(.36f*mix*goal.x-.38f+.13f*mix,1.24f+.13f*mix,.66f-.07f*mix);
            if(kind==0)axis.set(-.03f,.62f,.92f);
            axis.mul(.6f*mix).add(-.02f,.54f*(1-mix)+.13f,.76f);
            amount=.92f;
            goal.x+=.085f*u*mix;
            arm(b,0,key,.91f);
            point(blade,axis,2,amount);
            goal.set(.36f,1.15f+mix*.18f,.55f);
            arm(b,1,key,.67f);
            return;
        }
        if(amount>.001f){
            if(kind!='u' && kind!='i' && kind!='g' && kind!='s'){
                float aim=lower*.78f;
                goal.y-=lower*.30f;
                axis.y-=aim;
            }
            arm(b,0,key,amount);
            point(blade,axis,2,amount);
        }
        float elevation=(.095f-blade.m31())/limit;
        if(elevation>-.99f && blade.m21()<elevation){
            float y=Math.min(.85f,elevation);
            float len=(float)sqrt(max(0,1-y*y));
            axis.set(blade.m20(),0,blade.m22());
            if(axis.lengthSquared()<.0001f)axis.set(-.15f,0,1);
            axis.normalize(len);axis.y=y;
            point(blade,axis,2,1);
        }
        if(amount>.01f && (kind=='g' || w==1 && "hDdmt".indexOf(kind)>=0)){
            blade.transformPosition(goal.set(0,0,kind=='g'?.61f:.26f));
            arm(b,1,key,amount*.96f);
        }
    }
    void apply(Matrix4f[] joints,int w,int action,float time,float pitch,boolean first,float[] key){
        if(w==1 || w==5 || w==6){
            weapon(joints,w,action,time,pitch,first,key);return;
        }
        if(w==16 || action< -4 && action!=-5)return;
        boolean hover=(w==10 || w>=13 && w<=15);
        float d=time-peak(w,action);
        float weight=fade(1+d/3.4f)*fade(1-d/4.5f);
        float u=MathHelper.clamp(d/2.8f,-1,1);
        boolean flip=action==-2 || action==2 && w==9;
        if(action==0)weight=0;
        if(action==-5)weight=fade(time/2);
        if(hover){
            goal.set(.43f+.1f*weight,1.18f+.35f*weight,first?.57f:.49f);
            arm(joints,1,key,first?.78f:.66f);
        }
        if(weight<.001f)return;
        if(action==-5){
            for(int s=0;s<2;s++){
                goal.set(s==1?-.08f:.08f,1.44f+.14f*s,.44f+.12f*s);
                arm(joints,s,key,.88f*weight);
            }
        }else if(action<0 || (w==2 || w==4 || w==9) && (action==1 || action==5 || action==6)){
            boolean claw=w==2 || w==4 || w==9;
            float h=first?1.23f:1.34f-MathHelper.clamp(pitch/240,-.25f,.32f);
            float side=flip?1:-1;
            goal.set(side*(.18f-(claw?.59f:.27f)*u),h+(action==-3?.38f:-.31f)*u,.78f-.3f*u*u);
            arm(joints,flip && !hover?1:0,key,weight);
            if(claw && (action==-3 || action==-4)){
                goal.set(.26f+.1f*u,h+.08f,.8f-.45f*u*u);
                arm(joints,1,key,weight*.92f);
            }
        }
    }
}
