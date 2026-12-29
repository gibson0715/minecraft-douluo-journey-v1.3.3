package study;

import java.util.OptionalDouble;
import static study.RingGuide.*;

/**
 * R252 and R253. Read-only presentation target, evaluated after the logical snapshot.
 * No item operations and no combat timer. R254-256 wrist transitions are handled by WearGuide.
 */
public final class CombatRingGuide {
    private CombatRingGuide() {}
    public enum Size { BASE_SEQUENCE, FULL, MINI }
    public record Plan(Phase phase, Path path, Dock anchor, Size size, boolean guideBeam) {}

    /**
     * travelling means the ring is actually catching up, not just that the owner moved.
     * folding belongs to this particular ring and is cleared when its return completes.
     * RingGuide calculates the route threshold from the remaining length, not camera distance.
     */
    public static Plan plan(double tick, Timeline timeline, Snapshot who, OptionalDouble remaining,
                            Space clear, boolean combat, boolean travelling, boolean folding) {
        View base = view(tick, timeline, who, remaining, clear);
        // Never replace a pending rise, a foreign ring, a revoked slot or a stow with a follower.
        if (base.phase() != Phase.FOLLOW)
            return new Plan(base.phase(), base.path(), null, Size.BASE_SEQUENCE, false);
        if (base.path() == Path.WAIT_VALID_TRACE)
            return new Plan(Phase.FOLLOW, base.path(), null, combat ? Size.MINI : Size.BASE_SEQUENCE, false);
        boolean small = combat || base.dock() == Dock.SMALL;
        Path selected = folding ? Path.FOLD_HOME : base.path();
        // This flag only gates the optional trail. It cannot suppress the spinning ring or return spark.
        boolean beam = !combat && travelling && selected == Path.CONTINUE && remaining.orElse(0) > 0;
        return new Plan(Phase.FOLLOW, selected, small ? Dock.SMALL : base.dock(),
                        small ? Size.MINI : Size.FULL, beam);
    }
}
