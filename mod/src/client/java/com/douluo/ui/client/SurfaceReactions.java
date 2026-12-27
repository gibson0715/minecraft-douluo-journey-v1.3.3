package com.douluo.ui.client;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.registry.tag.FluidTags;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;

import static java.lang.Math.*;

/** Contact sampling for transient floor light. All reads stay in loaded client chunks.
 * One bounded column cast per candidate block, including the centre. */
final class SurfaceReactions {
    // Three bits, mirrored in imprint.fsh. The impact type is independent of the floor.
    static final int STONE=0, WATER=1, ICE=2, LAVA=3, SOIL=4, WOOD=5, SAND=6, METAL=7;
    private static final double LIFT=.017, STEP=.69;

    record Tile(BlockPos pos, BlockState top, BlockPos above, BlockState cap, int medium,
                double y, double x0, double z0, double x1, double z1) {
        boolean contains(double x,double z) {
            return x>=x0-.0001 && x<=x1+.0001 && z>=z0-.0001 && z<=z1+.0001;
        }
        boolean current(ClientWorld w) {
            return loaded(w,pos.getX(),pos.getZ()) && w.getBlockState(pos)==top && w.getBlockState(above)==cap;
        }
    }

    private static boolean loaded(ClientWorld w,int x,int z) {
        return w.getChunkManager().isChunkLoaded(x>>4,z>>4);
    }

    private static int material(BlockState b) {
        if(b.isOf(Blocks.ICE) || b.isOf(Blocks.BLUE_ICE) || b.isOf(Blocks.PACKED_ICE) ||
                b.isOf(Blocks.FROSTED_ICE) || b.isOf(Blocks.SNOW) || b.isOf(Blocks.SNOW_BLOCK) ||
                b.isOf(Blocks.POWDER_SNOW))return ICE;
        if(b.isOf(Blocks.SAND) || b.isOf(Blocks.RED_SAND) || b.isOf(Blocks.GRAVEL) ||
                b.isOf(Blocks.SOUL_SAND))return SAND;
        if(b.isIn(BlockTags.LOGS) || b.isIn(BlockTags.PLANKS) || b.isIn(BlockTags.WOODEN_SLABS) ||
                b.isIn(BlockTags.WOODEN_STAIRS) || b.isOf(Blocks.BAMBOO_BLOCK))return WOOD;
        if(b.isIn(BlockTags.DIRT) || b.isIn(BlockTags.LEAVES) || b.isOf(Blocks.MOSS_BLOCK) || b.isOf(Blocks.MUD) || b.isOf(Blocks.FARMLAND) ||
                b.isOf(Blocks.DIRT_PATH) || b.isOf(Blocks.MOSS_CARPET))return SOIL;
        if(b.isOf(Blocks.IRON_BLOCK) || b.isOf(Blocks.COPPER_BLOCK) || b.isOf(Blocks.CUT_COPPER) ||
                b.isOf(Blocks.GOLD_BLOCK) || b.isOf(Blocks.NETHERITE_BLOCK) ||
                b.isOf(Blocks.RAW_COPPER_BLOCK) || b.isOf(Blocks.RAW_IRON_BLOCK))return METAL;
        return STONE;
    }

