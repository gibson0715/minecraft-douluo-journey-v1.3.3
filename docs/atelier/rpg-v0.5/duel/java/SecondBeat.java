package study;

import com.douluo.ui.GuardRules;
import java.util.Objects;
import static com.douluo.ui.GuardRules.Result.PARRY;

/**
 * R278. Sample only. One instance for the current fighter session on the game thread.
 * Consume authoritative, ordered contact notifications. No queued attack field exists.
 * Do not reuse an instance for a different player, encounter or dimension.
 */
public final class SecondBeat {
    public enum Outcome { IGNORE, WAIT, EXPIRED, FRONT, LEFT, RIGHT }
    private long lastEvent = -1, lastEdge = -1, readyAt, endSide, endAll;
    private boolean active, held, maySide;

    // Called only for a confirmed incoming parry. Red precision evasion has its own rule.
    public boolean crossed(long event, long tick, GuardRules.Result result, int kind,
                           boolean heavy, boolean currentPhysicalDown) {
        if (event <= lastEvent || tick < 0 || result != PARRY || kind == GuardRules.RED) return false;
        lastEvent = event;
        held = currentPhysicalDown;
        // These sample markers match the pair of authored clips, not a universal cooldown.
        readyAt = tick + (heavy ? 3L : 2L);
        endSide = tick + GuardRules.STEP;
        endAll = tick + GuardRules.RIPOSTE;
        maySide = kind == GuardRules.BLUE;
        active = true;
        return true;
    }
    /**
     * Pass changes, including up, in session order. Input sequence is monotone for this session.
     * tick must be the trusted decision tick, never a client-supplied timestamp.
     * If an early local press was suppressed, never replay that same edge on a later tick.
     * Check equipped, controllable, alive and not busy before accepting. Consume once.
     */
    public Outcome input(long event, long seq, long tick, boolean down, boolean left, boolean right,
                         boolean canAttack, boolean pathSafe) {
        if (!active || event!=lastEvent || seq<=lastEdge) return Outcome.IGNORE;
        lastEdge=seq;
        boolean rise=down&&!held;
        held=down;
        if (tick>=endAll) {active=false;return Outcome.EXPIRED;}
        if (!rise) return Outcome.IGNORE;
        if (tick<readyAt || !canAttack) return Outcome.WAIT;
        active=false;
        if (!maySide || !pathSafe || left==right || tick>=endSide) return Outcome.FRONT;
        return left ? Outcome.LEFT : Outcome.RIGHT;
    }
    public void close() {active=false;held=false;}

    /** R279. Spawned from the unique accepted hit, never the earlier guard. */
    public static final class DrawOut {
        public enum Mark { NONE, INGRESS, LEAVE }
        private ContactFeedback.Key id;
        private boolean inside;
        public Mark begin(ContactFeedback.Receipt r, boolean frontThrust,
                          boolean critical, boolean broken, boolean fatal, boolean visibleBlood) {
            if (id!=null || !r.direct() || r.decision()!=GuardRules.Result.HIT ||
                    r.material()!=ContactFeedback.Material.FLESH || !frontThrust ||
                    critical || broken || fatal || !visibleBlood) return Mark.NONE;
            id=r.id();inside=true;
            return Mark.INGRESS;
        }
        public Mark sample(ContactFeedback.Key activeHit, boolean touching, boolean stillVisible) {
            if (!inside || !Objects.equals(id,activeHit)) return Mark.NONE;
            if (!stillVisible) {inside=false;return Mark.NONE;}
            if (touching) return Mark.NONE;
            inside=false;
            return Mark.LEAVE;
        }
        public void discard(){inside=false;}
    }
}
