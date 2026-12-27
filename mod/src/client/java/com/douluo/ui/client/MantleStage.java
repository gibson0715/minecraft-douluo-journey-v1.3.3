package com.douluo.ui.client;

import com.douluo.ui.WingGift;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import java.util.*;
import static com.douluo.ui.client.PlayerBones.*;
import static com.douluo.ui.client.CelestialStage.*;
import static java.lang.Math.*;

/** Physical changes belong to the affected skeleton, not the point the caster aimed at. */
final class MantleStage {
    private record Serving(int bite,int opened,int end,int received){}
    private record Look(int w,int slot,int at,int end){}
    private record Actor(AbstractClientPlayerEntity p,Vec3d pos,float yaw,PlayerBones pose,
                         int w,int gear,int armor,int intent,boolean near){}
    private static final Map<AbstractClientPlayerEntity,Serving> gifts=new WeakHashMap<>();
    private static final Map<AbstractClientPlayerEntity,Look> looks=new WeakHashMap<>();
    private static final List<Actor> figures=new ArrayList<>();
    private static FacetArchive.Book atlas;
    private static int allowed;
    private static int time(){return SceneDirector.time();}
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(WingGift.CHANNEL,(mc,h,b,r)->{
            int id=b.readVarInt(); UUID user=b.readUuid();
            int left=b.readVarInt();boolean bite=b.readBoolean();
            if(left<0 || left>WingGift.DURATION)return;
            mc.execute(()->{
                if(mc.world==null || !(mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p) ||
                        !user.equals(p.getUuid()))return;
                if(left==0){gifts.remove(p);return;}
                Serving old=gifts.get(p);
                int start=bite?time():old==null?time()-WingGift.DURATION+left:old.bite;
                // Refreshing in mid-air should not fold the current wings back into the shoulders.
                int open=old!=null && old.end>time()?old.opened:start;
                gifts.put(p,new Serving(start,open,time()+left,time()));
                if(bite)PlayerStage.ensureMeal(p);
                prepare(22);
            });
        });
    }
    static void reset(){gifts.clear();looks.clear();figures.clear();atlas=null;}
    static void tick(MinecraftClient mc){
        int t=time();
        gifts.entrySet().removeIf(e->e.getValue().end<=t || e.getValue().received+67<t ||
                !e.getKey().isAlive() || e.getKey().isRemoved() || e.getKey().getWorld()!=mc.world);
        looks.entrySet().removeIf(e->e.getValue().end<=t || e.getKey().isRemoved() || !e.getKey().isAlive());
        if(t%10==0 && (!gifts.isEmpty() || !looks.isEmpty()))prepare(22);
    }
    static void cast(AbstractClientPlayerEntity p,int w,int slot){
        if(!wears(w) && w!=15)return;
        int span=switch(w*100+slot){
            case 201,204,206,401,403,404,409,801,903,1104,1204,1603,1606->62;
            case 306,602,1507->84;
            default->slot==7?300:24;
        };
        looks.put(p,new Look(w,slot,time(),time()+span));
        prepare(22);
    }
    private static boolean wears(int w){
        return w==2 || w==3 || w==4 || w==6 || w==8 || w==9 || w==11 || w==12 || w==16;
    }
    static boolean eating(AbstractClientPlayerEntity p){
        var meal=gifts.get(p);
        return meal!=null && time()-meal.bite<12;
    }
    /** Hands lift the serving only when not aiming or guarding. */
    static void bitePose(AbstractClientPlayerEntity p,float[] v,float clock){
        var meal=gifts.get(p);
        if(meal==null)return;
        float t=clock-meal.bite;
        float u=(float)(ramp(0,5,t)*(1-ramp(7,12,t)));
        if(u<=0)return;
        v[0]=MathHelper.lerp(u,v[0],12);
        v[6]=MathHelper.lerp(u,v[6],-54);
        v[7]=MathHelper.lerp(u,v[7],22);
        v[8]=MathHelper.lerp(u,v[8],-13);
        v[24]=MathHelper.lerp(u,v[24],100);
    }

    static void open(){
        figures.clear();atlas=null;
        allowed=FrameBudget.critical()?0:FrameBudget.full()?2:1;
    }
    static boolean present(){return !figures.isEmpty();}
    /** A bit is set only when its replacement is resident. The original rig is the low-memory LOD. */
    static int bind(AbstractClientPlayerEntity p,Vec3d position,float yaw,PlayerBones pose,int w,int outfit,int seq){
        boolean meal=gifts.containsKey(p);
        if(!meal && !wears(w) && !(w==15 && looks.containsKey(p)))return 0;
        var mc=MinecraftClient.getInstance();
        boolean self=p==mc.player;
        if(!self && (allowed<1 || p.squaredDistanceTo(mc.player)>16*16))return 0;
        if(atlas==null)atlas=CelestialStage.atlas(22);
        if(atlas==null || FrameBudget.critical() && !meal)return 0;
        if(!self)allowed--;
        int mask=0;
        if(w==3 || w==6)mask=1;
        if(w==9 || w==16)mask=4;
        // The spider's eight physical legs already follow this pose's chest.
        if(w==11 && !meal)return 0;
        figures.add(new Actor(p,position,yaw,pose,w,outfit,mask,seq,self));
        return mask;
    }
    static void guests(SceneFrame frame){
        if(gifts.isEmpty())return;
        var mc=MinecraftClient.getInstance();
        for(var p:gifts.keySet()){
            if(p==null || p.isInvisibleTo(mc.player) || p.isSleeping() || p==mc.player && !frame.camera().isThirdPerson())continue;
            boolean found=false;
            for(var actor:figures)if(actor.p==p){found=true;break;}
            if(found)continue;
            float yaw=MathHelper.lerpAngleDegrees(frame.tickDelta(),p.prevBodyYaw,p.bodyYaw);
            // A guest in exploration mode can still eat, even with no spirit unlocked.
            bind(p,p.getLerpedPos(frame.tickDelta()),yaw,null,0,0,0);
        }
    }
    private static void mount(Act a,PlayerBones pose,int id){a.socket=pose==null?null:pose.bind[id];}
    private static void food(Act a,PlayerBones pose,double age,boolean first){
        if(age<0 || age>=10)return;
        double u=ramp(0,5.5,age);
        double x=-.292+.292*u,y=1.12+.49*u,z=.458-.142*u;
        if(pose!=null){
            var hand=pose.bind[RHAND];var head=pose.bind[HEAD];
            x=hand.m30()*(1-u)+head.m30()*u;
            y=hand.m31()*(1-u)+(head.m31()+.151)*u;
            z=(hand.m32()+.11)*(1-u)+(head.m32()+.33)*u;
        }
        if(first){x=-.29+.113*u;y=.97+.20*u;z=.68-.26*u;}
        double size=(first?.88:1.21)*(1-ramp(6,9.5,age));
        a.tint=0xFCC880;a.socket=null;
        a.piece(1,x,y,z,size,.22,-.38*u,.47*(1-u));
    }
    private static void film(Act a,PlayerBones b,FlightStage.State air,Serving serving,double clock){
        double time=clock-serving.opened;
        food(a,b,clock-serving.bite,false);
        double extension=ramp(4,15,time)*ramp(0,12,serving.end-clock);
        if(extension<.014)return;
        mount(a,b,CHEST);a.tint=0xCAA8FF;
        double ease=air==null?0:air.air((float)clock);
        double dt=clock-floor(clock);
        double stroke=air==null?0:sin(air.oldBeat+dt*(air.beat-air.oldBeat));
        double sweep=.28+.66*(1-ease)+.21*stroke*ease;
        double glide=air==null?0:air.oldGlide+dt*(air.glide-air.oldGlide);
        double angle=(.39*stroke*(1-.56*glide)+.16*glide)*ease;
        double bank=b==null?0:b.bank;
        double emerge=extension*(.71+.29*ease);
        // One transparent fan on each scapula, three independently folded membranes.
        for(int row=0;row<3;row++){
            double length=emerge*(1.-row*.097);
            double roll=.34-row*.513-.65*(1-extension)+angle*(1-.16*row)+.052*cos(time*.28-row*.48);
            for(int side=-1;side<=1;side+=2){
                a.place(0,.116*side,(b==null?1.37:.62)-row*.068,-.174-.075*row,
                    length*side,length*.81,length,.065*glide,
                    side*(sweep+.112*row-.28*glide)+bank*.12,side*roll);
            }
        }
    }

    private static void plumage(Act a,PlayerBones b,int w,double clock){
        mount(a,b,CHEST);
        boolean angel=w==6;
        double beat=b.wingBeat,g=b.wingSpread;
        double spread=.52+.44*g;
        int rows=angel?3:1;
        a.tint=angel?0xFFF3AB:0xFF4B0F;
        for(int k=0;k<rows;k++){
            double swing=beat*(.43-k*.07)*g+.056*sin(clock*.17-k*.32);
            double roll=(angel?.37-.52*k:.11)+swing-.24*(1-g);
            double length=spread*(1.16-k*.16);
            for(int side=-1;side<=1;side+=2){
                double sweep=.18+.66*(1-g)+.16*beat*g+.091*k;
                a.place(angel?3:2,side*.154,.596-k*.14,-.22-.077*k,
                    length*side,length*(angel?.87:1),length,-.21*g,
                    side*sweep+.09*b.bank,side*roll);
            }
        }
    }
    private static void features(Act a,PlayerBones b,int w,int seq,int using,double clock,boolean first){
        if(b==null)return;
        boolean full=seq==7;
        double act=seq==0?.25:seq<0?.69:full?1:.88;
        if(w==2 || w==4 || w==12){
            int id=w==2?5:w==4?6:10;
            a.tint=w==2?0x3787FF:w==4?0xF5E5B4:0x8E5CE0;
            for(int m=0;m<2;m++){
                if((using&(1<<m))!=0 || m==1 && w==2 && !full && seq!=6 && seq!=9 && seq!=10)continue;
                var hand=m==0?RHAND:LHAND;
                mount(a,b,hand);
                double scale=(first?.58:.78)*(.79+.26*act);
                if(w==12)scale*=1.12+.052*sin(clock*.19+m);
                a.place(id,0,-.042,.026,m==0?scale:-scale,scale,scale,PI*.5,0,0);
            }
        }else if(!first && (w==9 || w==16)){
            mount(a,b,HEAD);
            double tilt=(w==9?.026:.078)*sin(.32*clock)+.1*b.wingSpread;
            a.tint=w==9?0xBA8EFF:0xFF97AF;
            a.piece(w==9?7:8,0,.484,0,1.,tilt,0,.038*act);
        }else if(!first && w==8){
            a.tint=0x68F147;
            for(int s=-1;s<=1;s+=2){
                mount(a,b,s<0?RARM:LARM);
                a.place(9,s*.026,.026,0,s*.84,.84,.84,.012,0,-.09*s*act);
            }
        }
    }

    static void draw(SceneFrame frame){
        if(atlas==null || figures.isEmpty())return;
        double clock=time()+frame.tickDelta();
        for(int pass=0;pass<2;pass++)for(Actor f:figures){
            if((pass==0)!=f.near)continue;
            var food=gifts.get(f.p);var body=f.pose;
            var a=new Act(frame,atlas,f.pos,22,0,-toRadians(f.yaw),clock%1024,1,.34,1.,.962,false,f.near,0);
            if(food!=null)film(a,body,FlightStage.state(f.p),food,clock);
            else if((f.armor&1)!=0)plumage(a,body,f.w,clock);
            if(f.gear!=0 || f.intent!=0)features(a,body,f.w,f.intent,0,clock,false);
            var cue=looks.get(f.p);
            if(cue!=null && cue.w==15 && cue.slot==7 && body!=null){
                double age=clock-cue.at;
                mount(a,body,LHAND);
                a.tint=0x6CD7FF;
                a.piece(11,0,.209,.088,ramp(0,7,age)*ramp(0,8,cue.end-clock)*.68,0,age*.068,0);
            }
        }
    }
    static boolean wantsHands(AbstractClientPlayerEntity p,int w){
        return w==2 || w==4 || w==12 || eating(p);
    }
    static void hands(Act a,AbstractClientPlayerEntity p,PlayerBones pose,int w,int action,int using,float dt){
        features(a,pose,w,action,using,time()+dt,true);
        var serving=gifts.get(p);
        if(serving!=null)food(a,pose,time()+dt-serving.bite,true);
    }
    private MantleStage(){}
}
