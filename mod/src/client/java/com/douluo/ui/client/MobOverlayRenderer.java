package com.douluo.ui.client;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.ClientPlayerEntity;
import net.minecraft.client.render.Camera;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.decoration.ArmorStandEntity;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.text.Text;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * v23/v26 战斗信息浮层（纯客户端渲染）：
 * 1) 魂兽 / 怪物头顶血条：名字 + 渐变血条 + 当前/最大生命，按距离缩放，最多同时显示 24 条；
 *    v26：Boss 不再飘在头顶（巨兽的 20 格体型头顶会飞出屏幕），改由屏幕顶部固定的 Boss 血条显示；
 * 2) 魂技和普攻的伤害由服务端合计实际损血及吸收量，按施放者下发。野外仅保留准星目标的扣血反馈。
 * 3) v26 顶部固定 Boss 血条：服务端每 5 tick 通过 douluo:boss 通道下发最近存活的 dl_boss 实体 id + 名字，
 *    屏幕上方居中绘制「名字 + 金色边框大血条 + 受伤缓冲条 + 10% 刻度 + 血量数值/百分比 + 受击闪白」，
 *    只有进入 Boss 战（Boss 在 128 格内存活）才会出现；Boss 同时被纳入伤害数字监视。
 */
public final class MobOverlayRenderer {
    private static final double RANGE = 48.0;
    private static final int MAX_BARS = 24;

    private static final class Dmg {
        final String text;
        final int color;
        final long bornMs;
        final float scale;

        Dmg(String text, int color, long bornMs, float scale) {
            this.text = text;
            this.color = color;
            this.bornMs = bornMs;
            this.scale = scale;
        }
    }

    private static final class HpTrack {
        float hp;
        float max;
        long lastSeenTick;
        double x, y, z;
    }

    /** v38：HUD 血条候选缓存，每 4 个客户端 tick 刷新一次，避免每帧做 48 格实体检索/排序/tag 扫描。 */
    private static final class HudMob {
        LivingEntity entity;
        boolean boss;
        boolean soulBeast;
        int tier;
        double distSq;
    }

    private static final Map<UUID, HpTrack> TRACK = new HashMap<>();
    private static final List<Dmg> DMGS = new ArrayList<>();
    private static final List<HudMob> HUD_MOBS = new ArrayList<>();
    private static long clientTicks = 0;
    private static final long DMG_LIFE_MS = 1150L;
    private static final int DMG_MAX_SHOW = 4;
    private static final int[] barLeft=new int[MAX_BARS],barRight=new int[MAX_BARS],barY=new int[MAX_BARS];
    static void receipt(float damage,int hits,int kills){
        boolean group=hits>1;
        int color=kills>0?0xFFFFD37D:damage>=100?0xFFFFDA91:0xFFF3F7FF;
        String line=(group?"合计 ":"")+formatDmg(damage);
        if(group)line+="  · "+hits+"击";
        if(kills>0)line+="  斩"+(kills>1?" ×"+kills:"");
        DMGS.add(new Dmg(line,color,System.currentTimeMillis(),kills>0?.89f:.79f));
        if(DMGS.size()>DMG_MAX_SHOW)DMGS.remove(0);
    }
    private static boolean overlaps(int left,int right,int top,int count){
        for(int i=0;i<count;i++)if(right>barLeft[i]-3 && left<barRight[i]+3 && Math.abs(top-barY[i])<26)return true;
        return false;
    }

    // ---- v26 顶部固定 Boss 血条状态（由 DouluoUiClient 的 douluo:boss 接收端更新） ----
    private static int bossId = -1;
    private static String bossName = "";
    private static float bossLagHp = -1f;
    private static float bossShownHp = -1f;

    private MobOverlayRenderer() {
    }

    /** 服务端同步：最近存活 Boss 的实体 id 与名字（id = -1 表示附近没有 Boss）。 */
    public static int getBossId() {
        return bossId;
    }

    public static void setBoss(int id, String name) {
        if (id != bossId) {
            bossLagHp = -1f;
            bossShownHp = -1f;
        }
        bossId = id;
        bossName = name == null ? "" : name;
    }

    public static void clearBoss() {
        bossId = -1;
        bossName = "";
        bossLagHp = -1f;
        bossShownHp = -1f;
    }

    public static void init() {
        ClientTickEvents.END_CLIENT_TICK.register(MobOverlayRenderer::onClientTick);
        HudRenderCallback.EVENT.register(MobOverlayRenderer::onHudRender);
    }

