package com.douluo.ui;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/**
 * v29 扩展魂技（第 5~10 槽，16 武魂 × 6 = 96 个）服务端 3D 特效引擎。
 *
 * 每个魂技对应资源包内独立建模的 3D 精模（CMD = 8000 + wid*100 + (slot-5)*10 + 1），
 * 本引擎只负责按各魂技专属的“编排”（12 种运动模式 + 专属粒子调色板 + 延迟分段），
 * 把精模摆出贴合原著描写的形态：如万剑归宗天降剑雨、昊天真身巨灵悬顶、
 * 凤凰领域旋转火域、须弥锤升空后砸地、天使神装环身圣裁、蓝银森罗万象螺旋等。
 * 伤害/控制/冷却全部由数据包结算，本类纯视觉，不重复结算任何伤害。
 */
public final class UltSkillFxManager {
    public static final String TAG = "dl_skill6_fx";
    private static final int MAX_ACTIVE = 420;

    private enum P {BURST, RING, ORBIT, PROJ, RAIN, SLAM, FORM, SHIELD, BEAM, SPIRAL, SLASH, DOMAIN}

    /** 每个魂技的编排参数：pattern / 数量 / 主缩放 / 持续 tick / 半径 / 高度 / 速度或角速度 / 自旋（度/tick）。 */
    private record Cfg(P p, int n, float sc, int life, double r, double h, double spd, float spin) {
    }

    private static Cfg c(P p, int n, float sc, int life, double r, double h, double spd, float spin) {
        return new Cfg(p, n, sc, life, r, h, spd, spin);
    }

    private static final Cfg[][] CFG = new Cfg[17][11];

