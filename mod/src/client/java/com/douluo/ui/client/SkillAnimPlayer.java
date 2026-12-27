package com.douluo.ui.client;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;

/** Optional playerAnimator 1.0.2 integration. A fresh player after respawn needs its own layer. */
public final class SkillAnimPlayer {
    private static final Logger LOG = LoggerFactory.getLogger("douluoui/motion");
    private static final Map<AbstractClientPlayerEntity, Object> LAYERS = new WeakHashMap<>();
    private static final Set<Identifier> MISSING = new HashSet<>();
    private static final Bridge API = connect();
    private static boolean failed;
    private static final Map<AbstractClientPlayerEntity,Object> SPEEDS=new WeakHashMap<>();
    private static final Map<AbstractClientPlayerEntity,Integer> RESUME=new WeakHashMap<>();
    static void hitStop(AbstractClientPlayerEntity player,int frames){
        if(frames<1 || player==null || !SceneOptions.current.hitStop)return;
        PlayerStage.pause(player,frames);
        if(rate(player,.48f))RESUME.merge(player,SceneDirector.time()+frames,Math::max);
    }
    private static boolean rate(AbstractClientPlayerEntity player,float value){
        Object speed=SPEEDS.get(player);
        if(speed==null || API==null)return false;
        try{API.rate.setFloat(speed,value);return true;}
        catch(ReflectiveOperationException ignored){return false;}
    }
    static void tick(){
        if(RESUME.isEmpty())return;
        int now=SceneDirector.time();
        RESUME.entrySet().removeIf(e->{
            if(SceneOptions.current.hitStop && now<e.getValue())return false;
            rate(e.getKey(),1f);
            return true;
        });
    }
    /** F3+T replaces the clip registry, not playerAnimator's per-entity stack. */
    static void reload(){
        for(var p:RESUME.keySet())rate(p,1f);
        RESUME.clear();
        if(API!=null)for(var layer:LAYERS.values()){
            try{API.play.invoke(layer,(Object)null);}
            catch(ReflectiveOperationException ignored){}
        }
        MISSING.clear();
        failed=false;
    }

    private SkillAnimPlayer() {}

    private static Bridge connect() {
        if (!FabricLoader.getInstance().isModLoaded("player-animator")) {
            LOG.warn("未加载 playerAnimator。保留内置分节骨骼动作，跳过外部动画层。");
            return null;
        }
        try {
            return new Bridge();
        } catch (ReflectiveOperationException | LinkageError ex) {
            LOG.warn("playerAnimator 接口不兼容，无法绑定角色动作", ex);
            return null;
        }
    }

    public static boolean play(AbstractClientPlayerEntity player, int spirit, int slot, boolean arms) {
        if (spirit < 1 || spirit > 16 || slot < 1 || slot > 10) return false;
        PlayerStage.start(player,spirit,slot);
        if(API==null)return false;
        return playFile(player,String.format(Locale.ROOT,"dl_%02d_%02d",spirit,slot),arms);
    }
    static boolean action(AbstractClientPlayerEntity player,int wid,int step,boolean arms) {
        if(wid<1 || wid>16 || step<1 || step>18)return false;
        PlayerStage.start(player,wid,-step);
        return API!=null && playFile(player,String.format(Locale.ROOT,"basic_%02d_%02d",wid,step),arms);
    }
    private static boolean playFile(AbstractClientPlayerEntity player,String name,boolean arms){
        Identifier key = new Identifier("dl_motion",name);
        try {
            // Resolve by name each time to respect F3+T and resource pack overrides.
            Object clip = API.lookup.invoke(null, key);
            if (clip == null) {
                if (MISSING.add(key)) LOG.warn("找不到动作 {}", key);
                return false;
            }
            Object layer = LAYERS.get(player);
            if (layer == null) {
                Object stack = API.stack.invoke(null, player);
                if (stack == null) return false;
                layer = API.layer.newInstance();
                API.add.invoke(stack, 1500, layer);
                Object speed=API.speed.newInstance(1f);
                API.attach.invoke(layer,speed);
                SPEEDS.put(player,speed);
                LAYERS.put(player, layer);
            }
            if(RESUME.remove(player)!=null)rate(player,1f);
            Object track = API.track.newInstance(clip);
            // Third-person-model first person explicitly asks RenderWorld to draw the actor
            // over the camera. The jointed rig has its own first-person pass.
            if (arms && !SceneOptions.current.skeleton) {
                API.setMode.invoke(track, API.firstPerson);
                API.setConfig.invoke(track, API.config.newInstance(true, true, true, true));
            }
            API.play.invoke(layer, track);
            return true;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            if (!failed) LOG.warn("动作播放失败 {}", key, ex);
            failed = true;
            return false;
        }
    }

    public static void clear() {
        reload();
        // A client world can change while the local actor is retained.
        // Layer and speed entries expire with their weak player keys.
    }

    private static final class Bridge {
        final Method lookup, stack, add, play, setMode, setConfig;
        final Constructor<?> track, layer, config;
        final Object firstPerson;
        final java.lang.reflect.Field rate;
        final Constructor<?> speed;
        final Method attach;

        Bridge() throws ReflectiveOperationException {
            String api = "dev.kosmx.playerAnim.";
            Class<?> registry = Class.forName(api + "minecraftApi.PlayerAnimationRegistry");
            Class<?> access = Class.forName(api + "minecraftApi.PlayerAnimationAccess");
            Class<?> animation = Class.forName(api + "api.layered.IAnimation");
            Class<?> player = Class.forName(api + "api.layered.KeyframeAnimationPlayer");
            Class<?> modifier = Class.forName(api + "api.layered.ModifierLayer");
            Class<?> mode = Class.forName(api + "api.firstPerson.FirstPersonMode");
            Class<?> options = Class.forName(api + "api.firstPerson.FirstPersonConfiguration");
            Class<?> speedType=Class.forName(api+"api.layered.modifier.SpeedModifier");
            rate=speedType.getField("speed");
            speed=speedType.getConstructor(float.class);
            attach=modifier.getMethod("addModifierBefore",Class.forName(api+"api.layered.modifier.AbstractModifier"));
            lookup = registry.getMethod("getAnimation", Identifier.class);
            // getMethod requires the declared type (AbstractClientPlayerEntity, intermediary class_742).
            stack = access.getMethod("getPlayerAnimLayer", AbstractClientPlayerEntity.class);
            add = stack.getReturnType().getMethod("addAnimLayer", int.class, animation);
            layer = modifier.getConstructor();
            track = player.getConstructor(lookup.getReturnType());
            play = modifier.getMethod("setAnimation", animation);
            setMode = player.getMethod("setFirstPersonMode", mode);
            setConfig = player.getMethod("setFirstPersonConfiguration", options);
            config = options.getConstructor(boolean.class, boolean.class, boolean.class, boolean.class);
            firstPerson = mode.getField("THIRD_PERSON_MODEL").get(null);
        }
    }
}
