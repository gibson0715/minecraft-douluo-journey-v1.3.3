package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import com.douluo.ui.SpiritStyle;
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
import net.minecraft.entity.mob.HostileEntity;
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
    static int wid,combo,resource,chain,parry,ready,riposte,flank,wardTime,surge,feedbackColor,noticeUntil;
    static boolean guarding,dodging,stance;
    private static boolean holding;
    private static String notice="",lastMistake="";
    private static int hintAt=-1;
    private static LivingEntity lock;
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
        stance=guarding=dodging=holding=false;wid=combo=resource=chain=parry=ready=riposte=flank=wardTime=surge=noticeUntil=0;
        ward=0;hintAt=-1;lock=null;notice="";
        BasicTrails.reset();GUARDS.clear();lastTechnique=-200;SpiritJournal.reset();lastMistake="";
    }
    private static KeyBinding key(String name,int code){
        return KeyBindingHelper.registerKeyBinding(new KeyBinding("key.douluoui."+name,InputUtil.Type.KEYSYM,
                code,"key.categories.douluoui"));
    }
    static String label(KeyBinding key,String fallback){
        return key==null?fallback:key.getBoundKeyLocalizedText().getString();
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
            var stack=p.getMainHandStack();
            boolean mark=stack.hasNbt() && stack.getNbt().getInt("CustomModelData")==1000+wid;
            if(!mark && !(stack.isEmpty() && stance))return false;
            if(!stance && mc.crosshairTarget!=null && mc.crosshairTarget.getType()==HitResult.Type.BLOCK)return false;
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
                guarding=guard;dodging=roll;stance=mode;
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
        ClientPlayNetworking.registerGlobalReceiver(FEEDBACK,(mc,h,b,r)->{
            int color=b.readInt();String text=b.readString(128);int flags=b.readUnsignedByte();
            mc.execute(()->{
                if(mc.player==null)return;
                notice=text;feedbackColor=color;noticeUntil=SceneDirector.time()+(flags==6?48:22);
                if(flags==6)lastMistake=text;
                if(flags==2){
                    GUARDS.remove(mc.player);SkillAnimPlayer.action(mc.player,wid,6,SceneOptions.current.arms);
                    CameraMotion.kick(0,.54,1,false);
                }
                if(flags==3 || flags==4 || flags==7)SkillAnimPlayer.hitStop(mc.player,flags==3?1:2);
                if(flags==7)CameraMotion.kick(1,1.15,-1,true);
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
                        (e instanceof HostileEntity || BossStage.has(e.getId())) && p.canSee(e) &&
                        e.getBoundingBox().getCenter().subtract(p.getEyePos()).normalize().dotProduct(p.getRotationVec(1))>.4)
                .stream().min(Comparator.comparingDouble(e->e.squaredDistanceTo(p)*.002+
                        1-e.getBoundingBox().getCenter().subtract(p.getEyePos()).normalize().dotProduct(p.getRotationVec(1))))
                .orElse(null);
    }
    static void tick(MinecraftClient mc){
        BasicTrails.tick();
        if(mc.player==null)return;
        if(dodge==null)for(var k:mc.options.allKeys)if(k.getTranslationKey().equals("keybinds.combatroll.roll")){dodge=k;break;}
        int now=SceneDirector.time();
        if(mc.currentScreen!=null || !mc.player.isAlive()){
            if(holding){holding=false;request(0);}
            return;
        }
        if(lesson.wasPressed()){openJournal(mc);hintAt=0;return;}
        if(skip.wasPressed())BossStage.skip();
        if(focus.wasPressed() && wid>0){
            stance=!stance;request(stance?4:5);
            lock=stance?acquire(mc):null;
            notice=stance?(lock==null?"武魂架势  ·  空手可出招":"架势锁定  ·  再按解除"):"解除架势";
            feedbackColor=0xF1CF90;noticeUntil=now+34;
        }
        if(lock!=null){
            var p=mc.player;
            if(!stance || !lock.isAlive() || lock.isRemoved() || lock.squaredDistanceTo(p)>24*24 || !p.canSee(lock)){
                lock=null;
            }else{
                Vec3d d=lock.getBoundingBox().getCenter().subtract(p.getEyePos());
                float yaw=(float)Math.toDegrees(Math.atan2(-d.x,d.z));
                float pitch=(float)-Math.toDegrees(Math.atan2(d.y,d.horizontalLength()));
                p.setYaw(MathHelper.stepUnwrappedAngleTowards(p.getYaw(),yaw,15));
                p.setPitch(MathHelper.stepTowards(p.getPitch(),pitch,9));
            }
        }
        boolean down=block.isPressed() && wid>0;
        boolean tap=false;while(block.wasPressed())tap=true;
        if(tap || down && !holding){
            if(holding)request(0);
            request(1);
            if(!down)request(0);
        }else if(!down && holding)request(0);
        else if(down && now%4==0)request(7);
        holding=down;
        if(dodge!=null && dodge.getTranslationKey().equals("key.douluoui.dodge"))while(dodge.wasPressed())request(2);
    }
    static void draw(LightBatch b,float delta){
        BasicTrails.draw(b,delta);
        if(lock!=null && lock.isAlive()){
            var p=lock.getLerpedPos(delta);
            b.arc(p.add(0,.09,0),lock.getWidth()*.6+.4,.054,0xFFF3CD,.95,26,SceneDirector.time()*.075,4.3);
        }
    }
    static void small(DrawContext dc,String text,int x,int y,float s,int color,boolean centered){
        var m=dc.getMatrices();var font=MinecraftClient.getInstance().textRenderer;
        m.push();m.translate(x,y,0);m.scale(s,s,1);
        dc.drawTextWithShadow(font,text,centered?-font.getWidth(text)/2:0,0,0xff000000|color);
        m.pop();
    }
    static void hud(DrawContext dc,float delta){
        if(wid<1 || wid>16 || BossStage.showingIntro())return;
        int w=dc.getScaledWindowWidth(),h=dc.getScaledWindowHeight(),now=SceneDirector.time();
        var style=SpiritStyle.of(wid);
        if(SceneOptions.current.hud && (stance||guarding||resource>0||chain>0||surge>0||BossStage.engaged())){
            int x=w/2-90,y=h-79;
            dc.fill(x-1,y-1,x+181,y+10,0xB10A101A);
            small(dc,style.meter(),x+2,y+1,.75f,style.accent(),false);
            for(int i=0;i<style.limit();i++){
                int a=x+20+i*7;
                dc.fill(a,y+2,a+5,y+7,i<resource?0xff000000|style.accent():0xff465161);
                if(i<resource)dc.fill(a,y+2,a+5,y+3,0xfffbeccd);
            }
            String hint=flank>0?"侧移反击":dodging?"闪避":riposte>0?"反击":guarding?"格挡":
                    resource>=style.limit()?"重击就绪":chain>0?"连携  +"+(4*chain)+"%":stance?"架势":"";
            small(dc,hint,x+79,y+1,.72f,0xFFE2A6,true);
            if(surge>0){
                VitalHud.row(dc,x+100,y,80,9,"回魂 ×2",surge/20f,5,0,0xFF267D90,0xFFBAF9FF,false);
            }else{
                small(dc,guarding?"正面防御中":parry>0?"防御可用":"精准防御可回魂",x+140,y+1,.69f,guarding?0xFFDA87:0xB8D3EA,true);
            }
        }
        if(flank>0 && now>=noticeUntil-10)small(dc,"左右移动 + 普攻  ·  借影反击",w/2,h/2+24,.82f,0x90EFFF,true);
        else if(now<noticeUntil)small(dc,notice,w/2,h/2+24,.86f,feedbackColor,true);
        else if(now<hintAt && !BossStage.engaged() && !guarding && chain==0){
            String a="["+label(lesson,"H")+"] 魂师手札   ·   试练 "+com.douluo.ui.CombatBook.weapon(wid).name();
            dc.fill(w/2-82,10,w/2+82,24,0xDA101B28);
            small(dc,a,w/2,13,.78f,0xF4D59D,true);
        }
    }
    private CombatInput(){}
}
