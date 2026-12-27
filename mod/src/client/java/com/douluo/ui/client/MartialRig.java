package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.resource.ResourceManager;
import net.minecraft.util.Identifier;
import org.joml.Matrix4f;
import org.slf4j.LoggerFactory;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** DLR2 bind transforms + DLA1 animation curves. Motions and meshes are loaded from the same pack. */
final class MartialRig {
    private record Bone(String name,int parent,float x,float y,float z,int[] color,short[] xyz){}
    private record Action(int frames,short[] data){}
    // The client thread owns the LRU and admission queue. The worker decodes only one
    // immutable resource snapshot at a time. Its mutable pose matrices never cross back.
    // 6B：收紧模型缓存上限，降低多人/Boss 战常驻内存。
    private static final int MAX_BYTES=4*1024*1024, MAX_RIG=2*1024*1024, MAX_COUNT=16;
    private static final LinkedHashMap<String,MartialRig> CACHE=new LinkedHashMap<>(20,.75f,true);
    private static final Map<String,Long> FAILED=new HashMap<>();
    private static final long RETRY_FAILED_MS=15000L;
    private static final ArrayDeque<String> waiting=new ArrayDeque<>();
    private static final ExecutorService reader=Executors.newSingleThreadExecutor(task->{
        var thread=new Thread(task,"Douluo rig reader");
        thread.setDaemon(true);
        thread.setPriority(Thread.NORM_PRIORITY-1);
        return thread;
    });
    private record Job(String id,int epoch) {}
    private static Job active;
    private static int epoch,resident;
    private int bytes;

    static MartialRig model(String id){
        MartialRig ready=CACHE.get(id);
        if(ready==null && !CACHE.containsKey(id))request(id,true);
        return ready;
    }

    static void prefetchSpirit(int wid){
        if(wid>=1 && wid<=16)prefetch((wid<10?"spirit_0":"spirit_")+wid);
    }

    static void prefetch(String id){
        if(!CACHE.containsKey(id))request(id,false);
    }

    private static void request(String id,boolean visible){
        if(active!=null && active.epoch==epoch && active.id.equals(id))return;
        if(waiting.contains(id))return;
        Long failedAt=FAILED.get(id);
        if(failedAt!=null && System.currentTimeMillis()-failedAt<RETRY_FAILED_MS)return;
        if(visible){
            waiting.remove(id);
            if(waiting.size()>=32)waiting.removeLast();
            waiting.addFirst(id);
        }else if(waiting.size()<32 && !waiting.contains(id)){
            waiting.addLast(id);
        }
        pump();
    }

    private static void pump(){
        if(active!=null || waiting.isEmpty())return;
        var client=MinecraftClient.getInstance();
        ResourceManager resources=client.getResourceManager();
        Job job=active=new Job(waiting.removeFirst(),epoch);
        reader.execute(()->{
            MartialRig item=null;
            Exception error=null;
            try{item=new MartialRig(resources,job.id);}
            catch(RuntimeException|IOException ex){error=ex;}
            MartialRig result=item;
            Exception failure=error;
            client.execute(()->publish(job,result,failure));
        });
    }

    private static void publish(Job job,MartialRig item,Exception error){
        active=null;
        if(job.epoch==epoch){
            if(error!=null)LoggerFactory.getLogger("douluoui/rig").warn("未能读取模型 {}",job.id,error);
            if(item==null){
                // 6B：解码失败不写入缓存（避免永久 null 占位），15 秒内不反复重试浪费帧时间。
                FAILED.put(job.id,System.currentTimeMillis());
            }else{
                FAILED.remove(job.id);
                if(CACHE.containsKey(job.id))resident-=CACHE.remove(job.id).bytes;
                CACHE.put(job.id,item);
                resident+=item.bytes;
            }
            while((CACHE.size()>MAX_COUNT || resident>MAX_BYTES) && CACHE.size()>1){
                var first=CACHE.values().iterator();
                MartialRig evicted=first.next();
                first.remove();
                if(evicted!=null)resident-=evicted.bytes;
            }
        }
        pump();
    }