    private static Tile top(MinecraftClient mc,int x,int z,double ox,double oy,double oz) {
        ClientWorld w=mc.world;
        if(w==null || mc.player==null || !loaded(w,x,z))return null;
        Vec3d from=new Vec3d(ox,oy+.24,oz);
        var hit=w.raycast(new RaycastContext(from,from.add(0,-3.14,0),
                RaycastContext.ShapeType.COLLIDER,RaycastContext.FluidHandling.ANY,mc.player));
        if(hit.getType()==HitResult.Type.MISS || hit.getSide()!=Direction.UP || hit.isInsideBlock())return null;
        BlockPos pos=hit.getBlockPos().toImmutable();
        if(pos.getX()!=x || pos.getZ()!=z)return null;
        BlockState b=w.getBlockState(pos);
        if(b.isAir() || b.isOf(Blocks.MOVING_PISTON) || b.isOf(Blocks.PISTON_HEAD) || b.hasBlockEntity())return null;
        double y=hit.getPos().y;
        BlockPos above=pos.up();
        BlockState cap=w.getBlockState(above);
        // A one-layer snow cover has an empty collider. Higher snow colliders
        // are also one layer shorter than their visible outline. Powder
        // snow can have no collider at all for an ordinary player.
        if((cap.isOf(Blocks.SNOW) || cap.isOf(Blocks.POWDER_SNOW)) && abs(y-pos.getY()-1.)<.03) {
            pos=above;b=cap;above=pos.up();cap=w.getBlockState(above);
        }
        var fluid=b.getFluidState();
        if(b.isOf(Blocks.WATER) || b.isOf(Blocks.LAVA)) {
            int medium=fluid.isIn(FluidTags.WATER)?WATER:fluid.isIn(FluidTags.LAVA)?LAVA:-1;
            if(medium<0 || !cap.getFluidState().isEmpty() || !cap.getCollisionShape(w,above).isEmpty())return null;
            return new Tile(pos,b,above,cap,medium,y+LIFT,x,z,x+1,z+1);
        }
        // A waterlogged stair can report a hit on the liquid in its missing
        // half. Only accept an actual matching solid face in that case.
        boolean snow=b.isOf(Blocks.SNOW) || b.isOf(Blocks.POWDER_SNOW);
        var shape=snow?b.getOutlineShape(w,pos):b.getCollisionShape(w,pos);
        if(shape.isEmpty())return null;
        Box box=shape.getBoundingBox();
        if(snow)y=pos.getY()+box.maxY;
        if(abs(y-pos.getY()-box.maxY)>.03 || box.maxY>1.001)return null;
        if(cap.isOf(Blocks.POWDER_SNOW) || !cap.getFluidState().isEmpty() || !cap.getCollisionShape(w,above).isEmpty())return null;
        if(!shape.equals(net.minecraft.util.shape.VoxelShapes.fullCube())) {
            // Keep exactly one exposed rectangle. Reject compound tops,
            // fences, narrow rails and lower stair hits behind their risers.
            int faces=0;
            for(var part:shape.getBoundingBoxes()) {
                if(abs(y-pos.getY()-part.maxY)>.02)continue;
                if(++faces>1)return null;
                box=part;
            }
            if(faces!=1)return null;
        }
        if(box.getXLength()<.49 || box.getZLength()<.49 || box.minX<0 || box.maxX>1 ||
                box.minZ<0 || box.maxZ>1)return null;
        Tile tile=new Tile(pos,b,above,cap,material(b),y+LIFT,x+box.minX,z+box.minZ,x+box.maxX,z+box.maxZ);
        return tile.contains(ox,oz)?tile:null;
    }

    static final class Patch {
        final Tile[] tiles;
        final int hub;
        final long[] requires;
        final float[] slope;
        private final int width;
        private long visible,needed;
        private int checked=Integer.MIN_VALUE;

        Patch(Tile[] tiles,int hub,int width,Vec3d point) {
            this.tiles=tiles;this.hub=hub;this.width=width;
            requires=new long[tiles.length];
            slope=new float[tiles.length*4];
            for(int i=0;i<tiles.length;i++) {
                if(tiles[i]==null)continue;
                requires[i]=path(point,i);
                if(requires[i]!=0)visible|=1L<<i;
            }
            // Share the estimated surface height at each wet corner. Slabs
            // retain their own elevation, even when a pool touches the edge.
            for(long bits=visible;bits!=0;bits&=bits-1) {
                int i=Long.numberOfTrailingZeros(bits);
                int medium=tiles[i].medium;
                if(medium!=WATER && medium!=LAVA)continue;
                for(int v=0;v<4;v++) {
                    int cx=i%width+(v==1 || v==2?1:0),cz=i/width+(v<2?0:1);
                    double h=0,weight=0;
                    for(int x=max(0,cx-1);x<=cx && x<width;x++) {
                        for(int z=max(0,cz-1);z<=cz && z*width<tiles.length;z++) {
                            int k=z*width+x;
                            if((visible&(1L<<k))==0 || tiles[k].medium!=medium ||
                                    abs(tiles[k].y-tiles[i].y)>.4)continue;
                            // A fluid-corner estimate depends on the neighbour's
                            // height, even where the route itself does not cross it.
                            requires[i]|=1L<<k;
                            double w=tiles[k].top.getFluidState().isStill()?10.:1.;
                            h+=tiles[k].y*w;weight+=w;
                        }
                    }
                    if(weight>0)slope[4*i+v]=(float)(h/weight-tiles[i].y);
                }
            }
            for(long set:requires)needed|=set;
        }

