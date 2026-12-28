package atelier.capture;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.util.math.Vec3d;
import org.lwjgl.opengl.*;
import java.nio.file.Path;

/** Client thread only. No input injection, player rotation, target selection, world edits or audio. */
public final class Recorder {
    private Recorder() {}
    public static final boolean ENABLED=Boolean.getBoolean("dlrec.enable");
    private static FramePipe active, draining;
    private static ClientWorld origin;
    private static String pending="";
    private static Lens lens;
    public record Lens(Vec3d eye, float yaw, float pitch) {}
    public static Lens lens(){return lens;}
    public static boolean recording(){return active!=null;}
    public static boolean busy(){return active!=null || (draining!=null && !draining.done);}
    private static boolean ready(MinecraftClient c) {
        return c.player!=null && c.world!=null && c.getServer()!=null && !c.getServer().isRemote()
            && c.currentScreen==null && c.getOverlay()==null && !c.isPaused() && c.isWindowFocused();
    }

    /** Called in a client tick, before the next camera update. */
    public static boolean begin(String tag, String view) {
        if(!ENABLED) return false;
        MinecraftClient c=MinecraftClient.getInstance();
        if(!c.isOnThread()) throw new IllegalStateException("Call via MinecraftClient.execute");
        if(busy() || !ready(c)) { System.err.println("[DLREC] Not ready, in a menu, outside local world or still saving"); return false; }
        if(!tag.matches("[a-zA-Z0-9_-]{1,40}")||!("game".equals(view)||"side".equals(view)))
            throw new IllegalArgumentException("Use a short ASCII tag and game or side");
        try {
            var f=c.getFramebuffer();
            Lens setup=null;
            if(view.equals("side")){
                double angle=Math.toRadians(c.player.getYaw());
                Vec3d front=new Vec3d(-Math.sin(angle),0,Math.cos(angle));
                Vec3d right=new Vec3d(-Math.cos(angle),0,-Math.sin(angle));
                Vec3d target=c.player.getPos().add(front.multiply(2.5)).add(0,1,0);
                Vec3d eye=target.add(right.multiply(7)).add(0,1.6,0);
                Vec3d a=target.subtract(eye);
                setup=new Lens(eye,(float)Math.toDegrees(Math.atan2(-a.x,a.z)),
                        (float)-Math.toDegrees(Math.atan2(a.y,a.horizontalLength())));
            }
            active=new FramePipe(Path.of(System.getProperty("dlrec.ffmpeg","")),c.runDirectory.toPath().resolve("reels"),
                tag+"-"+view,f.textureWidth,f.textureHeight);
            lens=setup;
            origin=c.world;
            pending="start";
            c.getWindow().setTitle("[REC "+view+"] Minecraft - Ctrl+F8 / Ctrl+F9 to stop");
            return true;
        } catch(Exception ex) {
            System.err.println("[DLREC] Cannot start "+ex);
            if(active!=null) stop("start_error");
            return false;
        }
    }
    /** Mark the next accepted frame. Never put chat text or sensitive data in a tag. */
    public static void mark(String id) {
        if(active==null) return;
        if(!id.matches("[A-Za-z0-9_-]{1,40}")) throw new IllegalArgumentException("Bad mark");
        if(pending.length()<160)pending=pending.isEmpty()?id:pending+"|"+id;
    }
    public static void end(){stop("manual");}
    private static void stop(String reason) {
        if(active==null) return;
        draining=active;
        active=null;
        origin=null;
        lens=null;
        pending="";
        draining.stop(reason);
        if(!reason.equals("shutdown")) MinecraftClient.getInstance().updateWindowTitle();
    }
    public static void shutdown(){
        stop("shutdown");
        if(draining!=null&&!draining.done) draining.await(13000);
    }

    public static void frame(float delta) {
        FramePipe s=active;
        if(s==null) return;
        var c=MinecraftClient.getInstance();
        try {
            if(s.broken || s.done) { stop("encoder_error"); return; }
            if(c.world!=origin || !ready(c)){stop("menu_focus_or_world");return;}
            if(System.nanoTime()-s.start>=180_000_000_000L){stop("limit_180s");return;}
            var f=c.getFramebuffer();
            if(f.textureWidth!=s.w || f.textureHeight!=s.h || f.viewportWidth!=s.w || f.viewportHeight!=s.h || f.fbo<0) {
                stop("resize_or_fbo");return;
            }
            var rgb=s.pool.poll();
            if(rgb==null){s.skipped++;return;}
            rgb.clear();
            int prev=GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING);
            int align=GL11.glGetInteger(GL11.GL_PACK_ALIGNMENT);
            int length=GL11.glGetInteger(GL11.GL_PACK_ROW_LENGTH);
            int rows=GL11.glGetInteger(GL11.GL_PACK_SKIP_ROWS);
            int pixels=GL11.glGetInteger(GL11.GL_PACK_SKIP_PIXELS);
            int pbo=GL11.glGetInteger(GL21.GL_PIXEL_PACK_BUFFER_BINDING);
            long now=System.nanoTime();
            try {
                GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,f.fbo);
                GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,0);
                GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT,1);
                GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,0);
                GL11.glPixelStorei(GL11.GL_PACK_SKIP_ROWS,0);
                GL11.glPixelStorei(GL11.GL_PACK_SKIP_PIXELS,0);
                GL11.glReadPixels(0,0,s.w,s.h,GL11.GL_RGB,GL11.GL_UNSIGNED_BYTE,rgb);
            } finally {
                GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT,align);
                GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH,length);
                GL11.glPixelStorei(GL11.GL_PACK_SKIP_ROWS,rows);
                GL11.glPixelStorei(GL11.GL_PACK_SKIP_PIXELS,pixels);
                GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER,pbo);
                GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER,prev);
            }
            long cost=System.nanoTime()-now;
            var cam=c.gameRenderer.getCamera();
            var p=cam.getPos();
            String row=c.player.age+"\t"+delta+"\t"+p.x+"\t"+p.y+"\t"+p.z+"\t"+cam.getYaw()+"\t"+cam.getPitch()+"\t"+pending;
            s.offer(rgb,now,row,cost);
            pending="";
        } catch(Exception ex) {
            System.err.println("[DLREC] Readback failed "+ex);
            stop("capture_error");
        }
    }
}
