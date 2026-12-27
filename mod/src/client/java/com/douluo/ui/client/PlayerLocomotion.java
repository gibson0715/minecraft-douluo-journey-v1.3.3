package com.douluo.ui.client;

import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.entity.EntityPose;
import net.minecraft.item.CrossbowItem;
import net.minecraft.util.Arm;
import net.minecraft.util.Hand;
import net.minecraft.util.UseAction;
import static net.minecraft.util.math.MathHelper.*;

/** Actor-local gait. All stateful filters advance once per tick, never per camera pass. */
final class PlayerLocomotion {
    private float forward,side,vertical,oldF,oldS,oldY,duck,oldDuck,air,oldAir,sprint,oldSprint;
    private boolean airborne;
    private int landed=-20;
    private float landing;
    void tick(AbstractClientPlayerEntity p,int now){
        oldF=forward;oldS=side;oldY=vertical;oldDuck=duck;oldAir=air;oldSprint=sprint;
        sprint=lerp(.52f,sprint,p.isSprinting()?1:0);
        double x=p.getX()-p.lastRenderX,z=p.getZ()-p.lastRenderZ;
        double yaw=Math.toRadians(p.bodyYaw);
        float f=(float)(z*Math.cos(yaw)-x*Math.sin(yaw)),s=(float)(x*Math.cos(yaw)+z*Math.sin(yaw));
        forward=lerp(.48f,forward,clamp(f*4.5f,-1,1));
        side=lerp(.48f,side,clamp(s*4.5f,-1,1));
        vertical=lerp(.55f,vertical,clamp((float)(p.getY()-p.lastRenderY)*2,-1,1));
        duck=lerp(.48f,duck,p.getPose()==EntityPose.CROUCHING?1:0);
        if(airborne && p.isOnGround()){landed=now;landing=clamp(-oldY,.32f,1);}
        airborne=!p.isOnGround() && !p.isTouchingWater() && !p.hasVehicle() && !p.isClimbing();
        air=lerp(.56f,air,airborne?1:0);
    }
    static float smooth(float u){u=clamp(u,0,1);return u*u*(3-2*u);}
    static float pulse(float t,float start,float peak,float end){
        return t<=peak?smooth((t-start)/(peak-start)):1-smooth((t-peak)/(end-peak));
    }
    void gait(AbstractClientPlayerEntity p,float[] v,float dt,float age,int w){
        float f=lerp(dt,oldF,forward),s=lerp(dt,oldS,side),y=lerp(dt,oldY,vertical);
        float stride=clamp((float)Math.sqrt(f*f+s*s),0,1);
        float run=lerp(dt,oldSprint,sprint)*stride;
        float sneak=lerp(dt,oldDuck,duck);
        float jump=lerp(dt,oldAir,air);
        float catchStep=pulse(age-landed,0,1.4f,6)*landing;
        float phase=p.limbAnimator.getPos(dt)*.73f;
        float walk=sin(phase),breath=sin(age*.104f+p.getId()*.41f);
        float bend=38*sneak+49*catchStep;
        // 5A：兽武魂行走降低前倾/臂摆；胸/髋 yaw 等量反向抵消，去掉侧倾歪斜。
        float heavy=SpiritChoreography.beast(w)?1f:0f;
        v[3]+=(11-3*heavy)*run+18*sneak+16*catchStep+breath*.87f;
        v[0]-=(8-2*heavy)*run+11*sneak+10*catchStep;
        float yaw=walk*stride*8f;
        v[4]+=yaw;
        v[1]-=walk*stride*4f;
        v[5]+=s*2.4f+stride*1.2f*walk;
        v[19]-=yaw;
        for(int i=0;i<2;i++){
            int a=6+i*3,l=a+6,sign=i==0?-1:1;
            float swing=sign*walk;
            float fold=Math.max(0,sign*cos(phase))*stride*(33+29*run);
            v[a]-=swing*f*((22+14*run)-4.5f*heavy)+10*catchStep;
            v[a+2]+=sign*(breath*.8f+run*5+catchStep*10);
            v[24+i]+=run*24+stride*10-9*swing*run;
            v[l]=lerp(stride,v[l],swing*f*(32+15*run)-fold*.54f-6)-bend*.53f;
            v[l+2]=lerp(stride,v[l+2],-swing*s*31+sign*5);
            v[26+i]=lerp(stride,v[26+i],12+fold)+bend;
            v[36+i]=clamp(-v[l]-v[26+i]+12*stride*swing,-48,42);
            v[a]+=jump*(sign*21-y*10);
            v[a+2]+=sign*jump*(18-13*y);
            v[l]=lerp(jump,v[l],i==0?-43-y*22:7-y*9);
            v[26+i]=lerp(jump,v[26+i],i==0?54+19*y:31+14*y);
            v[36+i]=lerp(jump,v[36+i],15+7*y);
        }
        v[21]=v[23]=0;
        v[22]=0;
    }

