package com.douluo.ui;

import java.util.*;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.block.*;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.nbt.*;
import net.minecraft.registry.Registries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.*;
import net.minecraft.world.PersistentState;
import net.minecraft.world.World;

import static java.lang.Math.*;

/**
 * Reversible shallow cuts, surface coatings, frozen water and half-step ridges. No chunk tickets.
 * The original block is stored in its own dimension, with registry names that survive a restart.
 */
public final class CombatGround extends PersistentState {
    public static final Identifier CHANNEL=new Identifier("douluoui","combat_ground");
    public static final int MAX_PATCH=38;
    private static final int LIMIT=256;
    private static final int FLAGS=Block.NOTIFY_LISTENERS|Block.FORCE_STATE|Block.SKIP_DROPS;
    private static final String DATA="douluo_ground_v2";
    private record Scar(BlockState original,GroundShift change,long until,UUID grower){
        boolean matches(BlockState current){
            return change==GroundShift.PIT?current.isAir():current==material(change);
        }
    }
    private static BlockState material(GroundShift change){
        return (switch(change){
            case PIT -> Blocks.AIR;
            case CHAR -> Blocks.BLACKSTONE;
            case FROST -> Blocks.PACKED_ICE;
            case RIM -> Blocks.COBBLED_DEEPSLATE_SLAB;
            case ROOT -> Blocks.MOSS_BLOCK;
            case SOIL -> Blocks.COARSE_DIRT;
        }).getDefaultState();
    }
    private record Chip(BlockPos pos,int state,boolean open){}
    private final Map<BlockPos,Scar> wounds=new LinkedHashMap<>();
    private long nextWave=-1;
    private int waves,bursts;
    private static CombatGround get(ServerWorld world){
        return world.getPersistentStateManager().getOrCreate(CombatGround::read,CombatGround::new,DATA);
    }
    private static CombatGround read(NbtCompound src){
        var out=new CombatGround();
        var list=src.getList("Cells",NbtElement.COMPOUND_TYPE);
        for(int i=0;i<list.size();i++){
            var item=list.getCompound(i);
            GroundShift change=GroundShift.saved(item.getString("Change"));
            if(change==null || !item.contains("Block",NbtElement.COMPOUND_TYPE)
                    || !item.contains("At",NbtElement.LONG_TYPE))continue;
            var old=NbtHelper.toBlockState(Registries.BLOCK.getReadOnlyWrapper(),item.getCompound("Block"));
            if(old.hasBlockEntity() || old.isAir()!=(change==GroundShift.RIM))continue;
            if(!old.getFluidState().isEmpty() && !(change==GroundShift.FROST && source(old)))continue;
            if(change==GroundShift.SOIL && !old.isOf(Blocks.GRASS_BLOCK))continue;
            UUID grower=change==GroundShift.ROOT && item.containsUuid("Grower")?item.getUuid("Grower"):null;
            out.wounds.put(BlockPos.fromLong(item.getLong("At")),new Scar(old,change,item.getLong("Until"),grower));
        }
        return out;
    }

    @Override public NbtCompound writeNbt(NbtCompound out){
        NbtList list=new NbtList();
        wounds.forEach((at,scar)->{
            NbtCompound item=new NbtCompound();
            item.putLong("At",at.asLong());item.putLong("Until",scar.until);
            if(scar.change!=GroundShift.PIT)item.putString("Change",scar.change.name());
            if(scar.grower!=null)item.putUuid("Grower",scar.grower);
            item.put("Block",NbtHelper.fromBlockState(scar.original));list.add(item);
        });
        out.put("Cells",list);
        return out;
    }

