package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.douluo.ui.SpiritStyle;
import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.math.Vec3d;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class BasicTrails {
    private record Trail(int id,int wid,int step,int wind,int begin,boolean charged,
                         Vec3d base,Vec3d end,float yaw,double[][] points,Trace tracker) {}
    // Per-draw history for the actual skinned weapon. No additional entity or draw call.
    private static final class Trace {
        final Vec3d[] tips=new Vec3d[64],palms=new Vec3d[64];
        final double[] ages=new double[64];
        int size,head=-1;
        void add(double t,Vec3d hand,Vec3d tip){
            if(size>0 && t<ages[head])return;
            if(size>0 && hand.squaredDistanceTo(palms[head])>16)size=0;
            if(size==0 || t-ages[head]>.095){
                head=(head+1)&63;
                size=Math.min(64,size+1);
            }
            tips[head]=tip;palms[head]=hand;ages[head]=t;
        }
        Vec3d read(double age,boolean hand){
            if(size==0)return null;
            var keys=hand?palms:tips;
            if(age>=ages[head])return keys[head];
            int lo=0,hi=size-1;
            while(lo+1<hi){
                int m=(lo+hi)>>>1;
                if(ages[(head-m)&63]>age)lo=m;else hi=m;
            }
            int a=(head-hi)&63,b=(head-lo)&63;
            if(age<=ages[a] || a==b)return keys[a];
            return keys[a].lerp(keys[b],(age-ages[a])/Math.max(.001,ages[b]-ages[a]));
        }
    }
    static void trace(AbstractClientPlayerEntity p,int w,int step,int begin,float dt,PlayerBones bones,float yaw){
        if(LIVE.isEmpty())return;
        for(int i=LIVE.size()-1;i>=0;i--){
            var t=LIVE.get(i);
            if(t.id!=p.getId() || t.wid!=w || t.step!=step || t.begin!=begin)continue;
            int socket=PlayerBones.RHAND;
            float along=.078f,down=.09f;
            if(w==1 || w==5 || w==6){
                socket=PlayerBones.WEAPON;along=w==1?.83f:w==5?1.57f:1.23f;down=0;
            }else if(w==16){
                socket=step==2?PlayerBones.LFOOT:PlayerBones.RFOOT;along=.18f;down=.094f;
            }else if(w==2 || w==4 || w==9){
                socket=step==2?PlayerBones.LHAND:PlayerBones.RHAND;
                along=.025f;down=w==2?.41f:w==4?.30f:.48f;
            }else if(step==2 && w!=10 && w!=13 && w!=14 && w!=15)socket=PlayerBones.LHAND;
            var m=bones.bind[socket];
            double a=Math.toRadians(yaw),s=Math.sin(a),c=Math.cos(a);
            double x=m.m30(),y=m.m31(),z=m.m32();
            Vec3d palm=p.getLerpedPos(dt).add(c*x-s*z,y,s*x+c*z);
            double dx=along*m.m20()-down*m.m10(),dy=along*m.m21()-down*m.m11(),dz=along*m.m22()-down*m.m12();
            t.tracker.add(SceneDirector.time()+dt-begin,palm,palm.add(c*dx-s*dz,dy,s*dx+c*dz));
            break;
        }
    }
    private static final List<Trail> LIVE=new ArrayList<>();
    private static final Map<String,double[][]> CURVES=read();

    private static Map<String,double[][]> read(){
        try(var in=new InputStreamReader(Objects.requireNonNull(BasicTrails.class
                .getResourceAsStream("/assets/douluoui/basic_paths.json")), StandardCharsets.UTF_8)){
            return new Gson().fromJson(in,new TypeToken<Map<String,double[][]>>(){}.getType());
        }catch(Exception ex){throw new IllegalStateException("Missing weapon sockets",ex);}
    }
    static void reset(){LIVE.clear();}
    static void tick(){LIVE.removeIf(t->SceneDirector.time()>t.begin+t.wind+10);}
    static void start(AbstractClientPlayerEntity player,int wid,int step,boolean charged,int wind,Vec3d from,Vec3d end,float yaw){
        boolean local=player==MinecraftClient.getInstance().player;
        SpiritSurfaces.basic(wid,step,charged,wind,from,end,yaw,local);
        SkillAnimPlayer.action(player,wid,step,local && SceneOptions.current.arms);
        var list=CURVES.get(String.format(Locale.ROOT,"basic_%02d_%02d",wid,step));
        if(list==null)return;
        if(LIVE.size()>=36)LIVE.remove(0);
        LIVE.add(new Trail(player.getId(),wid,step,wind,SceneDirector.time(),charged,from,end,yaw,list,new Trace()));
        if(charged && local)CameraMotion.kick(wind,.46,step-3,false);
    }
    private static Vec3d tip(Trail t,double tick){
        Vec3d traced=t.tracker.read(tick,false);
        if(traced!=null)return traced;
        double a=Math.toRadians(t.yaw),s=Math.sin(a),c=Math.cos(a);
        tick=Math.max(0,Math.min(t.points.length-1,tick));
        int i=(int)tick;
        var v=t.points[i];var u=t.points[Math.min(i+1,t.points.length-1)];
        double k=tick-i;
        double x=v[0]+(u[0]-v[0])*k,y=v[1]+(u[1]-v[1])*k,z=v[2]+(u[2]-v[2])*k;
        return t.base.add(c*x-s*z,y,s*x+c*z);
    }
    static void draw(LightBatch b,float delta){
        for(var t:LIVE){
            if(b.left()<150 || b.camera.squaredDistanceTo(t.base)>38*38)continue;
            double age=SceneDirector.time()+delta-t.begin;
            if(age<0)continue;
            int rgb=SpiritStyle.of(t.wid).accent(),edge=CombatBook.weapon(t.wid).colors()[1];
            double fade=Math.max(0,Math.min(1,(t.wind+8-age)/6))*(t.charged?1.13:.86);
            Vec3d grip=t.tracker.read(age,true);
            if(grip==null)grip=t.base.add(0,1.17,0);
            int branches=t.wid==9||t.wid==2?3:t.wid==4?2:1;
            for(int k=0;k<branches;k++){
                Vec3d off=new Vec3d(0,(k-(branches-1)*.5)*.107,0);
                for(int j=0;j<14;j++){
                    double at=age-j*.36;
                    if(at<=0)break;
                    double g=(1-j/14.)*fade;
                    Vec3d v=tip(t,at).add(off),u=tip(t,at-.36).add(off);
                    b.ray(v,u,t.charged?.144:.081,edge,g);
                    b.ray(v,u,t.charged?.33:.167,rgb,g*.47);
                    if(j%3==0){
                        Vec3d hand=t.tracker.read(at,true);
                        b.ray((hand==null?grip:hand).lerp(v,.53),v,.042,rgb,g*.35);
                    }
                }
            }
            // Five short-lived weapon afterimages. No repeated entity rendering or extra hit boxes.
            for(int j=0;j<5;j++){
                double a=age-j*1.56;
                if(a<0)break;
                Vec3d v=tip(t,a);
                double g=fade*Math.pow(1-j*.18,2);
                if(t.wid==1){
                    double rot=t.yaw*Math.PI/180;
                    Vec3d axe=new Vec3d(Math.cos(rot)*.31,.14,Math.sin(rot)*.31);
                    b.ray(v.add(axe),v.subtract(axe),.30,rgb,g*.92);
                }
                if(t.wid==1 || t.wid==5 || t.wid==6){
                    var hand=t.tracker.read(a,true);
                    b.ray((hand==null?grip:hand).lerp(v,.21),v,.064,edge,g);
                }
            }
            if(SpiritStyle.of(t.wid).arc()==0 || (t.wid==5 && (t.step==1 || t.charged))){
                Vec3d p=tip(t,Math.max(0,t.wind-2));
                Vec3d end=t.end.add(0,.95,0);
                double u=Math.max(0,Math.min(1,(age-.35)/Math.max(1,t.wind-.35)));
                Vec3d head=p.lerp(end,u);
                b.dot(head,t.charged?.34:.18,edge,fade);
                int lobes=switch(t.wid){case 3,7,11 -> 3;case 10,14 -> 6;case 13 -> 4;default -> 1;};
                for(int i=0;i<lobes;i++){
                    double ang=i*Math.PI*2/lobes+age*.69;
                    Vec3d v=head.add(Math.cos(ang)*.26,Math.sin(ang)*.26,Math.sin(2*ang)*.16);
                    b.ray(p.lerp(end,Math.max(0,u-.17)),v,.073,rgb,fade*.92);
                    b.ray(head,v,.073,edge,fade);
                }
                if(t.wid==7 || t.wid==11 || t.wid==5 || t.charged)
                    b.ray(p,head,.067,rgb,fade*.81);
            }
            if(t.charged && age>=t.wind){
                double r=.22+Math.min(1,(age-t.wind)/7)*(t.wid==1?4.4:2.7);
                b.ring(t.base.add(0,.12,0),r,.117,rgb,fade,48);
            }
        }
    }
}
