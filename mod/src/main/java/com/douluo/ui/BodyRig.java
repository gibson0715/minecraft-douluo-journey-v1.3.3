package com.douluo.ui;

import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.*;
import java.util.regex.Pattern;

/**
 * Server-only hit volumes. Read pivots and authored animation curves from the very same files as the client.
 * Skip the triangle data. No damage-dealing marker, display, projectile or invisible mob is spawned.
 */
final class BodyRig {
    private record Bone(String name,int parent,float x,float y,float z){}
    private record Action(int frames,short[] samples){}
    private record Hull(int joint,double x,double y,double z,double w,double h,double d){}
    private static final Map<String,BodyRig> CACHE=new HashMap<>();
    private final Map<Integer,Action> clips=new HashMap<>();
    private final List<Hull> hulls=new ArrayList<>();
    private final float scale;
    private final Bone[] bones;
    private final Matrix4f[] joints;
    private static final Pattern REAR=Pattern.compile("tail[0-9]+|neck[0-9]+");

    static BodyRig get(String key){
        if(!CACHE.containsKey(key)){
            try{CACHE.put(key,new BodyRig(key));}
            catch(IOException|RuntimeException ex){
                org.slf4j.LoggerFactory.getLogger("douluoui/hit").error("未能加载首领判定骨架 {}",key,ex);
                CACHE.put(key,null);
            }
        }
        return CACHE.get(key);
    }
    static void clear(){CACHE.clear();}
    private static DataInputStream stream(String path)throws IOException{
        var s=BodyRig.class.getResourceAsStream("/assets/douluoui/rigs/"+path);
        if(s==null)throw new IOException(path);
        return new DataInputStream(new BufferedInputStream(s));
    }
    private BodyRig(String key)throws IOException{
        Map<String,Integer> names=new HashMap<>();
        try(var in=stream(key+".dlrig")){
            if(in.readInt()!=0x444c5232)throw new IOException("DLR2 expected");
            scale=in.readFloat();
            int n=in.readUnsignedShort();if(n>160 || n<1 || !(scale>0 && scale<=10))throw new IOException("Bad rig");
            bones=new Bone[n];joints=new Matrix4f[n];
            for(int i=0;i<n;i++){
                Bone b=new Bone(in.readUTF(),in.readShort(),in.readFloat(),in.readFloat(),in.readFloat());
                if(b.parent>=i || b.parent< -1)throw new IOException("Bad joint");
                names.put(b.name,i);bones[i]=b;joints[i]=new Matrix4f();
                int count=in.readInt();
                if(count<0||count>32000)throw new IOException("Bad part");
                in.skipNBytes(22L*count);
            }
        }
        try(var in=stream(key+".dla")){
            if(in.readInt()!=0x444c4131 || in.readUnsignedShort()!=bones.length)throw new IOException("Bad motion");
            int count=in.readUnsignedShort();
            if(count>32)throw new IOException("Too many actions");
            for(int i=0;i<count;i++){
                int id=in.readByte(),frames=in.readUnsignedShort();
                if(frames<1 ||frames>350)throw new IOException("Bad motion length");
                short[] xyz=new short[frames*bones.length*6];
                for(int k=0;k<xyz.length;k++)xyz[k]=in.readShort();
                clips.put(id,new Action(frames,xyz));
            }
        }
        switch(key){
            case "deep_sea_whale","trial_11","trial_20" -> {
                for(int i=0;i<5;i++)part(names,"spine",0,.04,-1.32+i*1.15,
                        new double[]{1.29,1.63,1.78,1.59,1.11}[i],i==4?.83:1.17,.76);
                part(names,"jaw",0,0,1.5,1.23,.43,.88);
                for(int i=0;i<3;i++)part(names,"tail"+i,0,0,-.52,.82-i*.18,.74-i*.16,.73);
                for(int s=-1;s<=1;s+=2)for(int i=0;i<3;i++){
                    part(names,"fin"+s,s*(.56+i*1.19),0,.19-.48*i,.66,.26,.64-.21*i);
                    part(names,"fluke",s*(.4+i*.91),.04+.14*i,-.23-.33*i,.58,.26,.54-.13*i);
                }
            }
            case "ice_scorpion" -> {
                for(int i=0;i<4;i++)part(names,"spine",0,0,-1.54+1.03*i,.92,.62,.77);
                for(int i=0;i<7;i++)part(names,"tail"+i,0,0,0,.52-.035*i,.54,.44);
                for(int s=-1;s<=1;s+=2){
                    part(names,"arm"+s,.41*s,.07,.52,.71,.32,.64);
                    part(names,"hand"+s,0,0,.65,.58,.49,.95);
                    part(names,"hand"+s,0,.07,1.61,.42,.34,.37);
                }
            }
            case "titan_ape" -> {
                part(names,"spine",0,.62,.17,1.12,1.29,.85);
                part(names,"head",0,.05,.34,.83,.71,.83);
                for(int s=-1;s<=1;s+=2){
                    part(names,"arm"+s,s*.23,-.35,.07,.72,.9,.65);
                    part(names,"hand"+s,0,-.77,.37,.69,.91,.79);
                    part(names,"leg"+s,0,-.51,.06,.52,.84,.45);
                }
            }
            case "azure_bull_python","garden_guardian" -> {
                part(names,"head",0,.11,.49,1.08,.86,1.07);
                for(int i=0;i<bones.length;i++){
                    String name=bones[i].name;
                    if(!REAR.matcher(name).matches())continue;
                    double w=name.startsWith("neck")?.7:.99-.064*Integer.parseInt(name.substring(4));
                    part(names,name,0,0,0,w,w,w);
                }
            }
            default -> {
                boolean heavy=key.equals("deep_sea_whale_2")||key.equals("tang_hao")||key.startsWith("tang_chen")
                        ||key.equals("trial_03")||key.equals("trial_06")||key.equals("trial_09")||key.equals("trial_18");
                part(names,"spine",0,.35,.03,heavy?.398:.323,.425,.272);
                part(names,"hip",0,-.08,0,.28,.196,.23);
                part(names,"head",0,.049,.05,.235,.274,.23);
                for(int s=-1;s<=1;s+=2){
                    part(names,"arm"+s,.055*s,-.135,0,.162,.24,.166);
                    part(names,"hand"+s,0,-.184,.077,.127,.243,.139);
                    part(names,"leg"+s,.019*s,-.24,.02,.139,.265,.139);
                    part(names,"knee"+s,.024*s,-.221,.021,.134,.273,.16);
                }
                if(names.containsKey("abdomen"))part(names,"abdomen",0,0,0,.51,.46,.44);
            }
        }
        if(hulls.isEmpty())throw new IOException("No collision hulls");
    }
    private void part(Map<String,Integer> names,String name,double x,double y,double z,double w,double h,double d){
        Integer i=names.get(name);
        if(i==null)throw new IllegalArgumentException("Unknown joint "+name);
        hulls.add(new Hull(i,x,y,z,w,h,d));
    }
    private static double size(float a,float b,float c,Hull p){
        double x=a*p.w,y=b*p.h,z=c*p.d;return Math.sqrt(x*x+y*y+z*z);
    }
    List<Box> frame(Vec3d pos,Vec3d facing,int action,int age,int duration){
        Action clip=clips.get(action);
        if(clip==null)clip=clips.get(BossBattle.IDLE);
        float t=action==BossBattle.IDLE?Math.floorMod(age,80):Math.min(clip.frames-1,
                Math.max(0,age)*(clip.frames-1f)/Math.max(1,duration));
        int lo=(int)t,hi=Math.min(lo+1,clip.frames-1);
        float f=t-lo;
        float[] pose=new float[6];
        for(int i=0;i<bones.length;i++){
            Bone bone=bones[i];
            Matrix4f m=joints[i];
            if(bone.parent<0)m.identity().rotateY((float)Math.atan2(facing.x,facing.z)).scale(scale);
            else m.set(joints[bone.parent]);
            int a=(lo*bones.length+i)*6,b=(hi*bones.length+i)*6;
            for(int k=0;k<6;k++)pose[k]=(clip.samples[a+k]*(1-f)+clip.samples[b+k]*f)/3072f;
            m.translate(bone.x+pose[3],bone.y+pose[4],bone.z+pose[5]).rotateYXZ(pose[1],pose[0],pose[2]);
        }
        var boxes=new ArrayList<Box>(hulls.size());
        var v=new Vector3f();
        for(Hull h:hulls){
            Matrix4f m=joints[h.joint];
            v.set((float)h.x,(float)h.y,(float)h.z).mulPosition(m);
            double x=pos.x+v.x,y=pos.y+v.y,z=pos.z+v.z;
            double w=size(m.m00(),m.m10(),m.m20(),h),height=size(m.m01(),m.m11(),m.m21(),h),d=size(m.m02(),m.m12(),m.m22(),h);
            boxes.add(new Box(x-w,y-height,z-d,x+w,y+height,z+d));
        }
        return boxes;
    }
}
