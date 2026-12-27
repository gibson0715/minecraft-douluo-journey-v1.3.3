package com.douluo.ui.client;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.text.Text;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

import static net.fabricmc.fabric.api.client.command.v2.ClientCommandManager.literal;

public final class SceneOptions {
    private static final Path PATH = FabricLoader.getInstance().getConfigDir().resolve("douluoui-scenes.json");
    private static final Gson JSON = new GsonBuilder().setPrettyPrinting().create();
    public static SceneOptions current = new SceneOptions();
    public boolean camera = true, flash = true, hud = true, arms = true, intro = true, models = true;
    public boolean hitStop=true, guidance=true, heat=true, skeleton=true, photon=false, shoulder=true, notice=true;
    private static int waterAt;
    public int quality = 1, lighting = 1;
    private static final String[] LIGHTING = {"off","soft","normal"};
    private static final String[] QUALITY = {"low", "balanced", "high"};

    int budget() { return FrameBudget.LIMIT[FrameBudget.tier]; }
    private boolean toggle(String key) {
        return switch(key) {
            case "camera" -> camera=!camera;
            case "intro" -> intro=!intro;
            case "flash" -> flash=!flash;
            case "arms" -> arms=!arms;
            case "stop" -> hitStop=!hitStop;
            case "guide" -> guidance=!guidance;
            case "shoulder" -> shoulder=!shoulder;
            case "photon" -> {
                photon=!photon;
                if(!photon)PhotonLayer.clear();
                yield photon;
            }
            case "skeleton" -> skeleton=!skeleton;
            case "heat" -> heat=!heat;
            case "models" -> models=!models;
            case "notice" -> notice=!notice;
            default -> hud=!hud;
        };
    }
    private static void save() {
        try { Files.writeString(PATH,JSON.toJson(current)); }
        catch(IOException e) { LoggerFactory.getLogger("douluoui/scene").warn("镜头设定只对本次游戏有效", e); }
    }
    static void init() {
        if(Files.exists(PATH)) {
            try {
                SceneOptions loaded=JSON.fromJson(Files.readString(PATH),SceneOptions.class);
                if(loaded!=null) current=loaded;
            } catch(IOException | RuntimeException e) {
                LoggerFactory.getLogger("douluoui/scene").warn("无法读取镜头设定，使用默认值",e);
            }
        }
        current.lighting=Math.min(2,Math.max(0,current.lighting));
        current.quality=Math.min(2,Math.max(0,current.quality));
        ClientCommandRegistrationCallback.EVENT.register((dispatcher, registry) -> {
            var cmd=literal("dlscene").executes(ctx -> {
                var o=current;
                ctx.getSource().sendFeedback(Text.literal("魂技演出  camera "+o.camera+"  flash "+o.flash
                        +"  arms "+o.arms+"  intro "+o.intro+"  models "+o.models+"  hud "+o.hud
                        +"  shoulder "+o.shoulder+"  skeleton "+o.skeleton+"  heat "+o.heat+"  photon "+o.photon
                        +"  light "+LIGHTING[o.lighting]+"  stop "+o.hitStop+"  guide "+o.guidance+"  notice "+o.notice+"  particles "+QUALITY[o.quality]));
                return 1;
            });
            for(String k:new String[]{"camera","flash","hud","arms","intro","models","stop","guide","heat","skeleton","photon","shoulder","notice"})
                cmd.then(literal(k).executes(ctx -> {
                    boolean enabled=current.toggle(k);
                    save();
                    ctx.getSource().sendFeedback(Text.literal("魂技演出  "+k+(enabled?" 已开启":" 已关闭")));
                    return 1;
                }));
            var light=literal("light");
            for(int i=0;i<LIGHTING.length;i++){
                int mode=i;
                light.then(literal(LIGHTING[i]).executes(ctx->{
                    current.lighting=mode;
                    SurfaceLight.reset();
                    save();
                    ctx.getSource().sendFeedback(Text.literal("魂技环境反光  "+(mode==0?"关":mode==1?"柔和":"标准")));
                    return 1;
                }));
            }
            cmd.then(light);
            cmd.then(literal("performance").executes(ctx -> {
                ctx.getSource().sendFeedback(Text.literal(FrameBudget.status()));return 1;
            }));
            cmd.then(literal("water").executes(ctx -> {
                var mc=ctx.getSource().getClient();
                if(mc.player==null || mc.world==null)return 0;
                if(waterAt>SceneDirector.time() && waterAt-SceneDirector.time()<=120)return 0;
                var p=mc.player;var eye=p.getEyePos();var aim=p.getRotationVec(1);
                var end=eye.add(aim.multiply(6.8));
                var hit=mc.world.raycast(new net.minecraft.world.RaycastContext(eye,end,net.minecraft.world.RaycastContext.ShapeType.COLLIDER,
                        net.minecraft.world.RaycastContext.FluidHandling.NONE,p));
                if(hit.getType()!=net.minecraft.util.hit.HitResult.Type.MISS)end=hit.getPos().subtract(aim.multiply(.63));
                if(eye.distanceTo(end)<1.8){ctx.getSource().sendFeedback(Text.literal("请朝向开阔的位置"));return 0;}
                waterAt=SceneDirector.time()+108;
                SpiritSurfaces.water(end,1.48);
                return 1;
            }));
            var preview=literal("ring");
            for(int i=0;i<RingStage.LOOKS.length;i++){
                int style=i;
                preview.then(literal(RingStage.LOOKS[i]).executes(ctx -> {
                    if(style>0 && (BossStage.engaged() || BossStage.showingIntro())){
                        ctx.getSource().sendFeedback(Text.literal("请在战斗外预览魂环"));
                        return 0;
                    }
                    RingStage.preview(style);
                    ctx.getSource().sendFeedback(Text.literal(style==0?"已恢复角色魂环":"仅本机试色  "+RingStage.LOOKS[style]+"   6 秒后还原"));
                    return 1;
                }));
            }
            cmd.then(preview);
            var quality=literal("particles");
            for(int i=0;i<QUALITY.length;i++){
                int level=i;
                quality.then(literal(QUALITY[i]).executes(ctx -> {
                    current.quality=level;
                    save();
                    ctx.getSource().sendFeedback(Text.literal("粒子档位  "+QUALITY[level]));
                    return 1;
                }));
            }
            dispatcher.register(cmd.then(quality));
        });
    }
}
