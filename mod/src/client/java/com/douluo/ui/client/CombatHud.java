package com.douluo.ui.client;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.util.math.Vec2f;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.effect.StatusEffect;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import static java.lang.Math.*;
import static com.douluo.ui.client.AstralHud.*;

/**
 * V1.4.1 双模式战斗 HUD。
 * <ul>
 *   <li>战斗态隐藏：原版快捷栏 / 副手槽 / 手持物品名 / 经验条、任务指引、Xaero 小地图（伪装 no_minimap 效果）、背包界面（setScreen 拦截）；Xaero 全屏世界地图保留可打开并传送；</li>
 *   <li>原快捷栏位置展示一排十个魂技，生命与生存状态靠左，右侧按需显示战斗信息；</li>
 *   <li>轮盘、调试等使用原版生存条的场合保留 {@link #LIFT} 的空间；</li>
 *   <li>快捷栏选中槽位锁死（滚轮 / 数字键切槽无效），退出战斗态（再按 G / 死亡 / 睡觉）自动解除。</li>
 * </ul>
 */
public final class CombatHud {
    /** 兼容标称值。实绘尺寸随窗口、骑乘和当前战斗状态调整。 */
    public static final int BAR_W = 400, BAR_H = 38;
    /** 战斗条激活期间原版护甲、饥饿和氧气整体上移像素（≥10 才能把生命行完整抬到战斗条顶边之上）。 */
    public static final int LIFT = 14;

    private static int lockedSlot = -1, hintsUntil;
    private static final Identifier ICONS=new Identifier("minecraft","textures/gui/icons.png");
    private static boolean effectResolved;
    private static StatusEffect noMinimap;

    private CombatHud() {}

    /** 是否处于战斗态：读取服务端每秒同步的 dl_combat（只随 G / 死亡 / 睡觉变化，切槽、用物品等都不会影响它）。 */
    public static boolean combat() {
        MinecraftClient mc = MinecraftClient.getInstance();
        return mc != null && mc.player != null && mc.world != null && ScoreUtil.get(mc, "dl_combat") == 1;
    }

    /** 战斗态 HUD 是否接管（设置里关闭 HUD 或旁观者时不接管，保持原版界面）。 */
    public static boolean active() {
        MinecraftClient mc = MinecraftClient.getInstance();
        return combat() && SceneOptions.current.hud && !mc.player.isSpectator();
    }

    /** 血条 / 魂力条上移像素；非战斗态为 0。供 mixin 与魂力条绘制读取。 */
    public static int lift() {
        return active() ? LIFT : 0;
    }

    /** Move the vanilla action message above armour/air, including up to three mount rows. */
    public static int actionLift() {
        if (!active()) return 0;
        var p = MinecraftClient.getInstance().player;
        int extra = 0;
        if (p.getVehicle() instanceof net.minecraft.entity.LivingEntity mount) {
            int hearts = Math.min(30, (int)(mount.getMaxHealth() + .5f) / 2);
            extra = 10 * Math.max(0, (hearts + 9) / 10 - 1);
        }
        // The compact layout needs at most 60 px, including two rows of bone cooldowns.
        return compact() ? 1 : 10 + extra;
    }

    /** Match chat rendering, click tests and height calculation to the same GUI-pixel baseline. */
    public static int chatLift() {
        int action = actionLift();
        if (action == 0) return 0;
        // Vanilla draws a pending-message button nine pixels below the last chat line.
        boolean queue = MinecraftClient.getInstance().getMessageHandler().getUnprocessedMessageCount() > 0;
        return 68 + action + 9 - 40 + (queue ? 10 : 0);
    }

    /** Xaero's Minimap 的 no_minimap 状态效果（懒解析；未装 Xaero 时为 null）。 */
    public static StatusEffect noMinimapEffect() {
        if (!effectResolved) {
            effectResolved = true;
            try {
                noMinimap = Registries.STATUS_EFFECT.get(new Identifier("xaerominimap", "no_minimap"));
            } catch (Throwable t) {
                noMinimap = null;
            }
        }
        return noMinimap;
    }

