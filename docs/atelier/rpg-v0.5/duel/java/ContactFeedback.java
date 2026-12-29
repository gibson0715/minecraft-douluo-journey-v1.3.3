package study;

import com.douluo.ui.GuardRules.Result;
import java.util.*;

/**
 * Demonstrates how presentation consumes a resolved match result.
 * Intentionally has no mutation path into a player's inventory, combat or input.
 * The caller owns play-out. This class must never call GuardRules.Window.resolve().
 */
public final class ContactFeedback {
    private ContactFeedback() {}
    public enum Material { FLESH, ARMOR, WEAPON, OTHER }
    public record V(double x,double y,double z) {
        public V { if (!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)) throw new IllegalArgumentException("non-finite point"); }
        V add(V b){return new V(x+b.x,y+b.y,z+b.z);}
        V sub(V b){return new V(x-b.x,y-b.y,z-b.z);}
        V mul(double f){return new V(x*f,y*f,z*f);}
        double dot(V b){return x*b.x+y*b.y+z*b.z;}
        double length2(){return dot(this);}
    }
    public record Segment(V heel,V tip) {
        public Segment { Objects.requireNonNull(heel); Objects.requireNonNull(tip); }
        V on(double t){return heel.add(tip.sub(heel).mul(t));}
    }
    /** start/end are deliberately excluded from identity. Retransmission must keep this id. */
    public record Key(UUID encounter, UUID attacker, long cast, int pulse, UUID receiver) {
        public Key { Objects.requireNonNull(encounter); Objects.requireNonNull(attacker); Objects.requireNonNull(receiver); }
    }
    public record Receipt(Key id, long serverTick, Result decision, boolean direct,
                          Material material, int motion, V fallback) {
        public Receipt {
            Objects.requireNonNull(id); Objects.requireNonNull(decision);
            Objects.requireNonNull(material); Objects.requireNonNull(fallback);
            if(motion<0 || motion>2)throw new IllegalArgumentException("the study supports three authored contacts only");
        }
    }
    public record Cue(String sample,int phase,double localHoldMs,boolean metal,boolean countered,V at) {}
    static double sat(double t){return Math.max(0,Math.min(1,t));}
    /** Exclude the guard, pommel and hands from both segments before calling. */
    public static Optional<V> cross(Segment a,Segment b,double epsilon) {
        if(a==null||b==null||!Double.isFinite(epsilon)||epsilon<0)return Optional.empty();
        V u=a.tip.sub(a.heel),v=b.tip.sub(b.heel),w=a.heel.sub(b.heel);
        double A=u.dot(u),B=u.dot(v),C=v.dot(v),D=u.dot(w),E=v.dot(w);
        if(A<1e-10||C<1e-10)return Optional.empty();
        double det=A*C-B*B;
        double s=det>1e-9*A*C?sat((B*E-C*D)/det):0;
        double t=(B*s+E)/C;
        if(t<0){ t=0; s=sat(-D/A); }
        else if(t>1){ t=1; s=sat((B-D)/A); }
        V p=a.on(s),q=b.on(t);
        if(p.sub(q).length2()>epsilon*epsilon+1e-12)return Optional.empty();
        return Optional.of(p.add(q).mul(.5));
    }
    /**
     * Pure cue selection for the sword example. Physical damage feedback is never
     * reconstructed from mere sprite overlap or a generic status animation.
     * The caller dispatches only matching combat pairs and physical weapon families.
     */
    public static Optional<Cue> cue(Receipt r, Segment a, Segment b) {
        if(!r.direct || r.decision==Result.DODGE)return Optional.empty();
        int j=r.motion;
        if(r.decision==Result.PARRY || r.decision==Result.BLOCK){
            if(r.material!=Material.WEAPON)return Optional.empty();
            boolean parry=r.decision==Result.PARRY;
            V anchor=cross(a,b,.09).orElse(r.fallback);
            double ms=new double[]{39.5,48,68}[j]*(parry?1:1.1);
            return Optional.of(new Cue((parry?"parry":"catch")+(j+1),j,ms,true,parry,anchor));
        }
        if(r.material!=Material.FLESH && r.material!=Material.ARMOR)return Optional.empty();
        boolean iron=r.material==Material.ARMOR;
        return Optional.of(new Cue((iron?"iron":"flesh")+(j+1),j,
            new double[]{55,70,90}[j]*(iron?.86:1),iron,false,r.fallback));
    }
    /**
     * One inbox per world/connection, called on a single client thread.
     * now is the estimated server tick in that world. The sample does not implement clock sync.
     * Fail closed for new cosmetic events if saturated. Never replay old ones to free space.
     */
    public static final class Inbox {
        private final Map<Key,Long> seen=new HashMap<>();
        public Optional<Cue> accept(Receipt r,long now,Segment a,Segment b) {
            if(r.serverTick<now-20||r.serverTick>now+2)return Optional.empty();
            seen.entrySet().removeIf(x->x.getValue()<now-20);
            if(seen.containsKey(r.id)||seen.size()>=2048)return Optional.empty();
            seen.put(r.id,r.serverTick);
            return cue(r,a,b);
        }
        public void clear(){seen.clear();}
    }
    /** Use time from an animation clock, not a wall-clock thread sleep or a server tick change. */
    public static double poseTimeMs(double elapsed,double hold,double recoverEnd,double give) {
        if(elapsed<0||hold<=0||elapsed>=recoverEnd)return elapsed;
        if(hold>=recoverEnd)throw new IllegalArgumentException("no time to recover");
        give=sat(give);
        if(elapsed<hold)return elapsed*give;
        double u=(elapsed-hold)/(recoverEnd-hold);
        return elapsed-(1-give)*(1-u)*(1-u)*(hold*(1+2*u)+(recoverEnd-hold)*u);
    }
}
