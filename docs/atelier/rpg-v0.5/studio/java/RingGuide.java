package study;

import java.util.List;
import java.util.OptionalDouble;
import static java.lang.Math.*;

/**
 * R141 and R244–250. A read-only view, not an item factory. Tick units,
 * gameplay authority and visibility are separate. A real snapshot should also
 * contain dimension, owner, origin, source beast, year, final anchor, revision.
 */
public final class RingGuide {
    private RingGuide(){}
    public enum Claim { UNASSIGNED, ASSIGNED_TO_OTHER, SELF, IN_STORAGE, ABSORBED }
    public enum Phase { NONE, LAST_ASH, INNER, WEAVE, CLOSE, RISE, HOVER, FOLLOW, REQUEST_STOW }
    public enum Path { IDLE, WAIT_VALID_TRACE, CONTINUE, FOLD_HOME }
    public enum Dock { BACK, LEFT, RIGHT, SMALL }
    public record Point(double x,double y,double z) {
        public Point {
            if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z))
                throw new IllegalArgumentException("invalid trace");
        }
        double distance(Point b) { return hypot(hypot(x-b.x,z-b.z),y-b.y); }
    }
    public record Timeline(double endOfBody, double startOfGlyph, double startOfRise, int years) {
        public Timeline {
            if(!Double.isFinite(endOfBody)||!(endOfBody<startOfGlyph&&startOfGlyph<startOfRise)
                    ||!Double.isFinite(startOfRise)||years<1)
                throw new IllegalArgumentException("not a valid ordinary drop timeline");
        }
        public double full() { return startOfRise+looseTicks(years); }
    }
    /** The same logical ID may already occupy the slot on restoration. */
    public record Snapshot(String ring, Claim claim, String slot, boolean allowed, boolean online) {
        public Snapshot {
            if(ring==null||ring.isBlank()||claim==null) throw new IllegalArgumentException();
        }
    }
    /** A side is safe only if a swept path AND the destination are free. */
    public record Space(boolean behind,boolean left,boolean right,Dock current) {}
    public record View(Phase phase,Path path,Dock dock) {}

    // Replaces the equivalent call to RingTiming.loose solely to compile outside the mod.
    public static double looseTicks(int years) {
        if(years<=0) throw new IllegalArgumentException("require an actual assigned year");
        double x=log10(years), a=x<=6?x:6+.72*(-expm1(-(x-6)/.72));
        return 11.6+5*a+.84*a*a;
    }
    /** Caller has already projected the ring onto an ordered valid trail. The final point
     * is the owner's feet, never the display slot. Empty means no reliable measurement. */
    public static OptionalDouble remaining(List<Point> trail,double consumed,boolean sameArea) {
        if(!sameArea||trail==null||trail.isEmpty()||!Double.isFinite(consumed)||consumed<0)
            return OptionalDouble.empty();
        double sum=0,loss=0; // compensated sum to avoid rounding every turn to blocks
        for(int i=0;i<trail.size();i++){
            if(trail.get(i)==null)return OptionalDouble.empty();
            if(i==0)continue;
            double d=trail.get(i-1).distance(trail.get(i))-loss,t=sum+d;
            loss=(t-sum)-d;sum=t;
        }
        if(!Double.isFinite(sum)||consumed>sum+1e-8)return OptionalDouble.empty();
        return OptionalDouble.of(max(0,sum-consumed));
    }
    public static Dock preferred(Space s){
        if(s.behind)return Dock.BACK;
        if(s.left&&s.right&&s.current==Dock.RIGHT)return Dock.RIGHT;
        if(s.left)return Dock.LEFT;
        if(s.right)return Dock.RIGHT;
        return Dock.SMALL;
    }
    private static View still(Phase phase){return new View(phase,Path.IDLE,null);}
    /** Stateless plan per snapshot. A fold in progress must be latched by the renderer
     * and completed once. REQUEST_STOW has no mutation and must be idempotent upstream. */
    public static View view(double t, Timeline z, Snapshot snap, OptionalDouble distance,Space space) {
        if(!Double.isFinite(t))throw new IllegalArgumentException();
        if(z==null||snap==null||snap.claim==Claim.ABSORBED||snap.claim==Claim.IN_STORAGE)
            return still(Phase.NONE);
        boolean mine=snap.claim==Claim.SELF;
        if(mine&&(!snap.online||snap.slot!=null&&!snap.slot.equals(snap.ring)))
            return still(Phase.REQUEST_STOW);
        if(t<z.endOfBody)return still(Phase.NONE);
        if(t<z.startOfGlyph)return still(Phase.LAST_ASH);
        if(t<z.startOfRise){
            double u=(t-z.startOfGlyph)/(z.startOfRise-z.startOfGlyph);
            // Visual bands are tunable, not additional durations or gameplay thresholds.
            return still(u<.29?Phase.INNER:u<.71?Phase.WEAVE:Phase.CLOSE);
        }
        if(t<z.full())return still(Phase.RISE);
        if(!mine||!snap.allowed)return still(Phase.HOVER);
        if(distance.isEmpty()||!Double.isFinite(distance.getAsDouble())||distance.getAsDouble()<0)
            return new View(Phase.FOLLOW,Path.WAIT_VALID_TRACE,null);
        return new View(Phase.FOLLOW,distance.getAsDouble()>24.0?Path.FOLD_HOME:Path.CONTINUE,
                        preferred(space));
    }
}