    // ------------------------------------------------------------------ 判定
    private static boolean isBoss(Entity e) {
        for (String t : e.getCommandTags()) {
            if (t.equals("dl_boss") || t.startsWith("dl_boss_")) return true;
        }
        return false;
    }

    private static boolean isSoulBeast(Entity e) {
        return SOUL_BEASTS.containsKey(e.getId()) || e.getCommandTags().contains("dl_soulbeast");
    }

    private static int beastTier(Entity e) {
        Integer synced = SOUL_BEASTS.get(e.getId());
        if (synced != null) return synced;
        int fallback = 1;
        // v28：血条颜色 / “高阶魂兽” 按这只魂兽自己的年份档位（dl_beast_agetier），没有时退回物种基础档位
        for (String t : e.getCommandTags()) {
            if (t.startsWith("dl_beast_agetier")) {
                try {
                    return Integer.parseInt(t.substring("dl_beast_agetier".length()));
                } catch (NumberFormatException ignored) {
                }
            }
            if (t.startsWith("dl_beast_tier")) {
                try {
                    fallback = Integer.parseInt(t.substring("dl_beast_tier".length()));
                } catch (NumberFormatException ignored) {
                }
            }
        }
        return fallback;
    }

    /** 是否是需要显示血条的“怪物”：当前 Boss、魂兽、Boss 载体，或未带任何 dl_ 标签的敌对生物（NPC 排除）。 */
    private static boolean isMonster(Entity e) {
        if (bossId >= 0 && e.getId() == bossId) return true;
        if (isSoulBeast(e) || isBoss(e)) return true;
        if (!(e instanceof HostileEntity)) return false;
        for (String t : e.getCommandTags()) {
            if (t.startsWith("dl_")) return false;
        }
        return true;
    }

    // v1304 性能：每 4 tick 才做一次 48 格实体检索并重建血条列表；伤害飘字仍每 tick 用缓存列表监视血量。
    // 血条闪烁的真正根因是魂环 health_boost 每秒续时触发原版最大生命钳制（已由 GrowthManager 属性修饰符修复），
    // 与 4 tick 缓存无关，因此恢复缓存不会让血条闪烁。
    private static final List<LivingEntity> NEARBY = new ArrayList<>();
    /** v50 性能：复用去重集合，避免每 tick new HashSet。 */
    private static final Set<UUID> SEEN = new HashSet<>();
    /** v1.5.0：服务端同步的附近魂兽（实体 id → 年份档位）；客户端实体没有命令标签，必须靠同步。 */
    private static final Map<Integer, Integer> SOUL_BEASTS = new HashMap<>();

    public static void setBeasts(int[] ids, int[] tiers) {
        SOUL_BEASTS.clear();
        for (int i = 0; i < ids.length && i < tiers.length; i++) {
            SOUL_BEASTS.put(ids[i], tiers[i]);
        }
    }

    public static void clearBeasts() {
        SOUL_BEASTS.clear();
    }

    /** 原地移除过期伤害飘字（v50：不再每 tick/每帧创建 removeIf lambda）。 */
    private static void purgeExpiredDmgs(long now) {
        int w = 0;
        for (int i = 0; i < DMGS.size(); i++) {
            Dmg d = DMGS.get(i);
            if (now - d.bornMs <= DMG_LIFE_MS) {
                DMGS.set(w++, d);
            }
        }
        if (w < DMGS.size()) {
            DMGS.subList(w, DMGS.size()).clear();
        }
    }