    static {
        // 1 昊天锤
        CFG[1][5] = c(P.SLAM, 1, 2.6f, 28, 4.0, 6.0, 0, 14f);         // 震地波
        CFG[1][6] = c(P.SLASH, 9, 1.7f, 26, 3.0, 0, 0.62, 34f);       // 昊天九绝
        CFG[1][7] = c(P.FORM, 1, 4.6f, 140, 0, 4.2, 0, 1.6f);         // 器魂真身·昊天真身
        CFG[1][8] = c(P.BURST, 3, 2.8f, 42, 2.4, 1.0, 0, 13f);        // 大须弥锤·碎星
        CFG[1][9] = c(P.SPIRAL, 9, 1.9f, 48, 2.6, 9.0, 0.28, 26f);    // 昊天九绝·破天
        CFG[1][10] = c(P.SLAM, 1, 6.0f, 80, 6.0, 14.0, 0, 18f);       // 神技·一锤定乾坤
        // 2 蓝电霸王龙
        CFG[2][5] = c(P.PROJ, 1, 2.8f, 34, 0, 0, 0.75, 6f);           // 雷霆龙首
        CFG[2][6] = c(P.BEAM, 1, 2.2f, 22, 0, 0, 1.15, 0);            // 雷龙吐息
        CFG[2][7] = c(P.ORBIT, 2, 3.0f, 60, 2.8, 2.2, 0.30, 7f);      // 雷翼风暴
        CFG[2][8] = c(P.RAIN, 10, 1.7f, 38, 7.0, 18.0, 0, 20f);       // 蓝电神雷劫
        CFG[2][9] = c(P.SPIRAL, 5, 2.8f, 58, 4.2, 8.0, 0.22, 16f);    // 雷龙灭世
        CFG[2][10] = c(P.RAIN, 14, 2.2f, 48, 8.0, 22.0, 0, 26f);      // 神技·九天雷罚
        // 3 邪火凤凰
        CFG[3][5] = c(P.RAIN, 12, 1.8f, 36, 7.0, 18.0, 0, 22f);       // 凤凰流星雨
        CFG[3][6] = c(P.PROJ, 1, 3.1f, 34, 0, 0, 1.0, 10f);           // 凤凰穿云击
        CFG[3][7] = c(P.FORM, 1, 4.0f, 90, 0, 3.0, 0, 2.0f);          // 凤翼天翔
        CFG[3][8] = c(P.BURST, 8, 1.9f, 60, 3.2, 0.8, 0, 6f);         // 十首火凤凰
        CFG[3][9] = c(P.DOMAIN, 6, 2.2f, 120, 6.5, 2.6, 0, 0f);       // 凤凰领域
        CFG[3][10] = c(P.FORM, 1, 6.0f, 160, 0, 5.0, 0, 1.8f);        // 神技·浴火涅槃·焚天
        // 4 白虎
        CFG[4][5] = c(P.FORM, 1, 3.6f, 100, 0, 2.6, 0, 1.2f);         // 白虎魔神变
        CFG[4][6] = c(P.SLASH, 4, 2.4f, 24, 0, 0, 0.85, 28f);         // 白虎破灭杀
        CFG[4][7] = c(P.FORM, 1, 5.0f, 150, 0, 3.8, 0, 1.0f);         // 白虎真身
        CFG[4][8] = c(P.DOMAIN, 4, 3.2f, 130, 7.0, 3.0, 0, 0f);       // 白虎领域
        CFG[4][9] = c(P.BURST, 1, 4.2f, 36, 0, 0.5, 0, 6f);           // 白虎裂天啸
        CFG[4][10] = c(P.SLAM, 1, 6.5f, 70, 7.0, 16.0, 0, 12f);       // 神技·白虎镇天吼
        // 5 七杀剑
        CFG[5][5] = c(P.ORBIT, 4, 2.2f, 50, 3.2, 1.8, 0.22, 22f);     // 威震四方
        CFG[5][6] = c(P.RAIN, 16, 1.5f, 44, 7.0, 20.0, 0, 16f);       // 万剑归宗
        CFG[5][7] = c(P.FORM, 1, 4.8f, 150, 0, 4.4, 0, 1.4f);         // 七杀真身
        CFG[5][8] = c(P.SLASH, 8, 2.8f, 34, 5.0, 0, 0.70, 12f);       // 移山填海
        CFG[5][9] = c(P.SLASH, 2, 4.0f, 30, 0, 0, 0.95, 32f);         // 神魔两斩
        CFG[5][10] = c(P.FORM, 1, 5.5f, 160, 0, 1.5, 0, 1.8f);        // 神技·人剑合一·七杀领域
        // 6 六翼天使
        CFG[6][5] = c(P.PROJ, 1, 3.2f, 36, 0, 0, 1.0, 8f);            // 神圣之剑
        CFG[6][6] = c(P.BURST, 1, 4.0f, 32, 0, 0.4, 0, 7f);           // 天使咆哮
        CFG[6][7] = c(P.FORM, 1, 4.6f, 120, 0, 4.6, 0, 0.8f);         // 天使虚像
        CFG[6][8] = c(P.DOMAIN, 6, 2.6f, 130, 7.0, 2.8, 0, 0f);       // 天使领域
        CFG[6][9] = c(P.RAIN, 12, 2.1f, 42, 8.0, 20.0, 0, 18f);       // 六翼审判
        CFG[6][10] = c(P.FORM, 1, 5.8f, 170, 0, 4.0, 0, 1.2f);        // 神技·天使神装·圣裁
        // 7 蓝银皇
        CFG[7][5] = c(P.BURST, 12, 1.5f, 40, 4.0, 0.2, 0, 3f);        // 蓝银突刺阵
        CFG[7][6] = c(P.BURST, 5, 2.2f, 44, 2.8, 1.0, 0, 10f);        // 蓝银邪魔镜之灭
        CFG[7][7] = c(P.PROJ, 1, 3.2f, 36, 0, 0, 0.8, 8f);            // 蓝银虎鲸魔之摄
        CFG[7][8] = c(P.SPIRAL, 3, 3.0f, 70, 3.6, 10.0, 0.16, 9f);    // 蓝银天青龙之魂
        CFG[7][9] = c(P.ORBIT, 5, 2.0f, 70, 2.6, 1.2, 0.25, 5f);      // 蓝银青龙缠之韧
        CFG[7][10] = c(P.DOMAIN, 8, 2.6f, 160, 7.0, 3.0, 0, 0f);      // 神技·蓝银领域·森罗万象
        // 8 碧磷蛇皇
        CFG[8][5] = c(P.SHIELD, 4, 2.4f, 100, 2.4, 1.4, 0.09, 9f);    // 蛇蟒天罡盾
        CFG[8][6] = c(P.DOMAIN, 6, 2.0f, 110, 6.0, 2.4, 0, 0f);       // 碧磷迷阵
        CFG[8][7] = c(P.RING, 1, 5.2f, 70, 0, 2.2, 0, 2.0f);          // 碧磷紫毒·蛇皇毒潮
        CFG[8][8] = c(P.BURST, 1, 4.2f, 60, 0, 1.2, 0, 9f);           // 时光凝固
        CFG[8][9] = c(P.BEAM, 1, 2.8f, 28, 0, 0, 1.1, 0);             // 碧磷神光
        CFG[8][10] = c(P.DOMAIN, 8, 2.6f, 160, 8.0, 3.2, 0, 0f);      // 神技·毒雾领域·万毒归墟
        // 9 幽冥灵猫
        CFG[9][5] = c(P.BURST, 6, 1.8f, 44, 3.0, 0.3, 0, 6f);         // 幽冥影分身
        CFG[9][6] = c(P.SLASH, 6, 1.8f, 26, 0, 0, 0.95, 26f);         // 幽冥影相连
        CFG[9][7] = c(P.SHIELD, 3, 2.2f, 90, 1.9, 1.0, 0.14, 12f);    // 幽冥附体
        CFG[9][8] = c(P.SPIRAL, 10, 1.4f, 44, 3.4, 4.0, 0.5, 32f);    // 幽冥千影·鬼步
        CFG[9][9] = c(P.SLASH, 9, 2.2f, 34, 0, 0, 1.0, 24f);          // 幽冥九命绝杀
        CFG[9][10] = c(P.FORM, 1, 5.2f, 140, 0, 3.2, 0, 1.4f);        // 神技·幽冥白虎·裂空
        // 10 奇茸通天菊
        CFG[10][5] = c(P.ORBIT, 6, 1.5f, 50, 3.0, 1.6, 0.25, 12f);    // 寒英之聚
        CFG[10][6] = c(P.BEAM, 1, 2.4f, 24, 0, 0, 0.9, 0);            // 金蕊泛流霞
        CFG[10][7] = c(P.BURST, 8, 1.6f, 50, 3.4, 0.4, 0, 9f);        // 流光万丈
        CFG[10][8] = c(P.RAIN, 14, 1.4f, 44, 7.0, 18.0, 0, 14f);      // 菊花残满地伤
        CFG[10][9] = c(P.DOMAIN, 6, 2.4f, 120, 6.0, 2.6, 0, 0f);      // 两极静止领域
        CFG[10][10] = c(P.DOMAIN, 10, 2.4f, 160, 8.0, 3.0, 0, 0f);    // 神技·万华天裁
        // 11 死亡蛛皇
        CFG[11][5] = c(P.DOMAIN, 5, 2.0f, 100, 5.5, 2.2, 0, 0f);      // 死亡毒雾
        CFG[11][6] = c(P.SLASH, 3, 2.6f, 24, 0, 0, 1.05, 28f);        // 死亡猎杀
        CFG[11][7] = c(P.BURST, 8, 1.8f, 38, 3.6, 0.4, 0, 4f);        // 嗜血蛛刺
        CFG[11][8] = c(P.BURST, 5, 2.6f, 60, 3.2, 0.5, 0, 4f);        // 蛛皇分身
        CFG[11][9] = c(P.SHIELD, 4, 2.6f, 110, 2.0, 1.0, 0.10, 12f);  // 不死之身
        CFG[11][10] = c(P.SLASH, 6, 3.6f, 40, 4.5, 0, 0.9, 32f);       // 神技·罗刹魔镰·修罗审判
        // 12 鬼魅
        CFG[12][5] = c(P.BURST, 1, 3.6f, 36, 0, 0.4, 0, 5f);          // 巨变鬼手
        CFG[12][6] = c(P.RING, 1, 5.2f, 70, 0, 2.4, 0, 1.6f);         // 鬼门关
        CFG[12][7] = c(P.RING, 1, 5.8f, 60, 0, 1.2, 0, 2.2f);         // 黑影地潭手
        CFG[12][8] = c(P.ORBIT, 6, 1.9f, 70, 3.2, 1.6, 0.28, 11f);    // 魑魅魍魉
        CFG[12][9] = c(P.SPIRAL, 8, 2.0f, 54, 3.8, 8.0, 0.30, 16f);   // 地狱魍魉
        CFG[12][10] = c(P.FORM, 1, 5.0f, 150, 0, 2.6, 0, 1.4f);       // 神技·黑狱鬼甲·万鬼朝宗
        // 13 七宝琉璃塔
        CFG[13][5] = c(P.ORBIT, 2, 2.8f, 90, 1.9, 2.0, 0.15, 7f);     // 攻击增幅·五曰攻
        CFG[13][6] = c(P.SHIELD, 6, 1.8f, 100, 2.4, 1.4, 0.09, 9f);   // 属性增幅·六曰增
        CFG[13][7] = c(P.FORM, 1, 4.8f, 150, 0, 3.4, 0, 1.2f);        // 九宝真身
        CFG[13][8] = c(P.SHIELD, 1, 3.4f, 110, 0, 1.2, 0.05, 5f);     // 九宝神光护体
        CFG[13][9] = c(P.BURST, 1, 4.4f, 50, 0, 1.0, 0, 9f);          // 九宝无敌神光
        CFG[13][10] = c(P.DOMAIN, 7, 2.4f, 160, 6.5, 3.0, 0, 0f);     // 神技·七宝领域·七宝神辉
        // 14 九心海棠
        CFG[14][5] = c(P.SHIELD, 4, 2.2f, 100, 2.2, 1.4, 0.08, 7f);   // 海棠守护
        CFG[14][6] = c(P.BURST, 5, 2.2f, 54, 2.6, 1.2, 0, 7f);        // 镜花水月
        CFG[14][7] = c(P.RAIN, 14, 1.5f, 44, 7.0, 18.0, 0, 14f);      // 落英缤纷·花雨葬
        CFG[14][8] = c(P.DOMAIN, 8, 2.0f, 130, 6.0, 2.2, 0, 0f);      // 九心轮回·涅槃花海
        CFG[14][9] = c(P.DOMAIN, 8, 2.2f, 150, 7.0, 2.8, 0, 0f);      // 九心领域·万花朝圣
        CFG[14][10] = c(P.FORM, 1, 4.6f, 160, 0, 4.0, 0, 1.2f);       // 神技·九心海棠·长生渡
        // 15 香肠
        CFG[15][5] = c(P.PROJ, 1, 2.6f, 34, 0, 0, 1.15, 12f);         // 急速飞行蘑菇肠
        CFG[15][6] = c(P.BURST, 1, 3.2f, 44, 0, 0.4, 0, 8f);          // 超越极限墨绿肠
        CFG[15][7] = c(P.BURST, 4, 2.2f, 54, 2.4, 0.4, 0, 5f);        // 复制镜像肠
        CFG[15][8] = c(P.ORBIT, 5, 1.6f, 80, 2.2, 1.8, 0.45, 18f);    // 坚挺金苍蝇
        CFG[15][9] = c(P.BURST, 6, 2.2f, 60, 3.0, 0.6, 0, 12f);       // 多一半钻石肠
        CFG[15][10] = c(P.DOMAIN, 7, 1.8f, 150, 5.5, 2.2, 0, 0f);     // 神技·食神盛宴·水晶毛虫肠
        // 16 柔骨兔
        CFG[16][5] = c(P.BURST, 1, 2.6f, 26, 0, 0.2, 0, 22f);         // 瞬移
        CFG[16][6] = c(P.SHIELD, 3, 2.6f, 90, 1.7, 1.2, 0.12, 12f);   // 无敌金身
        CFG[16][7] = c(P.ORBIT, 4, 2.2f, 80, 2.0, 1.4, 0.20, 8f);     // 柔骨锁
        CFG[16][8] = c(P.SLASH, 8, 2.0f, 32, 0, 0, 1.05, 28f);        // 虚无·爆杀八段摔
        CFG[16][9] = c(P.BURST, 1, 5.2f, 70, 0, 4.0, 0, 6f);          // 九天之月
        CFG[16][10] = c(P.DOMAIN, 8, 2.2f, 160, 6.5, 2.8, 0, 0f);     // 神技·金丝魔网·月华天牢
    }

