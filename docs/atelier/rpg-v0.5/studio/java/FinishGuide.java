package study;
import java.util.*;

/**
 * R206-R243. A pure Java 17 presentation example. No Minecraft calls, ticking,
 * health writes, input, network IO, actors, drops, sound files or timers.
 * Lifetime is one encounter. Feed ordered, final authoritative receipts, never
 * predictions. An incarnation changes on each respawn and phase transition.
 */
public final class FinishGuide {
    public enum Contact { MISS, SHIELD_ONLY, ARMOR_ONLY, BODY }
    public enum Victim { FLESH, ROCK, ICE, CONSTRUCT, PLAYER }
    public enum Result { CONTINUE, SAVED, PHASE, DOWN, RETREAT, BOSS_END, KILL }
    public enum Form { EDGE, STAB, CLAW, HAMMER, STRIKE, ARC, FIRE, FROST, POISON, WATER, PRESSURE, OTHER }
    public enum Route { NONE, SURFACE, HIT, KEEP_BODY, PHASE_CHANGE, WARD_CG, EXECUTION, CARRY, DISSOLVE }
    public enum Shape { INTACT, TWO_MASSES, TWO_WITH_CHIPS, CROSS_CUT, FRACTURE, MATERIAL_BREAK }
    public enum Mist { OFF, WISP, PLUME, SECONDARY }
    public enum Rhythm { BASE, SNAP, COMPRESS, SNAP_THEN_BREAK }
    public enum Ash { NONE, CUT_EDGE, CHARRED, AFTER_BOUNCE, MATERIAL_EDGE }
    /** target identity within this encounter, including a unique lifetime */
    public record Life(String target, long incarnation) {}
    /** cast IDs may be local to an actor. A delayed source gets its own cause. */
    public record Action(String actor, long cast, String cause) {}
    public record Receipt(long sequence, Life life, Action action, int pass,
            Contact contact, Victim victim, Result result, Form form,
            boolean crit, boolean brokeNow, boolean airborneDrop,
            boolean attachedLightning, boolean independentDamage) {}
    public record Options(boolean blood, boolean fragmentation) {}
    public record Plan(Route route, Form form, Shape shape, Rhythm rhythm,
            Mist mist, Ash ash, List<Integer> cutPasses, boolean accentArc) {
        static Plan quiet(Route r, Form k) {
            return new Plan(r,k,Shape.INTACT,Rhythm.BASE,Mist.OFF,Ash.NONE,List.of(),false);
        }
    }
    private record CastTarget(Action action, Life life) {}
    private record DropKey(Life life, long sequence) {}
    private final Map<CastTarget, LinkedHashSet<Integer>> slashes = new HashMap<>();
    private final Set<Life> ended = new HashSet<>();
    private final Map<DropKey, Receipt> pending = new HashMap<>();
    private final Map<Life,Long> last = new HashMap<>();