    // ------------------------------------------------------------------ 客户端 tick：血量监视 → 伤害飘字
    private static void onClientTick(MinecraftClient client) {
        clientTicks++;
        if (client.world == null || client.player == null) {
            NEARBY.clear();
            TRACK.clear();
            DMGS.clear();
            HUD_MOBS.clear();
            SOUL_BEASTS.clear();
            return;
        }
        ClientPlayerEntity player = client.player;
        boolean refresh = clientTicks % 4 == 0;
        if (refresh) {
            List<LivingEntity> nearby = client.world.getEntitiesByClass(LivingEntity.class,
                    player.getBoundingBox().expand(RANGE), e -> !(e instanceof ClientPlayerEntity)
                            && !(e instanceof ArmorStandEntity) && !e.isSpectator() && !e.isRemoved());
            NEARBY.clear();
            NEARBY.addAll(nearby);
            refreshHudMobs(player, NEARBY);
        }
        long now=System.currentTimeMillis();
        // The personal damage feed must never count another player's hit or a despawn.
        if(CombatInput.fighting()){
            if(!TRACK.isEmpty())TRACK.clear();
        }else{
            Set<UUID> seen = SEEN;
            seen.clear();
            for (LivingEntity e : NEARBY) {
                if (e == null || e.isRemoved() || e.isSpectator()) continue;
                if (!isMonster(e)) continue;
                UUID id = e.getUuid();
                seen.add(id);
                float hp = e.getHealth();
                float max = Math.max(1.0f, e.getMaxHealth());
                HpTrack t = TRACK.get(id);
                if (t == null) {
                    t = new HpTrack();
                    t.hp = hp;
                    t.max = max;
                    TRACK.put(id, t);
                } else {
                    // 最大生命变化（例如刚同步完成）时只重置基准，不飘字
                    if (Math.abs(t.max - max) > 0.01f && hp >= t.hp) {
                        t.hp = hp;
                        t.max = max;
                    } else if (hp < t.hp - 0.05f) {
                        float dmg = t.hp - hp;
                        double ratio = dmg / max;
                        int color = 0xFFFFFFFF;
                        float scale = 0.86f;
                        if (dmg >= 40.0f || ratio >= 0.25) {
                            color = 0xFFFFE14A; // 金：重击
                            scale = 1.06f;
                        } else if (dmg >= 15.0f || ratio >= 0.12) {
                            color = 0xFFFFA53D; // 橙：中击
                            scale = 0.96f;
                        }
                        String txt = formatDmg(dmg);
                        if(CombatInput.focus(e))DMGS.add(new Dmg(txt, color, now, scale));
                        t.hp = hp;
                    } else if (hp > t.hp + 0.05f) {
                        t.hp = hp; // 回血不飘字，只同步基准
                    }
                    t.max = max;
                }
                t.lastSeenTick = clientTicks;
                t.x = e.getX();
                t.y = e.getY();
                t.z = e.getZ();
            }
            TRACK.keySet().retainAll(seen);
        }
        // v1303：顶部 Boss 血条的受伤缓冲状态推进（取消受击整条闪白与扫光）
        updateBossState(client);
        // 过期飘字清理
        purgeExpiredDmgs(now);
        if (DMGS.size() > 10) {
            DMGS.subList(0, DMGS.size() - 10).clear();
        }
    }

    private static void refreshHudMobs(ClientPlayerEntity player, List<LivingEntity> nearby) {
        HUD_MOBS.clear();
        for (LivingEntity e : nearby) {
            if (!isMonster(e) || e.getHealth() <= 0.0f) continue;
            HudMob hm = new HudMob();
            hm.entity = e;
            hm.boss = isBoss(e);
            hm.soulBeast = isSoulBeast(e);
            hm.tier = hm.soulBeast ? beastTier(e) : 1;
            hm.distSq = e.squaredDistanceTo(player);
            HUD_MOBS.add(hm);
        }
        HUD_MOBS.sort(Comparator.comparingDouble(h -> CombatInput.focus(h.entity)?-1:h.distSq));
    }

    private static void updateBossState(MinecraftClient client) {
        if (bossId < 0 || client.world == null) {
            bossLagHp = -1f;
            bossShownHp = -1f;
            return;
        }
        Entity be = client.world.getEntityById(bossId);
        if (!(be instanceof LivingEntity ble) || !ble.isAlive()) {
            bossLagHp = -1f;
            bossShownHp = -1f;
            return;
        }
        float hp = ble.getHealth();
        float max = Math.max(1.0f, ble.getMaxHealth());
        if (bossLagHp < 0f || bossLagHp > max) bossLagHp = hp;
        if (bossLagHp > hp) {
            // 缓冲条按最大生命的 1.6%/tick + 固定值追赶，快速下落时能看清这一击削了多少
            bossLagHp = Math.max(hp, bossLagHp - max * 0.016f - 0.4f);
        } else {
            bossLagHp = hp;
        }
        bossShownHp = hp;
    }

    private static String formatDmg(float dmg) {
        if (Math.abs(dmg - Math.round(dmg)) < 0.06f) {
            return String.valueOf(Math.round(dmg));
        }
        return String.format(java.util.Locale.ROOT, "%.1f", dmg);
    }

    // ------------------------------------------------------------------ 世界坐标 → 屏幕坐标
    private static final class ScreenPos {
        int x, y;
        double depth;
    }

