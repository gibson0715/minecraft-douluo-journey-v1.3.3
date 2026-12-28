package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import net.fabricmc.fabric.api.client.command.v2.ClientCommandRegistrationCallback;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.event.client.player.ClientPreAttackCallback;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.entity.LivingEntity;
import net.minecraft.text.Text;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.lwjgl.glfw.GLFW;

import java.util.Comparator;
import java.util.Map;
import java.util.WeakHashMap;
import static net.fabricmc.fabric.api.client.command.v2.ClientCommandManager.literal;
import static com.douluo.ui.CombatEvents.*;

final class CombatInput {
    static KeyBinding block,dodge,focus,lesson,skip;
    static float ward;
    static int clashAt=-200,blockedAt=-200,evadeAt=-200;
    static int wid,combo,resource,chain,parry,ready,riposte,flank,wardTime,surge,feedbackColor,noticeUntil;
    static boolean guarding,dodging,stance;
    static void consumeJournalKey(){lessonHeld=true;KeyCaps.tap(lesson);}
    private static boolean holding,lessonHeld,focusHeld,skipHeld,dodgeHeld;
    private static final FocusMotion follow=new FocusMotion();
    static boolean locked(){return lock!=null;}
    private static Vec3d aim(LivingEntity e,Vec3d eye){
        Vec3d center=e.getBoundingBox().getCenter();
        if(!BossStage.has(e.getId()))return center;
        return new Vec3d(center.x,MathHelper.clamp(center.y,e.getY()+.68,eye.y+1.15),center.z);
    }
    private static String notice="",lastMistake="";
    private static int hintAt=-1;
    private static LivingEntity lock;
    private static int awaitingMode;
    private static int lastTechnique=-200;
    static boolean fighting(){
        return stance || guarding || BossStage.engaged() || SceneDirector.time()-lastTechnique<70;
    }
    static void cast(AbstractClientPlayerEntity p){
        GUARDS.remove(p);RingStage.action(p);
        if(p==MinecraftClient.getInstance().player)lastTechnique=SceneDirector.time();
    }
    static boolean focus(LivingEntity e){return e==lock || e==MinecraftClient.getInstance().targetedEntity;}
    private static final Map<AbstractClientPlayerEntity,Integer> GUARDS=new WeakHashMap<>();