    public static void reset() {
        lockedSlot = -1;
        hintsUntil=0;
    }

    /** 每客户端 tick：战斗态锁死快捷栏选中槽位（滚轮 / 数字键切槽都会立刻弹回），退出战斗态解除锁定。 */
    public static void tick(MinecraftClient mc) {
        if (mc == null || mc.player == null || !combat()) {
            lockedSlot = -1;
            return;
        }
        var inv = mc.player.getInventory();
        if (lockedSlot < 0 || lockedSlot > 8) {
            lockedSlot = inv.selectedSlot;
            hintsUntil=SceneDirector.time()+52;
            return;
        }
        if (inv.selectedSlot != lockedSlot) inv.selectedSlot = lockedSlot;
    }

    private static boolean compact(){
        var c=MinecraftClient.getInstance();
        return active() && VitalHud.enabled() && c.player.isAlive() && !c.player.isCreative()
                && !selecting() && !c.options.debugEnabled && c.currentScreen==null;
    }
    static boolean hints(){return SceneDirector.time()<hintsUntil;}

    /** Leave health ownership with VitalHud, including temporary pools and damage history.
     * Only replace renderStatusBars. Mount health and jump power have their own vanilla passes. */
    public static boolean survival(DrawContext d){
        if(!compact())return false;
        var mc=MinecraftClient.getInstance();
        VitalHud.draw(d,mc.player,d.getScaledWindowWidth()/2-91,d.getScaledWindowHeight()-39-LIFT);
        return true;
    }

    /** A small brass pin and two bevels, without an opaque box around every label. */
    static void strip(DrawContext d,int x,int y,int w,int h,int accent){
        d.fillGradient(x+1,y,x+w-1,y+h,0xe2112532,0xef06101d);
        d.fill(x,y+2,x+1,y+h-2,0xb666909b);
        d.fill(x+w-1,y+2,x+w,y+h-2,0xb666909b);
        d.fill(x+2,y,x+w-2,y+1,0xce507380);
        d.fill(x+2,y+h-1,x+w-2,y+h,0xe832505f);
        d.fill(x+2,y,x+min(12,w-2),y+1,accent);
    }
    private static void icon(DrawContext d,int x,int y,int u,int v){
        RenderSystem.enableBlend();
        d.drawTexture(ICONS,x,y,u,v,9,9);
        RenderSystem.disableBlend();
    }
    private static void stat(DrawContext d,int x,int y,int w,int u,int v,int value,int tint){
        int tw=min(w-10,width(Integer.toString(value)));
        int start=x+max(0,(w-tw-10)/2);
        icon(d,start,y,u,v);
        fittedNumber(d,Integer.toString(value),start+10,y,tw,tint);
    }
    private static void gauge(DrawContext d,int x,int y,int w,float now,float full,float trail,
                              int hue,int rim,boolean health){
        int fill=now>0?max(1,min(w,round(now*w/max(1,full)))):0;
        int high=min(w,round(trail*w/max(1,full)));
        d.fill(x,y,x+w,y+10,0xff213545);
        if(high>fill)d.fill(x+fill,y,x+high,y+10,0xffe8975e);
        if(fill>0){
            d.fillGradient(x,y,x+fill,y+10,hue,0xff000000|((hue&0xfefefe)>>>1));
            d.fill(x,y,x+fill,y+1,rim);
            d.fill(x+fill-1,y+1,x+fill,y+9,rim);
        }
        if(health){
            d.fill(x+3,y+4,x+9,y+6,PAPER);
            d.fill(x+5,y+2,x+7,y+8,PAPER);
        }else{
            BossRibbon.gem(d,x+6,y+5,3,BLUE);
            d.fill(x+5,y+4,x+6,y+5,PAPER);
        }
        String text=VitalHud.amount(now)+"/"+(int)ceil(full);
        boolean critical=health && now<full*.2f;
        fittedNumber(d,text,x+11,y+1,w-13,critical?CORAL:PAPER);
    }