    static void clear(){
        // Let the active read drain. A late completion cannot repopulate a new resource pack.
        epoch++;
        waiting.clear();
        CACHE.clear();
        FAILED.clear();
        resident=0;
    }

    final float scale;
    private final Bone[] bones;
    private boolean clawRig;
    /** Atelier 新兽武魂骨架：palm 骨向下延伸超过 0.27 格，第一人称按“利爪”单独取景。 */
    boolean isClaw(){return clawRig;}
    void measureClaw(){
        for(Bone b:bones){
            if(!b.name.contains("palm")&&!b.name.toLowerCase().contains("claw"))continue;
            for(int j=0;j<b.xyz.length;j+=3){
                if(b.xyz[j+1]/2048f < -0.27f){clawRig=true;return;}
            }
        }
    }
    private final Matrix4f[] joints;
    private final Map<Integer,Action> actions=new HashMap<>();
    private final float[] pose=new float[6];

    private static DataInputStream open(ResourceManager resources,String path) throws IOException {
        var r=resources.open(new Identifier("douluoui","rigs/"+path));
        return new DataInputStream(new BufferedInputStream(r));
    }
    private MartialRig(ResourceManager resources,String id)throws IOException{
        try(var in=open(resources,id+".dlrig")){
            if(in.readInt()!=0x444c5232)throw new IOException("DLR2 expected");
            scale=in.readFloat();
            int count=in.readUnsignedShort(),faces=0;
            if(count<1 || count>160 || !Float.isFinite(scale) || scale<=0 || scale>10)throw new IOException("Invalid rig size");
            bytes=1024+384*count;
            bones=new Bone[count];joints=new Matrix4f[count];
            for(int i=0;i<count;i++){
                String name=in.readUTF();int parent=in.readShort();
                if(name.length()>128 || parent>=i || parent< -1)throw new IOException("Invalid child");
                float x=in.readFloat(),y=in.readFloat(),z=in.readFloat();
                int n=in.readInt();faces+=n;if(n<0 || n>32000 || faces>52000)throw new IOException("Oversize mesh");
                bytes+=n*22+2*name.length();
                if(bytes>MAX_RIG)throw new IOException("Rig exceeds memory limit");
                int[] colors=new int[n];short[] coords=new short[n*9];
                for(int j=0;j<n;j++){
                    colors[j]=in.readInt();
                    for(int k=0;k<9;k++)coords[j*9+k]=in.readShort();
                }
                bones[i]=new Bone(name,parent,x,y,z,colors,coords);joints[i]=new Matrix4f();
            }
            if(in.read()!=-1)throw new IOException("DLR2 trailing bytes");
        }
        measureClaw();
        if(id.startsWith("spirit_"))return;
        try(var in=open(resources,id+".dla")){
            if(in.readInt()!=0x444c4131 || in.readUnsignedShort()!=bones.length)throw new IOException("Mismatched DLA1");
            int count=in.readUnsignedShort();
            if(count>32)throw new IOException("Too many actions");
            for(int i=0;i<count;i++){
                int index=in.readByte(),frames=in.readUnsignedShort();
                if(frames<1 || frames>350)throw new IOException("Bad frame count");
                bytes+=128+frames*bones.length*12;
                if(bytes>MAX_RIG)throw new IOException("Motion exceeds memory limit");
                short[] a=new short[frames*bones.length*6];
                for(int k=0;k<a.length;k++)a[k]=in.readShort();
                actions.put(index,new Action(frames,a));
            }
            if(in.read()!=-1)throw new IOException("DLA1 trailing bytes");
        }
    }
    private static float frame(Action clip,int action,float age,float duration){
        if(clip==null)return 0;
        if(action==-4){
            int period=Math.max(1,clip.frames-1);
            return (age%period+period)%period;
        }
        return Math.min(clip.frames-1,Math.max(0,age)*(clip.frames-1)/Math.max(1,duration));
    }

    private static float stride(String name,float age,float speed){
        if(speed<=.01f)return 0;
        return switch(name){
            case "leg1","arm-1" -> (float)Math.sin(age*.52)*speed*.36f;
            case "leg-1","arm1" -> -(float)Math.sin(age*.52)*speed*.36f;
            default -> 0;
        };
    }

