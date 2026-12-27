package com.douluo.ui.client;

import static java.lang.Math.*;

/** Compile directly together with client/FocusMotion.java. Run with -ea. */
public final class FocusProbe {
    static void check(boolean ok){if(!ok)throw new AssertionError();}
    public static void main(String[] args){
        for(int fps:new int[]{20,24,30,45,60,90,120,144,165,240}){
            FocusMotion follow=new FocusMotion();float yaw=-45,pitch=-6;
            double largest=0,tilt=0,old=0,err=0;
            for(int frame=0;frame<=fps;frame++){
                double at=33554432.+20.*frame/fps;
                check(follow.follow(at,yaw,pitch,82.,44.));
                double change=follow.yaw-yaw;
                largest=max(largest,abs(change));tilt=max(tilt,abs(follow.pitch-pitch));
                check(change>=-.00002 && follow.yaw<=82.00001);
                if(frame>fps/2)err=max(err,82.-follow.yaw);
                yaw=follow.yaw;pitch=follow.pitch;
                if(frame>0 && frame<=fps*9./20 && change<.00001)old++;
                check(follow.follow(at,yaw,pitch,82.,44.) && follow.yaw==yaw && follow.pitch==pitch);
            }
            check(old==0 && largest<=15.*20./fps+.0001 && tilt<=9.*20./fps+.0001 && err<1.5);
            check(abs(yaw-82)<.0005 && abs(pitch-44)<.0005);
            System.out.printf(java.util.Locale.ROOT,"%d Hz  turn_max=%.4f  tilt_max=%.4f  held=%.0f  error_after_500ms=%.4f%n",
                    fps,largest,tilt,old,err);
            follow.clear();yaw=173;
            for(int i=0;i<fps*2;i++){
                double target=173.+i*33./fps;
                check(follow.follow(i*20./fps,yaw,0,target>180?target-360:target,0));
                check(follow.yaw>=yaw && follow.yaw-yaw<2.1);
                yaw=follow.yaw;
            }
            check(yaw>235.);
            follow.clear();yaw=0;
            for(int i=0;i<fps;i++){
                check(follow.follow(i*20./fps,yaw,0,i%2==0?179.9:-179.9,0));
                if(i<fps/2)check(follow.yaw<=yaw);
                yaw=follow.yaw;
            }
            check(abs(yaw+180)<.18);
        }
        var f=new FocusMotion();check(f.follow(0,0,0,30,10));
        check(f.follow(.25,6,0,30,10));check(!f.follow(.5,f.yaw+5,f.pitch,30,10));
        check(f.follow(.8,90,40,30,5));check(f.yaw==90 && f.pitch==40);
        check(f.follow(200,90,40,30,5));check(f.yaw==90 && f.pitch==40);
        System.out.println("OK wrap, crossing, manual release, resume, repeated samples");
    }
}
