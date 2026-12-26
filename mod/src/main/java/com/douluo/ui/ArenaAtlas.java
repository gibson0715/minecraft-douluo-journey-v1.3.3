package com.douluo.ui;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.LeavesBlock;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.chunk.Chunk;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.zip.GZIPInputStream;
import org.slf4j.LoggerFactory;

/** Generated with the terrain, in this pack's private flat dimension only.
 * Reading columns requires neither chunk tickets nor changes to a neighbouring chunk. */
public final class ArenaAtlas {
    public static final int ORIGIN=8200, STEP=512, START=26, HIGH=118;
    private static final Identifier DIM=new Identifier("douluo","boss_arena");
    private static final int RANGE=5;
    private static final String[] KEYS={"","titan_ape","azure_bull_python","ice_scorpion","deep_sea_whale","hu_lie_na",
            "xie_yue","yan","gu_rong","tang_hao","bo_sai_xi","tang_chen","tang_san","bi_dong"};
    private static final Map<Integer,Layout> LIBRARY=new ConcurrentHashMap<>();
    private record Layout(BlockState[] palette,Map<Integer,byte[]> runs){}
    private static final Layout EMPTY=new Layout(new BlockState[0],Map.of());
    private static int key(int x,int z){return ((x+8)<<4)|(z+8);}
    public static int center(int n){return ORIGIN+(n-1)*STEP;}
    public static boolean isArena(ServerWorld world){return DIM.equals(world.getRegistryKey().getValue());}
    private static Layout read(int id){
        String name="/data/douluoui/arenas/site"+(id<10?"0":"")+id+".dlb";
        try(var raw=ArenaAtlas.class.getResourceAsStream(name)){
            if(raw==null)throw new IOException("missing layout");
            try(DataInputStream in=new DataInputStream(new GZIPInputStream(raw))){
                if(in.readInt()!=0x444c4231)throw new IOException("bad layout version");
                var palette=new BlockState[in.readUnsignedByte()+1];
                for(int i=1;i<palette.length;i++){
                    int n=in.readUnsignedByte();
                    String material=new String(in.readNBytes(n),java.nio.charset.StandardCharsets.US_ASCII);
                    String suffix="[persistent=true]";
                    boolean leaves=material.endsWith(suffix);
                    var block=Registries.BLOCK.get(new Identifier("minecraft",leaves?material.substring(0,n-suffix.length()):material));
                    var state=block.getDefaultState();
                    if(state.isAir() || state.hasBlockEntity())throw new IOException("bad material "+material);
                    palette[i]=leaves?state.with(LeavesBlock.PERSISTENT,true):state;
                }
                int count=in.readUnsignedShort();
                if(count>121)throw new IOException("too many chunks");
                var runs=new HashMap<Integer,byte[]>();
                for(int i=0;i<count;i++){
                    int x=in.readByte(),z=in.readByte(),bytes=in.readUnsignedShort()*4;
                    if(Math.abs(x)>RANGE || Math.abs(z)>RANGE || bytes>4*16*16*224)throw new IOException("invalid chunk");
                    byte[] data=new byte[bytes];in.readFully(data);
                    for(int q=0;q<bytes;q+=4){
                        int a=data[q+1]&255,b=data[q+2]&255,c=data[q+3]&255;
                        if(b<a || b>=224 || c==0 || c>=palette.length)throw new IOException("invalid column");
                    }
                    if(runs.put(key(x,z),data)!=null)throw new IOException("duplicate chunk");
                }
                if(in.read()!=-1)throw new IOException("unexpected trailing data");
                return new Layout(palette,Map.copyOf(runs));
            }
        }catch(IOException | RuntimeException e){
            LoggerFactory.getLogger("douluoui").error("Cannot load {}. Keeping the flat arena.",name,e);
            return EMPTY;
        }
    }
    public static void generate(ServerWorld world,Chunk chunk){
        if(!isArena(world))return;
        var pos=chunk.getPos();
        int dz=pos.z-(ORIGIN>>4);
        if(Math.abs(dz)>RANGE)return;
        int id=1+Math.floorDiv(pos.x-(ORIGIN>>4)+(STEP>>5),STEP>>4);
        if(id<1 || id>=KEYS.length)return;
        int dx=pos.x-(center(id)>>4);
        if(Math.abs(dx)>RANGE)return;
        Layout site=LIBRARY.computeIfAbsent(id,ArenaAtlas::read);
        byte[] cols=site.runs.get(key(dx,dz));
        if(cols==null)return;
        var at=new BlockPos.Mutable();
        for(int q=0;q<cols.length;q+=4){
            int x=pos.getStartX()+((cols[q]&255)>>4),z=pos.getStartZ()+(cols[q]&15);
            int low=cols[q+1]&255,high=cols[q+2]&255;
            BlockState material=site.palette[cols[q+3]&255];
            for(int y=low;y<=high;y++)chunk.setBlockState(at.set(x,y,z),material,false);
        }
    }
    static int secondStage(ServerWorld world,String key,double x,double y,double z){
        if(!isArena(world) || Math.abs(z-ORIGIN) > 80 || Math.abs(y-START)>28)return -1;
        int id=1+(int)Math.round((x-ORIGIN)/STEP);
        if(id<1 || id>=KEYS.length || Math.abs(x-center(id))>80 || !KEYS[id].equals(key))return -1;
        if(!world.isChunkLoaded(center(id)>>4,ORIGIN>>4))return -1;
        BlockPos mark=new BlockPos(center(id),HIGH-3,ORIGIN);
        if(!world.getBlockState(mark).isOf(Blocks.CHISELED_DEEPSLATE) ||
                !world.getBlockState(mark.east()).isOf(Blocks.CHISELED_QUARTZ_BLOCK))return -1;
        return id;
    }
    private ArenaAtlas(){}
}