    // One ordered, deduplicated logical receipt per target and pass.
    // Out-of-order transport must be resolved before this point.
    public Plan accept(Receipt x, Options prefs) {
        if(ended.contains(x.life) || x.sequence<=last.getOrDefault(x.life,Long.MIN_VALUE))
            return Plan.quiet(Route.NONE,x.form);
        last.put(x.life,x.sequence);
        if(x.contact==Contact.MISS)return Plan.quiet(Route.NONE,x.form);
        if(x.result==Result.PHASE||x.result==Result.RETREAT||x.result==Result.BOSS_END){
            ended.add(x.life);
            return Plan.quiet(x.result==Result.PHASE?Route.PHASE_CHANGE:
                    x.result==Result.RETREAT?Route.WARD_CG:Route.EXECUTION,x.form);
        }
        if(x.contact!=Contact.BODY)return Plan.quiet(Route.SURFACE,x.form);
        boolean blade=x.form==Form.EDGE && !x.independentDamage;
        if(blade)slashes.computeIfAbsent(new CastTarget(x.action,x.life),
                k->new LinkedHashSet<>()).add(x.pass);
        if(x.result==Result.CONTINUE || x.result==Result.SAVED || x.result==Result.DOWN)
            return Plan.quiet(x.result==Result.CONTINUE?Route.HIT:Route.KEEP_BODY,x.form);
        // The encounter service has already resolved all phase gates and survival effects.
        ended.add(x.life);
        if(x.victim==Victim.PLAYER)return Plan.quiet(Route.KEEP_BODY,x.form);
        if(x.airborneDrop && blade) {
            pending.put(new DropKey(x.life,x.sequence),x);
            return Plan.quiet(Route.CARRY,x.form);
        }
        return finish(x,prefs);
    }
    /** Called only after confirmed floor contact for the same lethal receipt. */
    public Optional<Plan> land(Life life,long sequence,Options now) {
        var x=pending.remove(new DropKey(life,sequence));
        return x==null?Optional.empty():Optional.of(finish(x,now));
    }
    private Plan finish(Receipt x, Options prefs) {
        boolean organic=x.victim==Victim.FLESH;
        boolean hard=x.crit||x.brokeNow;
        Rhythm rhythm=x.crit&&x.brokeNow?Rhythm.SNAP_THEN_BREAK:
            x.brokeNow?Rhythm.COMPRESS:x.crit?Rhythm.SNAP:Rhythm.BASE;
        List<Integer> passes=(x.form==Form.EDGE&&!x.independentDamage)
                ?List.copyOf(slashes.getOrDefault(new CastTarget(x.action,x.life),
                    new LinkedHashSet<>())):List.of();
        Mist mist=!prefs.blood||!organic?Mist.OFF:x.form==Form.ARC?Mist.SECONDARY:
                hard?Mist.PLUME:Mist.WISP;
        Shape shape;
        if(!prefs.fragmentation)shape=Shape.INTACT;
        else if(!organic)shape=Shape.MATERIAL_BREAK;
        else if(passes.size()>1)shape=Shape.CROSS_CUT;
        else if(passes.size()==1)shape=hard?Shape.TWO_WITH_CHIPS:Shape.TWO_MASSES;
        else if(x.form==Form.HAMMER||x.form==Form.ARC)shape=Shape.FRACTURE;
        else shape=Shape.INTACT; // neutral until a material-specific artist hook exists
        Ash ash=!passes.isEmpty()&&organic?Ash.CUT_EDGE:
                x.form==Form.ARC||x.form==Form.FIRE?Ash.CHARRED:
                x.form==Form.HAMMER?Ash.AFTER_BOUNCE:Ash.MATERIAL_EDGE;
        return new Plan(Route.DISSOLVE,x.form,shape,rhythm,mist,ash,passes,
                x.attachedLightning && !x.independentDamage && x.form!=Form.ARC);
    }
    /** Release finished casts only after every pending landing referencing them. */
    public void retire(Action a) {
        slashes.keySet().removeIf(k->k.action.equals(a) &&
            pending.values().stream().noneMatch(x->x.action.equals(a)&&x.life.equals(k.life)));
    }
    public void endEncounter(){
        last.clear();ended.clear();pending.clear();slashes.clear();
    }
    public record View(String target, double distance, double angle, boolean visible) {}
    /** Cosmetic detail only. Do not use this to filter receipts or damage. */
    public static List<String> detailed(Collection<View> views) {
        var ok=views.stream().filter(v->v.visible && Double.isFinite(v.distance)
             && v.distance>=0 && Double.isFinite(v.angle)).toList();
        var a=ok.stream().min(Comparator.comparingDouble(View::distance).thenComparing(View::target));
        if(a.isEmpty())return List.of();
        var first=a.get().target;
        var b=ok.stream().filter(v->!v.target.equals(first)).min(
             Comparator.<View>comparingDouble(v->Math.abs(v.angle)).thenComparing(View::target));
        return b.isPresent()?List.of(first,b.get().target):List.of(first);
    }
}
