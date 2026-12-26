package com.douluo.ui;

import static java.lang.Math.*;

/** Animation clocks in ticks. No colour, quality, combat or absorption cost here. */
public final class RingTiming {
    /** queued includes key-down followed by key-up between two client ticks. */
    public static boolean tapped(boolean queued,boolean down,boolean wasDown){
        return !wasDown && (queued || down);
    }

    public static final int GATHER=4, SLOTS=10;
    public static final double FREE_GATHER=4.;
    public static final int UNKNOWN=100;
    private RingTiming(){}
    // Continuous at the million-year boundary. Even custom ages remain slower
    // than younger rings but finish before the bestowed ring.
    private static double ageScale(int years){
        double x=log10(years>0?years:UNKNOWN);
        return x<=6?x:6+.72*(-expm1(-(x-6)/.72));
    }
    public static double loose(int years){
        double x=ageScale(years);
        return 11.6+5*x+.84*x*x;
    }
    public static double worn(int years,boolean bestowed){
        double x=ageScale(years);
        return bestowed?35.:9+2.18*x+.103*x*x;
    }
    public static double pull(int years,boolean bestowed){
        return bestowed?49.:14+4*ageScale(years);
    }
    public static double ease(double t){t=max(0,min(1,t));return t*t*(3-2*t);}
    public static double height(double start,double stop,double ticks,int years){
        return start+(stop-start)*ease((ticks-FREE_GATHER)/loose(years));
    }

    /** Once revealed every passive ring shares a plane, including the outermost ring.
     * Interruptions collapse the whole nest within five ticks without replaying it. */
    public static double plane(int index,double t,double age,double travel,double finish,
                               double interruptedFor,boolean firstPerson,boolean combat,double impulse){
        double rest=firstPerson?.060:combat?.068:.132+.012*sin(t*.081);
        double cut=interruptedFor<0?0:ease(interruptedFor/5.);
        double lift=ease(age/travel);
        double intro=(1-ease(finish/24))*(1-cut);
        double above=firstPerson?0:lift*(.17+.166*index+(.021+.003*index)*sin(t*.092-index*.52))*intro;
        double common=.018+(rest-.018)*(lift+(1-lift)*cut);
        return common+above+impulse*(firstPerson?.04:combat?.23:.58);
    }
    // Stack depth <= 10. Each beat is set by the ring actually rising before it.
    public static double plan(int[] years,int count,boolean bestowed,double[] onset,double[] travel){
        if(count<0 || count>SLOTS || onset.length<count || travel.length<count)throw new IllegalArgumentException();
        return planAt(years,0,count,bestowed,GATHER,onset,travel);
    }
    private static double planAt(int[] years,int i,int n,boolean god,double start,double[] onset,double[] travel){
        if(i>=n)return 0;
        int year=i<years.length?years[i]:UNKNOWN;
        boolean blessing=god && i==9;
        onset[i]=start;
        travel[i]=worn(year,blessing);
        double next=start+4.5+.77*ageScale(year);
        if(i+1<n){
            int following=i+1<years.length?years[i+1]:UNKNOWN;
            // A short rise behind a very ancient ring may not overtake the crest.
            next=max(next,start+travel[i]+2.5-worn(following,god && i+1==9));
        }
        return max(start+travel[i],planAt(years,i+1,n,god,next,onset,travel));
    }
}
