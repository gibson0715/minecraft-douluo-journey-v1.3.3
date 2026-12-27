package com.douluo.ui.client;

import com.douluo.ui.FlightManager;
import com.douluo.ui.SpiritStyle;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Vector3f;
import java.util.*;
import static net.minecraft.util.math.MathHelper.*;

final class FlightStage {
    private static final Map<AbstractClientPlayerEntity,State> STATES=new WeakHashMap<>();
    static final class State {
        final int wid,start;
        final boolean wing,borrowed;
        int until,end=-1;
        float speed,climb,turn,glide,lift,beat,oldTurn,oldGlide,oldLift,oldBeat;
        Vec3d last;
        State(AbstractClientPlayerEntity p,int wid,boolean borrowed){
            this.wid=wid;start=SceneDirector.time();this.borrowed=borrowed;wing=borrowed || FlightManager.winged(wid);
            last=p.getPos();
        }
        void stop(int now){if(end<0)end=now;}
        void advance(AbstractClientPlayerEntity p){
            Vec3d d=p.getPos().subtract(last);
            last=p.getPos();
            if(d.lengthSquared()>9)d=Vec3d.ZERO;
            oldTurn=turn;oldGlide=glide;oldLift=lift;oldBeat=beat;
            float turnRate=wrapDegrees(p.headYaw-p.prevHeadYaw);
            double yaw=Math.toRadians(p.headYaw);
            float strafe=(float)(d.x*Math.cos(yaw)+d.z*Math.sin(yaw));
            turn=lerp(.25f,turn,clamp(turnRate*.052f-strafe*.92f,-1,1));
            glide=lerp(.24f,glide,clamp((float)Math.max(d.horizontalLength(),speed)-.04f,0,1));
            lift=lerp(.31f,lift,clamp((float)(.7*d.y+.3*climb)*1.6f,-1,1));
            beat+=.39f-.23f*glide+.22f*Math.max(0,lift);
        }
        float air(float age){return ease((age-start+1)/7)*(end<0?1:1-ease((age-end)/7));}
        private static float ease(float u){u=clamp(u,0,1);return u*u*(3-2*u);}
        void apply(float[] v,PlayerBones bones,float age,float dt,float action){
            float amount=air(age);
            float g=lerp(dt,oldGlide,glide),bank=lerp(dt,oldTurn,turn);
            float y=lerp(dt,oldLift,lift),wave=sin(lerp(dt,oldBeat,beat));
            float launch=1-ease((age-start-2)/6),dive=Math.max(0,-y)*g;
            float flare=end<0?0:sin(clamp((age-end)/7,0,1)*(float)Math.PI);
            float arm=amount*(1-action);
            float lean=(wing?12+52*g:4+43*g)+dive*20-y*10-launch*14;
            bones.wingSpread=amount;
            bones.wingBeat=wave*(1-.72f*g)+launch*.7f+flare*.62f;
            bones.bank=bank;
            v[18]=lerp(amount,v[18],lean*(1-.6f*action));
            v[20]=lerp(amount,v[20],bank*(wing?28:17)*(1-.48f*action));
            v[3]=lerp(arm,v[3],-5-5*g+flare*16);
            v[4]=lerp(arm,v[4],-7*bank);
            v[0]=lerp(arm,v[0],-lean*.82f+4);
            v[2]=lerp(arm,v[2],-bank*11);
            v[22]=lerp(amount,v[22],4+13*g+wave*(wing?2.4f:1)+launch*4);
            for(int s=0;s<2;s++){
                int sign=s==0?-1:1,k=6+s*3,l=k+6;
                float reach=wing?11+30*g:sign<0?-18-56*g:10+46*g;
                v[k]=lerp(arm,v[k],reach+wave*2+bank*sign*13);
                v[k+1]=lerp(arm,v[k+1],sign*(9+g*4));
                v[k+2]=lerp(arm,v[k+2],sign*(wing?37-13*g+wave*8:19+7*g)+sign*(36*launch+24*flare));
                v[24+s]=lerp(arm,v[24+s],16+12*launch+sign*bank*7);
                v[l]=lerp(amount,v[l],(s==0?-30:-6)*(1-g)+g*4-wave*3*sign-launch*23);
                v[l+1]=lerp(amount,v[l+1],sign*5);
                v[l+2]=lerp(amount,v[l+2],sign*(7+4*launch));
                v[26+s]=lerp(amount,v[26+s],(s==0?51:24)*(1-g)+12*g+launch*30+flare*28);
                v[36+s]=lerp(amount,v[36+s],12+9*g);
            }
            SpiritChoreography.air(v,wid,g,y,wave,arm);
            v[3]+=flare*13;v[12]-=flare*20;v[15]-=flare*20;
            v[26]+=flare*34;v[27]+=flare*34;
        }
    }
    private FlightStage(){}
    static void init(){
        FlightManager.install(new FlightManager.Pilot(){
            public int spirit(PlayerEntity actor){
                State s=STATES.get(actor);
                return s!=null && s.end<0 && actor==MinecraftClient.getInstance().player?s.wid:0;
            }
            public boolean borrowed(PlayerEntity actor){
                State s=STATES.get(actor);
                return s!=null && s.end<0 && s.borrowed;
            }
            public int lift(){
                var input=MinecraftClient.getInstance().player.input;
                return (input.jumping?1:0)-(input.sneaking?1:0);
            }
        });
        ClientPlayNetworking.registerGlobalReceiver(FlightManager.STATE,(c,h,b,r)->{
            int id=b.readVarInt();UUID uuid=b.readUuid();int wid=b.readVarInt();
            boolean on=b.readBoolean();float speed=b.readFloat(),climb=b.readableBytes()>=4?b.readFloat():0;
            boolean borrowed=b.isReadable() && b.readBoolean();
            if(!Float.isFinite(speed) || !Float.isFinite(climb) || on && (wid<1 || wid>16))return;
            c.execute(()->{
                if(c.world==null || !(c.world.getEntityById(id) instanceof AbstractClientPlayerEntity p) ||
                        !p.getUuid().equals(uuid))return;
                State s=STATES.get(p);
                if(!on){if(s!=null)s.stop(SceneDirector.time());return;}
                if(s==null || s.end>=0 || s.wid!=wid || s.borrowed!=borrowed)STATES.put(p,s=new State(p,wid,borrowed));
                s.until=SceneDirector.time()+28;
                s.speed=clamp(speed,0,1.4f);s.climb=clamp(climb,-1,1);
                PlayerStage.ensureFlight(p);
            });
        });
    }
    static State state(AbstractClientPlayerEntity p){return STATES.get(p);}
    static boolean flying(AbstractClientPlayerEntity p){return STATES.containsKey(p);}
    static void clear(){STATES.clear();}
    static void tick(MinecraftClient mc){
        if(mc.world==null || mc.player==null)return;
        int budget=8,now=SceneDirector.time();
        var it=STATES.entrySet().iterator();
        while(it.hasNext()){
            var e=it.next();var p=e.getKey();State s=e.getValue();
            if(p==null || p.isRemoved() || p.getWorld()!=mc.world || !p.isAlive() || p.isSpectator() ||
                    p.isCreative() || p.hasVehicle() || p.isFallFlying() || s.end>=0 && now-s.end>=7){it.remove();continue;}
            if(now>s.until || p==mc.player && !p.getAbilities().flying)s.stop(now);
            s.advance(p);
            if(!SceneOptions.current.skeleton || p.isInvisible() || p.squaredDistanceTo(mc.player)>60*60 || --budget<0)continue;
            int quality=SceneOptions.current.quality;
            // Solid wings supply the silhouette. Ambient motes occur only at lift-off.
            if(quality==0 || s.borrowed || s.wing || (now-s.start>4 && (s.glide<.67f || now%5!=0)))continue;
            int rgb=SpiritStyle.of(s.wid).accent();
            var dust=new DustParticleEffect(new Vector3f((rgb>>16&255)/255f,(rgb>>8&255)/255f,(rgb&255)/255f),.86f+.38f*s.glide);
            Vec3d pos=p.getPos();
            double yaw=Math.toRadians(p.bodyYaw),x=Math.cos(yaw),z=Math.sin(yaw);
            boolean pulse=now-s.start==2 || s.end>=0 && now-s.end==3 && p.isOnGround();
            for(int side=-1;side<=1;side+=2){
                double phase=now*.18+side*Math.PI*.5;
                double spread=s.wing?side*(1.14+.14*Math.cos(s.beat)):.32*Math.cos(phase);
                double back=s.wing?.44+.29*s.glide:.34*Math.sin(phase)+.42*s.glide;
                double height=s.wing?1.37+.32*Math.sin(s.beat):.18+.13*Math.sin(phase)+.49*s.glide;
                mc.world.addParticle(dust,pos.x+x*spread+z*back,pos.y+height,pos.z+z*spread-x*back,
                        z*.18*s.glide,-.018-s.lift*.09,-x*.18*s.glide);
                if(quality>=1 && (pulse || s.glide>.68f && now%3==0))
                    mc.world.addParticle(s.wing?ParticleTypes.CLOUD:ParticleTypes.END_ROD,
                            pos.x+x*spread,pos.y+(pulse?.12:height),pos.z+z*spread,
                            .12*x*spread,.02,.12*z*spread);
            }
        }
    }
}