    private static final class U {
        final ServerWorld w;
        final int cmd;
        final P p;
        final int theme;
        final int life;
        final float s0;
        final float s1;
        final float spin;
        final boolean billboard;
        Vec3d origin = Vec3d.ZERO;
        Vec3d dir = Vec3d.ZERO;
        Vec3d vel = Vec3d.ZERO;
        Vec3d target = Vec3d.ZERO;
        Vec3d followOff = Vec3d.ZERO;
        Vec3d lastBase = Vec3d.ZERO;
        UUID ownerId;
        int age = 0;
        boolean spawned = false;
        boolean landed = false;
        boolean impacted = false;
        DisplayEntity.ItemDisplayEntity entity;
        double orbR = 0, orbR1 = 0, orbA = 0, orbSpd = 0, orbH = 0, orbH1 = 0, orbH2 = 0;
        float yaw0 = 0f;
        float pitch0 = 0f;

        U(ServerWorld w, int cmd, P p, int theme, int life, int delay, float s0, float s1, float spin, boolean billboard) {
            this.w = w;
            this.cmd = cmd;
            this.p = p;
            this.theme = theme;
            this.life = Math.max(4, life);
            this.s0 = s0;
            this.s1 = s1;
            this.spin = spin;
            this.billboard = billboard;
            this.age = -Math.max(0, delay);
        }
    }

    private static final List<U> ACTIVE = new ArrayList<>();

    private UltSkillFxManager() {
    }

    // ====================================================================== 对外入口