    private static ScreenPos project(MinecraftClient client, double wx, double wy, double wz) {
        Camera cam = client.gameRenderer.getCamera();
        Vec3d cp = cam.getPos();
        double dx = wx - cp.x;
        double dy = wy - cp.y;
        double dz = wz - cp.z;
        double yaw = Math.toRadians(cam.getYaw());
        double pitch = Math.toRadians(cam.getPitch());
        double sinY = Math.sin(yaw);
        double cosY = Math.cos(yaw);
        double sinP = Math.sin(pitch);
        double cosP = Math.cos(pitch);
        // 右方向 (-cosY, 0, -sinY)，前方向 (-sinY*cosP, -sinP, cosY*cosP)，上方向 (-sinY*sinP, cosP, cosY*sinP)
        double xc = dx * (-cosY) + dz * (-sinY);
        double yc = dx * (-sinY * sinP) + dy * cosP + dz * (cosY * sinP);
        double zc = dx * (-sinY * cosP) + dy * (-sinP) + dz * (cosY * cosP);
        if (zc <= 0.08) return null;
        double fov = client.options.getFov().getValue();
        double tanHalf = Math.tan(Math.toRadians(fov * 0.5));
        int sw = client.getWindow().getScaledWidth();
        int sh = client.getWindow().getScaledHeight();
        double aspect = (double) sw / (double) sh;
        double ndcX = xc / (zc * tanHalf * aspect);
        double ndcY = yc / (zc * tanHalf);
        if (Math.abs(ndcX) > 1.25 || Math.abs(ndcY) > 1.25) return null;
        ScreenPos p = new ScreenPos();
        p.x = (int) Math.round((ndcX * 0.5 + 0.5) * sw);
        p.y = (int) Math.round((0.5 - ndcY * 0.5) * sh);
        p.depth = zc;
        return p;
    }

    // ------------------------------------------------------------------ v26 顶部固定 Boss 血条
    private static void drawTopBossBar(DrawContext context, TextRenderer tr, MinecraftClient client) {
        if (bossId < 0 || client.world == null) return;
        Entity be = client.world.getEntityById(bossId);
        if (!(be instanceof LivingEntity boss) || !boss.isAlive()) return;
        int sw = client.getWindow().getScaledWidth();
        int barW = MathHelper.clamp((int) (sw * 0.36f), 200, 420);
        int barH = 11;
        int x0 = (sw - barW) / 2;
        int y0 = 24;
        float hp = Math.max(0.0f, boss.getHealth());
        float max = Math.max(1.0f, boss.getMaxHealth());
        float ratio = MathHelper.clamp(hp / max, 0.0f, 1.0f);
        float lag = bossLagHp < 0f ? ratio : MathHelper.clamp(bossLagHp / max, 0.0f, 1.0f);
        if (lag < ratio) lag = ratio;

        // 半透明背板 + 细金边（名字行 18px + 血条 11px + 底部留白）
        context.fill(x0 - 12, y0 - 20, x0 + barW + 12, y0 + barH + 8, 0x8C0A0810);
        context.drawBorder(x0 - 12, y0 - 20, barW + 24, barH + 28, 0x80E8B93A);

        // Boss 名字（居中，金色、带阴影）
        String title = bossName.isEmpty() ? boss.getDisplayName().getString() : bossName;
        context.drawCenteredTextWithShadow(tr, "◆ " + title + " ◆", sw / 2, y0 - 16, 0xFFFFD24A);
        // 名字左侧小标 BOSS
        context.drawTextWithShadow(tr, "BOSS", x0 - 4, y0 - 15, 0xFFE5484D);

        // 血条框：金色描边 → 深色底槽
        context.fill(x0 - 2, y0 - 2, x0 + barW + 2, y0 + barH + 2, 0xFFE8B93A);
        context.fill(x0 - 1, y0 - 1, x0 + barW + 1, y0 + barH + 1, 0xFF120C16);
        context.fill(x0, y0, x0 + barW, y0 + barH, 0xFF2A1420);

        // 受伤缓冲条（亮米色）：展示刚被削掉、正在缓慢回落的血量
        int lw = Math.round(barW * lag);
        if (lw > 0) {
            context.fill(x0, y0, x0 + lw, y0 + barH, 0xBBFFF0B0);
        }
        // 实际血量：随比例由暗红 → 绯红 → 橙金过渡
        int fw = Math.round(barW * ratio);
        if (fw > 0) {
            int col = ratio > 0.55f ? 0xFFD63C3C : (ratio > 0.28f ? 0xFFE5702A : 0xFFFFB03A);
            context.fill(x0, y0, x0 + fw, y0 + barH, col);
            context.fill(x0, y0, x0 + fw, y0 + 2, 0x55FFFFFF);          // 顶部高光
            context.fill(x0, y0 + barH - 2, x0 + fw, y0 + barH, 0x44000000); // 底部阴影
        }
        // 10% 刻度
        for (int i = 1; i < 10; i++) {
            int tx = x0 + barW * i / 10;
            context.fill(tx, y0, tx + 1, y0 + barH, 0x55000000);
        }

        // 血量数值 + 百分比（压在血条正中，小号带阴影）
        String hpTxt = ((int) Math.ceil(hp)) + " / " + ((int) Math.ceil(max))
                + "  (" + Math.round(ratio * 100f) + "%)";
        MatrixStack m = context.getMatrices();
        m.push();
        m.translate(sw / 2f, y0 + 1.5f, 0f);
        m.scale(0.72f, 0.72f, 1.0f);
        context.drawCenteredTextWithShadow(tr, hpTxt, 0, 0, 0xFFFFFFFF);
        m.pop();
    }