    static void reset(){
        clashAt=blockedAt=evadeAt=-200;follow.clear();stance=guarding=dodging=holding=false;wid=combo=resource=chain=parry=ready=riposte=flank=wardTime=surge=noticeUntil=0;
        ward=0;hintAt=-1;awaitingMode=0;lock=null;notice="";
        lessonHeld=focusHeld=skipHeld=dodgeHeld=false;
        BasicTrails.reset();GUARDS.clear();lastTechnique=-200;SpiritJournal.reset();lastMistake="";
    }
    private static KeyBinding key(String name,int code){
        return KeyBindingHelper.registerKeyBinding(new KeyBinding("key.douluoui."+name,InputUtil.Type.KEYSYM,
                code,"key.categories.douluoui"));
    }
    static String label(KeyBinding key,String fallback){
        return KeyCaps.label(key);
    }
    static void openJournal(MinecraftClient mc){
        if(mc.player!=null && (mc.currentScreen==null || mc.currentScreen instanceof net.minecraft.client.gui.screen.ChatScreen))
            mc.setScreen(new SpiritJournal(wid,lastMistake));
    }
    static void init(){
        SpiritJournal.initHonors();
        block=key("block",GLFW.GLFW_KEY_LEFT_ALT);
        if(!FabricLoader.getInstance().isModLoaded("combatroll"))dodge=key("dodge",GLFW.GLFW_KEY_V);
        focus=key("focus",GLFW.GLFW_KEY_I);
        lesson=key("lesson",GLFW.GLFW_KEY_H);
        skip=key("skip",GLFW.GLFW_KEY_ENTER);
        ClientCommandRegistrationCallback.EVENT.register((dispatcher,access)->dispatcher.register(literal("dlguide")
                .executes(ctx->{ctx.getSource().getClient().send(()->openJournal(MinecraftClient.getInstance()));return 1;})));
        ClientPreAttackCallback.EVENT.register((mc,p,clicks)->{
            if(mc.currentScreen!=null || p.isSpectator() || wid<1 || wid>16 || !ClientPlayNetworking.canSend(INPUT))return false;
            // V1.4.1 双模式：探索态（未开武魂）左键完全交还原版；战斗态一律由武魂招式接管。
            // 不再看主手是否有物品 / 准星是否指向方块 —— 切槽或用物品都不会让武魂“失效”。
            if(!CombatHud.combat())return false;
            if(clicks>0 && (!holding || riposte>0)){
                boolean left=mc.options.leftKey.isPressed(),right=mc.options.rightKey.isPressed();
                request(flank>0 && left!=right?(left?8:9):3);
            }
            return true;
        });
        ClientPlayNetworking.registerGlobalReceiver(POSE,(mc,h,b,r)->{
            int id=b.readVarInt();var uuid=b.readUuid();int w=b.readUnsignedByte();boolean raised=b.readBoolean();
            mc.execute(()->{
                if(mc.world!=null && mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p && uuid.equals(p.getUuid()))
                    guardPose(p,w,raised);
            });
        });
        ClientPlayNetworking.registerGlobalReceiver(STATE,(mc,h,b,r)->{
            int w=b.readUnsignedByte(),seq=b.readUnsignedByte(),units=b.readUnsignedByte(),comboStack=b.readUnsignedByte();
            float pool=b.readFloat();
            boolean guard=b.readBoolean(),roll=b.readBoolean(),mode=b.readBoolean();
            int cd=b.readVarInt(),delay=b.readVarInt(),reward=b.readVarInt(),reserve=b.readVarInt(),stun=b.readVarInt();
            int flankTicks=b.isReadable()?b.readVarInt():0;
            mc.execute(()->{
                if(mc.player==null)return;
                if(w>=1 && w<=16 && wid!=w && SceneOptions.current.guidance)hintAt=SceneDirector.time()+210;
                wid=w;combo=seq;resource=units;chain=comboStack;ward=pool;
                guarding=guard;dodging=roll;
                // STATE is a 3-tick snapshot and an older one can already be in
                // flight when the user presses focus. Wait briefly for the echo.
                if(stance==mode || w<=0 || SceneDirector.time()>=awaitingMode){
                    stance=mode;awaitingMode=0;
                }
                parry=cd;ready=delay;riposte=reward;flank=flankTicks;wardTime=reserve;surge=stun;
                if(!guard)release(mc.player);
            });
        });
        ClientPlayNetworking.registerGlobalReceiver(BASIC,(mc,h,b,r)->{
            int id=b.readVarInt();var uuid=b.readUuid();int w=b.readUnsignedByte(),step=b.readUnsignedByte();
            boolean charged=b.readBoolean();int wind=b.readUnsignedByte();
            var start=SceneDirector.vec(b);var to=SceneDirector.vec(b);float yaw=b.readFloat();
            mc.execute(()->{
                if(w>=1 && w<=16 && step>=1 && step<=4 && mc.world!=null &&
                        mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p && uuid.equals(p.getUuid())){
                    cast(p);
                    BasicTrails.start(p,w,step,charged,wind,start,to,yaw);
                }
            });
        });
        ClientPlayNetworking.registerGlobalReceiver(RECEIPT,(mc,h,b,r)->{
            float dealt=b.readFloat();int hits=b.readVarInt(),kills=b.readVarInt();
            mc.execute(()->{
                if(mc.player==null || !Float.isFinite(dealt) || dealt<=0 || hits<=0)return;
                lastTechnique=SceneDirector.time();
                MobOverlayRenderer.receipt(dealt,hits,kills);
            });
        });
        ClientPlayNetworking.registerGlobalReceiver(IMPACT,(mc,h,b,r)->{
            float dmg;
            int hitTier;
            Vec3d at;
            float dx,dz;
            boolean killed;
            try{
                dmg=b.readFloat();hitTier=b.readUnsignedByte();at=SceneDirector.vec(b);dx=b.readFloat();dz=b.readFloat();killed=b.readBoolean();
            }catch(Throwable t){return;}
            mc.execute(()->{ if(mc.player!=null && Float.isFinite(dmg)) ImpactFx.trigger(dmg,hitTier,dx,dz,killed); });
        });
        ClientPlayNetworking.registerGlobalReceiver(FEEDBACK,(mc,h,b,r)->{
            int color=b.readInt();String text=b.readString(128);int flags=b.readUnsignedByte();
            mc.execute(()->{
                if(mc.player==null)return;
                notice=text;feedbackColor=color;noticeUntil=SceneDirector.time()+(flags==6?48:22);
                if(flags==6)lastMistake=text;
                if(flags==2){
                    clashAt=SceneDirector.time();lastTechnique=clashAt;
                    GUARDS.remove(mc.player);
                    SkillAnimPlayer.action(mc.player,wid,6,SceneOptions.current.arms);
                    PlayerStage.perfectGuard(mc.player,wid);
                    if(SceneOptions.current.hitStop)SkillAnimPlayer.hitStop(mc.player,2);
                    CameraMotion.kick(0,.78,1,true);
                }else if(flags==5){
                    blockedAt=SceneDirector.time();CameraMotion.kick(0,.23,-1,false);
                }else if(flags==1){
                    evadeAt=SceneDirector.time();
                }
                if(flags==3 || flags==4 || flags==7)SkillAnimPlayer.hitStop(mc.player,flags==3?1:2);
                if(flags==7 && !BossStage.showingIntro())CameraMotion.kick(0,.83,-1,true);
            });
        });
    }
    static void guardPose(AbstractClientPlayerEntity p,int w,boolean raised){
        if(w<1 || w>16)return;
        if(raised){
            GUARDS.put(p,w);
            SkillAnimPlayer.action(p,w,5,p==MinecraftClient.getInstance().player && SceneOptions.current.arms);
        }else release(p);
    }
    private static void release(AbstractClientPlayerEntity p){
        Integer w=GUARDS.remove(p);
        if(w!=null)SkillAnimPlayer.action(p,w,7,p==MinecraftClient.getInstance().player && SceneOptions.current.arms);
    }
    static void request(int action){
        if(!ClientPlayNetworking.canSend(INPUT))return;
        var buf=PacketByteBufs.create();buf.writeByte(action);
        ClientPlayNetworking.send(INPUT,buf);
    }
    private static LivingEntity acquire(MinecraftClient c){
        var p=c.player;
        return c.world.getEntitiesByClass(LivingEntity.class,p.getBoundingBox().expand(20),
                e->e.isAlive() && e!=p && !e.isSpectator() && p.squaredDistanceTo(e)<400 &&
                        MobOverlayRenderer.targetable(e,p) && p.canSee(e) &&
                        aim(e,p.getEyePos()).subtract(p.getEyePos()).normalize().dotProduct(p.getRotationVec(1))>.4)
                .stream().min(Comparator.comparingDouble(e->e.squaredDistanceTo(p)*.002+
                        1-aim(e,p.getEyePos()).subtract(p.getEyePos()).normalize().dotProduct(p.getRotationVec(1))))
                .orElse(null);
    }
    static void tick(MinecraftClient mc){
        BasicTrails.tick();
        if(mc.player==null)return;
        if(!CombatHud.combat()){ guarding=false; dodging=false; holding=false; GUARDS.remove(mc.player); }
        if(dodge==null)for(var k:mc.options.allKeys)if(k.getTranslationKey().equals("keybinds.combatroll.roll")){dodge=k;break;}
        int now=SceneDirector.time();
        // Sample even while a menu is open. Closing the journal with its own
        // shortcut or accepting a rebind must not queue a second activation.
        boolean l=KeyCaps.down(mc,lesson),s=KeyCaps.down(mc,skip),f=KeyCaps.down(mc,focus);
        boolean ownRoll=dodge!=null && "key.douluoui.dodge".equals(dodge.getTranslationKey());
        boolean dodgeDown=ownRoll && KeyCaps.down(mc,dodge);
        boolean journal=(KeyCaps.tap(lesson)||l) && !lessonHeld,pass=(KeyCaps.tap(skip)||s) && !skipHeld;
        boolean target=(KeyCaps.tap(focus)||f) && !focusHeld,roll=ownRoll && (KeyCaps.tap(dodge)||dodgeDown) && !dodgeHeld;
        lessonHeld=l;skipHeld=s;focusHeld=f;dodgeHeld=dodgeDown;
        boolean blockTap=KeyCaps.tap(block);
        if(mc.currentScreen!=null || !mc.player.isAlive() || !mc.isWindowFocused()){
            if(holding){holding=false;request(0);}
            return;
        }
        if(journal){openJournal(mc);hintAt=0;return;}
        if(pass)BossStage.skip();
        if(target && wid>0){
            stance=!stance;awaitingMode=now+15;request(stance?4:5);
            lock=stance?acquire(mc):null;follow.clear();
            notice=stance?(lock==null?"武魂架势  ·  未锁定目标":"架势锁定  ·  再按解除"):"解除架势";
            feedbackColor=0xF1CF90;noticeUntil=now+34;
        }
        if(lock!=null){
            var p=mc.player;
            if(!stance || !MobOverlayRenderer.targetable(lock,p) || lock.squaredDistanceTo(p)>24*24 ||
                    !p.canSee(lock) || BossStage.showingIntro()){
                lock=null;follow.clear();
            }
        }
        boolean down=KeyCaps.down(mc,block) && wid>0;
        boolean tap=blockTap && wid>0;
        if(tap || down && !holding){
            if(holding)request(0);
            request(1);
            if(!down)request(0);
        }else if(!down && holding)request(0);
        else if(down && now%4==0)request(7);
        holding=down;
        if(roll)request(2);
    }
    /** The local camera reads raw player yaw. Waiting for END_CLIENT_TICK to
     * write it would move the entire image in discrete 50 ms steps. */
    static void track(MinecraftClient mc,float delta){
        if(lock==null)return;
        var p=mc.player;
        if(p==null || !stance || !lock.isAlive() || lock.isRemoved() || lock.getWorld()!=mc.world ||
                p.isSpectator() || !p.isAlive() || BossStage.showingIntro()){
            lock=null;follow.clear();return;
        }
        if(mc.isPaused() || mc.currentScreen!=null || !mc.isWindowFocused() || mc.getCameraEntity()!=p ||
                p.isSleeping() || p.hasVehicle() || BossStage.filming()){
            follow.clear();return;
        }
        float part=MathHelper.clamp(delta,0f,1f);
        Vec3d eye=p.getCameraPosVec(part);
        Vec3d shift=lock.getLerpedPos(part).subtract(lock.getPos());
        Vec3d d=aim(lock,eye.subtract(shift)).add(shift).subtract(eye);
        double flat=d.horizontalLength();
        double yaw=flat<.18?p.getYaw():Math.toDegrees(Math.atan2(-d.x,d.z));
        double pitch=-Math.toDegrees(Math.atan2(d.y,Math.max(.18,flat)));
        if(!follow.follow((double)SceneDirector.time()+part,p.getYaw(),p.getPitch(),yaw,pitch)){
            lock=null;return;
        }
        // Move the previous sample by exactly the input delta, matching mouse
        // look. In particular, never wrap the player through +/-180 on a turn.
        p.prevYaw+=follow.yaw-p.getYaw();
        p.prevPitch+=follow.pitch-p.getPitch();
        p.setYaw(follow.yaw);p.setPitch(follow.pitch);
    }
    static double convergence(Vec3d eye,float dt,double fallback){
        if(lock==null || !lock.isAlive() || lock.isRemoved())return fallback;
        Vec3d change=lock.getLerpedPos(dt).subtract(lock.getPos());
        return MathHelper.clamp(eye.distanceTo(aim(lock,eye.subtract(change)).add(change)),1.3,24);
    }
    static void draw(LightBatch b,float delta){
        BasicTrails.draw(b,delta);
        if(lock!=null && lock.isAlive()){
            var p=lock.getLerpedPos(delta);
            b.arc(p.add(0,.09,0),lock.getWidth()*.6+.4,.054,0xFFF3CD,.95,26,(SceneDirector.time()+(double)delta)*.075,4.3);
        }
    }
    static void small(DrawContext dc,String text,int x,int y,float s,int color,boolean centered){
        var m=dc.getMatrices();var font=MinecraftClient.getInstance().textRenderer;
        m.push();m.translate(x,y,0);m.scale(s,s,1);
        dc.drawTextWithShadow(font,text,centered?-font.getWidth(text)/2:0,0,0xff000000|color);
        m.pop();
    }
    static void hud(DrawContext dc,float delta){
        var c=MinecraftClient.getInstance();
        if(wid<1 || wid>16 || BossStage.showingIntro() || AstralHud.selecting() || c.player==null
                || c.player.isSpectator() || !c.player.isAlive() || c.options.debugEnabled)return;
        int w=dc.getScaledWindowWidth(),h=dc.getScaledWindowHeight(),now=SceneDirector.time();
        if(SceneOptions.current.hud && !CombatHud.active() && fighting())
            TechniqueHud.resource(dc,AstralHud.wide(w)?4:w-AstralHud.lifeSpan(w)-4,AstralHud.lifeY(w,h)-16,AstralHud.lifeSpan(w),wid);
        if(BossRibbon.execution())return;
        boolean boss=BossStage.engaged();
        // Never put lesson prompts or parry feedback across the third-person silhouette.
        int right=Math.max(90,w-AstralHud.effectsWidth(c));
        int mid=Math.min(w/2,right/2+22);
        int limit=Math.min(224,Math.min(mid,right-mid)*2-8);
        int y=8;
        if(boss){
            int reserved=AstralHud.effectsWidth(c);
            int margin=CombatHud.active()?6:Math.min(145,w/4);
            y=60;
            if(w-margin-reserved<168)y+=AstralHud.effectsBottom(c);
            if(y+16>=h/2-7)return;
            mid=w/2;
            limit=Math.min(w-16,222);
        }else if(limit<100){
            y=AstralHud.effectsBottom(c)+3;
            mid=w/2;
            limit=Math.min(w-16,222);
        }
        if(flank>0 && now>=noticeUntil-10)
            AstralHud.scroll(dc,"左右移动 + 普攻  ·  借影反击",mid,y,limit,AstralHud.AQUA);
        else if(now<noticeUntil)
            AstralHud.scroll(dc,notice,mid,y,limit,feedbackColor);
        else if(now<hintAt && !boss && !guarding && chain==0 && !fighting() && !CombatHud.active() && w>=510 && (h>=281 || !AstralHud.wide(w)))
            AstralHud.scroll(dc,KeyCaps.journal()+" 翻开魂师手札",w/2,8,Math.min(w-344,limit),AstralHud.OCHRE);
    }
    private CombatInput(){}
}