    /** 第 5~10 槽魂技施放时由 SkillFxManager.detectCasts 调用（纯视觉）。 */
    public static void castSkillFx(ServerPlayerEntity player, int wid, int slot) {
        if (player == null || wid < 1 || wid > 16 || slot < 5 || slot > 10) {
            return;
        }
        if (!(player.getWorld() instanceof ServerWorld w)) {
            return;
        }
        Cfg cf = CFG[wid][slot];
        if (cf == null) {
            return;
        }
        int cmd = 8000 + wid * 100 + (slot - 5) * 10 + 1;
        int theme = theme(wid, slot);
        Vec3d eye = player.getEyePos();
        Vec3d look = player.getRotationVec(1.0f);
        Vec3d dir = new Vec3d(look.x, 0, look.z);
        if (dir.lengthSquared() < 1e-4) {
            dir = new Vec3d(0, 0, 1);
        }
        dir = dir.normalize();
        Vec3d pos = player.getPos();
        double gy = groundY(w, pos.x, pos.y, pos.z);
        Vec3d ground = new Vec3d(pos.x, gy + 0.05, pos.z);
        float pyaw = player.getYaw();

        switch (cf.p) {
            case BURST -> {
                for (int i = 0; i < cf.n; i++) {
                    double a = cf.n > 1 ? i * Math.PI * 2 / cf.n : 0;
                    double rr = cf.n > 1 ? cf.r : 0;
                    Vec3d at = new Vec3d(pos.x + Math.cos(a) * rr, gy + 0.08 + cf.h, pos.z + Math.sin(a) * rr);
                    float s0 = cf.sc * (cf.n > 1 ? 0.62f : 0.68f);
                    float s1 = cf.sc * (cf.n > 1 ? 0.98f : 1.16f);
                    U u = new U(w, cmd, P.BURST, theme, cf.life, 0, s0, s1, cf.spin, false);
                    u.origin = at;
                    u.orbH = 0.35 + (i % 3) * 0.15;
                    u.yaw0 = pyaw + i * 23f + (float) (a * 57.3);
                    add(u);
                }
                addGroundRing(w, wid, theme, ground, cf.sc * 1.28f, Math.min(80, cf.life + 18), 1.4f, 0, (int) (cf.life * 0.48));
                themeBurst(w, theme, new Vec3d(pos.x, gy + 1.2, pos.z), cf.sc * 0.8f, cf.n > 2 ? 34 : 24);
            }
            case RING -> {
                addGroundRing(w, wid, theme, ground, cf.sc * 1.15f, cf.life, cf.spin, 0, 0);
                U u = new U(w, cmd, P.BURST, theme, cf.life, 4, cf.sc * 0.6f, cf.sc, cf.spin * 0.5f, false);
                u.origin = new Vec3d(pos.x, gy + 0.08 + cf.h, pos.z);
                u.orbH = 0.6;
                u.yaw0 = pyaw;
                add(u);
                themeBurst(w, theme, new Vec3d(pos.x, gy + 1.4, pos.z), cf.sc * 0.75f, 28);
            }
            case ORBIT -> {
                for (int i = 0; i < cf.n; i++) {
                    U u = new U(w, cmd, P.ORBIT, theme, cf.life, i, cf.sc * 0.70f, cf.sc, cf.spin, false);
                    u.ownerId = player.getUuid();
                    u.lastBase = pos;
                    u.orbA = i * Math.PI * 2 / cf.n;
                    u.orbR = cf.r;
                    u.orbR1 = cf.r;
                    u.orbSpd = cf.spd;
                    u.orbH = cf.h;
                    u.orbH1 = cf.h;
                    u.yaw0 = i * 37f;
                    add(u);
                }
                themeBurst(w, theme, pos.add(0, cf.h, 0), 1.6f, 22);
            }
            case PROJ -> {
                Vec3d perp = new Vec3d(-dir.z, 0, dir.x);
                for (int i = 0; i < cf.n; i++) {
                    double off = cf.n > 1 ? (i - (cf.n - 1) / 2.0) * 1.1 : 0;
                    Vec3d start = eye.add(dir.multiply(1.8)).add(perp.multiply(off));
                    U u = new U(w, cmd, P.PROJ, theme, cf.life - i * 2, i * 2, cf.sc * 0.72f, cf.sc, cf.spin, true);
                    u.origin = start;
                    u.vel = dir.multiply(cf.spd).add(0, look.y * cf.spd * 0.55, 0);
                    u.yaw0 = pyaw;
                    add(u);
                }
                themeBurst(w, theme, eye.add(dir.multiply(2.2)), 0.9f, 24);
            }
            case RAIN -> {
                Vec3d center = ground.add(dir.multiply(cf.r * 0.55));
                for (int i = 0; i < cf.n; i++) {
                    double a = i * 2.399963 + 0.4;
                    double rad = cf.r * Math.sqrt((i + 0.5) / cf.n) * 0.88;
                    double px = center.x + Math.cos(a) * rad;
                    double pz = center.z + Math.sin(a) * rad;
                    double py = groundY(w, px, pos.y, pz) + 0.06;
                    U u = new U(w, cmd, P.RAIN, theme, Math.max(18, cf.life - i), i * 2, cf.sc, cf.sc, cf.spin, true);
                    u.origin = new Vec3d(px, py, pz);
                    u.orbH = cf.h * (0.85 + 0.3 * ((i * 37) % 10) / 10.0);
                    u.yaw0 = (i * 53) % 360;
                    add(u);
                }
                themeBurst(w, theme, center.add(0, 1.0, 0), (float) (cf.r * 0.5), 26);
                addGroundRing(w, wid, theme, new Vec3d(center.x, groundY(w, center.x, pos.y, center.z) + 0.05, center.z),
                        (float) (cf.r * 0.95), 34, 1.0f, 8, 0);
            }
            case SLAM -> {
                Vec3d th = ground.add(dir.multiply(cf.r));
                double ty = groundY(w, th.x, pos.y, th.z) + 0.08;
                Vec3d tgt = new Vec3d(th.x, ty, th.z);
                U u = new U(w, cmd, P.SLAM, theme, cf.life, 0, cf.sc * 0.6f, cf.sc, cf.spin, false);
                u.origin = pos;
                u.target = tgt;
                u.orbH = cf.h;
                u.yaw0 = pyaw;
                add(u);
                int dImpact = (int) (cf.life * 0.5);
                addGroundRing(w, wid, theme, new Vec3d(tgt.x, groundY(w, tgt.x, pos.y, tgt.z) + 0.05, tgt.z),
                        (float) Math.max(4.0, cf.r * 1.35), Math.max(34, cf.life - dImpact + 14), 2.2f, dImpact, 0);
                themeBurst(w, theme, eye.add(dir.multiply(1.0)), 1.2f, 18);
                // 神技追加：连发余震（天降小型同款精模 + 第二圈震荡）
                if (cf.sc >= 5.8f) {
                    for (int i = 0; i < 6; i++) {
                        double a = i * 2.399963 + 1.1;
                        double px = tgt.x + Math.cos(a) * cf.r * 0.65;
                        double pz = tgt.z + Math.sin(a) * cf.r * 0.65;
                        U r2 = new U(w, cmd, P.RAIN, theme, 34, 16 + i * 3, cf.sc * 0.42f, cf.sc * 0.42f, 20f, true);
                        r2.origin = new Vec3d(px, groundY(w, px, tgt.y, pz) + 0.05, pz);
                        r2.orbH = cf.h * 0.8;
                        add(r2);
                    }
                }
            }
            case FORM -> {
                Vec3d off = new Vec3d(-dir.x * 2.3, cf.h, -dir.z * 2.3);
                U u = new U(w, cmd, P.FORM, theme, cf.life, 0, cf.sc * 0.55f, cf.sc, cf.spin, false);
                u.ownerId = player.getUuid();
                u.lastBase = pos;
                u.followOff = off;
                u.yaw0 = pyaw;
                add(u);
                addGroundRing(w, wid, theme, ground, Math.min(7.5f, cf.sc * 1.05f), Math.min(110, cf.life), 1.0f, 6, 0);
                if (cf.life >= 150) {
                    // 神技/真身：身侧同款环绕 + 天降余韵
                    for (int i = 0; i < 4; i++) {
                        U o = new U(w, cmd, P.ORBIT, theme, Math.min(120, cf.life), 10 + i * 4, cf.sc * 0.26f, cf.sc * 0.34f, 4f, false);
                        o.ownerId = player.getUuid();
                        o.lastBase = pos;
                        o.orbA = i * Math.PI * 0.5;
                        o.orbR = 4.0;
                        o.orbR1 = 4.0;
                        o.orbSpd = 0.05;
                        o.orbH = 2.0;
                        o.orbH1 = 2.0;
                        o.yaw0 = i * 45f;
                        add(o);
                    }
                }
                themeBurst(w, theme, pos.add(dir.multiply(1.0)).add(0, 2.2, 0), 2.2f, 32);
            }
            case SHIELD -> {
                double rr = cf.r <= 0 ? 1.25 : cf.r;
                for (int i = 0; i < cf.n; i++) {
                    U u = new U(w, cmd, P.SHIELD, theme, cf.life, 0, cf.sc * 0.75f, cf.sc, cf.spin, false);
                    u.ownerId = player.getUuid();
                    u.lastBase = pos;
                    u.orbA = i * Math.PI * 2 / cf.n;
                    u.orbR = rr;
                    u.orbR1 = rr;
                    u.orbSpd = cf.spd <= 0 ? 0.09 : cf.spd;
                    u.orbH = cf.h;
                    u.orbH1 = cf.h;
                    u.yaw0 = i * 45f;
                    add(u);
                }
                addGroundRing(w, wid, theme, ground, cf.sc * 1.35f, cf.life, 1.1f, 0, 0);
                themeBurst(w, theme, pos.add(0, cf.h + 0.6, 0), 1.4f, 22);
            }
            case BEAM -> {
                Vec3d lookN = look.lengthSquared() < 1e-5 ? dir : look.normalize();
                Vec3d start = eye.add(lookN.multiply(2.2));
                U u = new U(w, cmd, P.BEAM, theme, cf.life, 0, cf.sc, cf.sc, 0f, false);
                u.origin = start;
                u.dir = lookN;
                u.vel = lookN.multiply(cf.spd);
                u.yaw0 = yawOf(lookN);
                u.pitch0 = pitchOf(lookN);
                add(u);
                themeBurst(w, theme, eye.add(lookN.multiply(2.0)), 1.2f, 26);
                addGroundRing(w, wid, theme, ground.add(dir.multiply(2.5)), cf.sc * 1.5f, 30, 1.6f, 0, 0);
            }
            case SPIRAL -> {
                for (int i = 0; i < cf.n; i++) {
                    U u = new U(w, cmd, P.SPIRAL, theme, Math.max(24, cf.life - i), i * 2, cf.sc * 0.70f, cf.sc, cf.spin, false);
                    u.ownerId = player.getUuid();
                    u.lastBase = pos;
                    u.orbA = i * Math.PI * 2 / cf.n;
                    u.orbR = cf.r;
                    u.orbR1 = cf.r * 0.8;
                    u.orbSpd = cf.spd <= 0 ? 0.25 : cf.spd;
                    u.orbH = cf.h;
                    u.orbH1 = cf.h;
                    u.yaw0 = i * 31f;
                    add(u);
                }
                themeBurst(w, theme, pos.add(0, 1.2, 0), 1.6f, 24);
                addGroundRing(w, wid, theme, ground, (float) (cf.r * 0.95), Math.min(70, cf.life), 1.2f, 0, 0);
            }
            case DOMAIN -> {
                addGroundRing(w, wid, theme, ground, (float) (cf.r * 1.05), cf.life, 0.7f, 0, 0);
                double oh = 2.0 + Math.max(0, cf.h) * 0.25;
                for (int i = 0; i < cf.n; i++) {
                    U u = new U(w, cmd, P.ORBIT, theme, cf.life, i * 2, cf.sc * 0.70f, cf.sc, 1.0f, false);
                    u.ownerId = player.getUuid();
                    u.lastBase = pos;
                    u.orbA = i * Math.PI * 2 / cf.n;
                    u.orbR = cf.r;
                    u.orbR1 = cf.r;
                    u.orbSpd = 0.030 + (i % 2 == 0 ? 0.004 : -0.004);
                    u.orbH = oh + (i % 2) * 0.9;
                    u.orbH1 = u.orbH;
                    u.yaw0 = i * 40f;
                    add(u);
                }
                U core = new U(w, cmd, P.BURST, theme, cf.life, 0, cf.sc * 1.05f, cf.sc * 2.1f, 0.8f, false);
                core.origin = new Vec3d(pos.x, gy + 3.4, pos.z);
                core.orbH = 0.5;
                core.yaw0 = pyaw;
                add(core);
                themeBurst(w, theme, pos.add(0, 2.4, 0), (float) (cf.r * 0.5), 42);
            }
            case SLASH -> {
                for (int i = 0; i < cf.n; i++) {
                    float offYaw = (i - (cf.n - 1) / 2.0f) * (cf.n > 4 ? 7.5f : 11f);
                    Vec3d d = rotateYaw(look, offYaw);
                    if (d.lengthSquared() < 1e-5) {
                        d = dir;
                    }
                    d = d.normalize();
                    Vec3d lateral = rotateYaw(dir, offYaw + 90f);
                    Vec3d start = eye.add(dir.multiply(1.3)).add(lateral.multiply((i % 2 == 0 ? 1 : -1) * 0.18 * i));
                    U u = new U(w, cmd, P.SLASH, theme, Math.max(16, cf.life - i), i * 2, cf.sc * 0.75f, cf.sc, cf.spin, true);
                    u.origin = start;
                    u.vel = d.multiply(cf.spd);
                    u.yaw0 = offYaw * 2f;
                    add(u);
                }
                themeBurst(w, theme, eye.add(dir.multiply(1.8)), 1.2f, 20);
            }
            default -> {
            }
        }
    }