    // ------------------------------------------------------------------ HUD 渲染
    private static void onHudRender(DrawContext context, float tickDelta) {
        if (BossStage.showingIntro()) return;
        MinecraftClient client = MinecraftClient.getInstance();
        if (client.world == null || client.player == null) return;
        if (client.options.hudHidden || client.currentScreen!=null) return;

        // ---- 1. 怪物 / Boss 血条（v38：使用每 4 tick 刷新的 HUD_MOBS 缓存，渲染线程零检索/零排序） ----
        TextRenderer tr = client.textRenderer;
        int hudSw = client.getWindow().getScaledWidth();
        int hudSh = client.getWindow().getScaledHeight();
        int drawn = 0;
        for (int i = 0; i < HUD_MOBS.size(); i++) {
            if (drawn >= (CombatInput.fighting()?4:8)) break;
            HudMob hm = HUD_MOBS.get(i);
            LivingEntity e = hm.entity;
            if (e == null || e.isRemoved() || e.getHealth() <= 0.0f) continue;
            // v26：当前 Boss 改由屏幕顶部固定血条显示，不再在（巨大的）头顶飘条
            if (bossId >= 0 && e.getId() == bossId) continue;
            double distSq = e.squaredDistanceTo(client.player);
            double dist = Math.sqrt(distSq);
            boolean focused=CombatInput.focus(e);
            if(!focused && (dist>26 || (dist>12 && e.getHealth()>=e.getMaxHealth()) || e.isInvisibleTo(client.player)))continue;
            var at=e.getLerpedPos(tickDelta);
            ScreenPos sp = project(client, at.x, at.y + e.getHeight() + 0.42, at.z);
            if (sp == null) continue;
            if (sp.x < -40 || sp.x > hudSw + 40 || sp.y < -30 || sp.y > hudSh + 30) continue;
            boolean boss = hm.boss;
            int tier = hm.tier;
            int border;
            if (boss) {
                border = 0xFFE8B93A;
            } else if (hm.soulBeast) {
                border = switch (tier) {
                    case 2 -> 0xFF5BD75B;
                    case 3 -> 0xFF55AAFF;
                    case 4 -> 0xFFB56BFF;
                    case 5 -> 0xFFFFD24A;
                    default -> 0xFFC5C9CE;
                };
            } else {
                border = 0xFFC0392B;
            }
            double k = MathHelper.clamp(1.0 - (dist - 6.0) / 46.0, 0.55, 1.0);
            int barW = (int) Math.round((boss ? 118 : 82) * k);
            barW = MathHelper.clamp(barW, 30, 118);
            int barH = dist < 14.0 ? 6 : 5;
            float hp = e.getHealth();
            float max = Math.max(1.0f, e.getMaxHealth());
            float ratio = MathHelper.clamp(hp / max, 0.0f, 1.0f);
            int x0 = sp.x - barW / 2;
            int half=Math.max(barW/2,Math.round(Math.min(144,tr.getWidth(e.getDisplayName()))*.36f));
            if(sp.x-half<1||sp.x+half>=hudSw-1)continue;
            int top=BossStage.engaged()?60:15;
            int bottom=hudSh-89;
            int y0=sp.y;
            if(y0<top-20 || y0>bottom || bottom<top)continue;
            y0=Math.max(top,y0);
            if(overlaps(sp.x-half,sp.x+half,y0,drawn)){
                y0-=26;
                if(y0<top || overlaps(sp.x-half,sp.x+half,y0,drawn))continue;
            }
            barLeft[drawn]=sp.x-half;barRight[drawn]=sp.x+half;barY[drawn++]=y0;

            // 外框 + 底
            context.fill(x0 - 1, y0 - 1, x0 + barW + 1, y0 + barH + 1, border);
            context.fill(x0, y0, x0 + barW, y0 + barH, 0xE6101018);
            // 血量
            int fw = Math.max(0, Math.round(barW * ratio));
            if (fw > 0) {
                int col = ratio > 0.5f ? 0xFF4CD964 : (ratio > 0.25f ? 0xFFF5C542 : 0xFFFF453A);
                context.fill(x0, y0, x0 + fw, y0 + barH, col);
                if (barH >= 5) {
                    context.fill(x0, y0, x0 + fw, y0 + 1, 0x66FFFFFF); // 顶部高光
                }
            }
            // 10% 刻度
            if (barW >= 48) {
                for (int j = 1; j < 10; j++) {
                    int tx = x0 + barW * j / 10;
                    context.fill(tx, y0, tx + 1, y0 + barH, 0x40000000);
                }
            }

            // 名字（0.78 缩放）
            MatrixStack m = context.getMatrices();
            m.push();
            m.translate(sp.x, y0 - 11.5f, 0);
            float size=Math.min(.72f,2f*half/Math.max(1,tr.getWidth(e.getDisplayName())));
            m.scale(size,size,1.0f);
            context.drawCenteredTextWithShadow(tr, e.getDisplayName(), 0, 0, boss ? 0xFFFFD24A : 0xFFF2F2F2);
            m.pop();

            // 生命数值（0.62 缩放）
            m.push();
            m.translate(sp.x, y0 + barH + 2.0f, 0);
            m.scale(0.62f, 0.62f, 1.0f);
            String hpTxt = ((int) Math.ceil(hp)) + "/" + ((int) Math.ceil(max));
            String finalTxt = boss ? "BOSS  " + hpTxt : (hm.soulBeast && tier >= 4 ? "高阶魂兽  " + hpTxt : hpTxt);
            context.drawCenteredTextWithShadow(tr, finalTxt, 0, 0, 0xFFE6E6E6);
            m.pop();
        }

        // ---- 1.5 v26 顶部固定 Boss 血条 ----
        if(!BossStage.engaged() || !SceneOptions.current.hud) drawTopBossBar(context, tr, client);

        // ---- 2. 伤害数字：屏幕右侧空白处的小号播报栏（不跟随怪物、不遮准星） ----
        long now = System.currentTimeMillis();
        purgeExpiredDmgs(now);
        int sw2 = client.getWindow().getScaledWidth();
        int sh2 = client.getWindow().getScaledHeight();
        float anchorX = sw2 - 16f;
        float anchorY = sh2 * 0.48f;
        int slot = 0;
        for (int i = DMGS.size() - 1; i >= 0 && slot < DMG_MAX_SHOW; i--) {
            Dmg d = DMGS.get(i);
            float age = MathHelper.clamp((now - d.bornMs) / (float) DMG_LIFE_MS, 0f, 1f);
            // 出现：从右向左轻滑 + 轻微弹出；随后缓慢淡出
            float slide = 1f - Math.min(1f, age / 0.12f);
            float pop = age < 0.10f ? 0.74f + 0.26f * (age / 0.10f) : 1.0f - Math.min(0.05f, (age - 0.10f) * 0.22f);
            float alpha = age > 0.68f ? Math.max(0f, 1f - (age - 0.68f) / 0.32f) : 1f;
            if (slot >= 3) alpha *= 0.72f;
            if(alpha<.04f)continue;
            int col = ((int) Math.round(alpha * 255f) << 24) | (d.color & 0x00FFFFFF);
            float s = d.scale * pop;
            int tw = tr.getWidth(d.text);
            float y = anchorY - slot * 13f;
            MatrixStack m = context.getMatrices();
            m.push();
            m.translate(anchorX + slide * 10f, y, 0);
            m.scale(s, s, 1f);
            context.drawTextWithShadow(tr, d.text, -tw, 0, col);
            m.pop();
            slot++;
        }
    }
}