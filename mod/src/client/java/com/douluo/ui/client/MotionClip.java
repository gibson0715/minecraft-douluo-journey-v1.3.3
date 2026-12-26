package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Vec3d;
import org.slf4j.LoggerFactory;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.*;

/** Compact emitter paths, kept in a bounded LRU instead of constructing millions of particles. */
final class MotionClip {
    private static final Map<String, MotionClip> CACHE = new LinkedHashMap<>(32,.75f,true) {
        @Override protected boolean removeEldestEntry(Map.Entry<String, MotionClip> e) { return size()>28; }
    };
    static void clear() { CACHE.clear(); }
    static void trim(){
        int keep=FrameBudget.critical()?3:8;
        if(CACHE.size()<=keep)return;
        var it=CACHE.keySet().iterator();
        while(CACHE.size()>keep){it.next();it.remove();}
    }
    static MotionClip load(CombatBook.Skill skill) {
        String id=skill.id();
        if (CACHE.containsKey(id)) return CACHE.get(id);
        MotionClip clip=null;
        try (var stream = MinecraftClient.getInstance().getResourceManager()
                .open(new Identifier("douluoui","motion/"+id+".dlm"))) {
            clip = new MotionClip(skill,stream.readNBytes(4*1024*1024));
        } catch (RuntimeException | IOException e) {
            LoggerFactory.getLogger("douluoui/scene").warn("无法读取粒子轨迹 {}",id,e);
        }
        CACHE.put(id,clip);
        return clip;
    }

    final int active, length, primary, edge;
    final float anchor;
    private final ByteBuffer data;
    private final int[] starts, costs;
    private MotionClip(CombatBook.Skill skill,byte[] bytes) throws IOException {
        data=ByteBuffer.wrap(bytes);
        if (data.getInt()!=0x444c4d33 || !skill.id().equals("w"+u8()+"_s"+u8()))
            throw new IOException("Wrong DLM3 header");
        active=u8(); length=u8();
        data.position(20);
        anchor=data.getFloat(); primary=data.getInt(); edge=data.getInt();
        if (active!=skill.startupTicks() || length<=active || !Float.isFinite(anchor))
            throw new IOException("Bad DLM3 timing");
        starts=new int[length];costs=new int[length];
        for(int t=0;t<length;t++){
            starts[t]=data.position();
            int count=data.getShort()&65535;
            for(int k=0;k<count;k++){
                int n=u8();
                if(n<1 || u8()>3)throw new IOException("Bad emitter");
                data.position(data.position()+5+n*6);
                costs[t]+=Math.max(1,n-1);
            }
        }
        if(data.hasRemaining())throw new IOException("Trailing DLM3 bytes");
    }
    private int u8() { return data.get()&255; }

    void draw(LightBatch batch,Vec3d feet,float yaw,Vec3d target,boolean travel,float age,
              int quota,double opacity) {
        int t=(int)age;
        if(t<0 || t>=length || quota<=0)return;
        double r=Math.toRadians(yaw), s=Math.sin(r), c=Math.cos(r);
        // A rigid section at the hand, a distal section at the target, a connecting flight section.
        Vec3d delta=travel && anchor>.9 ? target.subtract(feet.add(-s*anchor,0,c*anchor)) : Vec3d.ZERO;
        double part=age-t;
        if(t+1<length && costs[t]+costs[t+1]<=quota && part>.06 && part<.94) {
            drawFrame(batch,feet,s,c,delta,t,quota,opacity*(1-part));
            drawFrame(batch,feet,s,c,delta,t+1,quota,opacity*part);
        } else drawFrame(batch,feet,s,c,delta,Math.min(length-1,Math.round(age)),quota,opacity);
    }

    private void drawFrame(LightBatch batch, Vec3d p,double s,double c,Vec3d delta,int t,int quota,double opacity) {
        data.position(starts[t]);
        int count=data.getShort()&65535;
        double ratio=Math.min(1,quota/(double)Math.max(1,costs[t])), sample=0;
        for(int k=0;k<count && batch.left()>0;k++){
            int n=u8(),type=u8(),sw=u8(),energy=u8(),color=(u8()<<16)|(u8()<<8)|u8();
            int cost=Math.max(1,n-1);
            if(ratio<1){
                sample+=cost*ratio;
                if(sample<cost*.50){ data.position(data.position()+6*n);continue; }
                sample-=cost;
            }
            double radius=switch(type) {
                case 0 -> .020 + sw*.0042;
                case 1 -> .026 + sw*.0026;
                case 2 -> .035 + sw*.011;
                default -> .05 + sw*.0039;
            };
            double alpha=energy*.005*opacity*(type==3?.48:1);
            double ax=0,ay=0,az=0;
            for(int i=0;i<n;i++){
                double x=data.getShort()/1024.,y=data.getShort()/1024.,z=data.getShort()/1024.;
                double weight=delta==Vec3d.ZERO?0:Math.min(1,Math.max(0,(z-.54)/(anchor-.54)));
                double bx=p.x-c*x-s*z+delta.x*weight;
                double by=p.y+y+delta.y*weight;
                double bz=p.z-s*x+c*z+delta.z*weight;
                if(n==1) batch.dot(bx,by,bz,radius,color,alpha);
                else if(i>0) batch.ray(ax,ay,az,bx,by,bz,radius,color,alpha);
                ax=bx;ay=by;az=bz;
            }
        }
    }
}
