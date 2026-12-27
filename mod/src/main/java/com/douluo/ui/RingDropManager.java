package com.douluo.ui;

import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity;
import net.minecraft.entity.decoration.InteractionEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.*;
import net.minecraft.world.RaycastContext;

import java.util.*;
import static java.lang.Math.*;

/** The existing InteractionEntity is a persistent, server-owned pickup record.
 * Its name format survives a restart. The client draws the entire effect in a batch. */
public final class RingDropManager {
    public static final String NAME_PREFIX="dl_ring_drop|", TAG="dl_ring_drop";
    public static final int EXPIRE_MS=300_000, OWNER_MS=60_000, MAX_NEARBY=40;
    private record Drop(InteractionEntity inter, int year, int sp, UUID owner, long ownerUntil, long expireAt, long bornAt, double startY, long bornTick) {
        boolean reserved(UUID user,long now){return owner!=null && !owner.equals(user) && now<ownerUntil;}
    }
    private static final Map<UUID,Drop> DROPS=new LinkedHashMap<>();
    // World age is persisted across saves and does not move while single-player is paused.
    private static long gameMs(net.minecraft.world.World world){return world.getTime()*50L;}

    public static int visualTier(int year){return year>=1_000_000?6:max(1,RingMeta.tierOfYear(year));}
    static void register(){
        ServerPlayNetworking.registerGlobalReceiver(DouluoUiMod.RING_PICKUP_CHANNEL,(server,player,handler,buf,sender)->{
            if(!buf.isReadable() || buf.readableBytes()>6)return;
            int id=buf.readVarInt();
            boolean attune=buf.isReadable() && buf.readBoolean();
            if(buf.isReadable() || id< -2)return;
            server.execute(()->{
                if(server.getPlayerManager().getPlayer(player.getUuid())!=player)return;
                var fighter=CombatEvents.fighter(player);
                if(fighter.now()<fighter.nextRingPickup)return;
                if(id==-2){
                    if(attune && RingLead.begin(player,player.getMainHandStack(),player.getPos().add(0,1.1,0)))
                        fighter.nextRingPickup=fighter.now()+8;
                    return;
                }
                if(tryPickup(player,id,attune))fighter.nextRingPickup=fighter.now()+8;
            });
        });
    }
    private static boolean tagged(InteractionEntity e){
        return !e.isRemoved() && e.getCommandTags().contains(TAG) && e.getCustomName()!=null
                && e.getCustomName().getString().startsWith(NAME_PREFIX);
    }
    private static Drop remember(InteractionEntity e,long now){
        if(!tagged(e))return null;
        var known=DROPS.get(e.getUuid());
        if(known!=null && known.inter==e)return known;
        try{
            String[] fields=e.getCustomName().getString().split("\\|",-1);
            if(fields.length<9)return null;
            int year=Integer.parseInt(fields[1]),sp=Integer.parseInt(fields[2]);
            UUID owner="-".equals(fields[4])?null:UUID.fromString(fields[4]);
            long until=Long.parseLong(fields[5]),expires=Long.parseLong(fields[6]),born=Long.parseLong(fields[7]);
            if(year<1 || sp<0 || expires<=born)return null;
            double y=fields.length>9?Double.parseDouble(fields[9]):e.getY()-.69;
            if(!Double.isFinite(y))return null;
            long tick;
            if(fields.length>10)tick=Long.parseLong(fields[10]);
            else {
                // One-time migration for records predating the persisted birth tick.
                long age=max(0L,min(System.currentTimeMillis()-born,EXPIRE_MS));
                tick=e.getWorld().getTime()-age/50;
                fields=Arrays.copyOf(fields,11);
                fields[9]=Double.toString(y);fields[10]=Long.toString(tick);
                e.setCustomName(Text.literal(String.join("|",fields)));
            }
            long origin=tick*50L;
            long deadline=origin+Math.min(EXPIRE_MS,expires-born);
            if(now>=deadline){e.discard();return null;}
            long lock=owner==null?0:origin+max(0L,min(until-born,OWNER_MS));
            var d=new Drop(e,year,sp,owner,lock,deadline,origin,y,tick);
            DROPS.put(e.getUuid(),d);return d;
        }catch(IllegalArgumentException badData){return null;}
    }
    private static void scan(ServerWorld world,Vec3d pos,double range,long now){
        var box=new Box(pos,pos).expand(range,24.,range);
        for(var inter:world.getEntitiesByClass(InteractionEntity.class,box,RingDropManager::tagged))
            remember(inter,now);
        // Retire only the former paired visuals, including leftovers in old chunks.
        for(var old:world.getEntitiesByClass(DisplayEntity.ItemDisplayEntity.class,box,
                e->e.getCommandTags().contains(TAG) && e.getCustomName()!=null &&
                        e.getCustomName().getString().startsWith(NAME_PREFIX)))old.discard();
    }
    public static boolean spawnAt(ServerWorld w,Vec3d pos,int year,int sp,int tier,ServerPlayerEntity killer){
        if(w==null || pos==null || year<1 || !Double.isFinite(pos.lengthSquared()))return false;
        long now=gameMs(w);
        scan(w,pos,48.,now);
        var nearby=new ArrayList<Drop>();
        for(Drop d:DROPS.values())if(d.inter.getWorld()==w && !d.inter.isRemoved()
                && d.inter.squaredDistanceTo(pos)<=48*48)nearby.add(d);
        var inter=new InteractionEntity(EntityType.INTERACTION,w);
        Vec3d from=pos.add(0,.21,0);
        var surface=w.raycast(new RaycastContext(from,pos.add(0,-10,0),RaycastContext.ShapeType.COLLIDER,
                RaycastContext.FluidHandling.ANY,inter));
        double y=surface.getType()==HitResult.Type.MISS?pos.y:surface.getPos().y;
        inter.setPosition(pos.x,y+.75,pos.z);
        UUID owner=killer==null || killer.isSpectator()?null:killer.getUuid();
        long until=owner==null?0:now+OWNER_MS;
        Drop d=new Drop(inter,year,max(0,sp),owner,until,now+EXPIRE_MS,now,MathHelper.clamp(pos.y+.065,y+.065,y+.25),w.getTime());
        // Preserve the wall-time fields for old renderers. Server deadlines only use game time.
        long legacy=System.currentTimeMillis();
        String name=NAME_PREFIX+year+"|"+d.sp+"|"+MathHelper.clamp(tier,1,5)+"|"+(owner==null?"-":owner)
                +"|"+(owner==null?0:legacy+OWNER_MS)+"|"+(legacy+EXPIRE_MS)+"|"+legacy+"|"+inter.getUuid()+"|"+d.startY+"|"+d.bornTick;
        inter.setCustomName(Text.literal(name));inter.setCustomNameVisible(false);
        inter.setNoGravity(true);inter.setInvulnerable(true);inter.addCommandTag(TAG);
        if(!w.spawnEntity(inter)){inter.discard();return false;}
        DROPS.put(inter.getUuid(),d);
        if(nearby.size()>=MAX_NEARBY){
            nearby.sort(Comparator.comparingLong(Drop::bornAt));
            for(int n=0;n<=nearby.size()-MAX_NEARBY;n++)remove(nearby.get(n));
        }
        w.playSound(null,pos.x,y+.3,pos.z,SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME,SoundCategory.NEUTRAL,
                .45f,.76f+.08f*visualTier(year));
        return true;
    }
    private static void remove(Drop d){
        DROPS.remove(d.inter.getUuid(),d);
        if(!d.inter.isRemoved())d.inter.discard();
    }
    public static void tick(MinecraftServer server){
        for(var it=DROPS.values().iterator();it.hasNext();){
            var d=it.next();
            if(d.inter.isRemoved()){it.remove();continue;}
            if(gameMs(d.inter.getWorld())>=d.expireAt){it.remove();d.inter.discard();}
        }
        if(server.getTicks()%40==0)for(var p:server.getPlayerManager().getPlayerList())
            scan(p.getServerWorld(),p.getPos(),32.,gameMs(p.getWorld()));
    }
    private static boolean clearPath(ServerPlayerEntity p,InteractionEntity e){
        return p.getWorld().raycast(new RaycastContext(p.getEyePos(),e.getPos().add(0,.27,0),
                RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.NONE,p)).getType()==HitResult.Type.MISS;
    }
    private static Drop pick(ServerPlayerEntity p,int id,long now){
        var w=p.getServerWorld();
        if(id>=0){
            // A stale request for a spent ring must never claim another ring nearby.
            if(!(w.getEntityById(id) instanceof InteractionEntity e) || e.squaredDistanceTo(p)>36 || !tagged(e)
                    || !clearPath(p,e))return null;
            return remember(e,now);
        }
        if(id!=-1)return null;
        double best=5.5*5.5;
        Drop selected=null,locked=null;
        for(var e:w.getEntitiesByClass(InteractionEntity.class,p.getBoundingBox().expand(6.),RingDropManager::tagged)){
            double d=e.squaredDistanceTo(p);
            if(d>best || !clearPath(p,e))continue;
            Drop found=remember(e,now);
            if(found==null || now>=found.expireAt)continue;
            if(found.reserved(p.getUuid(),now)){locked=found;continue;}
            best=d;selected=found;
        }
        return selected==null?locked:selected;
    }
    public static boolean tryPickup(ServerPlayerEntity p,int id){return tryPickup(p,id,false);}
    public static boolean tryPickup(ServerPlayerEntity p,int id,boolean attune){
        if(p==null || !p.isAlive() || p.isSpectator() || p.getCommandTags().contains("dl_in_dialog")
                || SoulRingAbsorbManager.isAbsorbing(p) || BossBattle.inCut(p))return false;
        long now=gameMs(p.getWorld());
        Drop d=pick(p,id,now);
        if(d==null || d.inter.isRemoved())return false;
        if(now>=d.expireAt){remove(d);CombatEvents.message(p,"§7魂环已经消散。");return true;}
        if(d.reserved(p.getUuid(),now)){
            CombatEvents.message(p,"§c击杀者优先，还需等待 "+max(1,(d.ownerUntil-now+999)/1000)+" 秒。");
            return true;
        }
        ItemStack ring=new ItemStack(Items.SNOWBALL);
        RingMeta.writeRingItem(ring,d.year,d.sp);
        if(attune && !RingLead.canBegin(p))return true;
        // Store the actual ring first. A full pack leaves the pickup
        // in the world. A cancelled ritual leaves the item in its owner's pack.
        var inv=p.getInventory();
        if((inv.getEmptySlot()<0 && inv.getOccupiedSlotWithRoomForStack(ring)<0)
                || !inv.insertStack(ring.copy())){
            CombatEvents.message(p,"§c背包已满，魂环仍留在原地。");return true;
        }
        double drawY=RingTiming.height(d.startY,d.inter.getY()+.27,
                p.getWorld().getTime()-d.bornTick,d.year);
        Vec3d origin=new Vec3d(d.inter.getX(),drawY,d.inter.getZ());
        remove(d);
        p.getInventory().markDirty();
        p.getServerWorld().playSound(null,p.getX(),p.getY()+1,p.getZ(),SoundEvents.ENTITY_ITEM_PICKUP,
                SoundCategory.PLAYERS,.64f,1.15f);
        if(attune){
            if(!RingLead.begin(p,ring,origin))CombatEvents.message(p,"§e当前无法引导，魂环已安全收进背包。");
        }else{
            String grade=d.year>=1_000_000?"百万年":RingMeta.TIER_NAMES[visualTier(d.year)];
            p.sendMessage(Text.literal("§a已收存 ").append(Text.literal(grade+"魂环 · "+RingMeta.speciesName(d.sp)
                    +"（"+RingMeta.fmtYear(d.year)+" 年）").formatted(Formatting.YELLOW)),true);
        }
        return true;
    }
    public static void clearAll(){DROPS.clear();}
    private RingDropManager(){}
}
