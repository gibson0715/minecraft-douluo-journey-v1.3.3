package com.douluo.ui;

/** The duel and the practice screen share exactly the same input windows (one tick = 50 ms). */
public final class GuardRules {
    public static final int PARRY_TICKS=4, EVADE_TICKS=6, PARRY_COOLDOWN=12, SURGE=100;
    public static final int REARM=2, PRECISE_EVADE=3, RIPOSTE=32, STEP=18, KEEPALIVE=10;
    public static final int NORMAL=0, RED=1, BLUE=2, YELLOW=3;
    public static final String[] LABEL={"普攻","红 · 闪避","蓝 · 回魂","黄 · 防御"};
    public static final int[] COLOR={0xEDF4FC,0xFF364C,0x59B4FF,0xFFCC49};
    public enum Result { HIT, DODGE, BLOCK, PARRY }

    /** Only a real rising edge arms precision. A held-key heartbeat can refresh plain guard only. */
    public static final class Window {
        private int holdUntil,precisionUntil,rearmAt;
        private boolean pressed;
        public boolean up(int tick){return holdUntil>tick;}
        public boolean fresh(int tick){return up(tick) && tick<precisionUntil;}
        public int waitTicks(int tick){return Math.max(0,rearmAt-tick);}
        public void press(int tick){
            if(pressed && up(tick)){hold(tick);return;}
            pressed=true;
            if(tick>=rearmAt){precisionUntil=tick+PARRY_TICKS;rearmAt=tick+PARRY_COOLDOWN;}
            holdUntil=tick+KEEPALIVE;
        }
        public void hold(int tick){
            if(!pressed)precisionUntil=0;
            pressed=true;
            holdUntil=tick+KEEPALIVE;
        }
        public void release(int tick){
            pressed=false;
            holdUntil=Math.min(holdUntil,precisionUntil);
        }
        public void cancel(){pressed=false;holdUntil=precisionUntil=0;}
        public Result resolve(int tick,int kind,boolean evade,boolean front,boolean ordinaryShield){
            Result value=decide(kind,evade,front,up(tick)||ordinaryShield,fresh(tick));
            if(value==Result.PARRY){
                // One edge buys one perfect contact only. The next attack still needs a new edge.
                precisionUntil=0;rearmAt=tick+REARM;
                if(!pressed)holdUntil=0;
            }
            return value;
        }
    }
    public static boolean facing(double dot){return dot>=.2588190451;}
    public static boolean preciseEvade(int age,int kind){return kind==RED && age>=0 && age<PRECISE_EVADE;}
    public static Result decide(int kind,boolean dodge,boolean frontal,boolean guarding,boolean fresh) {
        if(dodge)return Result.DODGE;
        if(!frontal || !guarding || kind==RED)return Result.HIT;
        return fresh?Result.PARRY:Result.BLOCK;
    }
    public static double fraction(Result result,int kind){
        return switch(result){
            case BLOCK -> kind==YELLOW?.12:.20;
            case PARRY,DODGE -> 0;
            case HIT -> 1;
        };
    }
    public static String feedback(Result r,int kind) {
        return switch(r){
            case DODGE -> "避开";
            case PARRY -> kind==BLUE?"蓝招借力  ·  回魂 ×2  ·  可侧步反击":"弹刀  ·  回魂 ×2 五秒  ·  反击强化";
            case BLOCK -> "正面防御";
            case HIT -> kind==RED?"红招命中  ·  闪避或走出范围":"受击  ·  面向来招防御";
        };
    }
    private GuardRules(){}
}