        // A conservative grid walk from impact to tile. A column behind a
        // wall, gap or unsupported half block cannot inherit light through it.
        private long path(Vec3d q,int goal) {
            if(goal==hub)return 1L<<hub;
            Tile dst=tiles[goal];
            double dx=(dst.x0+dst.x1)*.5-q.x,dz=(dst.z0+dst.z1)*.5-q.z;
            int sx=dx>0?1:-1,sz=dz>0?1:-1;
            double ddx=abs(dx)<1.e-8?1.e12:1./abs(dx);
            double ddz=abs(dz)<1.e-8?1.e12:1./abs(dz);
            double tx=abs(dx)<1.e-8?ddx:abs(floor(q.x)+(sx>0?1.:0.)-q.x)*ddx;
            double tz=abs(dz)<1.e-8?ddz:abs(floor(q.z)+(sz>0?1.:0.)-q.z)*ddz;
            double start=0.;
            long visited=0;
            int i=hub;
            for(int steps=0;steps<12 && i>=0 && i<tiles.length;steps++) {
                Tile tile=tiles[i];
                if(tile==null || !tile.contains(q.x+dx*start,q.z+dz*start))return 0;
                visited|=1L<<i;
                if(i==goal)return visited;
                start=min(tx,tz);
                if(start>1. || !tile.contains(q.x+dx*start,q.z+dz*start))return 0;
                if(abs(tx-tz)<.00001) {
                    int a=i+sx,b=i+sz*width;
                    if(a<0 || a>=tiles.length || b<0 || b>=tiles.length ||
                            tiles[a]==null || tiles[b]==null)return 0;
                    double cornerX=q.x+dx*start,cornerZ=q.z+dz*start;
                    if(!tiles[a].contains(cornerX,cornerZ) || !tiles[b].contains(cornerX,cornerZ) ||
                            abs(tiles[a].y-tile.y)>STEP || abs(tiles[b].y-tile.y)>STEP)return 0;
                    visited|=(1L<<a) | (1L<<b);
                    i+=sx+sz*width;tx+=ddx;tz+=ddz;
                }else if(tx<tz) {i+=sx;tx+=ddx;}
                else {i+=sz*width;tz+=ddz;}
                if(i<0 || i>=tiles.length || tiles[i]==null || abs(tiles[i].y-tile.y)>STEP)return 0;
            }
            return 0;
        }

        long sampledFaces(){return visible;}

        // Check block-state identity at most once a visible tick. No recasts
        // or allocations. When terrain moves, drop it and every dependent tile.
        long faces(ClientWorld w,int tick) {
            if(checked==tick || visible==0)return visible;
            checked=tick;
            long lost=0;
            // The two guards on a diagonal may not themselves be drawable.
            // Validate those and the wet-corner contributors as well.
            for(long bits=needed;bits!=0;bits&=bits-1) {
                int i=Long.numberOfTrailingZeros(bits);
                if(!tiles[i].current(w))lost|=1L<<i;
            }
            if(lost!=0) {
                needed=0;
                for(long bits=visible;bits!=0;bits&=bits-1) {
                    int i=Long.numberOfTrailingZeros(bits);
                    if((requires[i]&lost)!=0)visible&=~(1L<<i);
                    else needed|=requires[i];
                }
            }
            return visible;
        }
    }

    static Patch sample(MinecraftClient mc,Vec3d q,double radius) {
        int x0=MathHelper.floor(q.x-radius),z0=MathHelper.floor(q.z-radius);
        int width=MathHelper.floor(q.x+radius)-x0+1,depth=MathHelper.floor(q.z+radius)-z0+1;
        if(width<1 || width>6 || depth<1 || depth>6)return null;
        int bx=MathHelper.floor(q.x),bz=MathHelper.floor(q.z);
        Tile centre=top(mc,bx,bz,q.x,q.y,q.z);
        if(centre==null)return null;
        int hub=bx-x0+(bz-z0)*width;
        Tile[] tiles=new Tile[width*depth];
        tiles[hub]=centre;
        for(int i=0;i<tiles.length;i++) {
            if(i==hub)continue;
            int x=x0+i%width,z=z0+i/width;
            double dx=max(0,abs(x+.5-q.x)-.5),dz=max(0,abs(z+.5-q.z)-.5);
            if(dx*dx+dz*dz>radius*radius)continue;
            Tile tile=top(mc,x,z,x+.5,q.y,z+.5);
            if(tile!=null && abs(tile.y-centre.y)<=STEP)tiles[i]=tile;
        }
        return new Patch(tiles,hub,width,q);
    }
    private SurfaceReactions(){}
}
