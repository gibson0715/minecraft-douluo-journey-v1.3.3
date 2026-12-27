package com.douluo.ui;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.Entity;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.damage.DamageType;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;

import java.util.*;

import static net.minecraft.server.command.CommandManager.argument;
import static net.minecraft.server.command.CommandManager.literal;

/** Server-side entry for a validated attack. Only the server decides targets, costs and damage. */
public final class CombatEvents {
    public static final net.minecraft.world.GameRules.Key<net.minecraft.world.GameRules.BooleanRule> TERRAIN=
        net.fabricmc.fabric.api.gamerule.v1.GameRuleRegistry.register("douluoSkillTerrain",
            net.minecraft.world.GameRules.Category.MISC, net.fabricmc.fabric.api.gamerule.v1.GameRuleFactory.createBooleanRule(true));
    public static final Identifier FORM=id("form_state"), BONE=id("bone_action"), POSE=id("guard_pose"), INPUT=id("martial_input"), STATE=id("martial_state"),
            OUTFIT=id("spirit_rig"), MEDITATION=id("meditation"), EFFECT=id("status_scene"), BASIC=id("basic_scene"), BOSS=id("encounter"), FEEDBACK=id("combat_notice"), RECEIPT=id("dealt"), UNSEAL=id("seventh_trial"), BLESS=id("received_art"),
            NOTICE=id("light_notice"), IMPACT=id("hit_impact"), STORY=id("story_rigs");
    public static final int SLOW=1, ICE=2, POISON=3, BURN=4, THUNDER=5, HEAL=6, WARD=7, STUN=8,
            PARRY=9, GUARD=10, EVADE=11, MARK=12, HIT=13, SHATTER=14, TETHER=15, EXECUTE=16, MIST=17, AFTERIMAGE=18, REBOUND=19, DOUSE=20;
    public static final RegistryKey<DamageType> SPIRIT=RegistryKey.of(RegistryKeys.DAMAGE_TYPE,id("spirit")),
            TRIAL=RegistryKey.of(RegistryKeys.DAMAGE_TYPE,id("trial"));
    private static final Set<UUID> FORMS=new HashSet<>();
    private static final Map<UUID,Fighter> FIGHTERS=new HashMap<>();
    private static final Set<UUID> STANCE=new HashSet<>();
    private static Identifier id(String key){ return new Identifier("douluoui",key); }
    private CombatEvents(){}

