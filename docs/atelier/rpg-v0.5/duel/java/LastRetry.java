package study;

import study.PivotContact.Plate;
import study.PivotContact.Result;
import study.RiposteLink.Landing;
import study.RiposteLink.Step;

/**
 * R287-R290. Single-server-thread illustration, one instance per confirmed seven-sword
 * riposte chain in a specific encounter for one player, one weapon and one original target.
 * Use only when the first counter actually bounced on hard armor and the first
 * lateral RETURN was issued by RiposteLink. Movement/clock/source checks belong to the host.
 * Never construct a replacement instance on a retry or reset a normal combo globally.
 */
public final class LastRetry {
    public enum Phase { FIRST_RETURN, AGAIN, AIR, LANDED, SWING, NEXT, ENDED }
    public enum Request { NONE, PLAIN, RETRY_RETURN, CUT_MOON }
    private final long firstReturn;
    private long lastSeq, move=-1, issued=-1;
    private boolean buffered;
    private Request after=Request.NONE;
    private Phase phase=Phase.FIRST_RETURN;
    private int rebounds=1;
    public LastRetry(long counter, long firstReturn, long lastAcceptedTap) {
        if(counter<0 || firstReturn<=counter || lastAcceptedTap<0) throw new IllegalArgumentException();
        this.firstReturn=firstReturn;
        this.lastSeq=lastAcceptedTap;
    }
    public Phase phase(){return phase;}
    public int rebounds(){return rebounds;}
    /** Only accept a final authoritative result. Never count block VFX or a contact callback twice. */
    public boolean confirmFirstReturn(long id, Result result){
        if(phase!=Phase.FIRST_RETURN || id!=firstReturn || result==null || result.swingId()!=id || result.step()!=Step.RETURN)return false;
        if(!result.recoil() || result.contact()!=Plate.HARD){cancel();return false;}
        rebounds=2;
        phase=Phase.AGAIN;
        return true;
    }
    /** Host already authorized and paid for this second sidestep. */
    public boolean begin(long motion){
        if(phase!=Phase.AGAIN||motion<0||buffered)return false;
        move=motion;phase=Phase.AIR;return true;
    }
    public boolean land(long motion, Landing at){
        if(phase!=Phase.AIR||motion!=move)return false;
        if(at==null||at==Landing.INVALID){cancel();return false;}
        phase=Phase.LANDED;
        after=at==Landing.SIDE?Request.RETRY_RETURN:Request.PLAIN;
        return true;
    }
    /** One new, completed attack tap. Consume the original edge sequence even on rejection.
     * In SWING this reserves an input only, never a target, damage or next move.
     * The host keeps input identifiers monotonic even when switching back to normal attacks. */
    public boolean tap(long sequence){
        if(sequence<=lastSeq)return false;
        lastSeq=sequence;
        if(buffered || (phase!=Phase.AGAIN&&phase!=Phase.AIR&&phase!=Phase.LANDED&&phase!=Phase.SWING&&phase!=Phase.NEXT))return false;
        buffered=true;return true;
    }
    /** Call only when the ordinary attack can really start. No action is performed by this example. */
    public Request take(long attackId){
        if(!buffered||attackId<=Math.max(firstReturn,issued))return Request.NONE;
        if(phase==Phase.AGAIN){cancel();return Request.PLAIN;}
        if(phase!=Phase.LANDED&&phase!=Phase.NEXT)return Request.NONE;
        Request next=after;
        if(next==Request.RETRY_RETURN){
            buffered=false;issued=attackId;phase=Phase.SWING;after=Request.NONE;
        }else cancel();
        return next;
    }
    /** Only the direct result of THIS retry can unlock the finisher. Do not pass the prior hit,
     * a selected target, secondary particles, a neighboring crack or an elemental proc.
     * Report MISS only when the last active swept interval has been checked. A wind-up frame
     * or partial interval with no hit is not a miss. An old tap cannot trigger a fresh stab. */
    public boolean finish(long id,Result result){
        if(phase!=Phase.SWING||id!=issued||result==null||result.swingId()!=id||result.step()!=Step.RETURN||result.contact()==null)return false;
        switch(result.contact()){
            case HARD -> {rebounds=3;cancel();}
            case MISS -> cancel();
            case OPEN_CRACK, COAT -> {
                after=result.contact()==Plate.OPEN_CRACK?Request.CUT_MOON:Request.PLAIN;
                phase=Phase.NEXT;
            }
        }
        return true;
    }
    /** Call on ordinary timeout, rolling back an invalid dodge, entity replacement, death or disconnect.
     * Next ordinary taps are handled outside this exhausted branch. This never consumes a dodge. */
    public void cancel(){phase=Phase.ENDED;buffered=false;after=Request.NONE;}
}
