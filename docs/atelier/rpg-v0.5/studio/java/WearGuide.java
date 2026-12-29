package study;

import java.util.Objects;

/** R254-256. A small policy example, independent of packets, inventory, pose math and rendering.
 * Create one instance per authorized follow session. Invalidate it when that session ends.
 * Process equivalent server actions on its main thread. Caller validates sender and ownership.
 */
public final class WearGuide {
    public record Link(String owner, String ring, long generation) {
        public Link {
            if(owner==null||owner.isBlank()||ring==null||ring.isBlank()||generation<1)
                throw new IllegalArgumentException("missing session identity");
        }
    }
    public record Request(Link link,long number,boolean wrist) {}
    public record Frame(boolean reached,boolean handBusy,boolean chained,boolean combat,boolean tight) {}
    public enum Form { NONE, FOLLOW, MINI, WRIST }
    public enum Pending { NONE, ARRIVAL, RECOVERY }
    public record State(Form form,Pending waitFor,boolean requested,long applied) {}
    public static final class Input {
        private final Link link;
        private boolean wasDown,desired;
        private long serial;
        public Input(Link link, boolean desired, long lastSerial) {
            this.link=Objects.requireNonNull(link);
            this.desired=desired;serial=lastSerial;
        }
        /** Call on every down and up edge, including swallowed chat / rebind inputs. */
        public Request poll(boolean down,boolean menuOrRebinding) {
            boolean rising=down&&!wasDown;
            wasDown=down;
            if(!rising||menuOrRebinding)return null;
            desired=!desired;
            return new Request(link,++serial,desired);
        }
    }
    private final Link link;
    private boolean live=true,desired=false,worn=false;
    private long serial=0;
    public WearGuide(Link link){this.link=Objects.requireNonNull(link);}
    public boolean accept(String sender, Request r){
        if(!live||r==null||!link.owner().equals(sender)||!link.equals(r.link())||r.number()<=serial)return false;
        serial=r.number();desired=r.wrist();return true;
    }
    public void close(){live=false;desired=false;worn=false;}
    /** Resolve after processing accepted combo inputs. Reached is owned by the route logic,
     * never by checking a screen-space distance or counting how many frames were drawn. */
    public State settle(Frame f){
        if(!live)return new State(Form.NONE,Pending.NONE,false,serial);
        Pending wait=Pending.NONE;
        if(!desired)worn=false;
        else if(!worn){
            if(!f.reached())wait=Pending.ARRIVAL;
            else if(f.handBusy()||f.chained())wait=Pending.RECOVERY;
            else worn=true;
        }
        Form display=worn?Form.WRIST:(f.combat()||f.tight()?Form.MINI:Form.FOLLOW);
        return new State(display,wait,desired,serial);
    }
}
