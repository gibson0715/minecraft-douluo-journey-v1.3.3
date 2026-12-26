package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import static java.lang.Math.*;

/** Cinematic impulses are visual only. No modification to aim, clock, movement, or hit processing. */
public final class CameraMotion {
    private static int trigger=-200, nextFlash, sign=1, start;
    private static double power;
    private static boolean pulse;

    private CameraMotion() {}
    static void reset() { trigger=-200;power=0;nextFlash=0; }
    static void kick(int wind, double strength,int side,boolean white) {
        int now=SceneDirector.time();
        if(now<trigger && strength<power)return;
        start=now; trigger=now+wind; power=strength; sign=side>=0?1:-1;
        pulse=white && trigger>=nextFlash;
        if(pulse)nextFlash=trigger+45;
    }
    private static double age(float fraction) { return SceneDirector.time()+fraction-trigger; }
    private static boolean active() {
        MinecraftClient c=MinecraftClient.getInstance();
        return SceneOptions.current.camera && c.player!=null && c.getCameraEntity()==c.player
                && !c.player.isUsingSpyglass() && c.currentScreen==null;
    }
    public static double fov(double initial,float delta) {
        if(!active())return initial;
        double t=age(delta);
        double wind=max(0,min(1,1+t/max(1,trigger-start)));
        double k=t<0?-4.1*wind*wind : 4.6*exp(-.32*t)*cos(.48*t);
        double offset=BossStage.fov(delta);
        if(t<15 && t>=start-trigger)offset+=power*k;
        return initial+max(-initial*.13,min(initial*.12,offset));
    }
    public static float bank(float delta) {
        if(!active())return 0;
        double t=age(delta);
        if(t>10 || t< -4)return 0;
        return (float)(sign*power*(t<0?-.55*(1+t/4):1.10*cos(t*.78)*exp(-.37*t)));
    }
    static void overlay(DrawContext dc,float delta) {
        double t=age(delta);
        if(!SceneOptions.current.flash || !pulse || t<0 || t>3.8) return;
        int w=dc.getScaledWindowWidth(),h=dc.getScaledWindowHeight();
        double a=min(1,power);
        // Ink silhouette followed by a single thin white fan. The centre stays readable.
        if(t<1.25) dc.fill(0,0,w,h,((int)(86*a*(1-t/1.25)))<<24);
        if(t>.5) {
            double e=a*min(1,(t-.5)*2)*(1-(t-.5)/3.3);
            dc.fill(0,0,w,h,(((int)(24*e))<<24)|0xffffff);
            var m=dc.getMatrices();
            m.push();
            m.translate(w*.5,h*.48,0);
            for(int i=0;i<22;i++){
                m.multiply(net.minecraft.util.math.RotationAxis.POSITIVE_Z.rotationDegrees(360/22f));
                int begin=(int)(min(w,h)*(.11+.04*(i%4)+.04*t));
                dc.fill(begin,-1,begin+h/3,0,(((int)(120*e))<<24)|0xffffff);
            }
            m.pop();
        }
    }
}