    /** Reorient the entire hierarchy for a non-standing body, including the sockets.
     * Return the amount of normal look pitch the neck can still accept. */
    float special(AbstractClientPlayerEntity p,float[] v,float dt,float age,float action){
        float t=p.limbAnimator.getPos(dt);
        if(p.isSleeping()){
            java.util.Arrays.fill(v,0);
            v[18]=-90;v[22]=-47;v[23]=60;v[0]=6;
            v[8]=-8;v[11]=8;v[24]=v[25]=12;return 0;
        }
        if(p.isUsingRiptide() || p.isFallFlying() || p.isCrawling() || p.getPose()==EntityPose.SWIMMING){
            boolean spin=p.isUsingRiptide(),glide=p.isFallFlying(),swim=p.isTouchingWater();
            float travel=spin || glide?age*.21f:swim?age*.34f:t*.91f;
            v[18]=spin?90+p.getPitch(dt):glide?82+p.getPitch(dt):swim?82+p.getPitch(dt)*.60f:88;
            v[20]=spin?age*36:glide?clamp(wrapDegrees(p.headYaw-p.prevHeadYaw)*2,-33,33):sin(travel)*9;
            v[22]=glide || spin?-16:-46;
            v[3]=glide?0:-4;v[0]=spin?0:glide?-59:-53;
            for(int i=0;i<2;i++){
                int a=6+i*3,sign=i==0?-1:1;
                float stroke=sin(travel)*sign;
                float arm=spin?(i==0?-168:4):glide?9:(swim?-83:-122)+stroke*(swim?86:33);
                v[a]=lerp(action,arm,v[a]);
                v[a+2]=lerp(action,sign*(glide?14:spin?9:34+18*stroke),v[a+2]);
                v[24+i]=lerp(action,glide || spin?7:33-27*stroke,v[24+i]);
                v[a+6]=glide || spin?3*sign:stroke*(swim?24:33)-15;
                v[a+8]=sign*(swim?7:14);
                v[26+i]=glide || spin?7:swim?18-13*stroke:36-29*stroke;
                v[36+i]=16;
            }
            return glide || spin?0:.28f;
        }
        if(p.hasVehicle() || p.getPose()==EntityPose.SITTING){
            v[18]=v[19]=v[20]=0;v[22]=-62;
            v[12]=v[15]=-86;v[14]=-24;v[17]=24;v[26]=v[27]=75;v[36]=v[37]=5;
            if(action==0){v[6]=v[9]=-32;v[24]=v[25]=31;}
            return .76f;
        }
        if(p.isClimbing()){
            v[3]=-6;v[0]=-11;
            for(int i=0;i<2;i++){
                int a=6+3*i;
                float rung=sin(t*.86f)*(i==0?-1:1);
                v[a]=lerp(action,-116+43*rung,v[a]);
                v[24+i]=lerp(action,32+17*rung,v[24+i]);
                v[a+6]=-37-31*rung;v[26+i]=48+39*rung;v[36+i]=-11;
            }
            return .63f;
        }
        if(p.isTouchingWater() && !p.isOnGround()){
            for(int i=0;i<2;i++){
                int a=6+i*3,sign=i==0?-1:1;
                v[a]=lerp(action,-32+sin(age*.21f)*18,v[a]);
                v[a+2]=lerp(action,sign*(42+sin(age*.21f)*19),v[a+2]);
                v[a+6]=-16+sign*sin(age*.31f)*21;v[26+i]=21-sign*sin(age*.31f)*13;
            }
        }
        return 1;
    }
    static int sideOf(AbstractClientPlayerEntity p,Hand hand){
        return (hand==Hand.OFF_HAND) ^ (p.getMainArm()==Arm.LEFT)?1:0;
    }
    static int item(AbstractClientPlayerEntity p,float[] v,float dt){
        int hand=sideOf(p,p.preferredHand);
        int a=6+hand*3,sign=hand==0?-1:1;
        float swing=p.getHandSwingProgress(dt);
        int using=0;
        if(swing>.001f){
            float rise=pulse(swing,0,.21f,.57f),drive=pulse(swing,.18f,.54f,1);
            v[a]-=rise*83+drive*53;v[a+1]-=sign*22*drive;
            v[a+2]+=sign*17*rise;v[24+hand]+=rise*24-drive*12;
            v[4]+=sign*(rise*17-drive*24);v[3]+=drive*9;
            var held=p.getStackInHand(p.preferredHand==null?Hand.MAIN_HAND:p.preferredHand);
            int cmd=held.hasNbt()?held.getNbt().getInt("CustomModelData"):0;
            if(!held.isEmpty() && (cmd<1001 || cmd>1016))using=1<<hand;
        }
        if(!p.isUsingItem()){
            if(p.getMainHandStack().getItem() instanceof CrossbowItem && CrossbowItem.isCharged(p.getMainHandStack())){
                v[6]=v[9]=-59;v[24]=v[25]=35;return 3;
            }
            return using;
        }
        hand=sideOf(p,p.getActiveHand());a=6+hand*3;sign=hand==0?-1:1;
        UseAction kind=p.getActiveItem().getUseAction();
        float t=p.getItemUseTime()+dt,cycle=sin(t*.81f),pull=smooth(t/19);
        v[a+1]=0;v[a+2]=sign*9;v[24+hand]=29;
        switch(kind){
            case EAT,DRINK,TOOT_HORN,SPYGLASS -> {
                v[0]+=kind==UseAction.DRINK?-14:kind==UseAction.EAT?7+cycle*3:0;
                v[a]=-38;v[24+hand]=92;v[a+1]=-sign*27;
            }
            case BOW,CROSSBOW -> {
                boolean bow=kind==UseAction.BOW;
                v[4]=sign*(bow?27:12)*pull;v[1]=-v[4];
                v[6]=v[9]=-75;v[24]=v[25]=18;
                v[25-hand]+=pull*(bow?87:52);
                return 3;
            }
            case SPEAR -> {v[a]=-134-26*pull;v[4]=sign*26;v[24+hand]=46;}
            case BLOCK -> {v[a]=-38;v[a+1]=-sign*28;v[24+hand]=55;v[4]=-sign*14;}
            case BRUSH -> {v[a]=-47+cycle*15;v[a+1]=cycle*19;v[24+hand]=30+cycle*12;}
            default -> v[a]=-48;
        }
        return 1<<hand;
    }
}