    public static void init() {
        CommandRegistrationCallback.EVENT.register((dispatcher,registry,environment)->{
            // V1.4.0：魂技入口由数据包 skills/w*_s*.mcfunction 先加 dl_caster 再调用，cast() 内已做完整校验；
        // 不再额外要求 OP 权限，避免联机非 OP 玩家点技能被静默吞掉。
        dispatcher.register(literal("douluo_scene")
                    .then(literal("ring_bloom").executes(ctx->{
                        ServerPlayerEntity p=ctx.getSource().getPlayerOrThrow();
                        int slot=Math.max(1,Math.min(9,score(p,"dl_rings")));
                        int year=score(p,"dl_ringyr"+slot);
                        int tone=year>=1_000_000?7:year>0?RingMeta.tierOfYear(year):score(p,"dl_ring"+slot);
                        boolean whale=year>=1_000_000 && score(p,"dl_ringsp"+slot)==20;
                        meditation(p,whale?12:Math.max(1,Math.min(7,tone)),-1,1);return 1;
                    }))
                    .then(literal("divine_bloom").executes(ctx->{
                        meditation(ctx.getSource().getPlayerOrThrow(),6,-1,1);return 1;
                    }))
                    .then(argument("spirit",IntegerArgumentType.integer(1,16))
                    .then(argument("skill",IntegerArgumentType.integer(1,10))
                    .executes(ctx->cast(ctx.getSource().getPlayerOrThrow(),
                            IntegerArgumentType.getInteger(ctx,"spirit"),IntegerArgumentType.getInteger(ctx,"skill"))))));
            BossBattle.commands(dispatcher);
        });
        ServerPlayNetworking.registerGlobalReceiver(INPUT,(server,p,h,buf,sender)-> {
            if(buf.readableBytes()!=1)return;
            int action=buf.readUnsignedByte();
            if(action>9)return;
            server.execute(()->{
                if(server.getPlayerManager().getPlayer(p.getUuid())!=p)return;
                Fighter f=fighter(p);
                if(action==0){f.guard.release(f.now());return;}
                if(!f.active())return;
                switch(action){
                    case 1,7->Defense.raise(f,action==1);
                    case 8,9->BasicAttacks.request(p,action==8?-1:1);
                    case 2->Defense.fallbackDodge(f);
                    case 3->BasicAttacks.request(p);
                    case 4->{STANCE.add(p.getUuid());sendState(f);}
                    case 5->{STANCE.remove(p.getUuid());sendState(f);}
                    case 6->BossBattle.skip(p);
                }
            });
        });
        Defense.connectRoll();
        RingDropManager.register();RingLead.register();
        SpiritHonors.init();
        TrialActors.init();
        EncounterDefeats.init();
        ServerPlayConnectionEvents.JOIN.register((handler,sender,server)->{
            ArenaParty.join(handler.player);
            BossBattle.rejoin(handler.player);
            SoulRingAbsorbManager.restorePlayer(handler.player);
        });
        ServerPlayConnectionEvents.DISCONNECT.register((h,s)->{
            // V1.4.1 双模式：ServerPlayerEntity.onDeath 不调用 super.onDeath，Fabric AFTER_DEATH 对玩家不触发；
            // 死亡界面直接退游/断线时在玩家数据保存前强制收回武魂，避免重进后残留战斗态
            if(h.player!=null && combat(h.player))exitCombat(h.player);
            clearPlayer(h.player);
        });
        ServerLivingEntityEvents.AFTER_DEATH.register((entity,source)->{
            if(entity instanceof ServerPlayerEntity p)clearPlayer(p);
            else {
                creditTrialKill(entity,source);
                BossBattle.death(entity,source);
            }
        });
        ServerLivingEntityEvents.ALLOW_DEATH.register((entity,source,amount)->{
            if(BossBattle.advance(entity,source))return false;
            if(!(entity instanceof ServerPlayerEntity p) || source.isIn(net.minecraft.registry.tag.DamageTypeTags.BYPASSES_INVULNERABILITY))return true;
            Fighter f=FIGHTERS.get(p.getUuid());
            if(f==null || f.revived || f.reviveUntil<=f.now())return true;
            f.revived=BossBattle.inArena(p);
            f.reviveUntil=0;f.fieldLifeReady=f.now()+480;
            p.setHealth(1);heal(p,.15);f.immuneUntil=f.now()+10;
            return false;
        });
        ServerLifecycleEvents.SERVER_STOPPING.register(CombatGround::shutdown);
        ServerLifecycleEvents.SERVER_STOPPED.register(server->{
            FIGHTERS.clear();FORMS.clear();STANCE.clear();BasicAttacks.clear();BoneActions.clear();SkillCastController.clear();
            ElementSystem.clear();BossBattle.clear();RingLead.clear();WingGift.clear();
        });
    }
    private static void creditTrialKill(LivingEntity e,DamageSource source){
        if(!(e.getWorld() instanceof ServerWorld w) || !e.getCommandTags().contains("dl_sg_mob")
                || source.isOf(net.minecraft.entity.damage.DamageTypes.GENERIC_KILL)
                || !w.getRegistryKey().getValue().toString().equals("douluo:seagod_realm"))return;
        var manager=w.getServer().getCommandFunctionManager();
        manager.getFunction(new Identifier("douluo","gameplay/seagod/defeat"))
                .ifPresent(defeat->manager.execute(defeat,e.getCommandSource().withLevel(2).withSilent()));
    }
    private static void tridentReceipt(Fighter f,ServerPlayerEntity p){
        boolean confirmed=p.getCommandTags().contains("dl_sg_pulled");
        boolean fresh=confirmed && !f.seenTrident;
        f.seenTrident=confirmed;
        if(!fresh || !"douluo:seagod_realm".equals(p.getWorld().getRegistryKey().getValue().toString())
                || p.squaredDistanceTo(-95.5,-17,115.5)>10*10)return;
        for(ServerPlayerEntity v:watchers(p,UNSEAL)){
            var b=PacketByteBufs.create();
            b.writeBoolean(p==v);
            ServerPlayNetworking.send(v,UNSEAL,b);
        }
    }

