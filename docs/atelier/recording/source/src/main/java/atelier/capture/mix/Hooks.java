package atelier.capture.mix;

import atelier.capture.Recorder;
import net.minecraft.client.*;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.GameRenderer;
import net.minecraft.entity.Entity;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.BlockView;
import org.lwjgl.glfw.GLFW;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(GameRenderer.class)
abstract class RenderHook {
    @Inject(method="render",at=@At("RETURN"))
    private void dlrec$frame(float delta,long nanos,boolean tick,CallbackInfo ci) {
        if(Recorder.recording()) Recorder.frame(delta);
    }
}
@Mixin(MinecraftClient.class)
abstract class ExitHook {
    @Inject(method="stop",at=@At("HEAD"))
    private void dlrec$exit(CallbackInfo ci) {Recorder.shutdown();}
}
@Mixin(Keyboard.class)
abstract class KeyHook {
    @Inject(method="onKey",at=@At("HEAD"))
    private void dlrec$key(long window,int key,int scan,int action,int mods,CallbackInfo ci) {
        if(!Recorder.ENABLED||action!=GLFW.GLFW_PRESS||(mods&GLFW.GLFW_MOD_CONTROL)==0) return;
        if(key!=GLFW.GLFW_KEY_F8 && key!=GLFW.GLFW_KEY_F9) return;
        if(window!=MinecraftClient.getInstance().getWindow().getHandle()) return;
        if(Recorder.recording()) Recorder.end();
        else Recorder.begin("manual",key==GLFW.GLFW_KEY_F9?"side":"game");
    }
}
@Mixin(value=Camera.class,priority=850)
abstract class CameraHook {
    @Shadow private boolean thirdPerson;
    @Shadow protected abstract void setPos(Vec3d p);
    @Shadow protected abstract void setRotation(float yaw,float pitch);
    @Inject(method="update",at=@At("TAIL"))
    private void dlrec$lens(BlockView world,Entity focus,boolean third,boolean inverse,float delta,CallbackInfo ci) {
        var lens=Recorder.lens();
        if(lens==null) return;
        thirdPerson=true;
        setRotation(lens.yaw(),lens.pitch());
        setPos(lens.eye());
    }
}
