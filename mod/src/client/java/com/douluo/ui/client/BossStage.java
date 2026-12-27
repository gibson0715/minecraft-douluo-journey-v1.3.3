package com.douluo.ui.client;

import com.douluo.ui.*;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.entity.Entity;
import net.minecraft.network.PacketByteBuf;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.RaycastContext;
import java.util.*;

import static com.douluo.ui.BossBattle.*;
import static com.douluo.ui.client.SceneDirector.*;
import static java.lang.Math.*;

/** A camera track belongs to the local participant. Neither player rotation nor hit aim is changed. */
public final class BossStage {
    private static final Map<UUID,State> stages=new LinkedHashMap<>();
    private static State focus;
    public record Shot(Vec3d position,float yaw,float pitch){}
    private static boolean filming;
    static final class State {
        final UUID uuid;
        final String key;
        final int eid,display,serial,action,age,wind,duration,pass,phase,posture,level,spent,wid,hero;
        final boolean member,barrier,executed,second;
        final float hp,full,length;
        final Vec3d from,axis,target,center,cut;
        double lensSide;
        boolean finishing(){return action==DEATH || action==FINISH;}
        final BossPattern.Identity id;
        final CombatBook.Enemy spec;
        final EncounterPhase rite;
        int received,start;
        boolean skip,paused;
        float speed,oldSpeed,laggingHp;
        MotionRhythm.Heading heading;
        double displayLag,displayCatch;
        Vec3d shownAxis(float delta){
            double a=heading.sample((double)time()+delta);
            return new Vec3d(sin(a),0,cos(a));
        }
        float poseTime(float delta){
            double k=displayCatch<=0?1:min(1,max(0,((double)time()-received+delta)/displayCatch));
            return (float)max(0,t(delta)+displayLag*(1-k*k*(3-2*k)));
        }
        // One presentation clock for the body, attachments, and shadow. Hit warnings
        // continue to use t(), pct(), and the encounter's unmodified axis.
        float shownAge(float delta){return action==IDLE?time()+delta:poseTime(delta);}
        float shownSpeed(float delta){return oldSpeed+delta*(speed-oldSpeed);}
        double shownPct(float delta){return min(1,poseTime(delta)/max(1,duration));}
        double shownSize(float delta){
            if(action!=SHIFT)return action==DEATH?1-ease(.76,1,shownPct(delta)):1;
            double u=shownPct(delta),size=ease(.42,.71,u);
            // If a late join only has the new rig, give it the outgoing silhouette, too.
            if(u<.55 && (!second || MartialRig.model(key)==null))size=max(size,1-ease(.28,.55,u));
            return size;
        }
        Vec3d last;
        State(PacketByteBuf b){
            eid=b.readVarInt();uuid=b.readUuid();display=b.readVarInt();key=b.readString(64);
            serial=b.readVarInt();action=b.readByte();age=b.readVarInt();wind=b.readVarInt();duration=b.readVarInt();
            pass=b.readUnsignedByte();phase=b.readByte();posture=b.readUnsignedByte();level=b.readUnsignedByte();
            member=b.readBoolean();barrier=b.readBoolean();executed=b.readBoolean();
            hp=b.readFloat();full=b.readFloat();from=vec(b);axis=vec(b);target=vec(b);length=b.readFloat();
            second=b.readBoolean();center=vec(b);spent=b.readUnsignedByte();wid=b.readVarInt();hero=b.readVarInt();
            cut=finishing() && b.readableBytes()>=24?vec(b):from.add(0,1,0);
            id=BossPattern.identity(key);spec=CombatBook.enemy(key);rite=EncounterPhase.LIST.get(key);
            last=from;laggingHp=hp;
        }
        int kind(){return action==DOMAIN?GuardRules.YELLOW:BossPattern.kind(key,action);}
        CombatBook.Move move(){return action>=0?spec.moves()[action]:null;}
        boolean striking(){return action>=DOMAIN;}
        int hits(){return action==DOMAIN?3:action==BASIC_HIT?1:action<0?0:move().hits();}
        int interval(){return action==DOMAIN?40:action<0?0:move().intervalTicks();}
        String rig(){return second?key+"_2":key;}
        float t(float delta){return max(0,(time()-start)+delta);}
        double pct(float delta){return min(1,t(delta)/max(1,duration));}
        double height(){return switch(key) {
            case "titan_ape" -> 4.35;
            case "deep_sea_whale" -> second?3.28:4.6;
            case "trial_11" -> 3.4;
            case "trial_20" -> 3.82;
            case "azure_bull_python" -> 4.75;
            case "ice_scorpion" -> 2.6;
            case "garden_guardian" -> 3.5;
            case "bi_dong","gu_rong","tang_chen","bo_sai_xi","tang_hao" -> 2.45;
            default -> 2.0;
        };}
        Entity actor(){
            var w=MinecraftClient.getInstance().world;
            var e=w==null?null:w.getEntityById(eid);
            return e!=null && e.getUuid().equals(uuid)?e:null;
        }
        Vec3d pos(float delta){
            var a=actor();
            // Never interpolate the camera or the rig through the lower hall's ceiling.
            if(action==SHIFT && (a==null || abs(a.getLerpedPos(delta).y-center.y)>6))return center;
            return a==null||action==DEATH?last:a.getLerpedPos(delta);
        }
        void accept(MinecraftClient mc){
            if(mc.world==null || id==null || spec==null || action<FINISH || action>=spec.moves().length ||
                    !Double.isFinite(hp+full+length+cut.lengthSquared()+from.lengthSquared()+axis.lengthSquared()+center.lengthSquared()+target.lengthSquared()))return;
            var old=stages.get(uuid);
            received=time();start=time()-age;
            if(old!=null){
                if(old.serial==serial && old.action==action){
                    if(abs(old.start-start)<3)start=old.start;
                    skip=old.skip;paused=old.paused;lensSide=old.lensSide;
                }else if(action==DEATH && executed && old.action==FINISH && old.hero==hero){
                    skip=old.skip;paused=old.paused;lensSide=old.lensSide;
                    if(abs(old.start-start)<3)start=old.start;
                }
                last=old.last;speed=old.speed;oldSpeed=old.oldSpeed;
                if(old.serial==serial && old.action==action && action!=IDLE){
                    // Packet clock corrections affect gameplay immediately. Ease the
                    // skeletal recovery instead of rewinding an arm on a late packet.
                    displayLag=old.poseTime(0)-t(0);
                    if(abs(displayLag)>6)displayLag=0;
                    displayCatch=max(3,abs(displayLag)*2.4);
                }
                if(old.second==second)laggingHp=max(hp,old.laggingHp);
            }
            if(action==DEATH)last=from;
            if(action==SHIFT && abs(center.y-last.y)>6){last=center;oldSpeed=speed=0;}
            double rotate=action==IDLE?4.35:action==SHIFT?0:min(2.7,max(0,wind-age-1));
            if(old!=null && old.action==action && old.serial==serial && old.axis.squaredDistanceTo(axis)<1.e-8)
                heading=old.heading;
            else heading=new MotionRhythm.Heading(old==null?null:old.heading,time(),axis.x,axis.z,rotate);
            stages.put(uuid,this);
            if(SceneOptions.current.models && (old==null || old.second!=second)){
                MartialRig.prefetch(rig());
                // Four encounters have a second skin. Fetch it while the first is active.
                if(rite!=null)MartialRig.prefetch(second?key:key+"_2");
            }
            if(member && mc.player!=null){
                SpiritJournal.encounter(id.number());
                if(focus==null || focus.uuid.equals(uuid) || action==DEATH || mc.player.squaredDistanceTo(last)<mc.player.squaredDistanceTo(focus.last))
                    focus=this;
                if(action==INTRO && !SceneOptions.current.intro && !skip){skip=true;CombatInput.request(6);}
                if((old==null || old.serial!=serial) && focus==this) {
                    SpiritSurfaces.encounter(this);
                    if(finishing()){
                        boolean resumed=action==DEATH && executed && old!=null && old.action==FINISH;
                        if(!resumed && wid>0 && wid<=16 && mc.world.getEntityById(hero) instanceof AbstractClientPlayerEntity p)
                        {
                            SkillAnimPlayer.action(p,wid,8,p==mc.player && SceneOptions.current.arms);
                            PlayerStage.execute(p,wid);
                        }
                        if(!resumed && !skip && (action==DEATH || mc.player.getId()==hero))
                            CameraMotion.kick(max(0,CUT_TICK-age),1.16,wid%2==0?-1:1,true);
                    }else if(action==SHIFT)CameraMotion.kick(duration/2,1,-1,true);
                    else if(action==INTRO && !skip)CameraMotion.kick((int)(duration*.59),.73,id.number()%2==0?1:-1,false);
                }
            }
        }
    }
    static void init(){
        ClientPlayNetworking.registerGlobalReceiver(CombatEvents.BOSS,(mc,h,b,r)->{
            State s=new State(b);mc.execute(()->s.accept(mc));
        });
    }
    static void reset(){stages.clear();focus=null;filming=false;}
    static boolean has(int eid){for(var s:stages.values())if(eid==s.eid && s.action!=DEATH)return true;return false;}
    public static boolean hides(int eid){
        if(!SceneOptions.current.models)return false;
        for(State s:stages.values())if((eid==s.display || eid==s.eid) && s.actor()!=null && inView(s)){
            // Keep the vanilla actor visible while a replacement is still decoding.
            return MartialRig.model(s.rig())!=null ||
                    s.second && s.action==SHIFT && MartialRig.model(s.key)!=null;
        }
        return false;
    }
    private static boolean inView(State s){
        var player=MinecraftClient.getInstance().player;
        return player!=null && player.squaredDistanceTo(s.last)<100*100;
    }
    static boolean engaged(){return focus!=null;}
    static int encounterId(){
        return focus!=null && focus.member && focus.action!=DEATH && focus.actor()!=null && inView(focus)
                ? focus.eid : -1;
    }
    static boolean showingIntro(){
        var p=MinecraftClient.getInstance().player;
        if(focus==null || focus.skip || p==null || !p.isAlive() || p.isSpectator()
                || !SceneOptions.current.intro || !SceneOptions.current.camera)return false;
        if(focus.finishing())return focus.id.number()<=13 && (p.getId()==focus.hero ||
                focus.action==DEATH && !focus.executed) && p.squaredDistanceTo(focus.last)<36*36;
        return focus.action==INTRO || focus.action==SHIFT;
    }
    static void skip(){
        if(focus==null)return;
        if(focus.action==INTRO)CombatInput.request(6);
        if(showingIntro()){focus.skip=true;CameraMotion.reset();}
    }
    static void tick(MinecraftClient mc){
        filming=false;
        if(mc.player==null)return;
        var it=stages.values().iterator();
        while(it.hasNext()){
            var s=it.next();
            var e=s.actor();
            if(s.action==DEATH?s.t(0)>s.duration:(time()-s.received>32 || e==null && time()-s.received>8)){
                if(focus==s)focus=null;
                it.remove();continue;
            }
            if(e!=null && s.action!=DEATH){
                float speed=(float)min(1,s.last.distanceTo(e.getPos())*5);
                s.oldSpeed=s.speed;s.speed+=.29f*(speed-s.speed);
                s.last=e.getPos();
            }
            s.laggingHp+=.14f*(s.hp-s.laggingHp);
            if(s.finishing() && !s.paused && s.t(0)>=CUT_TICK){
                s.paused=true;
                if(mc.world.getEntityById(s.hero) instanceof AbstractClientPlayerEntity p && SceneOptions.current.hitStop)
                    SkillAnimPlayer.hitStop(p,2);
            }
        }
        if(focus==null || !focus.member || !inView(focus)){
            focus=null;
            double d=100*100;
            for(var s:stages.values())if(s.member && mc.player.squaredDistanceTo(s.last)<d){focus=s;d=mc.player.squaredDistanceTo(s.last);}
        }
    }
    static void mesh(SceneFrame ctx){
        if(stages.isEmpty())return;
        if(SceneOptions.current.models)
        try(var m=new FacetBatch(ctx,false)){
            for(State s:stages.values()){
                if(!inView(s))continue;
                float delta=ctx.tickDelta(),age=s.shownAge(delta);
                var rig=MartialRig.model(s.rig());
                double u=s.shownPct(delta);
                var old=s.second && s.action==SHIFT && (u<.55 || rig==null)?MartialRig.model(s.key):null;
                if(rig==null && old==null)continue;
                var p=s.pos(delta);
                var axis=s.shownAxis(delta);
                double k=s.shownSize(delta);
                if(old!=null){
                    double scale=rig==null?1:1-ease(.28,.55,u);
                    if(scale>.01)old.draw(m,m.basis(p,axis,1),SHIFT,age*1.9f,s.duration,scale,0);
                }
                if(rig!=null && k>.01)rig.draw(m,m.basis(p,axis,1),s.action,age,s.duration,k,s.shownSpeed(delta));
                if(s.second && s.rite!=null && s.action!=DEATH && (s.action!=SHIFT || u>.57))BossArt.nodes(m,s,time()+delta);
            }
        }
        try(var m=new FacetBatch(ctx,true)){
            for(State s:stages.values())if(inView(s))BossArt.floor(m,s,ctx.tickDelta());
        }
    }
    static void draw(LightBatch b,float delta){
        if(focus!=null)BossArt.draw(b,focus,delta);
        for(var s:stages.values())if(s!=focus && inView(s) && b.left()>3000 && s.last.squaredDistanceTo(b.camera)<45*45)
            BossArt.draw(b,s,delta);
    }
    static void hud(DrawContext dc,float delta){
        if(focus!=null && (SceneOptions.current.hud || showingIntro()))BossRibbon.draw(dc,focus,delta);
    }
    public static boolean cinematicHud(DrawContext dc,float delta){
        var c=MinecraftClient.getInstance();
        if(!filming || !showingIntro() || c.currentScreen!=null || c.player==null || !c.player.isAlive())return false;
        // Cinematic frames bypass Fabric HudRenderCallback. Keep the frame timer continuous.
        PerfWatchdog.onHud(dc,delta);
        if(!c.options.hudHidden){
            CameraMotion.overlay(dc,delta);
            BossRibbon.draw(dc,focus,delta);
        }
        return true;
    }
    public static boolean filming(){return filming;}
    static double ease(double a,double b,double x){
        double t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t);
    }
    static double fov(float delta){
        return SceneOptions.current.intro && SceneOptions.current.camera ? CinematicLens.fov(delta) : 0;
    }
    // Angle, radius, look height and lens height at the start / end of each of three connected shots.
    private static final double[][] LENS={
        {64,1.80,.21,.14,   39,1.24,.59,.37,   17,1.64,.77,.36,  -7,2.29,.57,.44},
        {-72,1.63,.61,.44, -37,1.55,.81,.57,   -9,1.94,.62,.17,  23,2.55,.54,.29},
        {83,2.18,.37,.33,   57,1.97,.68,1.05,   31,2.30,.49,1.35,  6,2.78,.51,.47},
        {93,2.39,.52,.27,   66,2.61,.56,.43,    46,2.71,.61,.87, 28,3.27,.56,.94},
        {-70,1.09,.81,.94, -32,.87,.86,.87,    -12,1.34,.71,.54, 15,1.77,.52,.29},
        {52,1.31,.34,.26,   25,1.03,.78,.61,    -6,1.47,.74,.48,-28,1.82,.56,.47},
        {-38,1.43,.21,.14, -27,1.12,.69,.22,   -16,1.35,.82,.44,  9,1.72,.52,.28},
        {72,1.74,.65,.95,   48,1.30,.77,.81,    19,1.66,.71,.46,-19,2.13,.60,.33},
        {-42,1.23,.51,.31, -12,1.09,.86,.69,    23,1.45,.74,.39, 38,2.10,.63,.25},
        {-64,1.81,.49,.65, -31,1.22,.64,.39,   -18,1.56,.81,.52,  4,2.07,.63,.32},
        {48,.98,.64,.65,    18,1.13,.83,.79,   -18,1.38,.66,.58,-29,1.78,.59,.36},
        {-32,1.07,.76,.92, -10,.93,.85,.79,     12,1.22,.77,.55, 35,2.07,.61,.31},
        {65,1.68,.39,.51,   31,1.38,.52,.26,    12,1.17,.82,.38, -9,2.09,.56,.23},
        {22,1.61,.51,.36,   11,1.41,.72,.49,     3,1.51,.67,.48, -4,1.75,.58,.34}
    };
    public static Shot shot(float delta,Shot live){
        filming=false;
        var mc=MinecraftClient.getInstance();
        if(!SceneOptions.current.camera || !SceneOptions.current.intro || mc.world==null || mc.player==null ||
                mc.getCameraEntity()!=mc.player || mc.currentScreen!=null || !mc.player.isAlive() ||
                mc.player.isSpectator() || mc.player.isSleeping() || mc.player.isUsingSpyglass()){
            CinematicLens.clear();
            return null;
        }
        double now=CinematicLens.clock(delta);
        if(!showingIntro()){
            var shot=CinematicLens.release(mc.player,live,now);
            filming=shot!=null;
            return shot;
        }
        State s=focus;
        var track=CinematicLens.begin(s,now,live);
        double u=track.u(now),h=s.height();
        // SHIFT teleports the group between floors. Stay relative to the packet's
        // arena centre and keep the orbital axis stable across that teleport.
        Vec3d p=s.action==SHIFT?s.center:s.pos(delta),center,eye;
        if(s.finishing()){
            var frame=CinematicLens.finish(s,track,u);
            center=frame.at();eye=frame.eye();
        }else if(s.action==SHIFT){
            double m=s.key.equals("deep_sea_whale")?1.65:1;
            center=p.add(0,h*(.56+.11*sin(PI*u)),0);
            eye=p.add(BossPattern.turn(track.axis,-48+82*ease(0,1,u)).multiply(h*(1.94*m-(m-.36)*sin(u*PI))))
                    .add(0,max(.48,h*(.48+.36*cos(PI*u))),0);
        }else{
            double[] a=LENS[min(s.id.number(),14)-1];
            double z=u<.31?u/.31:u<.61?1+(u-.31)/.30:2+(u-.61)/.39;
            int i=min(2,(int)z)*4;
            double k=ease(0,1,z-i/4.);
            double angle=a[i]+(a[i+4]-a[i])*k,radius=a[i+1]+(a[i+5]-a[i+1])*k;
            center=p.add(0,h*(a[i+2]+(a[i+6]-a[i+2])*k),0);
            eye=p.add(BossPattern.turn(track.axis,angle).multiply(h*radius)).add(0,h*(a[i+3]+(a[i+7]-a[i+3])*k),0);
        }
        var shot=track.resolve(mc.player,center,eye,live,now);
        filming=shot!=null;
        return shot;
    }
    private BossStage(){}
}