    static boolean vitals(DrawContext d,float life,float base,float trail,int bar,float shield,float temp){
        if(!compact())return false;
        var mc=MinecraftClient.getInstance();
        var p=mc.player;
        int w=d.getScaledWindowWidth(),h=d.getScaledWindowHeight();
        int end=railX(w)-3;
        if(p.hasVehicle())end=min(end,w/2-94);
        int span=min(132,min(wing(w),end-3)),x=end-span,y=h-37;
        strip(d,x,y,span,35,p.hurtTime>0?CORAL:OCHRE);
        gauge(d,x+3,y+2,span-6,life,base,trail,bar,p.hurtTime>0?PAPER:0xffffac9b,true);
        gauge(d,x+3,y+13,span-6,ScoreUtil.get(mc,"dl_mana"),ScoreUtil.get(mc,"dl_mana_max"),
                0,0xff206da1,0xff85dcff,false);
        int maxAir=max(1,p.getMaxAir()),air=max(0,min(maxAir,p.getAir()));
        boolean water=air<maxAir || p.isSubmergedIn(FluidTags.WATER);
        int cols=water?3:2,cell=(span-4)/cols;
        int armor=p.getArmor(),food=p.getHungerManager().getFoodLevel();
        boolean sick=p.hasStatusEffect(StatusEffects.HUNGER);
        stat(d,x+2,y+24,cell,armor>0?34:16,9,armor,armor>0?PAPER:QUIET);
        stat(d,x+2+cell,y+24,cell,sick?88:52,27,food,food<=6?CORAL:sick?0xffabd778:OCHRE);
        if(water){
            int bubbles=(int)ceil(air*10./maxAir),whole=(int)ceil((air-2)*10./maxAir);
            stat(d,x+2+2*cell,y+24,cell,whole<bubbles?25:16,18,bubbles,bubbles<=3?CORAL:BLUE);
        }
        if(shield>0 || temp>0){
            int half=(span-6)/2;
            strip(d,x,y-12,span,12,shield>0?OCHRE:AQUA);
            if(shield>0)VitalHud.reserve(d,x+3,y-10,temp>0?half-1:span-6,"护盾","盾",shield,OCHRE);
            if(temp>0)VitalHud.reserve(d,x+3+(shield>0?half+1:0),y-10,shield>0?half-1:span-6,"临时","暂",temp,AQUA);
        }
        return true;
    }

    /** Only the optional mod's default widget is moved. Its current binding is drawn by that mod. */
    public static Vec2f rollOffset(int half){
        var mc=MinecraftClient.getInstance();
        if(selecting() || mc.currentScreen!=null || mc.options.debugEnabled)
            return new Vec2f(min(136,half-42),-64);
        int w=mc.getWindow().getScaledWidth();
        int x=wingX(w,true)+min(36,wing(w)/2);
        return new Vec2f(min(half-42,x-half),-10);
    }

    public static void hud(DrawContext dc){
        if(!active() || selecting())return;
        var mc=MinecraftClient.getInstance();
        int w=dc.getScaledWindowWidth(),h=dc.getScaledWindowHeight();
        int x=wingX(w,true),span=min(138,wing(w));
        if(mc.player.hasVehicle()){
            int shift=max(0,w/2+94-x);
            span-=shift;
            x+=shift;
        }
        TechniqueHud.companion(dc,mc,x,h-39,span,CombatInput.wid);
        // Standalone dodge has no external key widget.
        if(hints() && CombatInput.dodge!=null &&
                !"keybinds.combatroll.roll".equals(CombatInput.dodge.getTranslationKey())){
            String key=KeyCaps.label(CombatInput.dodge)+" 闪";
            int size=min(span,width(key)+10);
            strip(dc,x,h-15,size,12,QUIET);
            fittedNumber(dc,key,x+3,h-13,size-6,key.contains("!")?CORAL:QUIET);
        }
    }
}
