package com.douluo.ui.client;

import static com.douluo.ui.client.PlayerLocomotion.*;
import static net.minecraft.util.math.MathHelper.*;

/** Profiled load, delayed weapon release and opposite planted leg.
 * The active frame always comes from the combat event. */
final class SpiritChoreography {
    private record Form(float release,float lean,float twist,float reach,float spread,float knee){}
    private static final Form[] FORMS={null,
        new Form(5.6f,  6,-14, 10, 7,19), // hammer
        new Form(3.6f, 10, 13,-15,11,12), // dragon
        new Form(4.7f, -5, -8,  4,16, 4), // phoenix
        new Form(4.2f, 11, 18, 13, 5,22), // tiger
        new Form(2.9f, -2,-21, 11, 3, 7), // sword
        new Form(4.8f, -6,  9, -5, 8, 3), // angel
        new Form(4.6f,  3, 11,-11,12, 6), // vine
        new Form(3.2f,  9,-17,  7, 5,14), // serpent
        new Form(2.7f, 16,-12, 17, 8,23), // cat
        new Form(4.5f, -2, 17, -9, 6, 4), // petals
        new Form(3.9f,  7, -6, -7,14,18), // spider
        new Form(2.5f, 10, 23,  9, 4,12), // ghost
        new Form(5.1f, -3,-12, -6, 3, 5), // pagoda
        new Form(5.4f, -5,  7,-13, 9, 7), // begonia
        new Form(3.4f,  4,-10,  8, 7,10), // food
        new Form(3.6f,  6, 14,-12, 5,18)  // rabbit
    };
    /** 5A：站姿与行走分离。move=0 保持原站姿；行走/奔跑时把歪斜的 lean/twist、侧倾与站姿膝弯
     * 平滑压低到 12%（兽武魂 2/3/4/8/9/16）或 20%，步态交给 PlayerLocomotion.gait，不再两套叠加。 */
    static boolean beast(int w){return w==2||w==3||w==4||w==8||w==9||w==16;}
    static void stance(float[] v,int w,float age,float move){
        Form f=FORMS[w];
        float m=clamp(move,0,1);
        float calm=1f-m*(beast(w)?.92f:.80f);
        float sway=sin(age*(.16f-.017f*f.release));
        v[3]+=f.lean*.64f*calm;v[4]+=f.twist*.56f*calm;v[19]-=f.twist*.24f*calm;
        v[1]-=f.twist*.32f*calm;v[0]-=f.lean*.52f*calm;
        float limbs=1f-m*.62f;
        v[6]+=f.reach*limbs;v[9]-=f.reach*.51f*limbs;
        v[8]-=f.spread*limbs;v[11]+=f.spread*.72f*limbs;
        float idle=1f-m*.55f;
        v[24]+=sway*4*idle;v[25]-=sway*3*idle;
        float drift=sin(age*(.07f+.006f*f.knee)+f.twist*.16f);
        v[28]+=drift*5*idle;v[29]+=drift*7*idle;v[9]+=drift*2*idle;
        float knee=f.knee*(1f-m*.58f);
        v[14]-=knee*.26f;v[17]+=knee*.23f;
        v[12]-=knee*.66f;v[26]+=knee;
        v[15]-=knee*.34f;v[27]+=knee*.67f;
    }
    /** The running arm which balances a raised claw follows the plant. A
     * presenting palm stays level and lets the empty arm take the stride. */
    /** 5A：combat=0（探索态走路）不再叠加站姿 twist 与大幅手型；出招期间保留原表现。 */
    static void stride(float[] v,int w,float phase,float amount,float combat){
        Form f=FORMS[w];
        float c=clamp(combat,0,1);
        float plant=cos(phase)*amount,drive=sin(phase)*amount;
        if(w==10 || w>=13 && w<=15){
            v[6]+=26*plant*(.55f+.45f*c);v[24]+=16*drive;
            v[9]-=8*drive*c;v[29]+=19*plant;
        }else{
            float spread=f.spread*(.42f+.58f*c);
            v[8]-=spread*drive;v[11]+=spread*plant;
            v[25]+=f.knee*drive*.38f*(.6f+.4f*c);v[28]+=f.twist*plant*.45f*c;
        }
        v[4]+=f.twist*plant*.39f*c*(beast(w)?.18f:1f);
    }
    static void air(float[] v,int w,float g,float y,float wave,float amount){
        Form f=FORMS[w];
        v[4]+=amount*f.twist*(.76f-.44f*g);
        v[1]-=amount*f.twist*.46f;
        v[6]+=amount*f.reach*(.72f+wave*.23f);
        v[9]-=amount*(f.spread+y*6);
        v[26]+=amount*f.knee*(1-g);
        if(w==1){v[6]+=amount*57;v[24]+=amount*24;}
        if(w==3){v[8]-=amount*21;v[11]+=amount*21;}
        if(w==6){v[6]-=amount*(44+49*g);v[9]+=amount*18;}
        if(w==5){v[6]+=amount*65;v[9]-=amount*55;}
        if(w>=13 && w<=15){v[9]-=amount*48;v[25]+=amount*32;}
        if(w==16){v[15]-=amount*34;v[27]+=amount*58;}
    }
    /** Finish a block, bone activation or stagger with the signature motion
     * of the non-striking hand. Different classes recover on different legs. */
    static void recovery(float[] v,int w,int seq,float t,int duration){
        if(MartialScore.get(w,seq)!=null)return;
        Form f=FORMS[w];
        float u=t/duration;
        float before=pulse(u,0,.13f,.44f);
        float catchStep=pulse(u,.08f,.31f,.67f);
        float second=pulse(u,.32f,.61f,.92f);
        float late=pulse(u,.52f,.76f,1);
        float turn=(f.twist*.84f)*(before-second);
        v[4]+=turn;v[19]-=.6f*turn;v[1]-=.4f*turn;
        v[14]-=f.knee*.5f*catchStep;v[17]+=f.knee*.6f*second;
        if(seq==CombatPose.EXECUTED)return;
        switch(w){
            case 1 -> {v[9]-=31*catchStep;v[25]+=29*second;v[3]+=14*late;}
            case 2 -> {v[8]-=31*catchStep;v[11]+=34*second;v[29]+=61*late;}
            case 3 -> {v[8]-=32*before;v[11]+=36*before;v[6]-=39*late;}
            case 4 -> {v[25]+=42*catchStep;v[24]+=33*second;v[3]+=18*catchStep;}
            case 5 -> {v[9]+=41*catchStep;v[28]-=65*second;v[30]+=33*late;}
            case 6 -> {v[9]-=46*before;v[11]+=53*second;v[29]-=42*late;}
            case 7 -> {v[10]-=42*before;v[28]+=68*second;v[6]-=32*late;}
            case 8 -> {v[5]+=21*(before-second);v[9]+=33*second;v[24]+=32*late;}
            case 9 -> {v[3]+=22*before;v[8]-=33*second;v[9]-=39*late;}
            case 10 -> {v[6]-=39*catchStep;v[28]+=71*before;v[29]-=52*second;}
            case 11 -> {v[8]-=42*catchStep;v[11]+=42*catchStep;v[7]+=38*late;}
            case 12 -> {v[24]+=41*before;v[11]+=37*late;v[5]-=17*second;}
            case 13 -> {v[9]-=37*second;v[7]+=33*catchStep;v[28]-=69*late;}
            case 14 -> {v[6]-=34*second;v[8]-=31*late;v[9]-=29*catchStep;}
            case 15 -> {v[6]+=47*before;v[24]+=32*catchStep;v[9]-=41*late;}
            case 16 -> {v[9]-=42*before;v[8]-=34*late;v[12]-=21*second;v[26]+=28*second;}
        }
        v[24]=clamp(v[24],2,126);v[25]=clamp(v[25],2,126);
    }
    private SpiritChoreography(){}
}
