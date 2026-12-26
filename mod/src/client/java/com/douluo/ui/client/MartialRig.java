package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import net.minecraft.util.Identifier;
import org.joml.Matrix4f;
import org.slf4j.LoggerFactory;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.*;

/** DLR2 bind transforms + DLA1 animation curves. Motions and meshes are loaded from the same pack. */
final class MartialRig {
    private record Bone(String name,int parent,float x,float y,float z,int[] color,short[] xyz){}
    private record Action(int frames,short[] data){}
    private static final Map<String,MartialRig> CACHE=new LinkedHashMap<>(18,.75f,true){
        @Override protected boolean removeEldestEntry(Map.Entry<String,MartialRig> e){return size()>20;}
    };
    static MartialRig model(String id){
        if(CACHE.containsKey(id))return CACHE.get(id);
        MartialRig item=null;
        try{item=new MartialRig(id);}
        catch(RuntimeException|IOException ex){LoggerFactory.getLogger("douluoui/rig").warn("未能读取模型 {}",id,ex);}
        CACHE.put(id,item);
        return item;
    }
    static void clear(){CACHE.clear();}
    final float scale;
    private final Bone[] bones;
    private final Matrix4f[] joints;
    private final Map<Integer,Action> actions=new HashMap<>();
    private final float[] pose=new float[6];

    private static DataInputStream open(String path) throws IOException {
        var r=MinecraftClient.getInstance().getResourceManager().open(new Identifier("douluoui","rigs/"+path));
        return new DataInputStream(new BufferedInputStream(r));
    }
    private MartialRig(String id)throws IOException{
        try(var in=open(id+".dlrig")){
            if(in.readInt()!=0x444c5232)throw new IOException("DLR2 expected");
            scale=in.readFloat();
            int count=in.readUnsignedShort(),faces=0;
            if(count<1 || count>160 || !Float.isFinite(scale) || scale<=0 || scale>10)throw new IOException("Invalid rig size");
            bones=new Bone[count];joints=new Matrix4f[count];
            for(int i=0;i<count;i++){
                String name=in.readUTF();int parent=in.readShort();
                if(parent>=i || parent< -1)throw new IOException("Invalid child");
                float x=in.readFloat(),y=in.readFloat(),z=in.readFloat();
                int n=in.readInt();faces+=n;if(n<0 || n>32000 || faces>52000)throw new IOException("Oversize mesh");
                int[] colors=new int[n];short[] coords=new short[n*9];
                for(int j=0;j<n;j++){
                    colors[j]=in.readInt();
                    for(int k=0;k<9;k++)coords[j*9+k]=in.readShort();
                }
                bones[i]=new Bone(name,parent,x,y,z,colors,coords);joints[i]=new Matrix4f();
            }
            if(in.read()!=-1)throw new IOException("DLR2 trailing bytes");
        }
        if(id.startsWith("spirit_"))return;
        try(var in=open(id+".dla")){
            if(in.readInt()!=0x444c4131 || in.readUnsignedShort()!=bones.length)throw new IOException("Mismatched DLA1");
            int count=in.readUnsignedShort();
            if(count>32)throw new IOException("Too many actions");
            for(int i=0;i<count;i++){
                int index=in.readByte(),frames=in.readUnsignedShort();
                if(frames<1 || frames>350)throw new IOException("Bad frame count");
                short[] a=new short[frames*bones.length*6];
                for(int k=0;k<a.length;k++)a[k]=in.readShort();
                actions.put(index,new Action(frames,a));
            }
            if(in.read()!=-1)throw new IOException("DLA1 trailing bytes");
        }
    }
    /** Evaluate a small parent chain for sparks and ribbon attachment points, also between frames. */
    net.minecraft.util.math.Vec3d socket(String name,net.minecraft.util.math.Vec3d origin,net.minecraft.util.math.Vec3d dir,
            int action,float age,float duration,double size,double forward) {
        int leaf=-1;
        for(int i=0;i<bones.length;i++)if(bones[i].name.equals(name)){leaf=i;break;}
        if(leaf<0)return origin;
        Action a=actions.get(action);
        if(a==null)return origin;
        float f=action==-4?(age%80+80)%80:Math.min(a.frames-1,Math.max(0,age)*(a.frames-1)/Math.max(1,duration));
        int ia=(int)f,ib=Math.min(ia+1,a.frames-1);
        float u=f-ia;
        org.joml.Vector3f p=new org.joml.Vector3f(0,0,(float)forward);
        for(int i=leaf;i>=0;i=bones[i].parent){
            Bone b=bones[i];
            int x=(ia*bones.length+i)*6,y=(ib*bones.length+i)*6;
            for(int j=0;j<6;j++)pose[j]=(a.data[x+j]*(1-u)+a.data[y+j]*u)/3072f;
            p.rotateZ(pose[2]).rotateX(pose[0]).rotateY(pose[1]).add(b.x+pose[3],b.y+pose[4],b.z+pose[5]);
        }
        p.mul((float)(scale*size)).rotateY((float)Math.atan2(dir.x,dir.z));
        return origin.add(p.x,p.y,p.z);
    }
    private boolean[] omitted;
    void equip(FacetBatch mesh,Matrix4f base,PlayerBones pose,float age,boolean first){
        if(omitted==null)omitted=new boolean[bones.length];
        for(int i=0;i<bones.length;i++){
            var b=bones[i];int id=PlayerBones.socket(b.name);
            boolean hand=id==PlayerBones.WEAPON || id==PlayerBones.OFF ||
                    id>=PlayerBones.RARM && id<=PlayerBones.LHAND;
            omitted[i]=first && (id>=0?!hand:b.parent<0 || omitted[b.parent]);
            if(omitted[i])continue;
            Matrix4f m=joints[i];
            if(id>=0)m.set(base).mul(pose.bind[id]);
            else m.set(b.parent<0?base:joints[b.parent]);
            if(b.name.startsWith("float") && b.parent>=0){
                // A levitating flower or tower follows the open palm without rolling upside-down.
                m.set(base).translate(pose.bind[PlayerBones.LHAND].m30(),pose.bind[PlayerBones.LHAND].m31(),
                        pose.bind[PlayerBones.LHAND].m32()).translate(0,first?.09f:.154f,first?.056f:.123f);
                if(first)m.scale(.57f);
            }else m.translate(b.x,b.y,b.z);
            if(b.name.startsWith("orbit"))m.rotateY(age*(i%2==0?.053f:-.034f));
            if(b.name.startsWith("crown"))m.rotateZ(age*.038f);
            if(b.name.startsWith("wing"))m.rotateX((float)Math.sin(age*.18+i*.31)*.14f);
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
        float frame=clip==null?0:action==-4?(age%80+80)%80:Math.min(clip.frames-1,
                Math.max(0,age)*(clip.frames-1)/Math.max(1,duration));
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
                if(action==-4 && speed>.01){
                    float step=(float)Math.sin(age*.52)*speed;
                    if(bone.name.equals("leg1")||bone.name.equals("arm-1"))m.rotateX(step*.36f);
                    if(bone.name.equals("leg-1")||bone.name.equals("arm1"))m.rotateX(-step*.36f);
                }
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
