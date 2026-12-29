package study;

import static study.RiposteLink.Landing.*;
import study.FlankTrace.Point;

/**
 * R285 and R286. Server-side reference only, not a mixin or network message.
 * Accept only the result of a confirmed lateral dodge in the same combat encounter.
 * XZ is a horizontal plane in one coordinate frame. If the player rides a moving platform,
 * remove the carrier displacement before supplying actualLateralTravel.
 */
public final class PivotContact {
    private PivotContact() {}
    public record Pose(Point center, Point front) {}

    /** Use a gameplay armor transform at touchdown, not the last rendered pose.
     *  actualLateralTravel is signed displacement along the accepted sidestep,
     *  after collision correction, without knockback or carrier motion.
     *  Prefer the boss region query if it is available. Thresholds only belong to the test rig.
     */
    public static RiposteLink.Landing landing(Pose target, Point player, double actualLateralTravel,
            boolean sameEncounterAndPart, boolean validDodge, double minTravel, double frontCos) {
        if(!sameEncounterAndPart || !validDodge || target==null || player==null
             || target.center()==null || target.front()==null || !player.valid()
             || !target.center().valid() || !target.front().valid() || !Double.isFinite(actualLateralTravel)
             || !(minTravel>0) || !Double.isFinite(minTravel) || !(frontCos>=0 && frontCos<1))return INVALID;
        double x=player.x()-target.center().x(), z=player.z()-target.center().z();
        double fx=target.front().x(), fz=target.front().z();
        double length=Math.hypot(x,z), flength=Math.hypot(fx,fz);
        if(length<1e-6 || flength<1e-6 || !Double.isFinite(length) || !Double.isFinite(flength))return INVALID;
        double facing=x/length*(fx/flength)+z/length*(fz/flength);
        return actualLateralTravel>minTravel && facing<frontCos?SIDE:FRONT;
    }

    // Only for the already resolved, primary blade contact in the whale rehearsal.
    // No target acquisition, health modification or network code lives here.
    public enum Plate { HARD, COAT, OPEN_CRACK, MISS }
    public record Result(long swingId,RiposteLink.Step step,Plate contact,double damage,boolean recoil){}
    public static final class Swing {
        private final long id;
        private final RiposteLink.Step step;
        private final double base;
        private boolean done;
        /** Each swing has its own base value, after all ordinary attack modifiers. */
        public Swing(long id,RiposteLink.Step selected, double plainDamage,double returnDamage) {
            if(id<0 || selected==null || selected==RiposteLink.Step.NONE)
                throw new IllegalArgumentException("invalid next attack");
            this.id=id;
            this.step=selected;
            this.base=selected==RiposteLink.Step.RETURN?returnDamage:plainDamage;
            if(!Double.isFinite(base)||base<0||!Double.isFinite(base*1.3))
                throw new IllegalArgumentException("invalid base damage");
        }
        /** Invoke on the game thread, once the swept blade has contacted or the window has ended.
         *  A single empty frame is not a MISS. Cancelling the encounter discards this instance.
         */
        public Result finish(long expectedSwingId,Plate surface) {
            if(done || expectedSwingId!=id || surface==null)return null;
            done=true;
            double amount=switch(surface){
                case HARD -> base*.10;
                case COAT -> base*.40;
                case OPEN_CRACK -> base*1.30;
                case MISS -> 0;
            };
            return new Result(id,step,surface,amount,surface==Plate.HARD);
        }
    }
}
