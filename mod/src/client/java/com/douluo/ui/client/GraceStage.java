package com.douluo.ui.client;

import com.douluo.ui.CombatEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import java.util.*;
import static java.lang.Math.*;
import static com.douluo.ui.client.CelestialStage.*;

/** A short receiving gesture follows the beneficiary even when they run
 * out of the original cast area. Only a successful server application starts it. */
final class GraceStage {
    private record Entry(AbstractClientPlayerEntity who,int spell,int code,int at,int span,
                         boolean linked,float direction){}
    private static final Deque<Entry> grants=new ArrayDeque<>();
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.BLESS,(mc,h,b,r)->{
            int id=b.readVarInt();UUID uuid=b.readUuid();
            int spell=b.readVarInt(),code=b.readVarInt();
            boolean linked=b.readBoolean();float dir=b.readFloat();
            if(!Float.isFinite(dir) || code<401 || code>1610 || code%100<1 || code%100>10)return;
            mc.execute(()->{
                if(mc.world==null || mc.player==null ||
                        !(mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p) ||
                        !p.getUuid().equals(uuid) || !p.isAlive() || p.isSpectator() || p.isInvisibleTo(mc.player))return;
                prepare(code/100);
                int now=SceneDirector.time();
                grants.removeIf(e->e.who==p && e.spell==spell);
                grants.addFirst(new Entry(p,spell,code,now,code==1408?46:code/100==15?23:29,linked,dir));
                while(grants.size()>24)grants.removeLast();
            });
        });
    }
    static void clear(){grants.clear();}
    static boolean present(){return !grants.isEmpty();}
    static void tick(){
        int now=SceneDirector.time();
        grants.removeIf(e->e.at+e.span<=now || e.who.isRemoved() || !e.who.isAlive());
    }
    static void draw(SceneFrame ctx){
        var mc=MinecraftClient.getInstance();
        int allowance=FrameBudget.tier==0?2:FrameBudget.full()?7:4;
        for(int pass=0;pass<2;pass++)for(var e:grants){
            if(allowance<=0)return;
            var p=e.who;
            boolean local=p==mc.player;
            if(local!=(pass==0) || p.isSpectator() || p.isInvisibleTo(mc.player) || p.getWorld()!=mc.world)continue;
            Vec3d pos=p.getLerpedPos(ctx.tickDelta());
            if(pos.squaredDistanceTo(ctx.camera().getPos())>24*24)continue;
            int w=e.code/100,slot=e.code%100;
            var book=atlas(w);
            if(book==null)continue;
            double age=SceneDirector.time()-e.at+ctx.tickDelta(),u=age/e.span;
            double arrive=ramp(0,8,age),fade=ramp(0,4,age)*ramp(0,8,e.span-age);
            if(fade<.01)continue;
            double yaw=-toRadians(MathHelper.lerpAngleDegrees(ctx.tickDelta(),p.prevBodyYaw,p.bodyYaw));
            boolean fp=local && !ctx.camera().isThirdPerson();
            double bearing=e.linked && !fp?e.direction:yaw;
            if(fp)bearing=-toRadians(ctx.camera().getYaw());
            var g=new Act(ctx,book,pos,w,slot,bearing,age,arrive,u,1.,
                    (fp?.59:local?.89:.77)*fade,false,local,0);
            if(fp){
                // A received effect sits at the rim of the view, away from the crosshair.
                double side=slot%2==0?-.66:.66;
                double y=p.getEyeY()-p.getY()-.46;
                int part=signature(w,slot);
                g.piece(part,side*(1.-.18*arrive),y-.1+.15*arrive,.94+.43*(1.-arrive),.18+.10*arrive,
                        -.13,.37+.064*age,.22*sin(.18*age));
            }else souvenir(g,e,age,u,arrive);
            if(g.drew())allowance--;
        }
    }
    private static int signature(int w,int s){
        return switch(w){
            case 4->s==8?3:2;
            case 6->s==4 || s==10?4:3;
            case 7->s==9?11:7;
            case 10->3;
            case 13->s==1 || s==5?2:s==4 || s==8?3:s==7 || s==10?4:1;
            case 14->s==8?4:s==4 || s==10?3:s==2 || s==6?1:0;
            case 15->switch(s){
                case 1->2;case 2->3;case 3->4;case 4,10->0;case 6->6;case 8->9;case 9->10;
                default->1;
            };
            case 16->4;
            default->0;
        };
    }
    private static void souvenir(Act g,Entry e,double t,double u,double on){
        double z=e.linked?1.75*(1.-on):0;
        double body=min(1.95,max(.54,e.who.getHeight()*.86));
        int part=signature(g.w,g.slot);
        double swing=sin(u*PI),spin=t*.105;
        switch(g.w){
            case 4->{
                for(int side=-1;side<=1;side+=2)
                    g.piece(part,side*(.82-.37*on),.78+.25*swing,z+.18,.41,1.13,.91*side,.52*side);
            }
            case 6->{
                g.piece(part,0,.77+.39*swing,z+.5,.49+.15*on,-.29,spin*.34,.17);
                g.piece(3,.44*cos(spin),.45+1.65*u,.45*sin(spin),.36,.29,-spin,.73);
            }
            case 7->g.place(part,0,.11+.39*u,z,.67,.58+.45*on,.67,.08,spin,.05);
            case 10,16->{
                for(int k=0;k<2;k++){
                    double a=spin+k*PI;
                    g.piece(part,.62*cos(a),.27+1.34*u,z+.62*sin(a),.45,.27,-a,.37);
                }
            }
            case 13->{
                if(part==1)g.place(1,0,.5+.24*swing,z,.54,.73,.54,.07,spin,.04);
                if(part==2)g.piece(2,.5-.22*on,body-.49,z+.26,.36,.33,-.66,.48+spin);
                if(part==3)g.piece(3,0,body-.42,z+.55,.47+.16*on,-.12,.22*sin(spin),.08);
                if(part==4)g.piece(4,0,body+.62-.34*on,z,.36,-.08,spin,.02);
                double a=spin+g.slot*.87;
                g.piece(2,.49*cos(a),.24+1.45*u,.49*sin(a),.227,-.43,-a,.18);
            }
            case 14->{
                double climb=g.slot==8?1.-on:u;
                g.piece(part,0,.13+climb*1.18,z,.42+.09*swing,.05,spin,.10);
                if(part!=1)g.piece(1,.39*cos(spin),.18+1.61*u,.39*sin(spin),.32,.04,-spin,.18);
            }
            case 15->{
                double bite=ramp(.31,.73,u),lift=ramp(0,.46,u);
                g.piece(part,.39*(1-lift),body-.44+.45*lift,z+.61-.39*bite,
                        .326-.24*bite,-.47*lift,1.51,-.21+.35*bite);
                if(e.spell==1507)g.piece(7,0,.92,-.32,.39,.04,-.11,spin);
                g.opacity*=ramp(.34,.59,u);
                g.piece(1,0,body+.16*u,.32,.33,.15,-spin,.04);
            }
        }
    }
    private GraceStage(){}
}
