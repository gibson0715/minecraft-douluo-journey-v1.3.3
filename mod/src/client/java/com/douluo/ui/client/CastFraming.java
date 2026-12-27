package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import static java.lang.Math.*;

/** Impact envelopes in local metres, indexed by weapon then numbered slot.
 * Sampled from the sculpt and pose tracks. Gameplay markers and hit tests
 * stay in world space when a large silhouette is brought inside the frame. */
final class CastFraming {
    private CastFraming(){}
    private static final double[][] SPAN={
        {},
        {1.68,1.16,2.33,1.90,1.40,1.49,1.54,2.06,2.46,4.28}, // 1
        {1.28,1.92,2.69,1.80,2.11,2.29,3.05,5.60,3.56,5.19}, // 2
        {1.81,2.80,1.40,1.45,4.29,2.82,1.89,4.33,3.53,5.31}, // 3
        {1.87,1.30,1.42,3.00,2.19,1.55,1.13,1.08,1.67,2.69}, // 4
        {1.28,1.84,1.63,1.67,2.10,2.73,2.25,2.06,1.80,2.43}, // 5
        {1.15,1.46,1.82,1.06,2.04,1.84,1.29,1.73,3.42,2.65}, // 6
        {0.95,1.97,1.48,1.14,1.67,1.86,1.14,1.35,2.24,2.27}, // 7
        {1.14,2.31,2.03,1.76,1.49,1.30,1.83,1.74,1.76,2.57}, // 8
        {1.66,1.21,1.09,1.62,2.11,1.48,1.53,1.40,1.84,2.21}, // 9
        {1.16,1.07,1.63,1.32,1.91,1.65,1.31,2.84,1.51,3.41}, // 10
        {1.68,0.99,1.80,1.20,1.63,1.81,1.56,2.00,1.42,2.15}, // 11
        {1.18,1.03,1.25,1.08,2.94,3.10,1.15,1.04,3.21,2.41}, // 12
        {1.00,0.92,0.71,1.64,1.00,1.23,1.08,1.92,2.01,2.04}, // 13
        {1.41,1.40,1.17,1.02,1.47,1.16,0.66,1.37,2.00,2.27}, // 14
        {0.72,0.98,1.01,1.38,1.12,0.85,0.94,1.19,0.91,1.68}, // 15
        {1.60,1.13,1.43,1.42,1.19,1.23,1.73,1.80,2.89,2.85}, // 16
    };
    static double fit(SceneFrame frame,int weapon,int slot,double distance,double raw,boolean hero){
        if(weapon<=0 || weapon>=SPAN.length || slot<=0 || slot>10)return raw;
        var projection=RenderSystem.getProjectionMatrix();
        double y=max(.55,abs(projection.m11()));
        double x=abs(projection.m00());
        boolean first=!frame.camera().isThirdPerson();
        double span=SPAN[weapon][slot-1];
        // The usable region follows the player's FOV and aspect ratio. Remote
        // attacks remain legible without occupying the local aiming window.
        double fraction=first?.57+.24*CelestialStage.ramp(2.7,6.7,distance):.815;
        if(!hero)fraction*=.87;
        if(weapon==1 && (slot==1 || slot==8 || slot==10))fraction*=.89;
        double cap=distance*fraction/(max(y,x*1.54)*span);
        double minimum=(first?.23:.36)*min(1.0,2.24/span);
        cap=max(minimum,cap);
        if(raw<.88*cap)return raw;
        // A smooth minimum avoids visible changes of speed during a lunge.
        double mix=max(0,.24*cap-abs(raw-cap));
        return min(raw,cap)-mix*mix/(.96*cap);
    }
}
