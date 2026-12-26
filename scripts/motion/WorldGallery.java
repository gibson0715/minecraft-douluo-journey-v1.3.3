import java.io.*;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import static java.nio.file.StandardOpenOption.*;

/** Independent Java 17 tool for the author. Never writes to the source world.
 * Its resource holds only our block coordinates and palette, no existing chunks or players. */
public final class WorldGallery {
    record Point(int xz,int y,int palette,int site,int mode){}
    record Part(int cx,int cz,List<Point> points){}
    record Tag(int type,Object v){}
    static class Obj extends LinkedHashMap<String,Tag> {
        int number(String key){return ((Number)get(key).v).intValue();}
        String str(String key){return get(key)==null?"":(String)get(key).v;}
        Obj obj(String key){return (Obj)get(key).v;}
        Seq list(String key){return (Seq)get(key).v;}
        void text(String key,String value){put(key,new Tag(8,value));}
    }
    static class Seq extends ArrayList<Object>{
        final int type;
        Seq(int type){this.type=type;}
    }
    static int size(DataInputStream in)throws IOException{
        int n=in.readInt();if(n<0 || n>8_388_608)throw new IOException("Invalid NBT array length");return n;
    }
    static Object load(int type,DataInputStream in,int depth)throws IOException{
        if(depth>128)throw new IOException("NBT nesting limit");
        switch(type){
            case 1:return in.readByte();
            case 2:return in.readShort();
            case 3:return in.readInt();
            case 4:return in.readLong();
            case 5:return in.readFloat();
            case 6:return in.readDouble();
            case 7:{byte[] v=new byte[size(in)];in.readFully(v);return v;}
            case 8:return in.readUTF();
            case 9:{
                int b=in.readUnsignedByte();int n=size(in);
                Seq s=new Seq(b);
                for(int i=0;i<n;i++)s.add(load(b,in,depth+1));
                return s;
            }
            case 10:{
                var obj=new Obj();
                for(;;){
                    int b=in.readUnsignedByte();if(b==0)return obj;
                    String key=in.readUTF();
                    if(obj.put(key,new Tag(b,load(b,in,depth+1)))!=null)throw new IOException("Duplicate NBT name");
                }
            }
            case 11:{int[] v=new int[size(in)];for(int i=0;i<v.length;i++)v[i]=in.readInt();return v;}
            case 12:{long[] v=new long[size(in)];for(int i=0;i<v.length;i++)v[i]=in.readLong();return v;}
            default:throw new IOException("Unknown NBT type "+type);
        }
    }
    static void save(int type,Object v,DataOutputStream out)throws IOException{
        switch(type){
            case 1->out.writeByte((Byte)v);
            case 2->out.writeShort((Short)v);
            case 3->out.writeInt((Integer)v);
            case 4->out.writeLong((Long)v);
            case 5->out.writeFloat((Float)v);
            case 6->out.writeDouble((Double)v);
            case 7->{byte[] a=(byte[])v;out.writeInt(a.length);out.write(a);}
            case 8->out.writeUTF((String)v);
            case 9->{Seq a=(Seq)v;out.writeByte(a.type);out.writeInt(a.size());for(var i:a)save(a.type,i,out);}
            case 10->{
                for(var e:((Obj)v).entrySet()){
                    Tag a=e.getValue();out.writeByte(a.type);out.writeUTF(e.getKey());save(a.type,a.v,out);
                }
                out.writeByte(0);
            }
            case 11->{int[] a=(int[])v;out.writeInt(a.length);for(var i:a)out.writeInt(i);}
            case 12->{long[] a=(long[])v;out.writeInt(a.length);for(var i:a)out.writeLong(i);}
            default->throw new IOException("invalid NBT data");
        }
    }
    static Obj readRoot(InputStream stream)throws IOException{
        try(var input=new DataInputStream(new BufferedInputStream(stream))){
            if(input.readUnsignedByte()!=10 || !input.readUTF().isEmpty())throw new IOException("Not a standard Minecraft NBT root");
            Obj ch=(Obj)load(10,input,0);
            if(input.read()!=-1)throw new IOException("Trailing bytes in chunk");
            return ch;
        }
    }
    static void writeRoot(OutputStream stream,Obj chunk)throws IOException{
        try(var out=new DataOutputStream(new BufferedOutputStream(stream))){
            out.writeByte(10);out.writeUTF("");save(10,chunk,out);
        }
    }
    static final Map<Path,Map<Integer,Part>> regions=new LinkedHashMap<>();
    static final List<String> materials=new ArrayList<>();
    static final int[] changed=new int[46],present=new int[46],blocked=new int[46],expected=new int[46];
    static int missing,verified,touched;
    static Path region(int dim,int x,int z) {
        return Path.of(dim==0?"region":"dimensions/douluo/slaughter_city/region","r."+(x>>5)+"."+(z>>5)+".mca");
    }
    static void blueprint()throws IOException{
        var src=WorldGallery.class.getResourceAsStream("/towns.dlt");
        if(src==null)throw new IOException("Missing towns.dlt");
        try(var in=new DataInputStream(new GZIPInputStream(src))){
            if(in.readInt()!=0x444c5431)throw new IOException("Invalid layout");
            for(int i=in.readUnsignedShort();i>0;i--)materials.add(in.readUTF());
            for(int i=in.readUnsignedShort();i>0;i--){
                int dimension=in.readUnsignedByte(),cx=in.readInt(),cz=in.readInt();
                var points=new ArrayList<Point>();
                for(int j=in.readUnsignedShort();j>0;j--){
                    var pt=new Point(in.readUnsignedByte(),in.readShort(),in.readUnsignedShort(),in.readUnsignedByte(),in.readUnsignedByte());
                    expected[pt.site]++;points.add(pt);
                }
                regions.computeIfAbsent(region(dimension,cx,cz),unused->new HashMap<>())
                        .put((cz&31)*32+(cx&31),new Part(cx,cz,points));
            }
            if(in.read()!=-1)throw new IOException("Layout contains unexpected records");
        }
    }
    static int bits(int n){return Math.max(4,32-Integer.numberOfLeadingZeros(n-1));}
    static int get(long[] a,int index,int bits){
        if(a==null)return 0;
        int span=64/bits;
        return (int)((a[index/span]>>>((index%span)*bits))&((1L<<bits)-1));
    }
    static void put(long[] a,int index,int bits,int v){
        int span=64/bits,shift=(index%span)*bits;
        long mask=((1L<<bits)-1)<<shift;
        a[index/span]=(a[index/span]&~mask)|((long)v<<shift);
    }
    static class Cells {
        final Obj states;
        final Seq palette;
        final int[] cells=new int[4096];
        final Map<String,Integer> added=new HashMap<>();
        boolean dirty;
        Cells(Obj section)throws IOException{
            states=section.obj("block_states");palette=states.list("palette");
            if(palette.isEmpty())throw new IOException("empty palette");
            if(palette.size()>1){
                int bits=bits(palette.size());
                long[] packed=(long[])states.get("data").v;
                for(int i=0;i<cells.length;i++){
                    cells[i]=get(packed,i,bits);
                    if(cells[i]>=palette.size())throw new IOException("invalid palette");
                }
            }
        }
        Obj block(int slot){return (Obj)palette.get(cells[slot]);}
        boolean matches(int slot,String kind){
            Obj b=block(slot);
            if(!b.str("Name").equals(name(kind)))return false;
            if(!kind.contains("["))return !b.containsKey("Properties");
            return b.containsKey("Properties") && "true".equals(b.obj("Properties").str("persistent"));
        }
        String name(String kind){
            return "minecraft:"+(kind.contains("[")?kind.substring(0,kind.indexOf('[')):kind);
        }
        static final Set<String> ROAD=Set.of("stone","stone_bricks","smooth_stone","polished_andesite","cobblestone",
                "mossy_stone_bricks","chiseled_stone_bricks","coarse_dirt","dirt","rooted_dirt","grass_block","snow_block",
                "dirt_path","gravel","andesite","calcite","sandstone","smooth_sandstone","prismarine_bricks","dark_prismarine",
                "red_terracotta","smooth_red_sandstone","stone_tiles","marble_tiles","limestone_tiles","marble_bricks",
                "layed_stone_bricks","herringbone_deepslate_bricks","overlapping_deepslate_tiles","polished_blackstone_bricks",
                "red_concrete","deepslate_tiles","polished_blackstone");
        boolean permit(int slot,boolean paving){
            Obj old=block(slot);String name=old.str("Name");
            if(name.equals("minecraft:air"))return true;
            if(!paving)return false;
            int colon=name.indexOf(':');
            return colon>0 && Set.of("minecraft","chipped","blockus").contains(name.substring(0,colon))
                    && ROAD.contains(name.substring(colon+1)) && (!old.containsKey("Properties") ||
                    old.obj("Properties").keySet().stream().allMatch("snowy"::equals));
        }
        void fill(int slot,String kind){
            cells[slot]=added.computeIfAbsent(kind,key->{
                Obj b=new Obj();b.text("Name",name(key));
                if(key.endsWith("[persistent=true]")){
                    Obj props=new Obj();props.text("persistent","true");props.text("distance","7");props.text("waterlogged","false");
                    b.put("Properties",new Tag(10,props));
                }
                int id=palette.indexOf(b);
                if(id>=0)return id;
                palette.add(b);return palette.size()-1;
            });
            dirty=true;
        }
        void flush(){
            if(!dirty)return;
            int sz=bits(palette.size()),span=64/sz;
            long[] longs=new long[(cells.length+span-1)/span];
            for(int i=0;i<cells.length;i++)put(longs,i,sz,cells[i]);
            states.put("data",new Tag(12,longs));
        }
    }

