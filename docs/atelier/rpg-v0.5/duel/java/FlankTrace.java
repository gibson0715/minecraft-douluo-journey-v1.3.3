package study;

import static study.RiposteLink.Landing.*;

/** Optional rehearsal geometry, not an MC threshold. Use the server's own target region when available. */
public final class FlankTrace {
    public record Point(double x,double z) {
        boolean valid(){return Double.isFinite(x)&&Double.isFinite(z);}
    }
    private FlankTrace(){}
    /**
     * All positions are authoritative. direction is +1 for the training left turn / -1 for right.
     * Start axis goes from the armour anchor to the player on impact. No client yaw is used.
     * Here minSideTravel and maxFrontCos are illustrative, supplied by caller from tuning.
     * Only for a stationary, circular reference target. Boss-local plate transforms take precedence.
     */
    public static RiposteLink.Landing end(Point anchor,Point start,Point stop,int direction,
        boolean sameTarget,boolean validMotion, double minSideTravel, double maxFrontCos) {
        if (!sameTarget||!validMotion||anchor==null||start==null||stop==null||
            !anchor.valid()||!start.valid()||!stop.valid()||(direction!=1&&direction!=-1)||
            !(minSideTravel>0)||!Double.isFinite(minSideTravel)||!(maxFrontCos>=0&&maxFrontCos<1))return INVALID;
        double sx=start.x-anchor.x,sz=start.z-anchor.z,ex=stop.x-anchor.x,ez=stop.z-anchor.z;
        double l=Math.hypot(sx,sz),m=Math.hypot(ex,ez);
        if(!Double.isFinite(l)||!Double.isFinite(m)||l<1e-6||m<1e-6)return INVALID;
        double f=sx/l,r=sz/l;
        double travel=direction*(f*(stop.z-start.z)-r*(stop.x-start.x));
        double cos=f*(ex/m)+r*(ez/m);
        if(!Double.isFinite(travel)||!Double.isFinite(cos))return INVALID;
        return travel>minSideTravel&&cos<maxFrontCos?SIDE:FRONT;
    }
}