    /** Evaluate a small parent chain for sparks and ribbon attachment points, also between frames. */
    net.minecraft.util.math.Vec3d socket(String name,net.minecraft.util.math.Vec3d origin,net.minecraft.util.math.Vec3d dir,
            int action,float age,float duration,double size,float speed,double forward) {
        int leaf=-1;
        for(int i=0;i<bones.length;i++)if(bones[i].name.equals(name)){leaf=i;break;}
        if(leaf<0)return origin;
        Action a=actions.get(action);
        if(a==null)return origin;
        float f=frame(a,action,age,duration);
        int ia=(int)f,ib=Math.min(ia+1,a.frames-1);
        float u=f-ia;
        org.joml.Vector3f p=new org.joml.Vector3f(0,0,(float)forward);
        for(int i=leaf;i>=0;i=bones[i].parent){
            Bone b=bones[i];
            int x=(ia*bones.length+i)*6,y=(ib*bones.length+i)*6;
            for(int j=0;j<6;j++)pose[j]=(a.data[x+j]*(1-u)+a.data[y+j]*u)/3072f;
            // draw() appends stride after YXZ, so a local point sees it first.
            if(action==-4)p.rotateX(stride(b.name,age,speed));
            p.rotateZ(pose[2]).rotateX(pose[0]).rotateY(pose[1]).add(b.x+pose[3],b.y+pose[4],b.z+pose[5]);
        }
        p.mul((float)(scale*size)).rotateY((float)Math.atan2(dir.x,dir.z));
        return origin.add(p.x,p.y,p.z);
    }
    private boolean[] omitted;
    void equip(FacetBatch mesh,Matrix4f base,PlayerBones pose,float age,boolean first){
        equip(mesh,base,pose,age,first,0);
    }
    void equip(FacetBatch mesh,Matrix4f base,PlayerBones pose,float age,boolean first,int using){
        if(omitted==null)omitted=new boolean[bones.length];
        for(int i=0;i<bones.length;i++){
            var b=bones[i];int id=PlayerBones.socket(b.name);
            boolean hand=id==PlayerBones.WEAPON || id==PlayerBones.OFF ||
                    id>=PlayerBones.RARM && id<=PlayerBones.LHAND;
            boolean clawFirst=first && clawRig;
            boolean handId=id==PlayerBones.RHAND || id==PlayerBones.LHAND;
            boolean armId=id==PlayerBones.RARM || id==PlayerBones.RELBOW || id==PlayerBones.LARM || id==PlayerBones.LELBOW;
            omitted[i]=first && (id>=0?!(hand || (clawFirst && handId)):(b.parent<0 || omitted[b.parent]));
            if(clawFirst && armId)omitted[i]=true;
            if(using!=0){
                boolean right=id==PlayerBones.WEAPON || id>=PlayerBones.RARM && id<=PlayerBones.RHAND;
                boolean left=id==PlayerBones.OFF || id>=PlayerBones.LARM && id<=PlayerBones.LHAND;
                omitted[i]|=right && (using&1)!=0 || left && (using&2)!=0 ||
                        id<0 && b.parent>=0 && omitted[b.parent];
            }
            if(!first && pose.ornaments!=0){
                if((pose.ornaments&1)!=0 && b.name.startsWith("wing") && !b.name.startsWith("wingSpider"))omitted[i]=true;
                if((pose.ornaments&4)!=0 && id==PlayerBones.HEAD)omitted[i]=true;
                if(id<0 && b.parent>=0 && omitted[b.parent])omitted[i]=true;
            }
            if(omitted[i])continue;
            Matrix4f m=joints[i];
            if(id>=0)m.set(base).mul(pose.bind[id]);
            else m.set(b.parent<0?base:joints[b.parent]);
            // 第一人称兽武魂利爪：放大爪掌并上移，避免新 Atelier 长掌骨落到屏幕下沿之外。
            if(clawFirst && handId)m.scaleAround(1.16f,m.m30(),m.m31(),m.m32()).m31(m.m31()+.045f);
            if(b.name.startsWith("float") && b.parent>=0){
                // A levitating flower or tower follows the open palm without rolling upside-down.
                m.set(base).translate(pose.bind[PlayerBones.LHAND].m30(),pose.bind[PlayerBones.LHAND].m31(),
                        pose.bind[PlayerBones.LHAND].m32()).translate(0,first?.09f:.154f,first?.056f:.123f);
                if(first)m.scale(.57f);
            }else m.translate(b.x,b.y,b.z);
            if(b.name.startsWith("orbit"))m.rotateY(age*(i%2==0?.053f:-.034f));
            if(b.name.startsWith("crown"))m.rotateZ(age*.038f);
            if(b.name.startsWith("wingSpider"))m.rotateX((float)Math.sin(age*.18+i*.31)*.14f);
            else if(b.name.startsWith("wing")){
                float side=b.x<0?-1:1;
                float layer=b.name.endsWith("_2")?2:b.name.endsWith("_1")?1:0;
                float spread=pose.wingSpread;
                float stroke=pose.wingBeat*(.51f-.07f*layer)-.13f*layer;
                m.rotateZ(side*((float)Math.sin(age*.16-layer*.33)*.09f*(1-spread)+spread*stroke))
                        .rotateY(side*(.30f*(1-spread)+spread*(.16f+.18f*pose.wingBeat)+.12f*side*pose.bank))
                        .rotateX(-spread*.24f);
            }
            if(b.name.startsWith("leaf"))m.rotateY((float)Math.sin(age*.089+i)*.15f);
            if(b.name.startsWith("tail"))m.rotateY((float)Math.sin(age*.15-i*.26)*.17f);
            if(b.name.startsWith("ribbon"))m.rotateX((float)Math.sin(age*.093-i*.31)*.19f);
            if(b.name.startsWith("float"))m.translate(0,(float)Math.sin(age*.16)*.024f,0);
            short[] v=b.xyz;
            for(int k=0;k<b.color.length;k++){
                int j=k*9;
                mesh.tri(m,b.color[k],v[j]/2048.,v[j+1]/2048.,v[j+2]/2048.,
                        v[j+3]/2048.,v[j+4]/2048.,v[j+5]/2048.,v[j+6]/2048.,v[j+7]/2048.,v[j+8]/2048.);
            }
        }
    }
    void draw(FacetBatch mesh,Matrix4f root,int action,float age,float duration,double size,float speed){
        Action clip=actions.get(action);
        float frame=frame(clip,action,age,duration);
        int i0=(int)frame,i1=clip==null?0:Math.min(clip.frames-1,i0+1);
        float u=frame-i0;
        root.scale((float)(scale*Math.max(.005,size)));
        for(int i=0;i<bones.length;i++){
            Bone bone=bones[i];
            Matrix4f m=joints[i].set(bone.parent<0?root:joints[bone.parent]);
            if(clip!=null){
                int a=(i0*bones.length+i)*6,b=(i1*bones.length+i)*6;
                for(int k=0;k<6;k++)pose[k]=(clip.data[a+k]*(1-u)+clip.data[b+k]*u)/3072f;
                m.translate(bone.x+pose[3],bone.y+pose[4],bone.z+pose[5]).rotateYXZ(pose[1],pose[0],pose[2]);
                if(action==-4 && speed>.01f)m.rotateX(stride(bone.name,age,speed));
            }else{
                m.translate(bone.x,bone.y,bone.z);
                if(bone.name.startsWith("orbit"))m.rotateY(age*.037f);
                if(bone.name.startsWith("wing"))m.rotateZ((float)Math.sin(age*.1+i*.31)*.13f);
                if(bone.name.startsWith("leaf"))m.rotateY((float)Math.sin(age*.087+i)*.17f);
            }
            short[] v=bone.xyz;
            for(int k=0;k<bone.color.length;k++){
                int j=k*9;
                mesh.tri(m,bone.color[k],v[j]/2048.,v[j+1]/2048.,v[j+2]/2048.,
                        v[j+3]/2048.,v[j+4]/2048.,v[j+5]/2048.,v[j+6]/2048.,v[j+7]/2048.,v[j+8]/2048.);
            }
        }
    }
}
