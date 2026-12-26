package com.douluo.ui.client;

import net.minecraft.client.MinecraftClient;
import com.douluo.ui.RingTiming;
import static com.douluo.ui.RingTiming.GATHER;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.util.math.Vec3d;
import java.util.*;
import static java.lang.Math.*;

/** Layered deployment. The glyphs are only cosmetics; combat reads no client timers. */
final class RingStage {
    private static final int[] EDGE={0,0xB7E8FF,0xFFE13D,0xD550FF,0x9675E9,0xFF2523,0xFFDB66,0xFFF1B7,0xFFAC89,0xDAFF54,0xFF9206,0xB671FF,0xFF6517};
    static final String[] LOOKS={"off","white","yellow","purple","black","red","divine","platinum","rose","nature","orange","abyss","scarlet"};
    private static int preview,startAt;
    static void preview(int style){
        preview=style>0 && style<LOOKS.length?style:0;
        startAt=SceneDirector.time();
    }
    private static final Map<AbstractClientPlayerEntity,Tracks> ACTIVE=new WeakHashMap<>();
    private static final double TURN=2*PI;
    // X points east and Z south. A negative angle is counterclockwise when viewed from above.
    static double orbit(double ticks,int index){
        return -(ticks%360.)*(TURN/360.)-index*(TURN/48.);
    }
    private static final class Tracks {
        int word,whaleSlots,start,until,slot,at=-100,activity=-100;
        int[] years;
        boolean bestowed;
        double end,interrupted=-1;
        final double[] onset=new double[10],travel=new double[10];
        void open(int bits,int[] ages,boolean god,int t){
            int count=(32-Integer.numberOfLeadingZeros(bits)+2)/3;
            end=t+RingTiming.plan(ages,count,god,onset,travel);
            word=bits;start=t;years=ages;bestowed=god;interrupted=-1;
        }
    }
    static void init(){AureoleBatch.init();}
    static void reset(){ACTIVE.clear();preview=0;}
    static void bind(AbstractClientPlayerEntity p,int bits,int[] years,boolean bestowed,int whaleSlots){
        if(bits==0){ACTIVE.remove(p);return;}
        int t=SceneDirector.time();
        Tracks r=ACTIVE.computeIfAbsent(p,k->new Tracks());
        if(r.until<t || r.word!=bits || r.bestowed!=bestowed || !Arrays.equals(years,r.years))
            r.open(bits,years,bestowed,t);
        r.whaleSlots=whaleSlots;r.until=t+47;
    }
    static void action(AbstractClientPlayerEntity p){
        Tracks r=ACTIVE.get(p);
        if(r!=null)r.activity=SceneDirector.time();
        if(p==MinecraftClient.getInstance().player)preview=0;
    }
    static void call(AbstractClientPlayerEntity p,int slot){
        Tracks r=ACTIVE.get(p);
        if(r!=null){r.slot=slot;r.at=r.activity=SceneDirector.time();}
    }
    private static double ease(double x){x=max(0,min(1,x));return x*x*(3-2*x);}
    static void draw(SceneFrame ctx,LightBatch fx){
        if(SceneDirector.time()-startAt>120 || BossStage.engaged() || BossStage.showingIntro())preview=0;
        if(ACTIVE.isEmpty() && preview==0 || BossStage.showingIntro())return;
        var mc=MinecraftClient.getInstance();
        double t=SceneDirector.time()+ctx.tickDelta();
        int others=FrameBudget.critical()?0:min(3,FrameBudget.extras());
        try(AureoleBatch m=fx==null?new AureoleBatch(ctx):null){
            if(m!=null && preview>0 && mc.player!=null){
                double age=max(0,t-startAt);
                var at=mc.player.getLerpedPos(ctx.tickDelta());
                double lift=ease(age/16);
                m.ring(at.add(0,.026+.205*lift+.029*sin(t*.09)*lift,0),preview,1.42*(.88+.12*lift),.132,orbit(t,0),t,
                       .64*sin(PI*lift),ease(age/4)*ease((120-age)/9),1,2);
            }
            for(var entry:ACTIVE.entrySet()){
                var p=entry.getKey();var r=entry.getValue();
                if(p==null || p.isRemoved() || !p.isAlive() || p.isSpectator() || p.getWorld()!=ctx.world() ||
                        p.isInvisible() || r.until<t || p.hasVehicle())continue;
                boolean local=p==mc.player;
                if(local && preview>0)continue;
                double sq=p.squaredDistanceTo(ctx.camera().getPos());
                if(!local && (sq>26*26 || others--<=0))continue;
                if(fx!=null && (fx.left()<22 || FrameBudget.critical() || t-r.at>22 && t>r.end+20))continue;
                var c=p.getLerpedPos(ctx.tickDelta());
                boolean close=local || sq<10*10;
                boolean eye=local && !ctx.camera().isThirdPerson();
                int rings=(32-Integer.numberOfLeadingZeros(r.word)+2)/3;
                int quality=!close || FrameBudget.tier<=0?0:FrameBudget.tier>=2 && !eye?2:1;
                boolean fighting=BossStage.engaged() || p.hurtTime>0 || t-r.activity<48 ||
                        local && (CombatInput.guarding || CombatInput.dodging);
                if(fighting && r.interrupted<0)r.interrupted=t;
                double interruptedFor=r.interrupted<0?-1:max(0,t-r.interrupted);
                double closed=interruptedFor<0?0:ease(interruptedFor/5.);
                double muted=1-ease((t-r.activity-28)/20);
                double strength=(eye?.39:local?1:.39)*(fighting?.32:1);
                // Keep the ornament, dark rim and air gap proportional as the nest grows.
                double first=max(.48,.99*pow(.92,rings-1));
                double delta=t-r.at;
                double casting=delta>0 && delta<22?pow(sin(PI*delta/22),.72):0;
                double finish=t-r.end;
                if(fx!=null && quality>0 && !eye && !fighting && r.interrupted<0 && muted<.3){
                    double open=(t-r.start)/(GATHER+6.);
                    if(open>=0 && open<1){
                        int color=EDGE[r.word&7];
                        double radius=.14+.39*ease(open);
                        for(int z=0;z<28 && fx.left()>=2;z++){
                            double a=TURN*z/28.-open*.54;
                            var point=c.add(radius*cos(a),.048,radius*sin(a));
                            fx.ray(point,point.add(0,.15+.12*sin(z*4.1),0),.038,color,
                                    sin(open*PI)*strength*.66);
                        }
                    }
                }
                for(int i=0;i<rings;i++){
                    int tone=(r.word>>>(i*3))&7;
                    if(tone==0)continue;
                    if(tone==7 && (r.whaleSlots&(1<<i))!=0)tone=12;
                    boolean active=r.slot==i+1;
                    double age=t-r.start-r.onset[i];
                    if(age<0 && closed<=0)continue;
                    boolean last=i==rings-1;
                    double travel=r.travel[i];
                    double born=max(closed,ease(age/(travel*.57)));
                    double intro=(1-closed)*sin(PI*ease(age/travel));
                    double answer=(1-closed)*(1-muted)*.16*sin(PI*ease((finish+5)/13));
                    double impulse=active?casting:0;
                    double excite=max(max(intro*(last?.87:.52),answer),impulse);
                    // A worn ring materialises at the soles. Only a fresh absorption arrives from above.
                    double y=RingTiming.plane(i,t,age,travel,finish,interruptedFor,eye,fighting,impulse);
                    double radius=first*pow(1.25,i);
                    double rad=radius*(1-(i==0?.32:.052)*(1-born)+.019*intro);
                    double turn=orbit(t,i);
                    double gain=strength*max(closed,ease(age/5.5))*(1-.61*muted+.61*impulse*muted);
                    if(fighting && impulse>0)gain*=1+.83*impulse;
                    if(MeditationStage.sitting(p))gain*=.27;
                    double outer=last?1:1-ease((age-(r.onset[i+1]-r.onset[i])+2)/6);
                    double edge=max(.042,max(outer,excite));
                    double width=rad*(rings>1?.094:.101)*(1+.11*excite);
                    if(fighting){width*=.77;edge*=.15+.36*impulse;}
                    if(eye){width*=.67;edge*=.25;}
                    var hub=c.add(0,y,0);
                    if(m!=null){
                        m.ring(hub,tone,rad,width,turn,t+41*i,excite,gain*(tone==4?1:.94),edge,quality);
                    }else if(excite>.14 && quality>0 && !eye && (!fighting || impulse>.14)){
                        if(i==9 && r.bestowed)blessing(fx,hub,rad,age/travel,t,gain*intro);
                        int n=fighting?8:active && casting>0?16:last?28:16;
                        for(int j=0;j<n && fx.left()>2;j++){
                            double a=turn+TURN*j/n;
                            double h=excite*(.147+.119*cos(t*.24+j))+
                                    intro*(.14+(last?.86:.51)*born)*(.69+.29*cos(j*2.4+i));
                            double x=c.x+rad*cos(a),z=c.z+rad*sin(a);
                            double k=gain*excite*(tone==4?.62:.84);
                            double tx=x+.068*sin(a),tz=z-.068*cos(a);
                            fx.ray(x,hub.y,z,tx,hub.y+h,tz,.032,EDGE[tone],k);
                            fx.dot(tx,hub.y+h,tz,.049,EDGE[tone],k);
                            if(intro>.02 && fx.left()>=2){
                                double drift=(age*.083+j*.381966)%1;
                                double az=a-.26*drift,rc=rad*(1-.081*drift);
                                double dx=c.x+rc*cos(az),dz=c.z+rc*sin(az);
                                double summit=hub.y+drift*(.44+.086*i);
                                fx.ray(dx,summit,dz,dx+.047*sin(az),summit+.073,dz-.047*cos(az),.024,
                                        EDGE[tone],strength*intro*sin(drift*PI)*.8*(1-.7*muted));
                            }
                        }
                    }
                }
            }
        }
    }
    // Six fine filaments and a few four-point pin lights. No screen flash.
    static void blessing(LightBatch fx,Vec3d c,double radius,double u,double time,double gain){
        if(gain<.035 || u<=0 || u>=1 || FrameBudget.critical() || fx.left()<42)return;
        for(int j=0;j<6 && fx.left()>=6;j++){
            Vec3d prev=null;
            for(int k=0;k<7;k++){
                double q=k/6.,f=.79*u+.21*q,a=TURN*j/6.-time*.017-.86*f;
                double r=radius*(1.08-.31*f);
                Vec3d at=c.add(r*cos(a),.043+(.56+.16*sin(j*3.8))*sin(PI*f),r*sin(a));
                if(prev!=null)fx.ray(prev,at,.018,0xFFBA36,gain*q*.72);
                prev=at;
            }
        }
        for(int i=0;i<12 && fx.left()>=3;i++){
            double a=TURN*i/12.-time*.016,r=radius*(1-.17*u+.06*cos(i*4.2));
            double s=.084*pow(max(0,cos(i*4.2+u*12)),3);
            if(s<.019)continue;
            Vec3d b=c.add(r*cos(a),.08+(.62+.45*cos(2.4*i))*u,r*sin(a));
            fx.ray(b.add(0,-s,0),b.add(0,s,0),.022,0xFFDA69,gain);
            fx.ray(b.add(-s*.66,0,0),b.add(s*.66,0,0),.017,0xFFDA69,gain);
            fx.dot(b,.05,0xFFF0B3,gain);
        }
    }
    private RingStage(){}
}
