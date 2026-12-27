package com.douluo.ui.client;

import static java.lang.Math.*;

/** Per-action clock for an impact accent. Only the local pose is retimed.
 * The camera, movement, hit detection and attack input are never suspended. */
final class MotionRhythm {
    private int start,span;
    private float delay;
    void reset(){start=span=0;delay=0;}
    private float loss(int tick,float part){
        if(span<=0)return delay;
        float u=min(1,max(0,(tick-start+part)/span));
        return delay+.42f*span*u*u*(3-2*u);
    }
    void impact(int tick,int ticks){
        if(ticks<1 || span!=0 && tick<start+span)return;
        delay=loss(tick,0);
        start=tick;
        span=min(3,ticks+1);
    }
    float sample(int tick,int at,float part){
        return max(0,tick-at+part-loss(tick,part));
    }

    // A packet may change a boss's heading by nearly a half-turn. Interpolate
    // the shown body through the shortest arc, reaching the attack axis before
    // contact. The telegraph and all server shapes use the unmodified axis.
    static final class Heading {
        final double target,origin,at,length;
        Heading(Heading previous,double when,double x,double z,double ticks){
            at=when;
            origin=previous==null?atan2(x,z):previous.sample(when);
            double turn=atan2(x,z)-origin;
            turn-=2*PI*floor((turn+PI)/(2*PI));
            if(previous!=null && abs(turn)>PI-.08 && turn*(previous.target-previous.origin)<0)
                turn-=copySign(2*PI,turn);
            target=origin+turn;
            length=ticks;
        }
        double sample(double now){
            if(length<=0 || now>=at+length)return target;
            double u=max(0,(now-at)/length);
            return origin+(target-origin)*u*u*(3-2*u);
        }
    }
}
