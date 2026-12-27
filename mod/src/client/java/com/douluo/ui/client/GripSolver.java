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
    /** 由 PlayerStage 根据当前 MartialRig 的 palm 骨长度设置（Atelier 新兽武魂骨架）。 */
    boolean clawRig;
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
    private final Vector3f hinge=new Vector3f();
    private final Matrix4f basis=new Matrix4f();
    private void link(Matrix4f m,float weight){
        from.set(elbow).normalize().negate();
        hinge.cross(from,to);
        basis.set(hinge.x,hinge.y,hinge.z,0,
                  from.x,from.y,from.z,0,
                  to.x,to.y,to.z,0,0,0,0,1);
        m.getTranslation(pivot);
        if(weight>=.999f)m.set(basis);
        else m.rotation(m.getUnnormalizedRotation(step).slerp(basis.getNormalizedRotation(rot),weight));
        m.setTranslation(pivot);
    }
    private void arm(Matrix4f[] b,int side,float[] key,float weight){
        arm(b,side,key,weight,0,0);
    }
    private void arm(Matrix4f[] b,int side,float[] key,float weight,float flare,float spin){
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
        // Transport the bend plane with the direction of the stroke.
        // The elbow hinge is shared by both links. A changing DLP shoulder
        // must never roll the wrist halfway around a fully extended arm.
        float sign=side==0?-1:1;
        float outward=spin+sign*.68f;
        to.set(normal).rotateY(-outward).rotateX(-.3f);
        rot.rotationTo(0,0,1,to.x,to.y,to.z);
        pole.set(sign*(.72f+flare),-1+flare,0).rotate(rot).rotateX(.3f).rotateY(outward);
        pole.normalize((float)sqrt(max(0,25f/256f-half*half)));
        normal.cross(pole,hinge).normalize();
        elbow.set(normal).mul(half).add(pole);
        link(upper,weight);
        upper.transformPosition(pivot.set(0,-5*UNIT,0));
        lower.setTranslation(pivot);
        elbow.set(normal).mul(half).sub(pole);
        link(lower,weight);
        hand.set(lower).translate(0,-4*UNIT,0).rotateY(key[28+side]*DEG);
        int k=30+side*3;
        b[side==0?WEAPON:OFF].set(hand).translate(0,-UNIT,0)
                .rotateYXZ(key[k+1]*DEG,(key[k]+90)*DEG,key[k+2]*DEG);
    }
    static int peak(int w,int action){
        if(action==CombatPose.EXECUTE)return CombatPose.CONTACT;
        if(action>0)return CombatBook.skill(w,action).startupTicks();
        int a=-action;
        return SpiritStyle.of(w).wind()+(a==4?4:a==3?1:0);
    }
    private final float[] path=new float[MartialScore.EDGE+3];
    private float cameraSupport;

    // A one-handed solve on a long lever can leave the lead hand floating.
    // Project the desired grip into the intersection of both shoulders'
    // reach spheres, after translating the left sphere by the shaft span.
    private final Vector3f right=new Vector3f(),left=new Vector3f(),shaft=new Vector3f();
    private void balance(Matrix4f[] b,float span){
        final float reach=.614f;
        b[RARM].getTranslation(right);
        b[LARM].getTranslation(left).fma(-span,shaft);
        if(goal.distanceSquared(right)>reach*reach)goal.sub(right).normalize(reach).add(right);
        if(goal.distanceSquared(left)<=reach*reach)return;
        goal.sub(left).normalize(reach).add(left);
        if(goal.distanceSquared(right)<=reach*reach)return;
        normal.set(left).sub(right);
        float half=normal.length()*.5f;
        normal.normalize();
        pivot.set(right).lerp(left,.5f);
        goal.sub(pivot).fma(-normal.dot(goal),normal);
        if(goal.lengthSquared()<.00001f)goal.set(0,0,1).fma(-normal.z,normal);
        goal.normalize((float)sqrt(max(0,reach*reach-half*half))).add(pivot);
    }
    private static boolean armed(int w){return w==1 || w==5 || w==6;}
    private static boolean support(int w){return w==10 || w>=13 && w<=15;}

    // The hammer head is almost as wide as its haft is long. Its low
    // corner reaches the floor before the end of the shaft does.
    private void floor(Matrix4f blade,int w){
        float h=blade.m31()-.036f;
        float length=w==1?1.14f:w==5?1.57f:1.23f;
        float radius=w==1?.54f:.078f;
        if(h+blade.m21()*length>=radius && (w!=1 || h>=radius))return;
        float span=w==1 && h<radius?.51f:length;
        float bound=(float)(atan2(radius,span)-asin(MathHelper.clamp(h/hypot(span,radius),-1,1)));
        float y=(float)sin(MathHelper.clamp(bound,-1.55f,1.55f));
        if(blade.m21()>=y)return;
        axis.set(blade.m20(),0,blade.m22());
        if(axis.lengthSquared()<.0001f)axis.set(-.15f,0,1);
        axis.normalize((float)sqrt(max(0,1-y*y)));axis.y=y;
        point(blade,axis,2,1);
    }
    private void idle(Matrix4f[] b,int w,int action,boolean first,float[] key){
        if(armed(w)){
            if(action==0 || action==-10 || action==-11){
                if(w==1){goal.set(-.44f,1.53f,.35f);axis.set(-.24f,.48f,-.87f);}
                else if(w==5){goal.set(-.51f,1.01f,.24f);axis.set(-.52f,-.38f,.8f);}
                else {goal.set(-.31f,1.14f,.48f);axis.set(.25f,.69f,.88f);}
                float weight=action==-11?.62f:.84f;
                arm(b,0,key,weight);
                b[WEAPON].getTranslation(pivot);
                axis.normalize();
                float yaw=(float)atan2(axis.x,axis.z),el=(float)asin(axis.y);
                b[WEAPON].rotationYXZ(yaw,-el,0).setTranslation(pivot);
            }
            if(!first)floor(b[WEAPON],w);
        }else if(support(w) && action>=-4){
            goal.set(.43f,1.18f,first?.57f:.49f);
            arm(b,1,key,first?.78f:.66f);
        }
    }

    // Keep the weapon attached through a cut, including its edge roll.
    // On a hammer stroke the leading hand follows the real shaft. Swords
    // leave it free to mark the line, expose the chest or counterbalance.
    void apply(Matrix4f[] b,int w,int action,float time,float pitch,boolean first,float[] key){
        cameraSupport=0;
        boolean release=action==-7;
        var clip=MartialScore.get(w,release?-5:action);
        if(clip==null){idle(b,w,action,first,key);return;}
        float weight=clip.grip(path,release?5:time);
        if(release)weight=fade(1-time/3.6f);
        if(first && w==1)cameraSupport=weight;
        if(weight<.999f)idle(b,w,0,first,key);
        if(weight<=.001f)return;
        float spin=first?0:clip.pivot(time)*DEG;
        float anchorX=.5f*(b[RARM].m30()+b[LARM].m30());
        float anchorY=.5f*(b[RARM].m31()+b[LARM].m31());
        float anchorZ=.5f*(b[RARM].m32()+b[LARM].m32());
        float aim=MathHelper.clamp(pitch/78,-.7f,.65f);
        float yaw=path[MartialScore.EDGE]*DEG+spin;
        float el=MathHelper.clamp(path[MartialScore.EDGE+1]-aim*39,-89,88)*DEG;
        float roll=path[MartialScore.EDGE+2]*DEG;
        if(armed(w) && weight<.999f){
            // Pick a winding at the end key, not anew each frame. Otherwise
            // an opening sweep across the back can flip the prop by 180°.
            var ready=b[WEAPON];
            float idleYaw=(float)atan2(ready.m20(),ready.m22());
            int end=release || time>clip.contact?clip.keys.length-1:0;
            float ref=clip.keys[end][MartialScore.EDGE];
            float begin=ref-MathHelper.wrapDegrees(ref-idleYaw/DEG);
            yaw=MathHelper.lerp(weight,begin*DEG+spin,yaw);
            el=MathHelper.lerp(weight,(float)asin(ready.m21()),el);
            roll*=weight;
        }
        float slide=.255f+.064f*fade((time-clip.contact+3)/3)
                +.047f*path[MartialScore.HAND+6]-.029f*path[MartialScore.HAND+5];
        for(int side=0;side<2;side++){
            int s=MartialScore.HAND+side*5;
            float z=path[s+2];
            goal.set(path[s],path[s+1]-aim*max(0,z)*.36f,z);
            if(spin!=0)goal.rotateY(spin);
            goal.add(anchorX,anchorY,anchorZ);
            if(w!=1){
                // Pass a folded wrist outside the shoulder, never through
                // its pivot. A crossing palm passes below the other wrist.
                var joint=b[side==0?RARM:LARM];
                joint.getTranslation(pivot);
                float fold=fade((.34f-goal.distance(pivot))/.28f);
                if(fold>0){
                    axis.set(side==0?-.13f:.13f,-.09f,.18f);
                    goal.fma(fold,axis.rotateY(spin));
                }
                if(side==1){
                    b[WEAPON].getTranslation(pivot);
                    joint.getTranslation(origin);
                    normal.set(goal).sub(origin);
                    if(normal.lengthSquared()>.62f*.62f)goal.set(origin).add(normal.normalize(.62f));
                    float d=goal.distance(pivot);
                    if(d<.25f){
                        float push=fade((.25f-d)/.22f);
                        axis.set(.065f,-.16f,-.11f).rotateY(spin);
                        normal.set(goal).sub(pivot).fma(push,axis);
                        if(normal.lengthSquared()<1.e-5f)normal.set(axis);
                        goal.set(pivot).add(normal.normalize(.25f));
                    }
                }
            }
            if(w==1 && side==0){
                rot.rotationYXZ(yaw,-el,roll).transformPositiveZ(shaft);
                balance(b,slide);
                if(!first){
                    Matrix4f blade=b[WEAPON];
                    blade.rotation(rot).setTranslation(goal);
                    floor(blade,w);
                    el=(float)asin(MathHelper.clamp(blade.m21(),-1,1));
                    shaft.set(blade.m20(),blade.m21(),blade.m22());
                    balance(b,slide);
                }
            }else if(w==1){
                b[WEAPON].transformPosition(goal.set(0,0,slide));
            }
            arm(b,side,key,weight,path[s+4]*.01f,spin);
            if(w==1 && side==1 && weight<.999f){
                var blade=b[WEAPON];
                blade.getTranslation(pivot);
                float d=b[OFF].getTranslation(axis).distance(pivot);
                if(d<.24f){
                    // Release the lower hand on the outside of the pommel.
                    if(d<.015f)axis.set(.3f,-.09f,.05f);
                    else axis.sub(pivot);
                    goal.set(pivot).add(axis.normalize(.31f));
                    arm(b,side,key,.85f*fade((.24f-d)/.17f));
                }
            }
            if(side!=0 || !armed(w))continue;
            Matrix4f blade=b[WEAPON];
            blade.getTranslation(pivot);
            rot.rotationYXZ(yaw,-el,roll);
            blade.rotation(rot).setTranslation(pivot);
            if(!first)floor(blade,w);
        }
    }
    /** Retarget the authored shoulders before solving the actual blade/claw arc.
     * The camera has its own FOV, so full body turns must not move the eye. */
    float[] cameraPose(float[] v,float[] into){
        System.arraycopy(v,0,into,0,v.length);
        java.util.Arrays.fill(into,18,24,0);
        into[3]*=.23f;into[4]*=.26f;into[5]*=.31f;
        for(int side=0;side<2;side++){
            int a=6+side*3;
            into[a]=MathHelper.clamp(-47+v[a]*.47f,-130,-25);
            into[a+1]*=.53f;
            into[a+2]*=.57f;
            into[24+side]*=.58f;
        }
        return into;
    }
    /** Compress the two hand paths into the camera frustum independently.
     * A sweep can cross beneath the crosshair. A raised blade stays on
     * the weapon side, including the broad head of a hammer. */
    void project(Matrix4f[] b,int w,int action,float[] pose,float[] key){
        boolean claw=w==2 || w==4 || w==9 || clawRig;
        boolean clawSide=claw;
        for(int side=0;side<2;side++){
            int sign=side==0?-1:1;
            Matrix4f socket=b[side==0?WEAPON:OFF];
            float roll=side==0 && armed(w)?(float)atan2(socket.m01(),socket.m11()):0;
            float dx=socket.m20(),dy=socket.m21(),dz=socket.m22();
            float swing=(float)sin((pose[4]+pose[19])*DEG);
            float wrist=(float)sin(pose[28+side]*DEG);
            float x=sign*socket.m30();
            float y=socket.m31()-1.29f;
            float z=socket.m32();
            float outer=side==1 && support(w)?.32f:claw?.25f:.236f;
            if(side==0)outer=switch(w){
                case 1 -> .38f;
                case 5 -> .33f;
                case 6 -> .44f;
                case 7 -> .32f;
                default -> outer;
            };
            float offset=.5f*(x+.12f)+.13f*sign*swing;
            x=sign*(outer+(.56f-outer)*fade(1.46f*offset));
            z=MathHelper.clamp(.41f+.40f*(z-.21f),.38f,.62f);
            // 兽武魂利爪抬高取景，避免掌骨下探到屏幕下沿之外只露出皮肤手臂。
            y=MathHelper.clamp((claw?1.44f:1.36f)+.46f*y+.06f*wrist,1.704f-.607f*(z+.186f),claw?1.64f:1.59f);
            goal.set(x,y,z);
            if(w==1 && side==1 && cameraSupport>0 && action!=0){
                // Present the butt of the haft to the near palm, leaving
                // room for the head and keeping both wrists below the eye.
                b[WEAPON].transformPosition(pivot.set(0,0,-.34f));
                pivot.z=MathHelper.clamp(pivot.z,.29f,.51f);
                pivot.y=MathHelper.clamp(pivot.y,1.704f-.58f*(pivot.z+.186f),1.465f);
                pivot.x=Math.max(pivot.x,-.15f-.08f*b[WEAPON].m20());
                goal.lerp(pivot,cameraSupport);
            }
            arm(b,side,key,1);
            if(w==7 && side==0){
                // Wind the tendrils around the outside of the casting wrist.
                // Rotating around local Y keeps both elbow and hand in place.
                var elbow=b[RELBOW];
                float a=-elbow.m00()-.63f*elbow.m01()+.16f*elbow.m02();
                float c=-elbow.m20()-.63f*elbow.m21()+.16f*elbow.m22();
                elbow.rotateY((float)atan2(a,c));
            }
            if(claw){
                // Claw tips extend down the local -Y axis beyond the fist.
                Matrix4f hand=b[side==0?RHAND:LHAND];
                axis.set(sign*.11f,claw?(-.20f+.62f*(y-1.40f)):(-.26f+.58f*(y-1.40f)),1);
                point(hand,axis,1,1);
                int k=30+side*3;
                socket.set(hand).translate(0,-UNIT,0)
                    .rotateYXZ(key[k+1]*DEG,(key[k]+90)*DEG,key[k+2]*DEG);
            }
            if(side!=0 || !armed(w))continue;
            // Clear the leading vambrace on a low, outward draw.
            float lift=w==1?.15f+.17f*dx:.24f*fade(-dx);
            axis.set(dx*.91f+.16f*swing,.25f+dy*.98f+lift,.65f+.56f*dz);
            if(action==0)axis.set(-.07f,.67f,.93f);
            axis.normalize();
            float depth=socket.m32()+.186f;
            float reach=w==1?1.14f:w==5?1.57f:1.23f;
            if(w==1){
                // Clearance for the near rim as well as the centreline.
                float sideAngle=-.56f+.25f*dx;
                axis.x=0;
                axis.normalize((float)sqrt(1-sideAngle*sideAngle));
                axis.x=sideAngle;
            }
            if(socket.m31()-1.701f+.12f*depth+reach*(axis.y+.12f*axis.z)>-.045f){
                float limit=(-socket.m30()-.12f*depth-.035f)/reach-.12f*axis.z;
                axis.x=min(axis.x,min(0,limit));
            }
            axis.normalize();
            float yaw=(float)atan2(axis.x,axis.z);
            float elevation=(float)asin(MathHelper.clamp(axis.y,-1,1));
            socket.getTranslation(pivot);
            socket.rotationYXZ(yaw,-elevation,roll).setTranslation(pivot);
        }
        // Frame the armoured sleeves below the sight line. Both sides get
        // the same camera-only translation, including the weapon sockets.
        for(int i=RARM;i<=OFF;i++){
            if(i>LHAND && i<WEAPON)continue;
            var m=b[i];
            if(clawSide)m.m31(m.m31()-.008f).m32(m.m32()+.092f);
            else m.m31(m.m31()-.054f).m32(m.m32()+.135f);
        }
    }
    // Preserve the DLP pitch and pole convention for ordinary item use.
    private void heldArm(Matrix4f[] b,int side,float[] key,float weight){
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
    void item(Matrix4f[] joints,net.minecraft.client.network.AbstractClientPlayerEntity p,float[] key,float dt,boolean first){
        if(!p.isUsingItem())return;
        var action=p.getActiveItem().getUseAction();
        int hand=PlayerLocomotion.sideOf(p,p.getActiveHand());
        float side=hand==0?-1:1;
        float pull=fade((p.getItemUseTime()+dt)/19),bob=(float)sin((p.getItemUseTime()+dt)*.81f);
        float lower=first?0:MathHelper.clamp(p.getPitch(dt)/90,-1,1);
        switch(action){
            case EAT,DRINK,SPYGLASS,TOOT_HORN -> {
                boolean scope=action==net.minecraft.util.UseAction.SPYGLASS;
                goal.set(side*.21f,1.22f+bob*.032f,.52f);
                if(!first)joints[HEAD].transformPosition(goal.set(side*.09f,scope?.16f:-.04f+bob*.025f,.36f));
                heldArm(joints,hand,key,.98f);
            }
            case BLOCK -> {
                goal.set(side*.14f,1.28f-.26f*lower,.57f);
                heldArm(joints,hand,key,.91f);
            }
            case CROSSBOW,BOW -> {
                boolean bow=action==net.minecraft.util.UseAction.BOW;
                float y=(first?1.32f:1.54f)-lower*.47f;
                goal.set(side*.115f,y,.58f+.09f*pull);
                heldArm(joints,hand,key,.99f);
                goal.set(-side*(.10f+.08f*pull),y+(bow?.01f:-.12f)+lower*.38f*pull,.5f-pull*(bow?.36f:.25f));
                heldArm(joints,1-hand,key,.99f);
            }
            default -> { }
        }
    }
}
