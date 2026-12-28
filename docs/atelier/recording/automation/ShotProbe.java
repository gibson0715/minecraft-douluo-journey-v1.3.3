package example;

import atelier.capture.Recorder;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.LivingEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import java.util.UUID;

/**
 * Optional QA helper. An existing harness supplies an isolated single-player test world,
 * a real target and the cast. This class never teleports, spawns or damages anything.
 * Each instance observes just one attack against one target, on the server thread.
 */
public final class ShotProbe {
    private final ServerPlayerEntity player;
    private final UUID target;
    private final String label;
    private final int start;
    private final float initial;
    private float last;
    private boolean firstDrop;
    private boolean closed;

    /** Call once on the client thread after the test world is stable. */
    public static boolean beginTake(String caseId,boolean side){
        return Recorder.begin(caseId,side?"side":"game");
    }
    /** Call on the client thread after the last recovery frame. */
    public static void endTake(){Recorder.end();}
    private static void note(String mark){
        MinecraftClient.getInstance().execute(()->Recorder.mark(mark));
    }
    /** Construct on the integrated server immediately before the actual input or cast. */
    public ShotProbe(ServerPlayerEntity player, LivingEntity target,String label){
        if(!label.matches("[A-Za-z0-9_-]{1,24}")) throw new IllegalArgumentException("short ASCII label");
        if(player.getServer()==null || !player.getServer().isOnThread() || player.getServer().isRemote()
                || target.getWorld()!=player.getServerWorld() || !target.isAlive() || target.isRemoved()
                || player.getServerWorld().getEntity(target.getUuid())!=target)
            throw new IllegalStateException("Expected a loaded target in an isolated integrated server");
        this.player=player;
        this.target=target.getUuid();
        this.label=label;
        start=player.getServer().getTicks();
        initial=last=target.getHealth();
        note("request_"+label);
        System.out.println("[SHOT] "+label+" startTick="+start+" hp="+initial+" eye="+player.getEyePos()+" yaw="+player.getYaw()+" pitch="+player.getPitch()+" target="+target.getPos());
    }

    /** Sample once per server tick. End before the next cast or unrelated source of damage. */
    public void sample(boolean end){
        if(closed) return;
        var server=player.getServer();
        if(server==null || !server.isOnThread())throw new IllegalStateException("server thread only");
        var actor=player.getServerWorld().getEntity(target);
        int t=server.getTicks()-start;
        if(!(actor instanceof LivingEntity e) || e.isRemoved() || !e.isAlive()){
            System.out.println("[SHOT] "+label+" UNKNOWN target missing/dead at +"+t+"; inspect death event");
            note("unresolved_"+label);
            closed=true;
            return;
        }
        float now=e.getHealth();
        if (now!=last) {
            System.out.println("[SHOT] "+label+" +"+t+" hp="+last+" -> "+now);
            if(now<last && !firstDrop){note("hp_loss_"+label);firstDrop=true;}
            last=now;
        }
        if(end) {
            System.out.println("[SHOT] "+label+" end +"+t+" netLoss="+(initial-now)+" observedDrop="+firstDrop);
            note("end_"+label);
            closed=true;
        }
    }
}
