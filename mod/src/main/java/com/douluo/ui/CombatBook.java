package com.douluo.ui;

import com.google.gson.Gson;

import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/** Same immutable input for server hit tests, HUD, telegraphs and resource validation. */
public final class CombatBook {
    public record Area(String shape, double radius, double reach, double halfWidth,
                       double length, double angleDeg, double jumpRadius) {
        public boolean line() { return shape.equals("线") || shape.equals("突"); }
        public boolean ground() { return shape.equals("点"); }
        public boolean travel() { return line() || ground() || shape.equals("锁") || shape.equals("链"); }
        public double extent() { return Math.max(length,Math.max(radius,reach)); }
    }
    public record Budget(int perHit,int hits,int intervalTicks,int dotPerSecond,int dotSeconds) {
        public int full() { return perHit * hits + dotPerSecond * dotSeconds; }
    }
    public record Skill(String id,int slot,String name,Budget damage,int echo,int mp,int cdTicks,
                        int startupTicks,Area geometry,int targetCap,int secondaryPct,String effects) {}
    public record Basic(int base,int ticks,double reach) {}
    public record Weapon(int wid,String name,int[] colors,Basic basic,Skill[] skills) {
        public boolean support() { return wid>=13 && wid<=15; }
    }
    public record Move(String key,String name,double pct,int hits,int intervalTicks,int cdTicks,
                       double startRange,Area geom,int lockTicks,int endLagTicks,
                       String effects,boolean rageOnly,int totalTicks) {}
    public record Enemy(String id,String name,int refLevel,int hp,int paceTicks,double basicPct,
                        double reach,double speed,int kbResPct,String domainName,double domainRadius,
                        double domainPct,String domainEffect,Move[] moves) {}
    public record TrialScene(String key,int number,String title,String action,String color,int tint,
                             double speed,int endLag,String counters,String tag) {}
    public record Trial(String id,String name,int refLevel,int hp,int paceTicks,double basicPct,
                        double reach,double bigPct,Area geometry,int lockTicks,int cdTicks,
                        boolean survival,TrialScene scene) {
        public String key(){return scene.key;}
        public boolean orca(){return key().equals("trial_11");}
        public boolean bridge(){return scene.tag.equals("dl_hr_active");}
        public boolean arena(){return scene.tag.equals("dl_shalu_fighting");}
        public Enemy enemy(){
            double start=geometry.ground()?geometry.reach:geometry.extent();
            Move special=new Move(key()+"_1",scene.action,bigPct,1,0,cdTicks,start,geometry,
                    lockTicks,scene.endLag,scene.counters,false,lockTicks+scene.endLag);
            return new Enemy(key(),name,refLevel,hp,paceTicks,basicPct,reach,scene.speed,65,
                    orca()?"狂暴水龙卷":"",orca()?8:0,orca()?5.5:0,
                    orca()?"内圈两格半安全":"",new Move[]{special});
        }
    }
    private record Table(double[] referenceDps,Weapon[] weapons,Enemy[] bosses,Trial[] additional) {}
    private static final Map<String,Trial> TRIALS=new HashMap<>();
    public static Trial trial(String key){return TRIALS.get(key);}
    public static java.util.Collection<Trial> trials(){return java.util.Collections.unmodifiableCollection(TRIALS.values());}
    private static final Table DATA;
    private static final Map<String,Enemy> ENEMIES = new HashMap<>();
    static {
        try (var source = new InputStreamReader(Objects.requireNonNull(CombatBook.class
                .getResourceAsStream("/data/douluoui/combat.json")), StandardCharsets.UTF_8)) {
            DATA = new Gson().fromJson(source, Table.class);
        } catch (IOException e) { throw new ExceptionInInitializerError(e); }
        if (DATA.referenceDps.length != 99 || DATA.weapons.length != 16)
            throw new IllegalStateException("Invalid level or spirit table");
        for (int i=1;i<=16;i++) {
            Weapon weapon=weapon(i);
            if (weapon.wid!=i || weapon.skills.length!=10 || weapon.colors.length!=2)
                throw new IllegalStateException("Invalid spirit "+i);
            for(int s=1;s<=10;s++){
                Skill skill=skill(i,s);
                if(skill.slot!=s || !skill.id.equals("w"+i+"_s"+s) || skill.startupTicks<1
                        || skill.mp<1 || skill.cdTicks<1 || skill.geometry==null || skill.targetCap<1)
                    throw new IllegalStateException("Invalid skill "+skill.id);
            }
        }
        for (Enemy enemy: DATA.bosses) {
            if (ENEMIES.putIfAbsent(enemy.id,enemy)!=null || enemy.hp<1)
                throw new IllegalStateException("Invalid encounter "+enemy.id);
        }
        if(DATA.additional.length!=20)throw new IllegalStateException("Invalid trial count");
        for(int i=0;i<DATA.additional.length;i++){
            Trial t=DATA.additional[i];
            if(t.scene.number!=16+i || t.hp<1 || t.lockTicks<10 || t.scene.color.length()!=1 ||
                    !t.key().equals(String.format(java.util.Locale.ROOT,"trial_%02d",i+1)) ||
                    t.geometry.extent()<=0 || t.scene.tag.isBlank() || t.bigPct<=0 ||
                    TRIALS.putIfAbsent(t.key(),t)!=null || ENEMIES.putIfAbsent(t.key(),t.enemy())!=null)
                throw new IllegalStateException("Invalid trial "+t.id);
        }
    }

    private CombatBook() {}
    public static boolean unlocked(int slot,int rings,int seventh,int divine){
        return slot>=1 && slot<=10 && rings>=Math.min(9,slot)
                && (slot!=7 || seventh>0) && (slot!=10 || divine==1);
    }
    public static Weapon weapon(int wid) { return DATA.weapons[wid-1]; }
    public static Skill skill(int wid,int slot) { return weapon(wid).skills[slot-1]; }
    public static Enemy enemy(String key) { return ENEMIES.get(key); }
    public static double dps(int level) { return DATA.referenceDps[Math.min(99,Math.max(1,level))-1]; }
    public static int bossHp(Enemy enemy,int level,int party,int supports) {
        int n=Math.max(1,Math.min(8,party));
        double scale=1+.70*(n-1)-.16*Math.min(Math.max(0,supports),n-1);
        return Math.max(1,(int)Math.round(enemy.hp*scale*dps(level)/dps(enemy.refLevel)/10))*10;
    }
    public static double referenceHealth(int level) {
        return 20+.30*level+2.5*Math.min(9,(level-1)/10);
    }
    public static double armor(double rating) {
        double a=Math.max(0,rating);
        return Math.min(.30, a/(80+a));
    }
    public static double incoming(int level,double pct,int phase,double armorRating,double resistance) {
        return referenceHealth(level)*pct*.01*(1+.08*Math.max(0,Math.min(2,phase-1)))
                *(1-armor(armorRating))/(1-armor(.14*level))*(1-Math.min(.40,Math.max(0,resistance)));
    }
}
