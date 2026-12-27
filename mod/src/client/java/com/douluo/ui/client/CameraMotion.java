package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import static java.lang.Math.*;

/** Cinematic impulses are visual only. No modification to aim, clock, movement, or hit processing. */
public final class CameraMotion {
    public static void track(float delta){CombatInput.track(MinecraftClient.getInstance(),delta);}
    private static int trigger=-200,nextFlash;
    private static double power,latest;
    private static boolean pulse;
    // A replacement fades the previous envelope, never the player's base field of view.
    // Equal-time triggers coalesce. Outgoing tails expire in at most three ticks.
    private record Accent(double start,double hit,double strength,int side,double release) {
        double sample(double now,boolean roll) {
            double t=now-hit, lead=hit-start;
            if(now<=start || t>=11 || now>=release+3)return 0;
            double pull=min(1.37,lead*.45);
            double pre=(roll?-.29:-2.65)*min(1,lead/3);
            double peak=roll?.64:3.15,tail=roll?-.087:-.36;
            double v;
            if(t< -pull)v=pre*ramp(-lead,-pull,t);
            else if(t<2.32)v=pre+(peak-pre)*ramp(-pull,2.32,t);
            else if(t<6.45)v=peak+(tail-peak)*ramp(2.32,6.45,t);
            else v=tail*(1-ramp(6.45,11,t));
            return strength*v*(roll?side:1)*(1-ramp(release,release+(roll?3:2.45),now));
        }
    }
    private static final Accent[] accents=new Accent[5];
    private static double ramp(double a,double b,double x){
        if(x<=a)return 0;
        if(x>=b)return 1;
        double u=(x-a)/(b-a);
        return u*u*u*(10+u*(-15+6*u));
    }
    private CameraMotion() {}
    static void reset() {
        trigger=-200;power=0;nextFlash=0;pulse=false;
        if(SceneDirector.time()==0){
            // SceneDirector zeroes its clock before a disconnect or world change.
            latest=0;
            CinematicLens.clear();
            java.util.Arrays.fill(accents,null);
        }else{
            // A skipped intro hands back control without dropping the current accent.
            release(max(latest,SceneDirector.time()));
        }
    }
    static void kick(int wind, double strength,int side,boolean white) {
        int tick=SceneDirector.time();
        if(tick<trigger && strength<power)return;
        trigger=tick+max(0,wind);power=strength;
        pulse=white && trigger>=nextFlash;
        if(pulse)nextFlash=trigger+45;
        if(!active())return;
        // Packets may land between two renders of the same tick.
        double now=max(tick,latest);
        int free=release(now);
        if(free>=0)accents[free]=new Accent(now,max(now,trigger),strength,side>=0?1:-1,Double.POSITIVE_INFINITY);
    }
    private static int release(double now){
        int free=-1;
        for(int i=0;i<accents.length;i++){
            Accent a=accents[i];
            if(a==null || now>=a.release+3 || now>=a.hit+11 || now<=a.start){
                accents[i]=null;free=i;
            }
            else if(a.release>now)accents[i]=new Accent(a.start,a.hit,a.strength,a.side,now);
        }
        return free;
    }
    private static double age(float fraction) { return SceneDirector.time()-trigger+(double)fraction; }
    private static boolean active() {
        MinecraftClient c=MinecraftClient.getInstance();
        return SceneOptions.current.camera && c.world!=null && c.player!=null && c.getCameraEntity()==c.player
                && c.player.isAlive() && !c.player.isSpectator() && !c.player.isSleeping()
                && !c.player.isUsingSpyglass() && c.currentScreen==null;
    }
    private static double sample(float delta,boolean roll){
        double now=CinematicLens.clock(delta);
        latest=max(latest,now);
        double sum=0;
        for(Accent a:accents)if(a!=null)sum+=a.sample(latest,roll);
        if(MinecraftClient.getInstance().options.getPerspective().isFirstPerson())sum*=roll?.38:.58;
        return sum;
    }
    public static double fov(double initial,float delta) {
        if(!active()){
            java.util.Arrays.fill(accents,null);
            return initial;
        }
        double offset=BossStage.fov(delta)+sample(delta,false);
        return initial+max(-initial*.13,min(initial*.12,offset));
    }
    public static float bank(float delta) {
        if(!active())return 0;
        double scale=MinecraftClient.getInstance().options.getDamageTiltStrength().getValue();
        return (float)(scale*max(-.87,min(.87,sample(delta,true))));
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
