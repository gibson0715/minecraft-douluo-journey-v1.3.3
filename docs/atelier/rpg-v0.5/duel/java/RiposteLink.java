package study;

import static study.SecondBeat.Outcome.FRONT;

/**
 * R281-284. One per controlled fighter and combat session. Pure Java 17 example.
 * Classify only the Seven-Kill Sword front counter. Never infer contact from VFX.
 * A trusted game-thread caller supplies the outcome after the full strike is resolved.
 * This class emits one next-step request. It never applies damage or calls request().
 */
public final class RiposteLink {
    public enum Contact { ACCEPTED, MISSED, REBOUNDED, CANCELLED }
    public enum Step {
        NONE(0), PLAIN(1), RETURN(2);
        public final int number;
        Step(int value) { number=value; }
    }

    private long current=-1, latestInput=-1, resolvedAt, canStart, ends, lastTick;
    private boolean waiting, held, queued;
    private Step selected=Step.NONE;

    // R283-284. One tracked dodge for this counter. A rejected linkage never disables actual dodge.
    // Only the server motor confirming an accepted lateral movement may open this branch.
    private boolean bounced, inMotion, moved;
    private long motionId;
    public enum Landing { FRONT, SIDE, INVALID }
    public boolean beginLateral(long event, long move, long now) {
        if (event!=current || move<0 || now<lastTick || !bounced || waiting || moved || queued) return false;
        if (now>=ends) { cancel(); return false; }
        lastTick=now;
        motionId=move;
        inMotion=moved=true;
        // Until the actual landing is known, only an input edge can be buffered.
        selected=Step.NONE;
        return true;
    }
    /** Resolve once after server collision, before activation. A wall is FRONT, a despawn is INVALID. */
    public boolean finishLateral(long event, long move, long now, Landing landing) {
        if (event!=current || !inMotion || move!=motionId || now<lastTick) return false;
        lastTick=now;
        if (landing==null || landing==Landing.INVALID || now>=ends) { cancel(); return false; }
        inMotion=false;
        selected=landing==Landing.SIDE?Step.RETURN:Step.PLAIN;
        return true;
    }

    /** event and input sequence must increase across this fighter's session. */
    public boolean begin(long event, SecondBeat.Outcome chosen, boolean isSevenKill,
                         long time, long acceptedAttackSequence, boolean physicalDown) {
        if (chosen!=FRONT || !isSevenKill || event<=current || time<lastTick
                || acceptedAttackSequence<=latestInput) return false;
        cancel();
        current=event;
        latestInput=acceptedAttackSequence;
        lastTick=time;
        held=physicalDown;
        waiting=true;
        return true;
    }
    /** Apply once at resolution, even if no enemy was found. Never for a cancelled swing. */
    public boolean resolve(long event, Contact result, long now, long unlock, long expiry) {
        if (event!=current || !waiting || now<lastTick) return false;
        lastTick=now;
        waiting=false;
        if (result==null || result==Contact.CANCELLED || expiry<=Math.max(now,unlock)) {
            cancel();
            return false;
        }
        bounced=result==Contact.REBOUNDED;
        resolvedAt=now;
        canStart=Math.max(now,unlock);
        ends=expiry;
        selected=result==Contact.ACCEPTED?Step.RETURN:Step.PLAIN;
        return true;
    }
    /** Raw input transitions must include releases, even during windup. */
    public boolean edge(long event, long seq, long now, boolean down) {
        if (event!=current || seq<=latestInput || now<lastTick) return false;
        latestInput=seq;
        lastTick=now;
        boolean click=down&&!held;
        held=down;
        if(waiting || (selected==Step.NONE&&!inMotion) || !click || queued || now<resolvedAt) return false;
        if(now>=ends) {cancel(); return false;}
        queued=true;
        return true;
    }
    /** Pass true only if weapon, world and control state still match. */
    public Step take(long event, long now, boolean stillValid) {
        if(event!=current || now<lastTick) return Step.NONE;
        lastTick=now;
        if(!stillValid || (!waiting && now>=ends)) {cancel(); return Step.NONE;}
        if(waiting || inMotion || !queued || now<canStart || selected==Step.NONE) return Step.NONE;
        Step out=selected;
        cancel();
        return out;
    }
    public void cancel(){
        waiting=false;held=false;queued=false;selected=Step.NONE;
        moved=inMotion=bounced=false;motionId=-1;
    }
}
