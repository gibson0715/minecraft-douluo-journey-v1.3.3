package com.douluo.ui;

import com.mojang.brigadier.CommandDispatcher;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.damage.DamageTypes;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

import java.util.*;
import static com.douluo.ui.CombatEvents.*;
import static net.minecraft.server.command.CommandManager.literal;

/** One encounter per actual boss UUID. Scaling is frozen on entry. Trial seats follow active participants. */
public final class BossBattle {
    public static final int IDLE=-4, INTRO=-3, DOMAIN=-2, BASIC_HIT=-1, DOWN=-5, DEATH=-6, SHIFT=-7, FINISH=-8;
    public static final int CUT_TICK=12, CUT_LENGTH=24;
    private UUID striker;
    private Vec3d rupture;
    private boolean committed;
    private static final Map<UUID,BossBattle> ACTIVE=new HashMap<>();
    private static final String MODE="dl_resonance";
    private final LivingEntity actor;
    private final int arenaRound;
    private final ServerWorld world;
    private final CombatBook.Enemy spec;
    private final BossPattern.Identity identity;
    private final int[] ready;
    private final EncounterPhase transition;
    private final CombatBook.Trial trial;
    private boolean secondLife;
    private int fullHp,spent,finisher,heroId=-1;
    private Vec3d stageCenter;
    private static final String CHANGED="dl_scene_second";
    private final Set<UUID> members=new LinkedHashSet<>();
    private final Set<UUID> halfEcho=new HashSet<>();
    private final Set<UUID> skipped=new HashSet<>();
    private Vec3d spawn;
    private UUID force;
    private int forcedUntil;
    private int level,phase=1,posture,postureLock,active=IDLE,age,wind,duration,pass;
    private int silentUntil;
    private int serial,moveCursor,modelId=-1,now,nextAction,nextBasic,domainAt,lastPoise,barrierUntil;
    private Vec3d from,axis,target;
    private double length,barrier;
    private boolean appeared,connected,executed;
    private BossBattle(LivingEntity e,CombatBook.Enemy data){
        actor=e;world=(ServerWorld)e.getWorld();spec=data;identity=BossPattern.identity(data.id());
        arenaRound=ArenaAtlas.isArena(world)?ArenaParty.active(world):0;
        transition=EncounterPhase.LIST.get(data.id());trial=CombatBook.trial(data.id());
        secondLife=transition!=null && e.getCommandTags().contains(CHANGED);
        stageCenter=e.getPos();
        ready=new int[data.moves().length]; spawn=e.getPos();from=spawn;target=spawn;axis=StrikeArea.flatFromYaw(e.getYaw());
        if(e instanceof MobEntity mob){mob.setAiDisabled(true);mob.setTarget(null);}
        e.setCustomNameVisible(false);
    }
    public static boolean isBoss(LivingEntity e){return e!=null && (e.getCommandTags().contains("dl_boss") || TrialActors.contains(e));}
    static boolean managed(LivingEntity e){
        if(ACTIVE.containsKey(e.getUuid()) || TrialActors.contains(e))return true;
        if(!isBoss(e))return false;
        for(String tag:e.getCommandTags())if(tag.startsWith("dl_boss_") && CombatBook.enemy(tag.substring(8))!=null)return true;
        return false;
    }
    static boolean inArena(ServerPlayerEntity p){return p.getCommandTags().contains("dl_in_arena") || encounter(p)!=null;}
    private static BossBattle encounter(ServerPlayerEntity p){
        for(BossBattle b:ACTIVE.values())if(b.world==p.getWorld() && b.actor.isAlive() && b.members.contains(p.getUuid())
                && b.actor.squaredDistanceTo(p)<96*96)return b;
        return null;
    }
    static boolean inCut(ServerPlayerEntity p){
        BossBattle b=encounter(p);
        return b!=null && (b.active==INTRO || b.active==SHIFT || b.active==FINISH && p.getUuid().equals(b.striker));
    }
    static boolean reduceEcho(ServerPlayerEntity p){
        BossBattle b=encounter(p); return b!=null && b.halfEcho.contains(p.getUuid());
    }
    static void commands(CommandDispatcher<ServerCommandSource> dispatcher){
        var cmd=literal("dlchallenge");
        for(String name:new String[]{"normal","scaled"})cmd.then(literal(name).executes(ctx->{
            var p=ctx.getSource().getPlayerOrThrow();
            if(inArena(p)){message(p,"§7离开战场后再切换挑战模式");return 0;}
            if(name.equals("scaled"))p.addCommandTag(MODE);else p.removeScoreboardTag(MODE);
            message(p,"§6下场挑战  ·  "+(name.equals("scaled")?"追阶":"普通"));
            return 1;
        }));
        dispatcher.register(cmd);
    }
    public static boolean rejectDamage(LivingEntity victim,DamageSource src){
        if(src==null || src.isOf(DamageTypes.OUT_OF_WORLD) || src.isOf(DamageTypes.GENERIC_KILL))return false;
        if(src.getAttacker() instanceof LivingEntity e && managed(e) && !src.isOf(TRIAL))return true;
        if(victim instanceof ServerPlayerEntity p && inCut(p))return true;
        if(!managed(victim))return false;
        BossBattle b=ACTIVE.get(victim.getUuid());
        if(b==null || !b.appeared || b.active==INTRO || b.active==SHIFT || b.survival())return true;
        return src.getAttacker() instanceof ServerPlayerEntity p
                && (!b.members.contains(p.getUuid()) || !b.eligible(p));
    }
    public static float adjust(LivingEntity target,float amount){
        BossBattle b=ACTIVE.get(target.getUuid());
        if(b==null)return amount;
        double mul=b.active==DOWN?1.20:b.now<b.barrierUntil?1-b.barrier:1;
        return (float)(amount*mul);
    }
    static void skip(ServerPlayerEntity p){
        BossBattle b=encounter(p);
        if(b!=null && b.active==INTRO)b.skipped.add(p.getUuid());
    }
    private boolean survival(){return trial!=null && trial.survival();}
    static void clear(){ACTIVE.clear();BodyRig.clear();TrialActors.clear();}
    private int boundsTick=-1,boundsSerial=-1;
    private java.util.List<net.minecraft.util.math.Box> volumes;
    static java.util.List<net.minecraft.util.math.Box> boxes(LivingEntity e){
        BossBattle b=ACTIVE.get(e.getUuid());
        if(b==null || b.actor!=e)return List.of(e.getBoundingBox());
        if(b.boundsTick==b.now && b.boundsSerial==b.serial && b.volumes!=null)return b.volumes;
        var rig=BodyRig.get(b.spec.id()+(b.secondLife?"_2":""));
        if(rig==null)return List.of(e.getBoundingBox());
        b.volumes=rig.frame(e.getPos(),b.axis,b.active,b.active==IDLE?b.now:b.age,b.duration);
        b.boundsTick=b.now;b.boundsSerial=b.serial;
        return b.volumes;
    }
    /** Include the unopened life bar when measuring actual damage across a transition. */
    static float remaining(LivingEntity e){
        BossBattle b=ACTIVE.get(e.getUuid());
        if(b!=null && b.actor==e && b.transition!=null && !b.secondLife)
            return e.getHealth()+b.fullHp-b.transition.firstHp(b.fullHp);
        return e.getHealth();
    }
    private double totalFraction(){
        double left=actor.getHealth();
        if(transition!=null && !secondLife)left+=fullHp-transition.firstHp(fullHp);
        return left/Math.max(1,fullHp);
    }
    /** Fabric ALLOW_DEATH fires before loot and advancements. Keep the same UUID and the same anchor. */
    static boolean advance(LivingEntity e,DamageSource cause){
        BossBattle b=ACTIVE.get(e.getUuid());
        if(b==null || !b.appeared || b.transition==null || b.secondLife || cause.isOf(DamageTypes.GENERIC_KILL)
                || cause.isOf(DamageTypes.OUT_OF_WORLD))return false;
        b.secondLife=true;e.addCommandTag(CHANGED);
        var life=e.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH);
        int hp=b.fullHp-b.transition.firstHp(b.fullHp);
        if(life!=null)life.setBaseValue(hp);
        e.setHealth(e.getMaxHealth());e.setAbsorptionAmount(0);e.extinguish();e.setVelocity(Vec3d.ZERO);
        ElementSystem.forget(e.getUuid());
        for(int kind:new int[]{SLOW,ICE,POISON,BURN,MARK})fx(e,kind,0);
        CombatGround.finishRound(b.world);
        b.striker=null;b.executed=false;b.finisher=0;b.heroId=-1;
        b.active=SHIFT;b.age=0;b.wind=0;b.pass=0;b.serial++;b.from=e.getPos();
        b.stageCenter=e.getPos();b.duration=b.transition.ticks();b.posture=0;b.barrierUntil=0;
        b.postureLock=0;b.silentUntil=0;b.domainAt=b.now+b.duration+155;b.phase=2;
        b.moveCursor=b.spec.id().equals("deep_sea_whale")?4:2;
        Arrays.fill(b.ready,0);
        fx(e,SHATTER,14);b.send();
        return true;
    }
    static void attackNode(ServerPlayerEntity p){
        BossBattle b=encounter(p);
        if(b!=null && b.secondLife && b.active!=SHIFT)
            b.spent=b.transition.interact(b.spent,b.stageCenter,b.actor,p,null,"",true,false);
    }
    static void death(LivingEntity e,DamageSource source){
        var b=ACTIVE.remove(e.getUuid());
        if(b==null || !b.appeared || b.survival() || source.isOf(DamageTypes.OUT_OF_WORLD) || source.isOf(DamageTypes.GENERIC_KILL))return;
        var killer=source.getAttacker() instanceof ServerPlayerEntity p?p:e.getPrimeAdversary() instanceof ServerPlayerEntity a?a:null;
        if(killer==null || !b.members.contains(killer.getUuid()))return;
        if(b.arenaRound==0 && e.getCommandTags().contains("dl_boss")){
            var anchors=b.world.getOtherEntities(e,e.getBoundingBox().expand(160),
                    a->a.getCommandTags().contains("dl_boss_anchor_"+b.spec.id()));
            if(anchors.size()==1)anchors.get(0).addCommandTag("dl_local_defeat");
        }
        // A valid player can reconnect and win before the next periodic restore.
        // Pay from the current floor, with the same roster as the datapack.
        if(b.arenaRound!=0 && b.secondLife)b.restoreSeats();
        b.finisher=score(killer,"dl_wuhun");b.heroId=killer.getId();
        boolean following=b.active==FINISH && b.committed && killer.getUuid().equals(b.striker);
        b.from=e.getPos();b.target=killer.getPos();
        b.active=DEATH;b.age=following?CUT_TICK:0;b.wind=CUT_TICK;b.duration=CUT_LENGTH;b.serial++;
        b.executed=following;
        if(!following)b.rupture=StrikeArea.contactPoint(killer,e,96,false);
        b.send();
        CombatGround.finishRound(b.world);
        if(b.arenaRound!=0 && ArenaParty.active(b.world)==b.arenaRound){
            var board=b.world.getScoreboard();
            var round=board.getObjective("dl_arena_round");
            if(round!=null && ArenaParty.current(killer,b.arenaRound) && killer.getWorld()==b.world)
                board.getPlayerScore("#won",round).setScore(b.arenaRound);
            var obj=board.getObjective("dl_tick");
            if(obj!=null)board.getPlayerScore("#dl_final_pose",obj).setScore(CUT_LENGTH-b.age+2);
        }
        for(ServerPlayerEntity member:b.nearby(80))SpiritHonors.victory(member,b.spec.id());
    }
    static void maintain(MinecraftServer s){
        TrialActors.tick(s);
        if(s.getTicks()%20==0)ACTIVE.values().removeIf(b->b.actor.isRemoved() || !b.actor.isAlive() || b.world!=b.actor.getWorld());
    }
    static boolean drive(LivingEntity e,String key,DisplayEntity.ItemDisplayEntity model){
        CombatBook.Enemy data=CombatBook.enemy(key);
        if(data==null)return false;
        BossBattle b=ACTIVE.computeIfAbsent(e.getUuid(),uuid->new BossBattle(e,data));
        if(b.actor!=e){b=new BossBattle(e,data);ACTIVE.put(e.getUuid(),b);}
        if(model!=null)b.modelId=model.getId();
        b.tick();
        return true;
    }
    static boolean trialParticipant(LivingEntity actor, ServerPlayerEntity player){
        var b=ACTIVE.get(actor.getUuid());
        return b!=null && b.actor==actor && b.members.contains(player.getUuid()) && b.eligible(player);
    }
    private boolean eligible(ServerPlayerEntity p){
        if(arenaRound!=0)return ArenaParty.current(p,arenaRound);
        if(actor.getCommandTags().contains("dl_boss_tangmen_trial"))return score(p,"dl_tm_fight")==1;
        if(actor.getCommandTags().contains("dl_boss_garden_guardian"))return score(p,"dl_tm_fight")==2;
        if(trial==null)return true;
        return p.getCommandTags().contains(trial.scene().tag())
                && (!trial.bridge() || actor.getCommandTags().contains("dl_hr_s"+score(p,"dl_hr_stage")));
    }
    private void refreshTrialSeats(){
        members.removeIf(id->{
            var p=world.getServer().getPlayerManager().getPlayer(id);
            if(p!=null && p.getWorld()==world && p.isAlive() && !p.isSpectator() && eligible(p))return false;
            halfEcho.remove(id);skipped.remove(id);
            return true;
        });
        for(var p:world.getPlayers()){
            if(members.size()>=ArenaParty.MAX)break;
            if(!p.isAlive() || p.isSpectator() || !eligible(p) || p.getCommandTags().contains("dl_in_dialog")
                    || actor.squaredDistanceTo(p)>=60*60 || !members.add(p.getUuid()))continue;
            int wid=score(p,"dl_wuhun");
            if(wid>=13 && wid<=15)halfEcho.add(p.getUuid());
        }
    }
    private List<ServerPlayerEntity> nearby(double r){
        return world.getPlayers(p->p.isAlive() && !p.isSpectator() && !p.getCommandTags().contains("dl_in_dialog")
                && eligible(p)
                && actor.squaredDistanceTo(p)<r*r && (members.isEmpty() || members.contains(p.getUuid())))
                .stream().sorted(Comparator.<ServerPlayerEntity>comparingDouble(p->p.squaredDistanceTo(actor))
                        .thenComparingInt(LivingEntity::getId)).limit(ArenaParty.MAX).toList();
    }
    private void enter(List<ServerPlayerEntity> players){
        int[] levels=players.stream().mapToInt(p->MathHelper.clamp(score(p,"dl_power"),1,99)).sorted().toArray();
        int n=levels.length;
        int median=(levels[n/2]+levels[(n-1)/2])/2;
        int team=Math.min(99,Math.min(median,levels[0]+5));
        var initiator=arenaRound==0?players.get(0):players.stream()
                .filter(p->p.getCommandTags().contains(ArenaParty.LEADER)).findFirst().orElse(players.get(0));
        boolean scaled=initiator.getCommandTags().contains(MODE);
        level=identity.number()<=13?(scaled?Math.max(spec.refLevel(),team):spec.refLevel()):(scaled?team:Math.min(team,spec.refLevel()));
        for(var p:players){
            members.add(p.getUuid());
            Fighter f=fighter(p);f.revived=false;
            if(f.wid>=13 && f.wid<=15)halfEcho.add(p.getUuid());
        }
        int hp=survival()?spec.hp():CombatBook.bossHp(spec,level,n,halfEcho.size());
        fullHp=hp;
        if(transition!=null)hp=secondLife?fullHp-transition.firstHp(fullHp):transition.firstHp(fullHp);
        if(halfEcho.size()==n)halfEcho.remove(players.get(0).getUuid());
        double pct=actor.getHealth()/Math.max(1,actor.getMaxHealth());
        var attr=actor.getAttributeInstance(EntityAttributes.GENERIC_MAX_HEALTH);
        if(attr!=null){
            attr.setBaseValue(hp);
            actor.setHealth((float)Math.max(1,pct*actor.getMaxHealth()));
        }
        appeared=true;active=identity.intro()>0?INTRO:IDLE;duration=identity.intro();age=0;serial++;
        if(trial!=null){
            // Existing quest titles already introduce the opponent. No camera cut during a timed trial.
            nextBasic=nextAction=now+18;
            if(trial.orca())domainAt=now+60;
        }
        target=players.get(0).getPos();face(target);
        actor.setVelocity(Vec3d.ZERO);
        send();
    }
    static void poise(LivingEntity enemy,int amount){
        BossBattle b=ACTIVE.get(enemy.getUuid());
        if(b==null || !b.appeared || b.survival() || b.active==INTRO || b.active==SHIFT || b.active==DOWN || b.active==FINISH || b.now<b.postureLock || amount<=0)return;
        b.posture=Math.min(100,b.posture+amount);b.lastPoise=b.now;
        if(b.posture>=100){
            b.postureLock=b.now+200;b.barrierUntil=0;b.active=DOWN;b.duration=40;
            b.age=0;b.serial++;b.executed=false;b.actor.setVelocity(Vec3d.ZERO);b.send();fx(enemy,SHATTER,15);
        }
    }
    static void taunt(LivingEntity e,ServerPlayerEntity p,int duration){
        BossBattle b=ACTIVE.get(e.getUuid());
        if(b!=null && b.members.contains(p.getUuid())){b.force=p.getUuid();b.forcedUntil=b.now+duration;}
    }
    static void silence(LivingEntity e,int ticks){
        var b=ACTIVE.get(e.getUuid());
        if(b==null || b.survival() || b.active==INTRO || b.active==SHIFT || b.active==DOWN || b.active==FINISH)return;
        b.silentUntil=Math.max(b.silentUntil,b.world.getServer().getTicks()+ticks);
        // Already committed strikes, red warnings and ordinary attacks retain their timing.
        if(b.active>=0 && b.age<b.wind && b.kind()!=GuardRules.RED)b.idle(4);
        fx(e,STUN,ticks);
        poise(e,7);
    }
    static void interrupt(LivingEntity e){
        var b=ACTIVE.get(e.getUuid());
        if(b!=null && !b.survival() && b.active>=0 && b.age<b.wind && b.kind()!=GuardRules.RED){
            b.idle(20);fx(e,STUN,12);
        }
    }
    static boolean execute(Fighter f,LivingEntity e){
        BossBattle b=ACTIVE.get(e.getUuid());
        if(b==null || b.active!=DOWN || b.executed || !b.members.contains(f.player.getUuid()))return false;
        var contact=StrikeArea.contactPoint(f.player,e,4.8,true);
        if(contact==null)return false;
        b.executed=true;b.committed=false;b.striker=f.player.getUuid();b.heroId=f.player.getId();b.finisher=f.wid;
        b.rupture=contact;b.target=f.player.getPos();b.from=e.getPos();
        b.active=FINISH;b.age=0;b.wind=CUT_TICK;b.duration=CUT_LENGTH;b.serial++;b.pass=0;
        b.actor.setVelocity(Vec3d.ZERO);b.send();
        f.guard.cancel();
        // The actor is pinned in a broken pose. Players may still walk away to cancel the strike.
        f.ready=Math.max(f.ready,f.now()+CUT_TICK);
        return true;
    }
    private void finishTick(){
        age++;
        if(age==CUT_TICK){
            var p=world.getServer().getPlayerManager().getPlayer(striker);
            if(p==null || p.getId()!=heroId || !p.isAlive() || p.isRemoved() || p.getWorld()!=world || p.isSpectator()
                    || !members.contains(striker) || (arenaRound!=0 && !ArenaParty.current(p,arenaRound))
                    || p.squaredDistanceTo(target)>3*3 || !BasicAttacks.equipped(p)
                    || score(p,"dl_wuhun")!=finisher || fighter(p).dodging()
                    || StrikeArea.contactPoint(p,actor,5.15,true)==null){
                posture=0;idle(14);return;
            }
            Fighter f=fighter(p);
            committed=true;
            Vec3d at=rupture;
            boolean landed=hit(p,actor,Math.min(actor.getMaxHealth()*.055,CombatBook.dps(level)*3.1),1);
            // ALLOW_DEATH may already have advanced the boss or sent the final pose.
            if(landed){
                f.addMana(10);sendState(f);
                feedback(f,0xFFDE95,"破势追击  ·  魂力 +10",7);
                world.playSound(null,at.x,at.y,at.z,SoundEvents.ENTITY_PLAYER_ATTACK_CRIT,
                        SoundCategory.PLAYERS,.86f,.68f);
                world.playSound(null,at.x,at.y,at.z,SoundEvents.BLOCK_AMETHYST_CLUSTER_BREAK,
                        SoundCategory.PLAYERS,.64f,1.13f);
                if(active==FINISH)fx(actor,SHATTER,9);
            }
        }
        if(active==FINISH && age>=duration){posture=0;idle(8);return;}
        if(active==FINISH && now%5==0)send();
    }
    private void face(Vec3d dest){
        Vec3d d=StrikeArea.horizontal(dest.subtract(actor.getPos()));
        if(d.lengthSquared()>.5)axis=d;
        float yaw=(float)Math.toDegrees(Math.atan2(-axis.x,axis.z));
        actor.setYaw(yaw);actor.setBodyYaw(yaw);actor.setHeadYaw(yaw);
    }
    private void move(Vec3d dest,double stride) {
        Vec3d d=StrikeArea.horizontal(dest.subtract(actor.getPos()));
        if(d.lengthSquared()<.1)return;
        actor.move(net.minecraft.entity.MovementType.SELF,d.multiply(stride));
    }
    /** Move the existing actor, model and victory anchor together. Both decks occupy the
     * same chunks. Old flat saves or ordinary overworld fights retain their current floor. */
    private void changeArena(){
        int id=ArenaAtlas.secondStage(world,spec.id(),spawn.x,spawn.y,spawn.z);
        if(id<0)return;
        var center=new Vec3d(ArenaAtlas.center(id)+.5,ArenaAtlas.HIGH,ArenaAtlas.ORIGIN+.5);
        var lower=center.add(0,ArenaAtlas.START-ArenaAtlas.HIGH,0);
        var team=world.getPlayers(p->p.isAlive() && !p.isSpectator() && ArenaParty.current(p,arenaRound)
                && members.contains(p.getUuid()) && p.squaredDistanceTo(lower)<80*80).stream().sorted(Comparator.comparingInt(LivingEntity::getId)).toList();
        if(team.isEmpty())return;
        var area=new net.minecraft.util.math.Box(lower,lower).expand(65,24,65);
        var anchors=world.getOtherEntities(actor,area,e->e.getCommandTags().contains("dl_boss_anchor_"+spec.id()));
        if(anchors.size()!=1)return;
        var marks=world.getOtherEntities(actor,area,e->e.getCommandTags().contains("dl_boss_model_"+spec.id()));
        Vec3d[] landing=new Vec3d[team.size()];
        for(int i=0;i<team.size();i++){
            double offset=(i%5-(Math.min(5,team.size()-i/5*5)-1)*.5)*2.25;
            Vec3d pos=landing[i]=center.add(offset,0,-9-2*(i/5));
            if(i>=25 || !clearLanding(pos))return;
        }
        if(!clearLanding(center))return;
        for(var marker:anchors)marker.refreshPositionAfterTeleport(center.x,center.y,center.z);
        for(var model:marks)model.refreshPositionAfterTeleport(center.x,center.y+1.9,center.z);
        // The former elevation must not propagate to velocity, damage surfaces or hit volumes.
        actor.refreshPositionAfterTeleport(center.x,center.y,center.z);
        actor.fallDistance=0;actor.setVelocity(Vec3d.ZERO);actor.velocityModified=true;
        actor.setYaw(180);actor.setBodyYaw(180);actor.setHeadYaw(180);
        spawn=from=stageCenter=center;axis=new Vec3d(0,0,-1);target=center.add(0,0,-9);
        length=0;boundsTick=-1;volumes=null;
        for(int i=0;i<team.size();i++){
            placeMember(team.get(i),landing[i],center);
        }
        send();
        fx(actor,SHATTER,18);
    }
    private void placeMember(ServerPlayerEntity p,Vec3d pos,Vec3d center){
        p.stopRiding();p.setVelocity(Vec3d.ZERO);p.velocityModified=true;p.fallDistance=0;
        p.teleport(world,pos.x,pos.y,pos.z,(float)Math.toDegrees(Math.atan2(pos.x-center.x,center.z-pos.z)),0);
        p.fallDistance=0;
    }
    // A disconnect can straddle the midpoint. Restore seats from this round only.
    // Never recompute the HP budget, replay loot or relocate someone already on the correct floor.
    static void rejoin(ServerPlayerEntity p){
        if(!ArenaParty.current(p))return;
        for(BossBattle b:ACTIVE.values()){
            if(!b.appeared || b.world!=p.getWorld() || !b.actor.isAlive()
                    || b.arenaRound==0 || !ArenaParty.current(p,b.arenaRound))continue;
            Vec3d center=b.currentDeck();
            if(center!=null)b.restoreSeat(p,center);
        }
    }
    private Vec3d currentDeck(){
        if(arenaRound==0 || ArenaParty.active(world)!=arenaRound)return null;
        int site=ArenaParty.arenaScore(world,"dl_arena_boss");
        if(site<1 || site>13 || Math.abs(ArenaAtlas.center(site)-spawn.x)>80)return null;
        return new Vec3d(ArenaAtlas.center(site)+.5,ArenaAtlas.HIGH,ArenaAtlas.ORIGIN+.5);
    }
    private void restoreSeats(){
        Vec3d center=currentDeck();
        if(center!=null)for(var p:world.getPlayers())restoreSeat(p,center);
    }
    private void restoreSeat(ServerPlayerEntity p,Vec3d center){
        if(!p.isAlive() || p.isSpectator() || !ArenaParty.current(p,arenaRound))return;
        if(!members.contains(p.getUuid())){
            if(members.size()>=ArenaParty.MAX)return;
            members.add(p.getUuid());
            int wid=score(p,"dl_wuhun");
            if(wid>=13 && wid<=15)halfEcho.add(p.getUuid());
        }
        if(!secondLife || !ArenaParty.needsLift(p.getY(),spawn.y))return;
        for(int i=0;i<15;i++){
            Vec3d pos=center.add((i%5-2)*2.25,0,-9-2*(i/5));
            if(!clearLanding(pos) || world.getPlayers().stream().anyMatch(a->a!=p && a.squaredDistanceTo(pos)<1.44))continue;
            placeMember(p,pos,center);
            message(p,"§b已回到本场战斗的第二阶段");
            break;
        }
    }
    private boolean clearLanding(Vec3d at){
        var feet=net.minecraft.util.math.BlockPos.ofFloored(at);
        return world.isChunkLoaded(feet) && !world.getBlockState(feet.down()).getCollisionShape(world,feet.down()).isEmpty()
                && world.isAir(feet) && world.isAir(feet.up()) && world.isAir(feet.up(2));
    }
    private void tick(){
        now=world.getServer().getTicks();
        if(arenaRound!=0 && (now%5==0 || !appeared))restoreSeats();
        if(appeared && arenaRound==0 && now%5==0
                && (actor.getCommandTags().contains("dl_tm_boss") || (trial!=null && (trial.arena() || trial.bridge() || trial.key().equals("trial_10")))))
            refreshTrialSeats();
        if(!appeared){
            List<ServerPlayerEntity> p=nearby(60);
            if(!p.isEmpty()){enter(p);return;}
            // 3A：野外未开战也把新 Atelier 骨骼外观常驻同步给 96 格内玩家（旧 item_display 模型已移除）。
            if(now%10==0)presence();
            return;
        }
        if(active==FINISH){finishTick();return;}
        if(posture>0 && active!=DOWN && now-lastPoise>60 && now%10==0)posture--;
        int prev=phase;
        double hp=totalFraction();
        phase=trial==null?(hp<=.35?3:hp<=.60?2:1)
                :trial.orca()?(hp<=.30?3:hp<=.70?2:1)
                :trial.key().equals("trial_10")?(hp<=1.0/3?3:hp<=2.0/3?2:1)
                :hp<=.35?3:1;
        if(phase==3 && prev!=3 && trial!=null && trial.arena())fx(actor,BURN,18);
        if(prev==1 && phase>=2 && (trial==null || !trial.orca()))domainAt=now+60;
        if(now%5==0)send();
        if(active==INTRO){
            if(++age>=duration || skipped.containsAll(members)){
                nextBasic=now+12;idle(12);
            }
            return;
        }
        if(active==SHIFT){
            if(++age==duration/2)changeArena();
            if(age>=duration){idle(18);nextBasic=now+40;}
            return;
        }
        if(secondLife && spent!=7 && now%3==0)for(var member:nearby(35))
            spent=transition.interact(spent,stageCenter,actor,member,null,"",false,false);
        if(active==DOWN){
            if(++age>=duration){posture=0;idle(14);}
            return;
        }
        if(active!=IDLE){
            age++;
            int interval=active==DOMAIN?40:active<0?0:skill().intervalTicks();
            int count=active==DOMAIN?3:active<0?1:Math.max(1,skill().hits());
            if(age>=wind+pass*interval && pass<count){
                int before=serial;
                strike();
                if(serial!=before)return;
                pass++;
            }
            if(age>=duration)idle(!connected && (spec.id().equals("hu_lie_na") || spec.id().equals("titan_ape"))?24:8);
            return;
        }
        List<ServerPlayerEntity> players=nearby(72);
        if(players.isEmpty())return;
        ServerPlayerEntity opponent=players.get(0);
        if(forcedUntil>now)for(var p:players)if(p.getUuid().equals(force))opponent=p;
        face(opponent.getPos());
        double distance=actor.distanceTo(opponent);
        if(now>=nextAction){
            if(now>=silentUntil && spec.domainRadius()>0 && (trial!=null && trial.orca() || phase>=(trial==null?2:3)) && now>=domainAt){domainAt=now+360;begin(DOMAIN,opponent);return;}
            boolean close=distance<=spec.reach()+.12;
            if(close && now>=nextBasic && (serial%2==0 || serial==1)){begin(BASIC_HIT,opponent);return;}
            for(int i=0;now>=silentUntil && i<ready.length;i++){
                int index=(moveCursor+i)%ready.length;var skill=spec.moves()[index];
                if(spec.id().equals("deep_sea_whale") && secondLife!=(index>=4))continue;
                if(spec.id().equals("tang_san") && !secondLife && index==2)continue;
                if(spec.id().equals("tang_san") && secondLife && index==0)continue;
                if(now<ready[index] || distance>skill.startRange() || skill.rageOnly() && phase<3)continue;
                if(skill.geom().shape().equals("自") && hp>.86)continue;
                moveCursor=(index+1)%ready.length;begin(index,opponent);return;
            }
            if(close && now>=nextBasic){begin(BASIC_HIT,opponent);return;}
        }
        if(now>=nextAction-6 && distance>spec.reach()*.72 && actor.squaredDistanceTo(spawn)<96*96){
            double speed=spec.speed()*.67*(1+(damagePhase()-1)*.065);
            var a=actor.getAttributeInstance(EntityAttributes.GENERIC_MOVEMENT_SPEED);
            if(a!=null && a.getBaseValue()>0)speed*=MathHelper.clamp(a.getValue()/a.getBaseValue(),0,1.3);
            move(opponent.getPos(),speed);
        }
    }
    private void idle(int pause){
        striker=null;rupture=null;committed=false;heroId=-1;finisher=0;executed=false;
        active=IDLE;nextAction=now+pause;duration=0;age=0;serial++;pass=0;
        from=actor.getPos();send();
    }
    private int damagePhase(){return spec.id().equals("trial_03")?1:phase;}
    private void begin(int index,ServerPlayerEntity p){
        active=index;age=0;pass=0;serial++;connected=false;
        from=actor.getPos();target=p.getPos();face(target);length=0;
        if(index>=0 && spec.id().equals("trial_02")){
            Vec3d back=axis.multiply(-.85);
            var box=actor.getBoundingBox().offset(back);
            if(world.isSpaceEmpty(actor,box) && !world.isSpaceEmpty(actor,box.offset(0,-.3,0))){
                actor.move(net.minecraft.entity.MovementType.SELF,back);from=actor.getPos();
            }
        }
        actor.setVelocity(Vec3d.ZERO);
        if(index==DOMAIN){wind=40;duration=132;}
        else if(index==BASIC_HIT){
            wind=10+identity.number()%4;duration=wind+12;nextBasic=now+Math.max(30,survival()?spec.paceTicks()+30:spec.paceTicks()/2
                    -(spec.id().equals("trial_03") && phase==3?12:0));
        }else{
            var s=skill();var g=s.geom();
            wind=s.lockTicks();duration=s.totalTicks();ready[index]=now+s.cdTicks();
            if(s.key().equals("tang_hao_2"))target=target.add(p.getVelocity().multiply(4));
            if(g.ground()){
                Vec3d d=target.subtract(from);
                if(d.length()>g.reach())target=from.add(d.normalize().multiply(g.reach()));
                target=StrikeArea.limit(actor,from.add(0,1,0),target.add(0,1,0)).subtract(0,1,0);
            }
            if(g.line()){
                Vec3d a=from.add(0,1,0);
                length=StrikeArea.limit(actor,a,a.add(axis.multiply(g.length()))).distanceTo(a);
                if(g.shape().equals("突")) {
                    for(double l=.2;l<=length;l+=.2)if(!world.isSpaceEmpty(actor,actor.getBoundingBox().offset(axis.multiply(l)))){
                        length=l-.2;break;
                    }
                }
            }
        }
        if(index!=BASIC_HIT)world.playSound(null,from.x,from.y,from.z,switch(kind()){
            case GuardRules.RED->SoundEvents.BLOCK_RESPAWN_ANCHOR_DEPLETE.value();
            case GuardRules.BLUE->SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME;
            default->SoundEvents.BLOCK_NOTE_BLOCK_BELL.value();
        },SoundCategory.HOSTILE,.69f,kind()==GuardRules.RED?.7f:1.33f);
        send();
    }
    private CombatBook.Move skill(){return spec.moves()[active];}
    private int kind(){return active==DOMAIN?GuardRules.YELLOW:BossPattern.kind(spec.id(),active);}
    private void strike(){
        String k=active<0?"":skill().key();
        if(active>=0 && skill().hits()==0){
            barrier=k.equals("ice_scorpion_4")?.20:.18;barrierUntil=now+(barrier>.18?100:80);
            fx(actor,WARD,barrierUntil-now);return;
        }
        var zone=BossPattern.zone(spec,active,pass,from,axis,target,length);
        if(secondLife && k.equals("tang_san_3")){
            for(var p:nearby(35)){
                spent=transition.interact(spent,stageCenter,actor,p,zone.center(),k,false,false);
                if(active==DOWN)return;
            }
        }
        if(active>=0 && skill().geom().shape().equals("突")){move(from.add(axis.multiply(length)),length);}
        if(k.equals("hu_lie_na_3") || k.equals("titan_ape_4")){
            move(target,Math.min(actor.getPos().distanceTo(target),skill().geom().reach()));
        }
        CombatGround.boss(actor,spec,active,pass,zone);
        for(var p:nearby(58)){
            if(p.isCreative() || !zone.contains(p.getPos()) || !StrikeArea.visible(actor,zone.center().add(0,1,0),p.getEyePos()))continue;
            if(k.equals("hu_lie_na_1") && StrikeArea.flatFromYaw(p.getYaw()).dotProduct(axis)>.12)continue;
            if((k.equals("titan_ape_2")||k.equals("tang_san_1")) && !p.isOnGround() && p.getY()>zone.center().y+.32)continue;
            int before=serial;
            resolve(p,k,zone);
            if(serial!=before)break;
        }
    }
    private void resolve(ServerPlayerEntity p,String key,BossPattern.Zone zone){
        Fighter f=fighter(p);if(f.immune())return;
        int color=kind();
        GuardRules.Result outcome=Defense.resolve(f,actor,color,from,axis);
        if(secondLife && outcome!=GuardRules.Result.HIT)
            spent=transition.interact(spent,stageCenter,actor,p,zone.center(),key,false,true);
        if(active==DOWN)return;
        double fraction=GuardRules.fraction(outcome,color);
        if(fraction<=0)return;
        double pct=active==DOMAIN?spec.domainPct():active==BASIC_HIT?spec.basicPct():skill().pct()/Math.max(1,skill().hits());
        double armor=p.getAttributeValue(EntityAttributes.GENERIC_ARMOR)+.5*p.getAttributeValue(EntityAttributes.GENERIC_ARMOR_TOUGHNESS);
        var potion=p.getStatusEffect(StatusEffects.RESISTANCE);
        double res=CombatBalance.incomingResistance(f.bonus("resist"),potion==null?0:potion.getAmplifier()+1,
                f.bonus("dotRes"),CombatBalance.periodic(key,active==DOMAIN,pass));
        int levels=0;
        for(var part:p.getArmorItems())
            levels+=net.minecraft.enchantment.EnchantmentHelper.getLevel(net.minecraft.enchantment.Enchantments.PROTECTION,part);
        float raw=(float)(CombatBook.incoming(level,pct,damagePhase(),armor,res)*fraction
                *(1-ElementSystem.weakness(actor))*(1-CombatBalance.protection(levels)));
        float capped=f.budget(raw);
        if(capped<.001f)return;
        float wardBefore=f.ward;
        float amount=f.absorb(capped);
        if(amount>.0001 && !p.damage(source(actor,TRIAL),amount)){f.ward=wardBefore;return;}
        f.spend(capped);connected=true;
        if(outcome==GuardRules.Result.BLOCK)return;
        if(active==DOMAIN)BossConsequences.domain(spec.id(),p);
        else BossConsequences.hit(key,pass,actor,zone,p);
    }
    private void send(){
        for(var p:watchers(actor,BOSS))writeTo(p);
    }
    /** 3A：未开战外观同步，半径与 BossSkillManager 每 10 tick 的扫描范围一致（96 格）。 */
    private void presence(){
        for(ServerPlayerEntity p:world.getPlayers(q->q.isAlive() && !q.isSpectator()
                && !q.getCommandTags().contains("dl_in_dialog") && actor.squaredDistanceTo(q)<96*96))
            if(ServerPlayNetworking.canSend(p,BOSS))writeTo(p);
    }
    private void writeTo(ServerPlayerEntity p){
        var b=PacketByteBufs.create();
            b.writeVarInt(actor.getId());b.writeUuid(actor.getUuid());b.writeVarInt(modelId);b.writeString(spec.id());
            b.writeVarInt(serial);b.writeByte(active);b.writeVarInt(age);b.writeVarInt(wind);b.writeVarInt(duration);
            b.writeByte(pass);b.writeByte(phase);b.writeByte(posture);b.writeByte(level);b.writeBoolean(members.contains(p.getUuid()));
            b.writeBoolean(now<barrierUntil);b.writeBoolean(executed);
            b.writeFloat(actor.getHealth());b.writeFloat(actor.getMaxHealth());
            write(b,from);write(b,axis);write(b,target);b.writeFloat((float)length);
            b.writeBoolean(secondLife);write(b,stageCenter);b.writeByte(spent);
            b.writeVarInt(finisher);b.writeVarInt(heroId);
            if(active==FINISH || active==DEATH)write(b,rupture==null?from.add(0,1,0):rupture);
            ServerPlayNetworking.send(p,BOSS,b);
    }
}