    static int index(Point pt){
        return ((pt.y&15)<<8)|((pt.xz&15)<<4)|(pt.xz>>4);
    }
    static int mask(int x,int y,int z){return ((y+128)<<8)|((z&15)<<4)|(x&15);}
    static final Set<String> LOCKED=Set.of("minecraft:barrel","minecraft:ender_chest","minecraft:chest","minecraft:trapped_chest");
    static List<Point> patch(Obj ch,Part part)throws IOException{
        if(ch.number("xPos")!=part.cx || ch.number("zPos")!=part.cz)throw new IOException("Misplaced input chunk");
        if(!ch.str("Status").endsWith("full") || ch.number("DataVersion")!=3465)throw new IOException("Requires a complete 1.20.1 map at "+part.cx+", "+part.cz);
        Set<Integer> protect=new HashSet<>();
        for(Object entry:ch.list("block_entities")){
            Obj e=(Obj)entry;
            int bx=e.number("x"),by=e.number("y"),bz=e.number("z");
            for(int n=0;n<=(LOCKED.contains(e.str("id"))?2:1);n++)protect.add(mask(bx,by+n,bz));
        }
        var sections=new HashMap<Integer,Obj>();
        for(Object entry:ch.list("sections")){
            Obj s=(Obj)entry;
            if(s.containsKey("block_states"))sections.put(s.number("Y"),s);
        }
        var grids=new HashMap<Integer,Cells>();
        List<Point> edited=new ArrayList<>();
        for(Point pt:part.points){
            int y=pt.y>>4,i=index(pt);
            if(!sections.containsKey(y) || protect.contains(((pt.y+128)<<8)|(i&255))){blocked[pt.site]++;continue;}
            if(!grids.containsKey(y))grids.put(y,new Cells(sections.get(y)));
            Cells grid=grids.get(y);
            String kind=materials.get(pt.palette);
            if(grid.matches(i,kind)){present[pt.site]++;continue;}
            if(!grid.permit(i,pt.mode==1)){blocked[pt.site]++;continue;}
            grid.fill(i,kind);changed[pt.site]++;edited.add(pt);
        }
        if(!edited.isEmpty()){
            grids.values().forEach(Cells::flush);
            // 1.20.1 ChunkSerializer repopulates absent heightmaps, which also covers modded materials.
            ch.remove("Heightmaps");ch.remove("isLightOn");
            for(Object it:ch.list("sections")){
                Obj s=(Obj)it;s.remove("BlockLight");s.remove("SkyLight");
            }
            touched++;
        }
        return edited;
    }
    static Obj decode(byte[] record)throws IOException{
        var buf=new ByteArrayInputStream(record,1,record.length-1);
        return readRoot(switch(record[0]){
            case 1->new GZIPInputStream(buf);
            case 2->new InflaterInputStream(buf);
            case 3->buf;
            default->throw new IOException("Unsupported terrain compression");
        });
    }
    static byte[] encode(Obj ch,List<Point> changes)throws IOException{
        var buf=new ByteArrayOutputStream();buf.write(2);
        writeRoot(new DeflaterOutputStream(buf),ch);
        byte[] data=buf.toByteArray();
        Obj check=decode(data);
        var grids=new HashMap<Integer,Cells>();
        for(Object obj:check.list("sections")){
            Obj sec=(Obj)obj;
            if(sec.containsKey("block_states"))grids.put(sec.number("Y"),new Cells(sec));
        }
        for(Point change:changes){
            if(!grids.get(change.y>>4).matches(index(change),materials.get(change.palette)))
                throw new IOException("Output verification failed for site "+change.site);
            verified++;
        }
        return data;
    }
    static void regionFile(Path file,Path dest,Map<Integer,Part> parts)throws IOException{
        if(!Files.isRegularFile(file)){
            missing+=parts.size();
            for(Part part:parts.values())for(Point p:part.points)blocked[p.site]++;
            return;
        }
        if(dest!=null)Files.createFile(dest);
        try(RandomAccessFile in=new RandomAccessFile(file.toFile(),"r");
            RandomAccessFile out=dest==null?null:new RandomAccessFile(dest.toFile(),"rw")){
            int[] header=new int[1024];int[] time=new int[1024];
            for(int i=0;i<1024;i++)header[i]=in.readInt();
            for(int i=0;i<1024;i++)time[i]=in.readInt();
            if(out!=null)out.seek(8192);
            for(int i=0;i<1024;i++){
                Part part=parts.get(i);
                if(header[i]==0){
                    if(part!=null){missing++;for(Point point:part.points)blocked[point.site]++;}
                    continue;
                }
                if(part==null && out==null)continue;
                int loc=header[i]>>>8,sz=header[i]&255;
                if(loc<2 || sz==0 || loc*4096L+5>in.length())throw new IOException("Invalid region offset "+file);
                in.seek(loc*4096L);int size=in.readInt();
                if(size<1 || size>4096*sz-4)throw new IOException("Invalid region size "+file);
                byte[] blob=new byte[size];in.readFully(blob);
                if(part!=null){
                    Obj chunk=decode(blob);
                    var edits=patch(chunk,part);
                    if(!edits.isEmpty()){
                        blob=encode(chunk,edits);
                        time[i]=(int)(System.currentTimeMillis()/1000L);
                    }
                }
                if(out!=null){
                    int sectors=(blob.length+4+4095)/4096;
                    if(sectors>=256)throw new IOException("Output chunk too large");
                    header[i]=((int)(out.getFilePointer()/4096)<<8)|sectors;
                    out.writeInt(blob.length);out.write(blob);
                    out.write(new byte[sectors*4096-blob.length-4]);
                }
            }
            if(out!=null){
                out.seek(0);
                for(int entry:header)out.writeInt(entry);
                for(int entry:time)out.writeInt(entry);
            }
        }
    }
    static String report(boolean copy){
        StringBuilder b=new StringBuilder("site,planned,written,already_present,skipped\n");
        for(int i=1;i<changed.length;i++){
            if(expected[i]!=changed[i]+present[i]+blocked[i])throw new IllegalStateException("Incomplete record "+i);
            b.append(i).append(',').append(expected[i]).append(',').append(changed[i]).append(',')
                    .append(present[i]).append(',').append(blocked[i]).append('\n');
        }
        if(Arrays.stream(changed).sum()!=verified)throw new IllegalStateException("Incomplete round trip");
        System.out.println((copy?"Printed to a new world":"Dry run, no files changed")+" | blocks "+verified+
            " | verified chunks "+touched+" | already present "+Arrays.stream(present).sum()+
            " | protected or occupied "+Arrays.stream(blocked).sum()+" | missing chunks "+missing);
        return b.toString();
    }
    static void closed(Path path)throws IOException{
        Path lock=path.resolve("session.lock");
        if(!Files.exists(lock))return;
        try(var ch=FileChannel.open(lock,READ);var held=ch.tryLock(0L,Long.MAX_VALUE,true)){
            if(held==null)throw new IOException("Close this save before copying.");
        }
    }
    static void copy(Path source,Path output)throws IOException{
        Path parent=output.getParent().toRealPath();
        if(output.startsWith(source) || parent.startsWith(source) || Files.exists(output))
            throw new IOException("Select a new, non-existent sibling folder.");
        closed(source);
        var stamp=Files.getLastModifiedTime(source.resolve("level.dat"));
        List<Path> all;
        try(var files=Files.walk(source)){all=files.sorted().toList();}
        long size=0;
        for(Path file:all){
            if(Files.isSymbolicLink(file) || !file.toRealPath().startsWith(source))throw new IOException("World contains a link. Use an ordinary save.");
            if(Files.isRegularFile(file))size+=Files.size(file);
        }
        if(Files.getFileStore(parent).getUsableSpace()<size+1_073_741_824L)throw new IOException("Not enough space for a full independent copy.");
        Files.createDirectory(output);
        for(Path file:all){
            if(source.equals(file))continue;
            Path rel=source.relativize(file),dest=output.resolve(rel);
            if(Files.isDirectory(file)){Files.createDirectories(dest);continue;}
            if(rel.toString().equals("level.dat") || rel.toString().equals("level.dat_old") ||
                    rel.toString().equals("session.lock") || regions.containsKey(rel))continue;
            Files.copy(file,dest);
        }
        for(var e:regions.entrySet())
            regionFile(source.resolve(e.getKey()),output.resolve(e.getKey()),e.getValue());
        if(missing>0 || verified==0)throw new IOException("Incomplete template or no changes. No level.dat written.");
        String csv=report(true);
        Files.writeString(output.resolve("DouluoGallery.csv"),csv,CREATE_NEW);
        closed(source);
        if(!stamp.equals(Files.getLastModifiedTime(source.resolve("level.dat"))))throw new IOException("Source save changed while copying.");
        Obj level=readRoot(new GZIPInputStream(Files.newInputStream(source.resolve("level.dat"))));
        Obj data=level.obj("Data");
        data.text("LevelName",data.str("LevelName")+" · 地标试建");
        Path pending=output.resolve("DL-validated.tmp");
        writeRoot(new GZIPOutputStream(Files.newOutputStream(pending,CREATE_NEW)),level);
        readRoot(new GZIPInputStream(Files.newInputStream(pending)));
        Files.move(pending,output.resolve("level.dat"));
        System.out.println("READY "+output);
    }
    public static void main(String[] args)throws Exception{
        if(args.length==0){
            System.out.println("java -Xmx192m -jar WorldGallery.jar --check <save>");
            System.out.println("java -Xmx192m -jar WorldGallery.jar --copy <save> <new-folder>");
            return;
        }
        blueprint();
        Path source=Path.of(args[1]).toRealPath();
        if(!Files.isRegularFile(source.resolve("level.dat")))throw new IOException("Missing level.dat");
        if(args.length==2 && args[0].equals("--check")){
            for(var e:regions.entrySet())regionFile(source.resolve(e.getKey()),null,e.getValue());
            System.out.print(report(false));
        }else if(args.length==3 && args[0].equals("--copy")){
            copy(source,Path.of(args[2]).toAbsolutePath().normalize());
        }else throw new IllegalArgumentException("Use --copy <source> <new-folder> or --check <source>");
    }
}