    /** Mining, block interaction, pistons and explosions consult the same live ledger.
     * Leave an empty scar buildable. A replacement block belongs to the builder. */
    public static boolean locked(ServerWorld world,BlockPos pos){
        if(!world.isChunkLoaded(pos))return false;
        var ledger=get(world).wounds;
        Scar scar=ledger.get(pos);
        if(scar!=null && scar.change!=GroundShift.PIT && scar.matches(world.getBlockState(pos)))return true;
        Scar above=ledger.get(pos.up());
        return above!=null && above.change==GroundShift.RIM && above.matches(world.getBlockState(pos.up()));
    }

    static int active(ServerWorld world){return get(world).wounds.size();}

    static void tick(MinecraftServer server){
        if((server.getTicks()&3)==0)for(var w:server.getWorlds())get(w).settle(w,false);
    }
    static void shutdown(MinecraftServer server){
        for(var w:server.getWorlds())get(w).settle(w,true);
    }
    static void finishRound(ServerWorld world){
        if(ArenaAtlas.isArena(world))get(world).settle(world,true);
    }
    private void settle(ServerWorld w,boolean force){
        if(wounds.isEmpty())return;
        int budget=force?LIMIT:48;
        long now=w.getTime();
        if(!force && w.getGameRules().getBoolean(CombatEvents.TERRAIN)){
            // A living carpet gives its own caster a little footing. Never replace a stronger buff.
            for(var p:w.getPlayers()){
                if(!p.isAlive() || p.isSpectator() || !p.isOnGround())continue;
                BlockPos under=p.getBlockPos().down();
                Scar mat=wounds.get(under);
                if(mat!=null && mat.change==GroundShift.ROOT && p.getUuid().equals(mat.grower)
                        && !GroundShift.expired(mat.until,now) && w.isChunkLoaded(under)
                        && mat.matches(w.getBlockState(under)) && !p.hasStatusEffect(StatusEffects.SPEED))
                    p.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED,12,0,false,false,false));
            }
        }
        for(var it=wounds.entrySet().iterator();it.hasNext() && budget>0;){
            var entry=it.next();var at=entry.getKey();var scar=entry.getValue();
            if(!force && !GroundShift.expired(scar.until,now))continue;
            if(!w.isChunkLoaded(at))continue;
            var state=w.getBlockState(at);
            if(scar.matches(state) && state!=scar.original){
                if(scar.change==GroundShift.PIT && occupied(w,new Box(at).contract(.001)))continue;
                if(scar.change==GroundShift.SOIL && wounds.containsKey(at.up()))continue;
                if(!w.setBlockState(at,scar.original,FLAGS))continue;
            }
            it.remove();budget--;markDirty();
        }
    }

    private static boolean occupied(ServerWorld w,Box box){
        return !w.getOtherEntities(null,box,e->e.isAlive() && !e.isSpectator()).isEmpty();
    }
    private static boolean source(BlockState cell){
        return cell.isOf(Blocks.WATER) && cell.getFluidState().isStill();
    }
    private static boolean stone(Block b){
        return b==Blocks.STONE || b==Blocks.GRASS_BLOCK || b==Blocks.DIRT || b==Blocks.COARSE_DIRT
                || b==Blocks.GRANITE || b==Blocks.ANDESITE || b==Blocks.DIORITE || b==Blocks.CALCITE
                || b==Blocks.SNOW_BLOCK || b==Blocks.DEEPSLATE || b==Blocks.PACKED_ICE || b==Blocks.CLAY
                || b==Blocks.TUFF || b==Blocks.MOSS_BLOCK || b==Blocks.TERRACOTTA;
    }
    private static boolean solid(ServerWorld w,BlockPos at,BlockState s){
        return !s.hasBlockEntity() && s.getFluidState().isEmpty() && s.getHardness(w,at)>=0 &&
                s.isFullCube(w,at) && !(s.getBlock() instanceof FallingBlock) && !s.emitsRedstonePower();
    }
    // Only authored floor materials. Exclude luminous trim, redstone, ores and stage markers.
    private static boolean arenaFloor(Block b){
        return stone(b) || b==Blocks.ROOTED_DIRT || b==Blocks.SPRUCE_PLANKS || b==Blocks.WARPED_PLANKS
                || b==Blocks.STRIPPED_SPRUCE_WOOD || b==Blocks.STRIPPED_OAK_WOOD || b==Blocks.STRIPPED_WARPED_HYPHAE
                || b==Blocks.DARK_PRISMARINE || b==Blocks.PRISMARINE || b==Blocks.PRISMARINE_BRICKS
                || b==Blocks.LIGHT_BLUE_TERRACOTTA || b==Blocks.CYAN_TERRACOTTA || b==Blocks.BLUE_TERRACOTTA
                || b==Blocks.PURPLE_TERRACOTTA || b==Blocks.PINK_TERRACOTTA || b==Blocks.WHITE_TERRACOTTA
                || b==Blocks.BROWN_TERRACOTTA || b==Blocks.BLACK_TERRACOTTA || b==Blocks.RED_TERRACOTTA
                || b==Blocks.POLISHED_DEEPSLATE || b==Blocks.DEEPSLATE_TILES || b==Blocks.POLISHED_BASALT
                || b==Blocks.POLISHED_BLACKSTONE || b==Blocks.POLISHED_BLACKSTONE_BRICKS
                || b==Blocks.STONE_BRICKS || b==Blocks.MOSSY_STONE_BRICKS || b==Blocks.CRACKED_STONE_BRICKS
                || b==Blocks.SMOOTH_STONE || b==Blocks.POLISHED_ANDESITE || b==Blocks.POLISHED_DIORITE
                || b==Blocks.QUARTZ_BRICKS || b==Blocks.SMOOTH_QUARTZ || b==Blocks.QUARTZ_PILLAR
                || b==Blocks.RED_NETHER_BRICKS || b==Blocks.NETHER_BRICKS || b==Blocks.CUT_SANDSTONE;
    }

    private static boolean editable(ServerWorld w,BlockPos at,BlockState state,boolean arena,boolean water){
        if(!water && (!solid(w,at,state) || state.getLuminance()!=0))return false;
        if(!w.getBlockState(at.up()).isAir() || !w.getBlockState(at.up(2)).isAir())return false;
        if(arena){
            if(at.getY()!=ArenaAtlas.START-1 && at.getY()!=ArenaAtlas.HIGH-1)return false;
            int id=1+(int)round((at.getX()-ArenaAtlas.ORIGIN)/(double)ArenaAtlas.STEP);
            if(id<1 || id>13 || Math.hypot(at.getX()-ArenaAtlas.center(id),at.getZ()-ArenaAtlas.ORIGIN)>19)return false;
            if(!water && !arenaFloor(state.getBlock()))return false;
        }else if((!water && !stone(state.getBlock())) || DouluoUiMod.isProtected(w,at)
                || !w.getBiome(at).getKey().map(k->"minecraft".equals(k.getValue().getNamespace())).orElse(false))return false;

        var floor=at.down();
        var base=w.getBlockState(floor);
        if(!(water && source(base)) && (!solid(w,floor,base) || !arena && !stone(base.getBlock())))return false;
        for(var dir:Direction.Type.HORIZONTAL){
            var adj=at.offset(dir);
            if(!w.isChunkLoaded(adj))return false;
            var side=w.getBlockState(adj);
            if(water && source(side))continue;
            if(!side.getFluidState().isEmpty() || side.hasBlockEntity() || side.emitsRedstonePower()
                    || !side.isAir() && !solid(w,adj,side))return false;
            if(water && side.isAir())return false;
            // Do not expose the face of an ore seam or an adjacent player structure.
            if(!arena && !side.isAir() && !stone(side.getBlock()) && !side.isOf(Blocks.BLACKSTONE))return false;
        }
        return true;
    }

    private boolean place(ServerWorld w,BlockPos at,BlockState original,GroundShift change,long until,UUID grower){
        var block=material(change);
        if(original==block || !w.setBlockState(at,block,FLAGS))return false;
        wounds.put(at,new Scar(original,change,until,change==GroundShift.ROOT?grower:null));
        markDirty();
        return true;
    }

    private boolean raise(ServerWorld w,BlockPos at,BlockState floor,long until){
        boolean grass=floor.isOf(Blocks.GRASS_BLOCK);
        BlockPos rim=at.up();
        if((grass && wounds.size()+2>LIMIT) || w.isOutOfHeightLimit(at.up(3))
                || !w.getBlockState(at.up(3)).isAir() || occupied(w,new Box(rim).expand(.08,.12,.08)))return false;
        for(var dir:Direction.Type.HORIZONTAL){
            var side=w.getBlockState(rim.offset(dir));
            if(!side.isAir() && side!=material(GroundShift.RIM))return false;
        }
        if(!place(w,rim,w.getBlockState(rim),GroundShift.RIM,until,null))return false;
        // A covered grass block can turn into dirt on a random tick. Protect the
        // substrate as a separate receipt and restore the slab first.
        if(grass && !place(w,at,floor,GroundShift.SOIL,until,null)){
            if(w.setBlockState(rim,wounds.get(rim).original,FLAGS))wounds.remove(rim);
            return false;
        }
        return true;
    }

    private Chip overlap(ServerWorld w,BlockPos at,Scar scar,BlockState current,GroundShift incoming,long until,UUID grower){
        if(!scar.matches(current)){
            wounds.remove(at);markDirty();return null;
        }
        GroundShift next=scar.change.overlap(incoming,source(scar.original));
        if(next!=null){
            long end=GroundShift.expired(scar.until,w.getTime())?until:max(scar.until,until);
            if(next!=scar.change && !w.setBlockState(at,material(next),FLAGS))return null;
            // Frost on scorched natural ice (or roots on scorched moss) already
            // equals the original. No receipt or mining lock should survive it.
            if(material(next)==scar.original){
                wounds.remove(at);markDirty();
                return new Chip(at,Block.getRawIdFromState(scar.original),false);
            }
            if(next==scar.change && next==GroundShift.ROOT)grower=scar.grower;
            wounds.put(at,new Scar(scar.original,next,end,next==GroundShift.ROOT?grower:null));
            markDirty();
        }
        return chip(at,scar.original,scar.change);
    }

    private static Chip chip(BlockPos pos,BlockState original,GroundShift change){
        BlockState shown=original.isAir() || source(original)?material(change):original;
        return new Chip(pos,Block.getRawIdFromState(shown),change==GroundShift.PIT);
    }

    static void hero(LivingEntity user,int wid,int slot,StrikeArea path,LivingEntity first){
        var land=path.end();
        if(first!=null){
            if(user instanceof net.minecraft.server.network.ServerPlayerEntity p){
                var contact=StrikeArea.contactPoint(p,first,48,true);
                if(contact!=null)land=new Vec3d(contact.x,first.getY(),contact.z);
                else land=first.getPos();
            }
        }else if(path.area().shape().equals("扇") || path.area().shape().equals("身")){
            land=path.origin().add(path.forward().multiply(max(1.5,path.area().radius()*.54)));
        }
        // Clip a missed cast before a wall. Compare at torso height so ordinary half steps
        // and a source water block do not stop a ground wave.
        if(first==null){
            Vec3d clipped=StrikeArea.limit(user,path.eye(),land.add(0,.78,0));
            land=new Vec3d(clipped.x,land.y,clipped.z);
        }
        impact(user,land,path.forward(),slot==0?1.68:min(5.9,1.32+slot*.46),wid);
    }

    static void impact(LivingEntity owner,Vec3d point,Vec3d axis,double radius,int wid){
        if(wid<1 || wid>16)return;
        int cut=switch(wid){case 5,9,12->1;case 2,6->2;case 3,7,10,11->3;default->0;};
        rupture(owner,point,axis,radius,cut,SpiritStyle.of(wid).accent(),null,GroundShift.hero(wid),false);
    }

    static void element(LivingEntity target,int kind){
        if(target==null || target.isRemoved())return;
        GroundShift effect=switch(kind){
            case CombatEvents.ICE -> GroundShift.FROST;
            case CombatEvents.THUNDER,CombatEvents.BURN -> GroundShift.CHAR;
            default -> null;
        };
        if(effect==null)return;
        rupture(target,target.getPos(),new Vec3d(0,0,1),effect==GroundShift.FROST?2.2:1.55,0,0,null,effect,true);
    }

    static void boss(LivingEntity actor,CombatBook.Enemy spec,int action,int pass,BossPattern.Zone zone){
        if(pass>0 && (pass%2==1 || pass>4))return;
        var id=spec.id();
        int pattern=switch(id){
            case "xie_yue","tang_chen","gu_rong"->1;
            case "tang_san","azure_bull_python","ice_scorpion"->2;
            case "bi_dong","hu_lie_na","bo_sai_xi","deep_sea_whale"->3;
            default->0;
        };
        double extent=zone.line()?zone.length():zone.radius();
        if(extent<.45)return;
        double reach=zone.line()?extent*.55:zone.degrees()<330?max(zone.inner(),extent*.53):0;
        Vec3d land=zone.at(0,reach);
        double radius=action==BossBattle.BASIC_HIT?1.64:min(6.8,extent*.63+1.3);
        if(zone.inner()>0 && reach==0)radius=min(8.25,zone.radius());
        rupture(actor,land,zone.axis(),radius,pattern,BossPattern.identity(id).tint(),zone,GroundShift.boss(id,action),false);
    }
    static boolean footprint(double side,double along,double radius,int style){
        if(radius<=0 || side*side+along*along>radius*radius)return false;
        double x=side/radius,z=along/radius;
        return switch(style){
            case 1->abs(x-.16*sin(2.8*z))<max(.74/radius,.20);
            case 2->abs(x-.18*sin(8*z))<.20 || abs(x+.68*z)<.115 || abs(x-.61*z)<.115;
            case 3->x*x+z*z<.15 || abs(hypot(x,z)-.71)<.17 || abs(sin(3*atan2(x,z)))<.26;
            default->hypot(x,z)<.59 || abs(sin(4*atan2(x,z)+.54*hypot(x,z)))<.45;
        };
    }
    private Chip column(ServerWorld world,BlockPos at,double y,GroundShift change,long deadline,UUID grower,
                        boolean arena,boolean physical){
        if(!world.isChunkLoaded(at) || !world.getWorldBorder().contains(at))return null;
        for(int depth=0;depth<=5;depth++,at=at.down()){
            if(world.isOutOfHeightLimit(at))return null;
            var old=wounds.get(at);
            var found=world.getBlockState(at);
            if(old!=null){
                if(!physical || !arena && DouluoUiMod.isProtected(world,at))return null;
                return overlap(world,at,old,found,change,deadline,grower);
            }
            if(found.isAir())continue;
            boolean water=change==GroundShift.FROST && source(found);
            if((!water && !solid(world,at,found)) || abs(y-at.getY()-1)>3.4
                    || !world.getBlockState(at.up()).isAir() || !world.getBlockState(at.up(2)).isAir())return null;
            if(physical && wounds.size()<LIMIT && !wounds.containsKey(at.up()) && !wounds.containsKey(at.down())
                    && editable(world,at,found,arena,water)){
                if(change==GroundShift.RIM){
                    raise(world,at,found,deadline);
                }else{
                    boolean safe=change==GroundShift.PIT?!occupied(world,new Box(at.up()).expand(.06,.1,.06))
                            :!water || !occupied(world,new Box(at).contract(.001));
                    if(safe && place(world,at,found,change,deadline,grower))return chip(at,found,change);
                }
            }
            return water?null:new Chip(at,Block.getRawIdFromState(found),false);
        }
        return null;
    }

    private static void rupture(LivingEntity owner,Vec3d point,Vec3d axis,double r,int style,int tint,
                                BossPattern.Zone zone,GroundShift theme,boolean direct){
        if(!(owner.getWorld() instanceof ServerWorld world) || !world.getGameRules().getBoolean(CombatEvents.TERRAIN)
                || !(r>0 && r<=8.25) || !Double.isFinite(point.lengthSquared()+axis.lengthSquared())
                || owner.squaredDistanceTo(point)>76*76)return;
        boolean arena=ArenaAtlas.isArena(world);
        boolean physical=arena || world.getRegistryKey().equals(World.OVERWORLD);
        if(direct && !physical)return;
        var state=get(world);
        long time=world.getTime();
        if(state.nextWave!=time){state.nextWave=time;state.waves=state.bursts=0;}
        // Ring procs can chain in a crowd. They never consume the main strike budget
        // and don't send a second debris packet or create effect entities.
        if(direct?++state.bursts>4:++state.waves>6)return;
        var cells=new ArrayList<Chip>(direct?16:MAX_PATCH);
        int limit=(int)ceil(r),core=0;
        BlockPos base=BlockPos.ofFloored(point);
        Vec3d waveOrigin=point.add(0,.78,0);
        long deadline=time+48+(direct?0:(int)round(r*5));
        double yaw=atan2(axis.x,axis.z),ax=sin(yaw),az=cos(yaw);
        UUID grower=theme==GroundShift.ROOT && owner instanceof ServerPlayerEntity?owner.getUuid():null;
        // Visit concentric shells, interleave opposite sides so the bounded work still looks radial.
        outer:for(int d=0;d<=limit;d++)for(int i=-d;i<=d;i++)for(int dir=0;dir<4;dir++){
            if(d==0 && dir>0 || d!=0 && i==d)continue;
            int dx=switch(dir){case 0->d;case 1->-d;case 2->i;default->-i;};
            int dz=switch(dir){case 0->i;case 1->-i;case 2->-d;default->d;};
            double x=base.getX()+dx+.5-point.x,z=base.getZ()+dz+.5-point.z;
            double side=x*az-z*ax,along=x*ax+z*az;
            GroundShift change=theme.pattern(side,along,r,footprint(side,along,r,style),direct);
            if(change==null || zone!=null && !zone.contains(point.add(x,0,z)))continue;
            if(theme==GroundShift.RIM && change==GroundShift.PIT && core>=26)continue;
            var column=base.add(dx,1,dz);
            if(!world.isChunkLoaded(column) || !world.getWorldBorder().contains(column))continue;
            Vec3d destination=waveOrigin.add(x,0,z);
            if(!StrikeArea.visible(owner,waveOrigin,destination))continue;
            Chip chip=state.column(world,column,point.y,change,deadline,grower,arena,physical);
            if(chip==null)continue;
            cells.add(chip);
            if(change==GroundShift.PIT)core++;
            if(cells.size()>=(direct?16:MAX_PATCH))break outer;
        }
        if(direct || cells.isEmpty())return;
        for(var viewer:world.getPlayers(p->p.squaredDistanceTo(point)<48*48 && ServerPlayNetworking.canSend(p,CHANNEL))){
            var out=PacketByteBufs.create();
            out.writeIdentifier(world.getRegistryKey().getValue());
            CombatEvents.write(out,point);out.writeInt(tint);out.writeByte((int)(deadline-time));out.writeByte(cells.size());
            for(var cell:cells){out.writeBlockPos(cell.pos);out.writeVarInt(cell.state);out.writeBoolean(cell.open);}
            ServerPlayNetworking.send(viewer,CHANNEL,out);
        }
    }
    private CombatGround(){}
}