    static boolean stance(ServerPlayerEntity p){return STANCE.contains(p.getUuid());}
    /** V1.4.1 双模式：dl_wuhun_on 标签即战斗态（按 G 开启武魂 → 战斗态；再按 G / 死亡 / 睡觉 → 探索态）。 */
    public static boolean combat(ServerPlayerEntity p){return p.getCommandTags().contains("dl_wuhun_on");}
    /** V1.4.1 双模式：以服务器权限静默执行数据包 off 函数，强制收回武魂并退出战斗态。 */
    static void exitCombat(ServerPlayerEntity p){
        MinecraftServer server=p.getServer();
        if(server==null)return;
        server.getCommandManager().executeWithPrefix(p.getCommandSource().withLevel(2).withSilent(),"function douluo:gameplay/wuhun/off");
    }
    private static void clearPlayer(ServerPlayerEntity p){
        WingGift.forget(p);
        RingLead.cancel(p,null);
        FIGHTERS.remove(p.getUuid());STANCE.remove(p.getUuid());FORMS.remove(p.getUuid());
        BasicAttacks.cancel(p); BoneActions.cancel(p); SkillCastController.cancel(p);
        ElementSystem.forget(p.getUuid());
    }
    public static int score(ServerPlayerEntity p,String key){
        return GrowthManager.readScore(p.getScoreboard(),p,key);
    }
    static void score(ServerPlayerEntity p,String key,int value){ SoulBoneManager.setScore(p.getServer(),p,key,value); }
    public static boolean seventhRing(ServerPlayerEntity p){
        return score(p,"dl_awakened")==1 && score(p,"dl_rings")>=7 && score(p,"dl_ring7")>0;
    }
    public static boolean inForm(ServerPlayerEntity p){
        return p.getCommandTags().contains("dl_zhen_on") && p.isAlive() && seventhRing(p)
                && score(p,"dl_zhen_time")>0 && score(p,"dl_form_wid")==score(p,"dl_wuhun");
    }
    static boolean veiled(ServerPlayerEntity p){
        var f=FIGHTERS.get(p.getUuid());
        return f!=null && f.player==p && f.bonus("veilRange")>0;
    }
    static Fighter fighter(ServerPlayerEntity p){
        int wid=score(p,"dl_awakened")==1?score(p,"dl_wuhun"):0;
        Fighter f=FIGHTERS.get(p.getUuid());
        if(f==null || f.player!=p || f.wid!=wid){
            f=new Fighter(p,wid);
            FIGHTERS.put(p.getUuid(),f);
        }
        return f;
    }
    static void message(ServerPlayerEntity p,String text){ p.sendMessage(Text.literal(text),true); }
    private static int cast(ServerPlayerEntity p,int wid,int slot){
        Fighter f=fighter(p);
        if(f.wid!=wid || !f.active() || !p.getCommandTags().contains("dl_caster")
                || !CombatBook.unlocked(slot,score(p,"dl_rings"),slot==7?score(p,"dl_ring7"):0,
                    slot==10?score(p,"dl_god_skill"):0))return 0;
        if(BossBattle.inCut(p)){
            message(p,"§7演出中，魂力和冷却均未消耗");
            return 0;
        }
        if(wid==5 && slot==3 && f.recast>f.now()){
            f.recast=0;
            SkillEffects.step(p,6,0);
            fx(p,EVADE,8);
            return 0;
        }
        CombatBook.Skill skill=CombatBook.skill(wid,slot);
        int mp=score(p,"dl_mana");
        if(f.ready>f.now() || f.dodging())return 0;
        if(score(p,"dl_cd_skill"+slot)>0 || slot==7 && (score(p,"dl_cd_true")>0 || inForm(p))){
            message(p,"§7魂技尚在冷却");return 0;
        }
        if(mp<skill.mp()){message(p,"§c魂力不足，需要 "+skill.mp()+" 点");return 0;}
        var cast=SkillCastController.prepare(f,skill);
        if(cast==null)return 0;
        f.guard.cancel();
        if(f.bonus("veil")>0)p.removeStatusEffect(StatusEffects.INVISIBILITY);
        score(p,"dl_mana",mp-skill.mp());
        score(p,"dl_cd_skill"+slot,skill.cdTicks());
        if(slot==7)score(p,"dl_cd_true",skill.cdTicks());
        f.ready=f.now()+20;
        f.chain=cast.chain;
        f.lastCast=f.now(); f.lastSlot=slot; f.castNumber++;
        SkillCastController.start(cast);
        for(ServerPlayerEntity viewer:watchers(p,DouluoUiMod.CAST_CHANNEL)){
            var b=PacketByteBufs.create();
            b.writeVarInt(p.getId());b.writeVarInt(wid);b.writeVarInt(slot);b.writeUuid(p.getUuid());
            write(b,cast.path.origin());write(b,cast.path.end());
            b.writeFloat(p.getYaw());b.writeBoolean(inForm(p));
            ServerPlayNetworking.send(viewer,DouluoUiMod.CAST_CHANNEL,b);
        }
        return 1;
    }
    static void transform(ServerPlayerEntity p,int wid){
        if(!seventhRing(p) || score(p,"dl_wuhun")!=wid || inForm(p))return;
        score(p,"dl_form_wid",wid); score(p,"dl_zhen_time",300);
        p.addCommandTag("dl_zhen_on");
        var source=p.getCommandSource().withLevel(2).withSilent();
        p.getServer().getCommandManager().executeWithPrefix(source,"advancement grant @s only douluo:gameplay/true_body");
        p.getServer().getCommandManager().executeWithPrefix(source,"playsound douluo:true_body master @a[distance=..48] ~ ~ ~ 0.55 1.1");
        SpiritHonors.earn(p,17);
        message(p,"§6武魂真身  15 秒  ·  后续武魂攻击 +20%");
    }
    static void write(PacketByteBuf b,Vec3d point){b.writeDouble(point.x);b.writeDouble(point.y);b.writeDouble(point.z);}
    static List<ServerPlayerEntity> watchers(Entity e,Identifier channel){
        if(!(e.getWorld() instanceof ServerWorld world))return List.of();
        return world.getPlayers(v->v.squaredDistanceTo(e)<64*64 && ServerPlayNetworking.canSend(v,channel));
    }
    static void bless(ServerPlayerEntity caster,ServerPlayerEntity receiver,int spell,int effect){
        for(var v:watchers(receiver,BLESS)){
            if(v.squaredDistanceTo(receiver)>32*32 || receiver!=v && receiver.isInvisibleTo(v))continue;
            var b=PacketByteBufs.create();
            b.writeVarInt(receiver.getId());b.writeUuid(receiver.getUuid());
            b.writeVarInt(spell);b.writeVarInt(effect);
            // No tracking of the caster by the recipient. Send just the incident bearing.
            var ray=caster.getPos().subtract(receiver.getPos());
            boolean linked=caster!=receiver && !caster.isInvisibleTo(v) && ray.horizontalLengthSquared()>.64;
            b.writeBoolean(linked);
            b.writeFloat(linked?(float)Math.atan2(ray.x,ray.z):0);
            ServerPlayNetworking.send(v,BLESS,b);
        }
    }
    // Positive ticks mean in progress, zero cancels, -1 is a confirmed grant.
    static void meditation(ServerPlayerEntity p,int tone,int left,int total){
        meditation(p,tone,left,total,null,0,false);
    }
    static void meditation(ServerPlayerEntity p,int tone,int left,int total,Vec3d source,int year,boolean bestowed){
        for(ServerPlayerEntity watcher:watchers(p,MEDITATION)){
            var packet=PacketByteBufs.create();
            packet.writeVarInt(p.getId());packet.writeUuid(p.getUuid());
            packet.writeByte(tone);packet.writeShort(left);packet.writeShort(total);
            packet.writeByte(score(p,"dl_wuhun"));
            if(source!=null)write(packet,source);
            packet.writeInt(Math.max(0,year));packet.writeBoolean(bestowed);
            ServerPlayNetworking.send(watcher,MEDITATION,packet);
        }
    }
    public static void fx(LivingEntity e,int kind,int ticks){
        if(e==null || !(e.getWorld() instanceof ServerWorld))return;
        if(ticks>0 && (kind==ICE || kind==BURN || kind==THUNDER))CombatGround.element(e,kind);
        for(ServerPlayerEntity v:watchers(e,EFFECT)){
            var b=PacketByteBufs.create();
            b.writeVarInt(e.getId());b.writeByte(kind);b.writeVarInt(Math.max(0,Math.min(600,ticks)));
            b.writeUuid(e.getUuid());write(b,e.getPos());
            if(e instanceof ServerPlayerEntity p)b.writeByte(score(p,"dl_wuhun"));
            ServerPlayNetworking.send(v,EFFECT,b);
        }
    }
    static void feedback(Fighter f,int color,String text,int flags){
        if(!ServerPlayNetworking.canSend(f.player,FEEDBACK))return;
        var b=PacketByteBufs.create();b.writeInt(color);b.writeString(text);b.writeByte(flags);
        ServerPlayNetworking.send(f.player,FEEDBACK,b);
    }
    private static void sendReceipt(Fighter f){
        if(f.connections==0)return;
        if(ServerPlayNetworking.canSend(f.player,RECEIPT)){
            var b=PacketByteBufs.create();
            b.writeFloat(f.dealt);b.writeVarInt(f.connections);b.writeVarInt(f.confirmedKills);
            ServerPlayNetworking.send(f.player,RECEIPT,b);
        }
        f.connections=f.confirmedKills=0;f.dealt=0;
    }
    static void sendState(Fighter f){
        ServerPlayerEntity p=f.player;
        if(!ServerPlayNetworking.canSend(p,STATE))return;
        var b=PacketByteBufs.create();
        b.writeByte(f.wid);b.writeByte(f.combo);b.writeByte(f.resource);b.writeByte(f.chain);
        b.writeFloat(f.ward);
        b.writeBoolean(f.guarding());b.writeBoolean(f.dodging());b.writeBoolean(stance(p));
        b.writeVarInt(f.guard.waitTicks(f.now()));b.writeVarInt(Math.max(0,f.ready-f.now()));
        b.writeVarInt(Math.max(0,f.riposte-f.now()));b.writeVarInt(Math.max(0,f.wardUntil-f.now()));
        b.writeVarInt(Math.max(0,f.surgeUntil-f.now()));
        b.writeVarInt(Math.max(0,f.flankUntil-f.now()));
        ServerPlayNetworking.send(p,STATE,b);
    }
    static List<ServerPlayerEntity> party(ServerPlayerEntity p,double r){
        return p.getServerWorld().getPlayers(a->a.isAlive() && !a.isSpectator() && a.squaredDistanceTo(p)<=r*r
                && (p==a || StrikeArea.visible(p,p.getEyePos(),a.getEyePos())));
    }
    static List<LivingEntity> nearIncluding(ServerPlayerEntity p,LivingEntity e,double radius,int limit){
        List<LivingEntity> list=new ArrayList<>();
        if(e.isAlive())list.add(e);
        list.addAll(near(p,e,radius,Math.max(0,limit-list.size())));
        return list;
    }
    static List<LivingEntity> near(ServerPlayerEntity p,LivingEntity e,double radius,int limit){
        return p.getServerWorld().getEntitiesByClass(LivingEntity.class,e.getBoundingBox().expand(radius),
                a->a!=e && StrikeArea.enemy(p,a) && e.squaredDistanceTo(a)<=radius*radius &&
                        StrikeArea.visible(p,e.getEyePos(),a.getBoundingBox().getCenter())).stream()
                .sorted(Comparator.<LivingEntity>comparingDouble(a->a.squaredDistanceTo(e)).thenComparingInt(Entity::getId))
                .limit(limit).toList();
    }
    static DamageSource source(LivingEntity owner,RegistryKey<DamageType> key){
        return new DamageSource(owner.getWorld().getRegistryManager().get(RegistryKeys.DAMAGE_TYPE).entryOf(key),owner);
    }
    static boolean hit(ServerPlayerEntity p,LivingEntity e,double raw,int effect){
        if(!p.isAlive() || e.getWorld()!=p.getWorld() || !StrikeArea.enemy(p,e) || !(raw>0) || !Double.isFinite(raw))return false;
        float before=BossBattle.remaining(e)+e.getAbsorptionAmount();
        if(!e.damage(source(p,SPIRIT),(float)Math.min(raw,1_000_000)))return false;
        var owner=FIGHTERS.get(p.getUuid());
        if(owner!=null && owner.player==p){
            owner.receipt(before-BossBattle.remaining(e)-e.getAbsorptionAmount(),e.isDead());
        }
        if(effect!=0)fx(e,HIT,5);
        if(effect!=0){
            float dealt=Math.max(0f,before-BossBattle.remaining(e)-e.getAbsorptionAmount());
            boolean killed=!e.isAlive() || e.isDead();
            int tier=killed?2:dealt>=85f || dealt>=e.getMaxHealth()*.18f?2:dealt>=30f?1:0;
            impact(p,e,dealt,tier,killed);
        }
        return true;
    }
    /** 4A 轻量打击感：服务端负责粒子、分层音效、受击硬直/击退与 Boss 失衡；客户端收到 IMPACT 做顿帧/定向震屏/边缘脉冲。 */
    private static void impact(ServerPlayerEntity p,LivingEntity e,float dealt,int tier,boolean killed){
        if(!(e.getWorld() instanceof ServerWorld w))return;
        Vec3d at=e.getPos().add(0,e.getHeight()*.56,0);
        Vec3d away=StrikeArea.horizontal(e.getPos().subtract(p.getPos()));
        if(away.lengthSquared()<1e-6)away=StrikeArea.flatFromYaw(p.getYaw());
        away=away.normalize();
        if(ServerPlayNetworking.canSend(p,IMPACT)){
            var b=PacketByteBufs.create();
            b.writeFloat(dealt);b.writeByte(tier);write(b,at);b.writeFloat((float)away.x);b.writeFloat((float)away.z);b.writeBoolean(killed);
            ServerPlayNetworking.send(p,IMPACT,b);
        }
        int crit=2+tier*3;
        w.spawnParticles(tier==2?net.minecraft.particle.ParticleTypes.CRIT:net.minecraft.particle.ParticleTypes.ENCHANTED_HIT,
                at.x,at.y,at.z,crit,.22,.28,.22,.22+tier*.08);
        if(tier>=1)w.spawnParticles(net.minecraft.particle.ParticleTypes.SWEEP_ATTACK,at.x,at.y,at.z,1,0,0,0,0);
        if(tier==2)w.spawnParticles(net.minecraft.particle.ParticleTypes.DAMAGE_INDICATOR,at.x,at.y,at.z,4,.16,.2,.16,.12);
        float vol=.38f+tier*.14f;
        if(tier==0){
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_WEAK,net.minecraft.sound.SoundCategory.PLAYERS,vol,1.22f);
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.BLOCK_STONE_HIT,net.minecraft.sound.SoundCategory.PLAYERS,.20f,1.55f);
        }else if(tier==1){
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_STRONG,net.minecraft.sound.SoundCategory.PLAYERS,vol,1.05f);
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.BLOCK_STONE_HIT,net.minecraft.sound.SoundCategory.PLAYERS,.28f,1.15f);
        }else{
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_CRIT,net.minecraft.sound.SoundCategory.PLAYERS,vol,0.92f);
            w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,net.minecraft.sound.SoundCategory.PLAYERS,.32f,0.85f);
        }
        if(killed)w.playSound(null,at.x,at.y,at.z,net.minecraft.sound.SoundEvents.ENTITY_PLAYER_ATTACK_SWEEP,net.minecraft.sound.SoundCategory.PLAYERS,.44f,1.5f);
        if(!BossBattle.isBoss(e) && !(e instanceof ServerPlayerEntity) && e.isAlive()){
            double push=.18+tier*.28;
            e.addVelocity(away.x*push,.08+tier*.055,away.z*push);
            e.velocityModified=true;
            e.addStatusEffect(new net.minecraft.entity.effect.StatusEffectInstance(StatusEffects.SLOWNESS,3+tier*2,1,false,false,false));
        }else if(BossBattle.isBoss(e) && e.isAlive()){
            BossBattle.poise(e,1+tier*2);
        }
    }
    /** 2C：统一轻提示，不抢焦点、不触发 screenOpen。 */
    public static void notice(ServerPlayerEntity p,String text,int rgb){
        if(p==null || text==null || text.isBlank() || !ServerPlayNetworking.canSend(p,NOTICE))return;
        if(text.length()>96)text=text.substring(0,96);
        var b=PacketByteBufs.create();b.writeString(text,256);b.writeInt(rgb&0xffffff);
        ServerPlayNetworking.send(p,NOTICE,b);
    }
    static void heal(ServerPlayerEntity p,double fraction){
        if(!p.isAlive() || p.getHealth()>=p.getMaxHealth())return;
        p.heal((float)(p.getMaxHealth()*fraction));fx(p,HEAL,14);
    }
    static void push(Entity p,LivingEntity e,double blocks){
        if(BossBattle.isBoss(e))return;
        Vec3d v=StrikeArea.horizontal(e.getPos().subtract(p.getPos())).multiply(.34*blocks);
        e.addVelocity(v.x,.12,v.z);e.velocityModified=true;
    }
    /** Called from the damage head also for ordinary mobs. No guard against lava, void or PvP. */
    public static float ordinary(LivingEntity victim,DamageSource src,float amount) {
        if(victim.getWorld().isClient || !(amount>0) || src.isOf(SPIRIT) || src.isOf(TRIAL))return amount;
        if(!(victim instanceof ServerPlayerEntity p))return amount;
        Fighter f=FIGHTERS.get(p.getUuid());
        if(f==null || !f.active())return amount;
        if(src.getAttacker() instanceof LivingEntity enemy && !(enemy instanceof ServerPlayerEntity)){
            if(BossBattle.managed(enemy))return 0;
            if(src.getSource()==enemy && enemy.squaredDistanceTo(p)<64) {
                var result=Defense.resolve(f,enemy,GuardRules.NORMAL);
                amount*=GuardRules.fraction(result,GuardRules.NORMAL);
            }
            amount*=1-ElementSystem.weakness(enemy);
        }else if(src.getAttacker()!=null || src.isIn(net.minecraft.registry.tag.DamageTypeTags.BYPASSES_INVULNERABILITY))return amount;
        if(f.immune())return 0;
        if(src.isIn(net.minecraft.registry.tag.DamageTypeTags.IS_FIRE) || src.isOf(net.minecraft.entity.damage.DamageTypes.WITHER)
                || src.isOf(net.minecraft.entity.damage.DamageTypes.MAGIC)) amount*=1-f.bonus("dotRes");
        return f.absorb(amount*(float)(1-f.bonus("resist")));
    }
    public static void tick(MinecraftServer server){
        CombatGround.tick(server);RingLead.tick(server);
        BasicAttacks.tick();BoneActions.tick();SkillCastController.tick();ElementSystem.tick(server);BossBattle.maintain(server);StoryRigs.tick(server);
        for(ServerPlayerEntity p:server.getPlayerManager().getPlayerList()){
            // V1.4.1 双模式：死亡 / 上床睡觉自动收回武魂、退出战斗态（只有 G、死亡、睡觉三种退出方式）
            if(combat(p) && (!p.isAlive() || p.isSleeping()))exitCombat(p);
            if(!p.isAlive())continue;
            if(p.removeScoreboardTag("dl_sync_journal"))SpiritHonors.sync(p);
            if(server.getTicks()%10==0)SpiritHonors.deliverPending(p);
            Fighter f=fighter(p);
            f.tick();
            if((server.getTicks()+p.getId())%20==0 && p.getCommandTags().contains("dl_killing_domain") && !p.isSpectator())
                ElementSystem.domain(p);
            tridentReceipt(f,p);
            sendReceipt(f);
            boolean body=p.getCommandTags().contains("dl_possessing")||p.getCommandTags().contains("dl_wuhun_on");
            if(f.outfitSent<0 && body){
                // Migrate old infinite invisibility used only by the retired possession model.
                var hidden=p.getStatusEffect(net.minecraft.entity.effect.StatusEffects.INVISIBILITY);
                if(hidden!=null && hidden.isInfinite() && hidden.getAmplifier()==0 && !hidden.shouldShowParticles()
                        && p.getCommandTags().contains("dl_possessing"))
                    p.removeStatusEffect(net.minecraft.entity.effect.StatusEffects.INVISIBILITY);
            }
            int shown=(body || stance(p) || inForm(p))?f.wid:0;
            int signature=shown>0 && p.getCommandTags().contains("dl_wuhun_on")
                    ?1+score(p,"dl_rings")+16*score(p,"dl_god_ring"):0;
            if(shown!=f.outfitSent || signature!=f.ringSignature || shown>0 && (server.getTicks()+p.getId())%20==0){
                f.outfitSent=shown;f.ringSignature=signature;
                int rings=shown>0?SoulRingManager.palette(p):0;
                int count=rings==0?0:Math.max(0,Math.min(9,score(p,"dl_rings")));
                boolean bestowed=count==9 && score(p,"dl_god_ring")>=1;
                int[] years=new int[count];
                int whaleSlots=0;
                for(int i=0;i<count;i++){
                    years[i]=Math.max(0,score(p,"dl_ringyr"+(i+1)));
                    if(years[i]>=1_000_000 && score(p,"dl_ringsp"+(i+1))==20)whaleSlots|=1<<i;
                }
                for(ServerPlayerEntity viewer:watchers(p,OUTFIT)){
                    var buf=PacketByteBufs.create();
                    buf.writeVarInt(p.getId());buf.writeUuid(p.getUuid());buf.writeByte(shown);
                    buf.writeInt(rings);
                    buf.writeByte(count);buf.writeBoolean(bestowed);
                    for(int year:years)buf.writeVarInt(year);
                    buf.writeShort(whaleSlots);
                    ServerPlayNetworking.send(viewer,OUTFIT,buf);
                }
            }
            if(f.guarding()!=f.guardSent){
                f.guardSent=f.guarding();
                for(ServerPlayerEntity v:watchers(p,POSE)){
                    var b=PacketByteBufs.create();
                    b.writeVarInt(p.getId());b.writeUuid(p.getUuid());b.writeByte(f.wid);b.writeBoolean(f.guardSent);
                    ServerPlayNetworking.send(v,POSE,b);
                }
            }
            if((server.getTicks()+p.getId())%3==0)sendState(f);
            if(p.age==12 || p.age%120==0){
                if(f.wid>0)SpiritHonors.earn(p,0);
                SpiritHonors.sync(p);
            }
            boolean active=inForm(p);
            if(!active && p.getCommandTags().contains("dl_zhen_on")){
                p.removeScoreboardTag("dl_zhen_on"); score(p,"dl_zhen_time",0);score(p,"dl_form_wid",0);
            }
            if(active){
                if(!FORMS.add(p.getUuid()) && server.getTicks()%20!=0)continue;
            }else if(!FORMS.remove(p.getUuid()))continue;
            for(var v:watchers(p,FORM)){
                var b=PacketByteBufs.create();b.writeUuid(p.getUuid());b.writeVarInt(active?f.wid:0);
                b.writeVarInt(active?score(p,"dl_zhen_time"):0);
                ServerPlayNetworking.send(v,FORM,b);
            }
        }
    }
}
