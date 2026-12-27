package com.douluo.ui.client;

import static com.douluo.ui.client.PlayerLocomotion.*;

/** Additional curves sampled in server ticks on top of each spirit's authored DLP tracks. */
final class CombatPose {
    static final int PERFECT=-19,REBOUND=-20,EXECUTE=-21,EXECUTED=-22;
    static final int CONTACT=12;
    static int length(int seq){
        return switch(seq){
            case PERFECT -> 10;
            case REBOUND -> 12;
            case EXECUTE,EXECUTED -> 24;
            case -12 -> 8;
            default -> 0;
        };
    }
    static boolean execution(int seq){return seq==EXECUTE || seq==EXECUTED;}
    // Shoulder, grip, wing and DLP all use the same time warp. A changed
    // server wind never rescales the follow-through after contact.
    static float frame(int wid,int seq,float t,float wind){
        int active=GripSolver.peak(wid,seq);
        return t<=wind?t*active/wind:active+t-wind;
    }
    static void strike(float[] v,int wid,int step,float t,float contact,boolean charged){
        MartialScore.get(wid,-step).shape(v,frame(wid,-step,t,contact),charged);
    }
    static void accent(float[] v,int wid,int seq,float t,int side){
        var clip=MartialScore.get(wid,seq);
        if(clip!=null){clip.shape(v,t,false);return;}
        switch(seq){
            case EXECUTED -> {
                float reel=pulse(t,11.8f,13.4f,18),drop=pulse(t,13,18,24);
                v[3]=26-62*reel+21*drop;v[0]=15-30*reel;v[4]=-33*reel;v[5]=13*drop;
                v[6]=-3+24*reel;v[9]=-5+37*reel;v[8]=-7-38*reel;v[11]=12+27*reel;
                v[24]=13+39*drop;v[25]=21+29*drop;v[12]=-32-39*drop;v[15]=-21-20*drop;
                v[26]=54+51*drop;v[27]=44+66*drop;
            }
            case -12 -> {
                float recoil=pulse(t,-.6f,1.2f,4.3f),recover=pulse(t,1,4,8);
                v[3]+=-23*recoil+16*recover;v[4]+=side*22*recoil;v[5]+=side*13*recover;
                v[0]+=18*recoil-11*recover;v[1]-=side*15*recoil;
                v[6]+=26*recoil;v[9]+=17*recoil;v[24]+=19*recover;v[25]+=28*recover;
                v[12]-=16*recover;v[15]-=10*recover;v[26]+=29*recover;v[27]+=18*recover;
            }
        }
    }
    private CombatPose(){}
}
