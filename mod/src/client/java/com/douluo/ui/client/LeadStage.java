package com.douluo.ui.client;

import com.douluo.ui.*;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.networking.v1.PacketByteBufs;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.util.math.Vec3d;
import java.util.*;
import static java.lang.Math.*;

/** The light follows an inventory item. Rendering and key presses never mutate that item. */
final class LeadStage {
    private static final class Track {
        final AbstractClientPlayerEntity player;
        final int token,tone;
        final String label;
        int seen,age,state,span;
        Vec3d from,to;
        Track(AbstractClientPlayerEntity p,int key,int year,int species,Vec3d point){
            player=p;token=key;
            tone=LooseRings.tone(year,species);
            label=LooseRings.label(year,species);
            from=to=point;
        }
        Vec3d point(double t){return from.lerp(to,max(0,min(1,(t-seen)/max(1,span))));}
    }
    private static final Map<UUID,Track> live=new HashMap<>();
    private static int nextInput;
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(RingLead.CHANNEL,(mc,h,b,r)->{
            int id=b.readVarInt();UUID uuid=b.readUuid();
            int token=b.readInt();
            if(!b.readBoolean()){
                mc.execute(()->{
                    var a=live.get(uuid);
                    if(a!=null && a.token==token)live.remove(uuid);
                });
                return;
            }
            int year=b.readVarInt(),sp=b.readVarInt(),state=b.readUnsignedByte(),age=b.readUnsignedByte();
            if(b.readableBytes()!=24 || year<0 || sp<0 || state>RingLead.CAP)return;
            var point=SceneDirector.vec(b);
            if(!Double.isFinite(point.lengthSquared()))return;
            mc.execute(()->{
                if(mc.world==null || !(mc.world.getEntityById(id) instanceof AbstractClientPlayerEntity p)
                        || !p.getUuid().equals(uuid) || p.squaredDistanceTo(point)>144)return;
                int t=SceneDirector.time();
                Track a=live.get(uuid);
                if(a==null || a.player!=p || a.token!=token){
                    a=new Track(p,token,year,sp,point);live.put(uuid,a);
                    if(p==mc.player)nextInput=0;
                }
                a.from=a.point(t);a.to=point;
                a.span=max(1,min(age<=12?1:4,t-a.seen));a.seen=t;a.state=state;a.age=age;
            });
        });
    }
    static void clear(){live.clear();nextInput=0;}
    static void tick(){
        if(live.isEmpty())return;
        var mc=MinecraftClient.getInstance();
        live.values().removeIf(a->a.player.getWorld()!=mc.world || a.player.isRemoved() ||
                !a.player.isAlive() || a.player.isSpectator() || SceneDirector.time()-a.seen>30);
    }
    static boolean following(MinecraftClient mc){
        return mc.player!=null && live.containsKey(mc.player.getUuid());
    }
    static boolean input(MinecraftClient mc){
        if(mc.player==null || !ClientPlayNetworking.canSend(RingLead.CHANNEL))return false;
        var link=live.get(mc.player.getUuid());
        if(link==null)return false;
        if(SceneDirector.time()<nextInput)return true;
        nextInput=SceneDirector.time()+6;
        var b=PacketByteBufs.create();b.writeInt(link.token);
        b.writeByte(mc.options.sneakKey.isPressed() || mc.player.isSneaking()?0:1);
        ClientPlayNetworking.send(RingLead.CHANNEL,b);
        return true;
    }
    static String shortcut(KeyBinding key){
        String name=key.getBoundKeyTranslationKey().equals("key.keyboard.comma")?"逗号":key.getBoundKeyLocalizedText().getString();
        return "["+name+"]";
    }
    static boolean hint(DrawContext g,MinecraftClient mc,int sw,int sh,KeyBinding key){
        var a=live.get(mc.player.getUuid());
        if(a==null)return false;
        String k=key.isUnbound()?"右键环":shortcut(key);
        String help=a.state==RingLead.READY?k+" 入定":RingLead.reason(a.state);
        help+="   潜行+"+k+" 收存";
        if(BossStage.engaged() || mc.player.hurtTime>0)help="";
        card(g,mc,sw,sh,a.label,help,LooseRings.edge(a.tone),true);
        return true;
    }
    static void card(DrawContext g,MinecraftClient mc,int sw,int sh,String label,String help,int color,boolean active){
        var font=mc.textRenderer;
        String title=(active?"跟随  ":"")+label;
        int width=17+max(font.getWidth(title),font.getWidth(help));
        int height=help.isEmpty()?16:28;
        double factor=min(.94,min(sw*.35/width,sh/273.));
        var m=g.getMatrices();m.push();
        m.translate(7,sh*.35-height*factor*.5,0);
        m.scale((float)factor,(float)factor,1);
        g.fill(0,0,width,height,0xbf07111f);
        g.fill(0,1,2,height-1,0xff000000|color);
        g.fill(2,0,width,1,0x59000000|color);
        g.fill(2,height-1,width,height,0x36000000|color);
        g.drawText(font,title,8,4,0xff000000|color,true);
        if(!help.isEmpty())g.drawText(font,help,8,16,0xffe5eef6,false);
        m.pop();
    }
    static void draw(SceneFrame ctx,LightBatch fx){
        if(live.isEmpty() || BossStage.showingIntro())return;
        var mc=MinecraftClient.getInstance();
        double t=SceneDirector.time()+ctx.tickDelta();
        var eye=ctx.camera().getPos();
        try(AureoleBatch batch=fx==null?new AureoleBatch(ctx):null){
            for(var a:live.values()){
                var p=a.player;
                if(p.isRemoved() || p.isInvisible() || !p.isAlive() || p.getWorld()!=ctx.world() || p.isSpectator())continue;
                Vec3d v=a.point(t);
                double distance=eye.distanceTo(v);
                if(distance<.56 || distance>28 || v.squaredDistanceTo(p.getPos())>81)continue;
                boolean quiet=a.state==RingLead.DANGER || BossStage.engaged() || p.hurtTime>0;
                double gain=RingTiming.ease((28-distance)/9)*RingTiming.ease((distance-.56)/1.12)*(quiet?.42:.93);
                double born=RingTiming.ease((a.age+t-a.seen)/12.);
                double r=(.78-.26*born+.012*sin(t*.109))*(quiet?.72:1);
                double angle=RingStage.orbit(t,0);
                int detail=FrameBudget.critical() || distance>16?0:FrameBudget.tier>=2 && distance<9?2:1;
                if(batch!=null){
                    batch.ring(v,a.tone,r,r*.11,angle,t,.14,gain,.55,detail);continue;
                }
                if(detail==0 || quiet || fx.left()<26)continue;
                int rgb=LooseRings.edge(a.tone);
                Vec3d end=p.getLerpedPos(ctx.tickDelta()).add(0,.79,0);
                Vec3d path=end.subtract(v);
                if(path.lengthSquared()>.3){
                    Vec3d start=v.add(path.normalize().multiply(r*.81));
                    Vec3d last=start;
                    for(int j=1;j<=12 && fx.left()>=3;j++){
                        double f=j/12.;
                        var n=start.lerp(end,f).add(0,.128*sin(f*PI),0);
                        double pulse=pow(max(0,cos(f*6.283-t*.216)),8.);
                        fx.ray(last,n,.012,rgb,gain*(.25+pulse*.4));
                        if(pulse>.47)fx.dot(n,.036,0xFFEABD,gain*pulse*.79);
                        last=n;
                    }
                }
                for(int j=0;j<(detail==2?9:4) && fx.left()>=3;j++){
                    double f=(t*.029+j*.618)%1.,b=angle+j*2.4+f*.72;
                    double radius=r*(.9+.15*sin(PI*f));
                    var n=v.add(radius*cos(b),.22*f+.03,radius*sin(b));
                    fx.dot(n,.024+.014*sin(PI*f),j%3==0?0xFFDE9A:rgb,gain*.93*sin(PI*f));
                }
            }
        }
    }
    private LeadStage(){}
}
