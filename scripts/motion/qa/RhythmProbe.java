package com.douluo.ui.client;

import static java.lang.Math.*;

/** Standalone deterministic tests, no renderer or game session required. */
public final class RhythmProbe {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        for(int fps:new int[]{20,24,30,45,60,90,120,144,165,240}){
            var rhythm=new MotionRhythm();
            float previous=0;double slowest=1,fastest=0;
            int last=Integer.MIN_VALUE;
            int start=33554432;
            var turn=new MotionRhythm.Heading(null,0,sin(toRadians(172)),cos(toRadians(172)),0);
            double heading=turn.sample(0),jump=0;
            for(int frame=0;frame<=fps*4;frame++){
                double now=20.*frame/fps;
                int tick=(int)floor(now);
                float part=(float)(now-tick);
                if(tick!=last){
                    if(tick==4 || tick==5 || tick==28 || tick==45 || tick==62){
                        rhythm.impact(tick+start,2);rhythm.impact(tick+start,2);
                    }
                    if(tick%5==0){
                        double d=toRadians(172+(tick/5+1)*9.);
                        turn=new MotionRhythm.Heading(turn,tick,sin(d),cos(d),4.35);
                    }
                    last=tick;
                }
                var t=rhythm.sample(tick+start,start,part);
                if(frame!=0){
                    double rate=(t-previous)*fps/20.;
                    slowest=min(slowest,rate);fastest=max(fastest,rate);
                    check(rate>.369 && rate<1.001);
                }
                check(t==rhythm.sample(tick+start,start,part));
                previous=t;
                double next=turn.sample(now);
                check(next>=heading);
                jump=max(jump,toDegrees(next-heading));heading=next;
            }
            check(abs(previous-(80-3*.42*4))<.001);
            check(abs(toDegrees(heading)-(172+16*9))<.001);
            rhythm.reset();check(rhythm.sample(start+1,start,.75f)==1.75f);
            System.out.printf(java.util.Locale.ROOT,"%d Hz  impact_speed=%.4f..%.4f  boss_9deg_step=%.4f%n",fps,slowest,fastest,jump);
        }
    }
}