    public static void tick(MinecraftServer server) {
        Iterator<U> it = ACTIVE.iterator();
        while (it.hasNext()) {
            U u = it.next();
            u.age++;
            if (u.age < 0) {
                continue;
            }
            if (u.age > u.life) {
                discard(u);
                it.remove();
                continue;
            }
            try {
                tickOne(u);
            } catch (Exception ignored) {
            }
        }
        while (ACTIVE.size() > MAX_ACTIVE) {
            U old = ACTIVE.remove(0);
            discard(old);
        }
        if (server.getTicks() % 100 == 0) {
            sweepOrphans(server);
        }
    }

    public static void clearAll(MinecraftServer server) {
        for (U u : ACTIVE) {
            discard(u);
        }
        ACTIVE.clear();
        if (server == null) {
            return;
        }
        for (ServerWorld world : server.getWorlds()) {
            List<? extends net.minecraft.entity.Entity> list = world.getEntitiesByType(EntityType.ITEM_DISPLAY,
                    e -> e.getCommandTags().contains(TAG));
            for (net.minecraft.entity.Entity e : list) {
                e.discard();
            }
        }
    }

    // ====================================================================== 每 tick 动画

    private static void tickOne(U u) {
        float t = u.age / (float) Math.max(1, u.life);
        float k = easeOut(MathHelper.clamp(t, 0f, 1f));
        float fade = t > 0.82f ? Math.max(0.001f, (1f - t) / 0.18f) : 1f;
        switch (u.p) {
            case BURST -> {
                float grow = Math.min(1f, t * 3.0f);
                float sc = (u.s0 + (u.s1 - u.s0) * easeOut(grow)) * fade;
                float yaw = u.yaw0 + u.spin * u.age;
                Vec3d at = u.origin.add(0, Math.sin(Math.min(1f, t * 2f) * Math.PI * 0.5) * u.orbH, 0);
                apply(u, at, sc, sc, sc, yaw, 0f, u.billboard);
                if (u.age % 3 == 0) {
                    themeAt(u.w, u.theme, at, 0.55f * sc, 2);
                }
            }
            case RING -> {
                float grow = easeOut(Math.min(1f, t * 4.0f));
                float sc = (u.s0 + (u.s1 - u.s0) * grow) * fade;
                float yaw = u.yaw0 + u.spin * u.age;
                Vec3d at = u.origin.add(0, 0.02, 0);
                apply(u, at, sc, sc, sc, yaw, 0f, false);
                if (u.age % 4 == 0) {
                    themeRing(u.w, u.theme, u.origin, Math.max(1.2, sc * 0.62), 2);
                }
            }
            case ORBIT, SHIELD, SPIRAL -> {
                ServerPlayerEntity ow = owner(u.w, u.ownerId);
                Vec3d base = u.lastBase;
                if (ow != null && ow.getWorld() == u.w) {
                    base = ow.getPos();
                    u.lastBase = base;
                }
                double ang = u.orbA + u.orbSpd * u.age;
                double rr = u.orbR + (u.orbR1 - u.orbR) * k;
                double hh = u.orbH + (u.orbH1 - u.orbH) * k;
                if (u.p == P.SPIRAL) {
                    hh = u.orbH * (0.10 + 0.90 * t);
                    rr = u.orbR * (0.55 + 0.45 * Math.min(1f, t * 1.8f));
                } else if (u.p == P.SHIELD) {
                    hh = u.orbH + Math.sin(ang * 2.0 + u.yaw0) * 0.12;
                } else {
                    hh = hh + Math.sin(ang * 1.7 + u.yaw0) * 0.16;
                }
                Vec3d at = base.add(Math.cos(ang) * rr, hh, Math.sin(ang) * rr);
                float sc = (u.s0 + (u.s1 - u.s0) * k) * (t > 0.86f ? Math.max(0.001f, (1f - t) / 0.14f) : 1f);
                apply(u, at, sc, sc, sc, u.yaw0 + u.spin * u.age, 0f, false);
                if (u.age % 4 == 0) {
                    themeAt(u.w, u.theme, at, 0.45f * sc, 2);
                }
            }
            case PROJ, SLASH -> {
                Vec3d at = u.origin.add(u.vel.multiply(u.age));
                float sc = (u.s0 + (u.s1 - u.s0) * Math.min(1f, t * 2.6f)) * fade;
                apply(u, at, sc, sc, sc, u.yaw0 + u.spin * u.age, 0f, true);
                if (u.age % 2 == 0) {
                    themeAt(u.w, u.theme, at, 0.5f * sc, u.p == P.SLASH ? 3 : 4);
                }
                if (u.age == 1 || u.age == u.life / 2) {
                    themeBurst(u.w, u.theme, at, 0.9f * sc, 10);
                }
            }
            case RAIN -> {
                float fallT = MathHelper.clamp(t / 0.62f, 0f, 1f);
                double drop = u.orbH * fallT * fallT;
                Vec3d at = u.origin.add(0, u.orbH - drop, 0);
                float sc = u.s1 * (0.42f + 0.58f * fallT);
                if (t > 0.84f) {
                    sc *= Math.max(0.001f, (1f - t) / 0.16f);
                }
                if (fallT >= 0.999f && !u.landed) {
                    u.landed = true;
                    themeBurst(u.w, u.theme, u.origin.add(0, 0.6, 0), 1.7f, 20);
                    u.w.spawnParticles(ParticleTypes.CLOUD, u.origin.x, u.origin.y + 0.3, u.origin.z, 5, 0.6, 0.2, 0.6, 0.02);
                }
                apply(u, at, sc, sc, sc, u.yaw0 + u.spin * u.age, 0f, true);
                if (u.age % 3 == 0) {
                    themeAt(u.w, u.theme, at.add(0, u.landed ? 0.3 : 1.0, 0), 0.45f * sc, 2);
                }
            }
            case SLAM -> {
                double upY = u.origin.y + u.orbH;
                Vec3d mid = new Vec3d(u.origin.x, upY, u.origin.z);
                Vec3d tgt = u.target;
                Vec3d at;
                float sc;
                float yaw;
                if (t < 0.32f) {
                    float q = easeOut(t / 0.32f);
                    at = new Vec3d(mid.x, u.origin.y + 0.6 + (upY - u.origin.y - 0.6) * q, mid.z);
                    sc = u.s0 * (0.55f + 0.45f * q);
                    yaw = u.yaw0 + u.spin * u.age * 2f;
                } else if (t < 0.55f) {
                    float q = MathHelper.clamp((t - 0.32f) / 0.23f, 0f, 1f);
                    float e = q * q;
                    at = new Vec3d(mid.x + (tgt.x - mid.x) * q, upY + (tgt.y - upY) * e, mid.z + (tgt.z - mid.z) * q);
                    sc = u.s0 + (u.s1 - u.s0) * q;
                    yaw = u.yaw0 + u.spin * u.age * 2f;
                } else {
                    float ft = MathHelper.clamp((t - 0.55f) / 0.45f, 0f, 1f);
                    at = tgt;
                    sc = u.s1 * Math.max(0.001f, 1f - ft) * (1f + 0.3f * ft);
                    yaw = u.yaw0 + u.spin * u.age * 0.3f;
                }
                if (t >= 0.50f && !u.impacted) {
                    u.impacted = true;
                    themeBurst(u.w, u.theme, tgt.add(0, 0.6, 0), Math.min(6f, u.s1 * 1.25f), 40);
                    u.w.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, tgt.x, tgt.y + 0.6, tgt.z, 1, 0, 0, 0, 0.0);
                    u.w.spawnParticles(ParticleTypes.LARGE_SMOKE, tgt.x, tgt.y + 0.8, tgt.z, 18, 2.2, 0.6, 2.2, 0.04);
                    u.w.spawnParticles(ParticleTypes.CLOUD, tgt.x, tgt.y + 0.5, tgt.z, 12, 2.8, 0.4, 2.8, 0.08);
                }
                apply(u, at, sc, sc, sc, yaw, 0f, false);
                if (u.age % 2 == 0) {
                    themeAt(u.w, u.theme, at, 0.6f * sc, 3);
                }
            }
            case FORM -> {
                ServerPlayerEntity ow = owner(u.w, u.ownerId);
                Vec3d base = u.lastBase;
                if (ow != null && ow.getWorld() == u.w) {
                    base = ow.getPos();
                    u.lastBase = base;
                }
                float grow = Math.min(1f, t * 5.0f);
                float sc = (u.s0 + (u.s1 - u.s0) * easeOut(grow))
                        * (t > 0.88f ? Math.max(0.001f, (1f - t) / 0.12f) : 1f);
                double bob = Math.sin(u.age * 0.09 + u.life) * 0.25;
                Vec3d at = base.add(u.followOff).add(0, bob, 0);
                apply(u, at, sc, sc, sc, u.yaw0 + u.spin * u.age, 0f, false);
                if (u.age % 4 == 0) {
                    themeAt(u.w, u.theme, at.add(0, 0.3, 0), 1.6f, 4);
                }
                if (u.age % 14 == 0) {
                    int my = (int) Math.floor(u.lastBase.y);
                    u.w.spawnParticles(palette(u.theme).a, u.lastBase.x, my + 0.4, u.lastBase.z, 8, 1.4, 0.4, 1.4, 0.03);
                }
            }
            case BEAM -> {
                Vec3d at = u.origin.add(u.vel.multiply(u.age));
                float sc = u.s0;
                float sx = sc * 0.44f;
                float sy = sc * 0.44f;
                float sz = sc * 2.6f;
                if (t > 0.62f) {
                    float f = Math.max(0.001f, (1f - t) / 0.38f);
                    sx *= f;
                    sy *= f;
                    sz *= f;
                }
                applySized(u, at, sx, sy, sz, u.yaw0, u.pitch0, false);
                if (u.age % 2 == 0) {
                    themeAt(u.w, u.theme, at, 0.8f * sc, 3);
                }
                if (u.age == 1) {
                    themeBurst(u.w, u.theme, at, 1.3f * sc, 22);
                }
            }
            default -> {
            }
        }
    }

    // ====================================================================== 生成与 Display 底层

    private static void add(U u) {
        if (u == null) {
            return;
        }
        ACTIVE.add(u);
    }

    /** 地面法阵：使用资源包原有 5100 系列的圆形阵图模型（平铺贴地）。 */
    private static void addGroundRing(ServerWorld w, int wid, int theme, Vec3d ground, float sc, int life, float spin, int delay, int unused) {
        int ringCmd = 5100 + wid * 10 + 3;
        U u = new U(w, ringCmd, P.RING, theme, Math.max(16, life), delay, Math.max(0.6f, sc * 0.35f), sc, spin, false);
        u.origin = new Vec3d(ground.x, ground.y + 0.02, ground.z);
        u.yaw0 = 0f;
        add(u);
    }

    private static void apply(U u, Vec3d pos, float sx, float sy, float sz, float yaw, float pitch, boolean billboard) {
        if (!u.spawned) {
            DisplayEntity.ItemDisplayEntity d = new DisplayEntity.ItemDisplayEntity(EntityType.ITEM_DISPLAY, u.w);
            d.setPosition(pos.x, pos.y, pos.z);
            ItemStack stack = new ItemStack(Items.AMETHYST_SHARD);
            stack.getOrCreateNbt().putInt("CustomModelData", u.cmd);
            d.getStackReference(0).set(stack);
            d.addCommandTag(TAG);
            u.w.spawnEntity(d);
            u.entity = d;
            u.spawned = true;
        }
        if (u.entity == null || u.entity.isRemoved()) {
            u.age = u.life + 1;
            return;
        }
        SkillFxManager.applyDisplayEx(u.entity, pos.x, pos.y, pos.z, sx, sy, sz, yaw, pitch, billboard, 5.0f);
    }

    private static void applySized(U u, Vec3d pos, float sx, float sy, float sz, float yaw, float pitch, boolean billboard) {
        apply(u, pos, sx, sy, sz, yaw, pitch, billboard);
    }

    private static void discard(U u) {
        if (u != null && u.entity != null) {
            try {
                u.entity.discard();
            } catch (Exception ignored) {
            }
        }
    }

    private static void sweepOrphans(MinecraftServer server) {
        Set<UUID> live = new HashSet<>();
        for (U u : ACTIVE) {
            if (u.entity != null && !u.entity.isRemoved()) {
                live.add(u.entity.getUuid());
            }
        }
        for (ServerPlayerEntity pl : server.getPlayerManager().getPlayerList()) {
            if (!(pl.getWorld() instanceof ServerWorld world)) {
                continue;
            }
            try {
                List<DisplayEntity.ItemDisplayEntity> list = world.getEntitiesByClass(
                        DisplayEntity.ItemDisplayEntity.class, pl.getBoundingBox().expand(96.0, 48.0, 96.0),
                        e -> e.getCommandTags().contains(TAG));
                for (DisplayEntity.ItemDisplayEntity e : list) {
                    if (!live.contains(e.getUuid())) {
                        e.discard();
                    }
                }
            } catch (Exception ignored) {
            }
        }
    }

    private static ServerPlayerEntity owner(ServerWorld w, UUID id) {
        if (id == null || w.getServer() == null) {
            return null;
        }
        return w.getServer().getPlayerManager().getPlayer(id);
    }

    // ====================================================================== 粒子调色板（18 类元素主题）

    private record Palette(ParticleEffect a, ParticleEffect b, ParticleEffect c, DustParticleEffect dust) {
    }

    // v29 性能：18 套调色板与尘埃粒子对象在类加载时一次性构建，施放期间零分配复用
    private static final Palette[] PALETTES = new Palette[18];

    static {
        PALETTES[0] = pal(ParticleTypes.FLAME, ParticleTypes.SOUL_FIRE_FLAME, ParticleTypes.LAVA, 1.0f, 0.45f, 0.12f, 1.9f);
        PALETTES[1] = pal(ParticleTypes.ELECTRIC_SPARK, ParticleTypes.END_ROD, ParticleTypes.GLOW, 0.48f, 0.78f, 1.0f, 1.5f);
        PALETTES[2] = pal(ParticleTypes.END_ROD, ParticleTypes.TOTEM_OF_UNDYING, ParticleTypes.ENCHANT, 1.0f, 0.92f, 0.55f, 1.7f);
        PALETTES[3] = pal(ParticleTypes.HAPPY_VILLAGER, ParticleTypes.SPORE_BLOSSOM_AIR, ParticleTypes.SNEEZE, 0.48f, 0.95f, 0.28f, 1.6f);
        PALETTES[4] = pal(ParticleTypes.SOUL, ParticleTypes.SCULK_SOUL, ParticleTypes.PORTAL, 0.52f, 0.26f, 0.78f, 1.6f);
        PALETTES[5] = pal(ParticleTypes.CRIT, ParticleTypes.ENCHANT, ParticleTypes.END_ROD, 1.0f, 0.82f, 0.35f, 1.8f);
        PALETTES[6] = pal(ParticleTypes.SWEEP_ATTACK, ParticleTypes.END_ROD, ParticleTypes.ENCHANT, 0.76f, 0.95f, 1.0f, 1.5f);
        PALETTES[7] = pal(ParticleTypes.HAPPY_VILLAGER, ParticleTypes.COMPOSTER, ParticleTypes.SPORE_BLOSSOM_AIR, 0.38f, 0.78f, 1.0f, 1.6f);
        PALETTES[8] = pal(ParticleTypes.CHERRY_LEAVES, ParticleTypes.SPORE_BLOSSOM_AIR, ParticleTypes.HEART, 1.0f, 0.62f, 0.82f, 1.6f);
        PALETTES[9] = pal(ParticleTypes.HEART, ParticleTypes.TOTEM_OF_UNDYING, ParticleTypes.HAPPY_VILLAGER, 1.0f, 0.86f, 0.92f, 1.5f);
        PALETTES[10] = pal(ParticleTypes.ENCHANT, ParticleTypes.END_ROD, ParticleTypes.TOTEM_OF_UNDYING, 1.0f, 0.85f, 0.42f, 1.8f);
        PALETTES[11] = pal(ParticleTypes.COMPOSTER, ParticleTypes.HAPPY_VILLAGER, ParticleTypes.CRIT, 1.0f, 0.58f, 0.22f, 1.6f);
        PALETTES[12] = pal(ParticleTypes.END_ROD, ParticleTypes.SNOWFLAKE, ParticleTypes.WHITE_ASH, 0.95f, 0.95f, 1.0f, 1.5f);
        PALETTES[13] = pal(ParticleTypes.END_ROD, ParticleTypes.CRIT, ParticleTypes.SWEEP_ATTACK, 1.0f, 0.97f, 0.82f, 1.8f);
        PALETTES[14] = pal(ParticleTypes.SNEEZE, ParticleTypes.ITEM_SLIME, ParticleTypes.COMPOSTER, 0.36f, 0.82f, 0.22f, 1.6f);
        PALETTES[15] = pal(ParticleTypes.SCULK_SOUL, ParticleTypes.SOUL, ParticleTypes.LARGE_SMOKE, 0.30f, 0.30f, 0.42f, 1.7f);
        PALETTES[16] = pal(ParticleTypes.SNOWFLAKE, ParticleTypes.END_ROD, ParticleTypes.WHITE_ASH, 0.70f, 0.90f, 1.0f, 1.5f);
        PALETTES[17] = pal(ParticleTypes.CRIT, ParticleTypes.GLOW, ParticleTypes.SNOWFLAKE, 0.62f, 1.0f, 1.0f, 1.7f);
    }

    private static Palette pal(ParticleEffect a, ParticleEffect b, ParticleEffect c, float r, float g, float bl, float sc) {
        return new Palette(a, b, c, new DustParticleEffect(new Vector3f(r, g, bl), sc));
    }

    private static Palette palette(int theme) {
        return PALETTES[theme < 0 || theme >= PALETTES.length ? 5 : theme];
    }

    private static int theme(int wid, int slot) {
        if (wid == 8 && slot == 8) {
            return 16;
        }
        if (wid == 10 && slot == 9) {
            return 16;
        }
        if (wid == 11 && slot == 9) {
            return 16;
        }
        if (wid == 11 && slot == 10) {
            return 4;
        }
        if (wid == 15 && (slot == 9 || slot == 10)) {
            return 17;
        }
        if (wid == 14 && (slot == 7 || slot == 8)) {
            return 8;
        }
        return switch (wid) {
            case 1 -> 5;
            case 2 -> 1;
            case 3 -> 0;
            case 4 -> 13;
            case 5 -> 6;
            case 6 -> 2;
            case 7 -> 7;
            case 8 -> 3;
            case 9 -> 4;
            case 10 -> 8;
            case 11 -> 14;
            case 12 -> 15;
            case 13 -> 10;
            case 14 -> 9;
            case 15 -> 11;
            case 16 -> 12;
            default -> 5;
        };
    }

    private static void themeBurst(ServerWorld w, int theme, Vec3d pos, float spread, int count) {
        Palette pal = palette(theme);
        float sp = Math.max(0.4f, spread);
        w.spawnParticles(pal.a, pos.x, pos.y, pos.z, count, sp * 0.55, sp * 0.45, sp * 0.55, 0.05);
        w.spawnParticles(pal.b, pos.x, pos.y, pos.z, Math.max(4, count / 2), sp * 0.6, sp * 0.5, sp * 0.6, 0.04);
        w.spawnParticles(pal.c, pos.x, pos.y, pos.z, Math.max(2, count / 4), sp * 0.45, sp * 0.4, sp * 0.45, 0.03);
        w.spawnParticles(pal.dust, pos.x, pos.y, pos.z, Math.max(6, count / 2), sp * 0.65, sp * 0.55, sp * 0.65, 0.02);
    }

    private static void themeAt(ServerWorld w, int theme, Vec3d pos, float spread, int count) {
        Palette pal = palette(theme);
        float sp = Math.max(0.2f, spread * 0.5f);
        w.spawnParticles(pal.a, pos.x, pos.y, pos.z, count, sp, sp, sp, 0.02);
        w.spawnParticles(pal.dust, pos.x, pos.y, pos.z, count, sp, sp, sp, 0.01);
    }

    private static void themeRing(ServerWorld w, int theme, Vec3d center, double radius, int perPoint) {
        Palette pal = palette(theme);
        int n = 8;
        for (int i = 0; i < n; i++) {
            double a = i * Math.PI * 2 / n + (center.y * 31.0);
            double x = center.x + Math.cos(a) * radius;
            double z = center.z + Math.sin(a) * radius;
            w.spawnParticles(pal.a, x, center.y + 0.15, z, perPoint, 0.15, 0.1, 0.15, 0.01);
            if (i % 2 == 0) {
                w.spawnParticles(pal.b, x, center.y + 0.35, z, 1, 0.1, 0.1, 0.1, 0.0);
            }
        }
        w.spawnParticles(pal.dust, center.x, center.y + 0.3, center.z, 4, (float) radius * 0.7, 0.25,
                (float) radius * 0.7, 0.01);
    }

    // ====================================================================== 数学与地面工具

    private static float easeOut(float t) {
        return 1.0f - (1.0f - t) * (1.0f - t);
    }

    private static Vec3d rotateYaw(Vec3d v, float deg) {
        double a = Math.toRadians(deg);
        double cs = Math.cos(a), sn = Math.sin(a);
        return new Vec3d(v.x * cs - v.z * sn, v.y, v.x * sn + v.z * cs);
    }

    private static float yawOf(Vec3d dir) {
        return (float) Math.toDegrees(Math.atan2(-dir.x, dir.z));
    }

    private static float pitchOf(Vec3d dir) {
        double len = Math.sqrt(dir.x * dir.x + dir.z * dir.z);
        return (float) -Math.toDegrees(Math.atan2(dir.y, len));
    }

    private static double groundY(ServerWorld w, double x, double refY, double z) {
        BlockPos.Mutable m = BlockPos.ofFloored(x, refY, z).mutableCopy();
        for (int i = 0; i < 18; i++) {
            if (!w.getBlockState(m).isAir()) {
                return m.getY() + 1.02;
            }
            m.move(0, -1, 0);
        }
        return refY;
    }
}