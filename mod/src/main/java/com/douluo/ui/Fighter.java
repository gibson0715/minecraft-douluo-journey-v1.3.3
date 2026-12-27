package com.douluo.ui;

import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;

import java.util.*;

/** Ephemeral, per-player state. Cooldowns that survive reconnects remain scoreboard-owned. */
final class Fighter {
    final ServerPlayerEntity player;
    final int wid;
    int nextRingPickup;
    int ready, nextBasic, lastBasic=-200, combo, resource, lastCharge, formDash, chain, lastCast=-200, lastSlot;
    final GuardRules.Window guard=new GuardRules.Window();
    int flankUntil, dodgeUntil, dodgeReady, lastUpdate, lastHit;
    int fieldLifeReady,coverReady,mendTicks;
    int immuneUntil, cleanseUntil, immunityLock, reviveUntil, nextLife, escape, lastDodge=-200;
    int savedElement, saveUntil, lastMeal=1, riposte, concentration, trainingFlag, recast, lastExecute;
    int castNumber,surgeUntil,flow;
    boolean revived,guardSent,seenTrident;
    int outfitSent=-1,ringSignature=-1;
    float dealt;
    int connections,confirmedKills;
    void receipt(float amount,boolean kill){
        if(!Float.isFinite(amount) || amount<=0)return;
        dealt+=amount;
        connections++;
        if(kill)confirmedKills++;
    }
    UUID lastTarget, markedBoss, counterTarget;
    float ward;
    int wardUntil;
    private final Map<String,List<Effect>> modifiers=new HashMap<>();
    private final Deque<Loss> losses=new ArrayDeque<>();
    private record Loss(int tick,float amount){}
    private record Effect(int until,double magnitude){}

    Fighter(ServerPlayerEntity p,int spirit) { player=p;wid=spirit; }
    int now(){ return player.getServer().getTicks(); }
    boolean guarding() { return guard.up(now()) && dodgeUntil<=now(); }
    boolean dodging() { return dodgeUntil>now(); }
    boolean immune(){ return immuneUntil>now(); }
    boolean active() {
        return wid>=1 && wid<=16 && player.isAlive() && !player.isSpectator()
                && !player.getCommandTags().contains("dl_in_dialog")
                && !SoulRingAbsorbManager.isAbsorbing(player);
    }
    void apply(String key,double magnitude,int duration){
        var list=modifiers.computeIfAbsent(key,k->new ArrayList<>());
        int end=now()+duration;
        list.removeIf(e->e.until<=now() || (e.until<=end && e.magnitude<=magnitude));
        if(list.size()<12)list.add(new Effect(end,magnitude));
    }
    double bonus(String key) {
        double best=0;
        var list=modifiers.get(key);
        if(list!=null)for(Effect e:list) if(e.until>now())best=Math.max(e.magnitude,best);
        return best;
    }
    static int nextChain(int age,int last,int slot,int chain){
        return age>=0 && age<=80 && last>0 && last!=slot ? Math.min(3,chain+1) : 0;
    }
    double multiplier() { return multiplier(chain); }
    double multiplier(int effectiveChain) {
        double extra=bonus("attack")+(CombatEvents.inForm(player)?.20:0)+.04*effectiveChain;
        int level=Math.min(100,Math.max(1,CombatEvents.score(player,"dl_power")));
        var strong=player.getStatusEffect(StatusEffects.STRENGTH);
        double power=CombatBalance.attack(extra,strong==null?0:strong.getAmplifier()+1,CombatEvents.score(player,"dl_god_done")>=1);
        return (1-ElementSystem.weakness(player))*(1+level*.025)*(1+RingMeta.totalBonus(player.getScoreboard(),player))
                *(1+SoulBoneManager.combatBonus(player))*power;
    }
    boolean grantLife(){
        if(BossBattle.inArena(player)){
            if(revived)return false;
        }else{
            if(now()<fieldLifeReady)return false;
            revived=false;
        }
        reviveUntil=now()+120;
        return true;
    }
    void shield(double fraction,int ticks) {
        float hp=player.getMaxHealth();
        ward=Math.min(.25f*hp,Math.max(ward,(float)(fraction*hp)));
        wardUntil=Math.max(wardUntil,now()+ticks);
        CombatEvents.fx(player,CombatEvents.WARD,ticks);
    }
    float absorb(float amount) {
        if(ward<=0 || wardUntil<=now())return amount;
        float consumed=Math.min(amount,ward);
        ward-=consumed;
        if(ward<.001f)ward=0;
        return amount-consumed;
    }
    /** A burst window is measured in real server ticks per defender, across all bosses. */
    float budget(float raw) {
        int t=now();
        while(!losses.isEmpty() && losses.peek().tick<=t-40)losses.remove();
        double free=.45*player.getMaxHealth();
        for(Loss l:losses)free-=l.amount;
        return (float)Math.min(raw,Math.max(0,free));
    }
    void spend(float value) { if(value>0)losses.add(new Loss(now(),value)); }
    void charge(int n) {
        resource=Math.max(0,Math.min(SpiritStyle.of(wid).limit(),resource+n));
        lastCharge=now();
    }
    void addMana(int value) {
        int cap=CombatEvents.score(player,"dl_mana_max");
        CombatEvents.score(player,"dl_mana",Math.max(0,Math.min(cap,CombatEvents.score(player,"dl_mana")+value)));
    }
    void tick() {
        int t=now();
        if(t>=wardUntil)ward=0;
        // A short lease is renewed by the datapack for the other paths. Using
        // a vanilla regeneration lease would reset its 50 tick healing phase.
        int path=wid>0 && !player.isSpectator() && player.getCommandTags().contains("dl_wuhun_on")
                ?CombatEvents.score(player,"dl_direction"):0;
        if(path==4 || path==5){
            if(++mendTicks>=50){
                mendTicks=0;
                if(!player.hasStatusEffect(StatusEffects.REGENERATION) && player.getHealth()<player.getMaxHealth())
                    player.heal(1);
            }
            if(path==4 && t>=coverReady && ward<=0){
                shield(4.0/Math.max(1,player.getMaxHealth()),160);
                coverReady=t+400;
            }
        }else mendTicks=0;
        if(t>=saveUntil)savedElement=0;
        if(t-lastCast>80)chain=0;
        if(t-lastBasic>38)combo=0;
        if(t-lastCharge>150 && resource>0 && t%20==0)resource--;
        if(surgeUntil>t && active()) {
            int mana=CombatEvents.score(player,"dl_mana");
            if(mana<CombatEvents.score(player,"dl_mana_max")){
                flow+=40+Math.min(100,CombatEvents.score(player,"dl_power"));
                if(flow>=400){flow-=400;addMana(1);}
            } else flow=0;
        }else flow=0;
        if(guarding() && !active())guard.cancel();
        if(t%40==0)modifiers.values().forEach(list->list.removeIf(e->e.until<=t));
        if(t%20==0 && bonus("regen")>0)player.heal((float)(player.getMaxHealth()*bonus("regen")));
    }
}
