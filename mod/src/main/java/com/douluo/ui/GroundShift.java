package com.douluo.ui;

import static java.lang.Math.*;

/** Pure geometry and compatibility rules. The stored names are part of douluo_ground_v2. */
enum GroundShift {
    PIT, CHAR, FROST, RIM, ROOT, SOIL;

    static GroundShift hero(int wid) {
        return switch(wid){
            case 1 -> RIM;
            case 2,3 -> CHAR;
            case 7,14 -> ROOT;
            default -> PIT;
        };
    }

    static GroundShift boss(String id,int action) {
        return switch(id){
            case "titan_ape","tang_hao","tang_chen" -> RIM;
            case "tang_san" -> action==2?RIM:action==3?CHAR:ROOT;
            case "yan","trial_18" -> CHAR;
            case "hu_lie_na" -> action==1?CHAR:PIT;
            case "azure_bull_python" -> action==3?PIT:CHAR;
            case "ice_scorpion" -> FROST;
            case "deep_sea_whale" -> action==5?FROST:PIT;
            case "garden_guardian" -> action==0?PIT:FROST;
            default -> PIT;
        };
    }

    static GroundShift saved(String name) {
        if(name.isEmpty())return PIT; // Original v2 entries only recorded air cuts.
        for(var kind:values())if(kind.name().equals(name))return kind;
        return null;
    }

    boolean coating(){return this==CHAR || this==FROST || this==ROOT;}

    // A new coating can replace another coating. Never change the topology of a live
    // cell or replace a water bridge with a non-water material.
    GroundShift overlap(GroundShift incoming,boolean water) {
        if(this==incoming)return this;
        if(!water && coating() && incoming.coating())return incoming;
        return null;
    }

    static boolean expired(long until,long now) {
        return until<=now || until>now+120;
    }

    GroundShift pattern(double side,double along,double radius,boolean cut,boolean direct){
        double d=hypot(side,along)/radius;
        if(!(d<=1))return null;
        if(direct)return this;
        if(this==PIT)return cut?PIT:null;
        double a=atan2(side,along);
        if(this==RIM){
            // Discontinuous, walkable half-steps. Leave routes between the ridges.
            if(d>=.61 && d<=.96 && abs(sin(3*a+.63))>.46)return RIM;
            return cut && d<.61?PIT:null;
        }
        if(this==FROST)return d<=.76 || cut?FROST:null;
        if(this==ROOT)return d<=.36 || abs(sin(3*a+1.5*d))<.31 || cut && d>.63?ROOT:null;
        // A fissure through the burnt dust retains the original shallow break.
        if(cut && d>.42 && d<.87 && abs(sin(3*a+.29*d))<.34)return PIT;
        return d<.56 || cut?CHAR:null;
    }
}
