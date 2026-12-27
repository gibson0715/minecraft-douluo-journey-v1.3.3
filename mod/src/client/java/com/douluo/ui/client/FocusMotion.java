package com.douluo.ui.client;

import static java.lang.Math.*;

/** Both axes use game ticks with sub-tick precision. The same view is used
 * by the camera and the game's crosshair ray, including for rapid turns. */
final class FocusMotion {
    private static double wrap(double degrees) {
        return degrees-360.*floor((degrees+180.)/360.);
    }
    private static final class Axis {
        final double speed;
        double rate;
        Axis(double speed){this.speed=speed;}

        // Closed-form critically damped follow. Bound the distance used for
        // acceleration, not just the last step, so distant targets ease in.
        double advance(double error,double dt){
            if(dt<=0)return 0;
            if(error*rate<0 && abs(error)>171 && abs(rate)>1.5)
                error-=copySign(360.,error);
            double omega=2.47;
            double limit=2*speed/omega;
            if(abs(error)>limit){
                // Integrate the speed-limited part separately so 20, 60 and 144 Hz
                // traverse a long pan at the same rate, then ease into the target.
                double end=copySign(speed,error),rate0=rate;
                double a=dt,beta=2*omega;
                if(abs(error)-limit<speed*dt){
                    double low=0;
                    for(int i=0;i<14;i++){
                        double x=(low+a)*.5;
                        double travel=end*x+(rate0-end)*-expm1(-beta*x)/beta;
                        if(abs(error-travel)>limit)low=x;else a=x;
                    }
                }
                double change=end*a+(rate0-end)*-expm1(-beta*a)/beta;
                rate=end+(rate0-end)*exp(-beta*a);
                if(dt-a<1.e-6)return change;
                error-=change;dt-=a;
                return change+coast(error,dt,omega);
            }
            return coast(error,dt,omega);
        }
        private double coast(double x,double dt,double omega){
            double decay=exp(-omega*dt);
            double q=rate-omega*x;
            double change=x+(q*dt-x)*decay;
            rate=max(-speed,min(speed,(rate-omega*q*dt)*decay));
            return max(-speed*dt,min(speed*dt,change));
        }
    }
    private final Axis pan=new Axis(15),tilt=new Axis(9);
    private double last=Double.NaN,manualYaw,manualPitch;
    private int inputTick;
    private float appliedYaw,appliedPitch;
    float yaw,pitch;
    void clear(){
        last=Double.NaN;
        manualYaw=manualPitch=pan.rate=tilt.rate=0;
    }
    boolean follow(double clock,float fromYaw,float fromPitch,double targetYaw,double targetPitch) {
        int tick=(int)floor(clock);
        if(!Double.isFinite(last) || clock-last>3 || clock<last-.001){
            clear();last=clock;
            appliedYaw=fromYaw;appliedPitch=fromPitch;
        }
        if(tick!=inputTick){
            manualYaw=manualPitch=0;
            inputTick=tick;
        }
        // Include all mouse events in a game tick, even at a high frame rate.
        manualYaw+=wrap(fromYaw-appliedYaw);
        manualPitch+=fromPitch-appliedPitch;
        if(abs(manualYaw)>10 || abs(manualPitch)>10){clear();return false;}
        double dt=min(1.,max(0,clock-last));
        last=max(last,clock);
        appliedYaw=yaw=fromYaw+(float)pan.advance(wrap(targetYaw-fromYaw),dt);
        double desired=max(-48,min(48,targetPitch));
        double next=fromPitch+tilt.advance(desired-fromPitch,dt);
        appliedPitch=pitch=(float)max(-90,min(90,next));
        return true;
    }
}
