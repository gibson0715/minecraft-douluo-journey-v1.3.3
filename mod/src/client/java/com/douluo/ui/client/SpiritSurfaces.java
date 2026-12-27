package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import com.douluo.ui.SpiritStyle;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.Vec3d;

import java.util.*;

import static com.douluo.ui.CombatEvents.*;
import static com.douluo.ui.BossBattle.*;
import static java.lang.Math.*;

/** Short-lived value records in one render list. Never spawns a projectile, marker or display. */
final class SpiritSurfaces {
    static final int SEA=1,FIRE=2,FROST=3,SLASH=4,EARTH=5,STORM=6,VENOM=7,SEAL=8,PETALS=9,FANG=10,WEB=11,HAZE=12;
    private static final int[] STYLE={0,EARTH,STORM,FIRE,FANG,SLASH,SEAL,PETALS,VENOM,SLASH,PETALS,WEB,HAZE,SEAL,PETALS,EARTH,FANG};
    private static final String[] STATUS={"","slow","ice","toxin","burn","thunder","heal","ward","stun","parry","guard","evade","mark","hit","shatter","tether","execute","mist"};
    private static final double TAU=PI*2;
    private static final List<Cue> CUES=new ArrayList<>();
    private static final Map<Integer,Integer> notices=new HashMap<>();
    private static int now(){return SceneDirector.time();}
    static void init(){VeilBatch.init();ReliefBatch.init();GroundImprint.init();}
    static void clear(){CUES.clear();notices.clear();GroundImprint.clear();VeilBatch.reset();}
    static final class Cue {
        final Vec3d start,end;
        final int at,active,duration,kind,rgb,mark,weapon,slot;
        final double radius;
        final String key,score;
        final float yaw;
        final boolean hero;
        final UUID boss;
        final int serial,action,wave;
        final String castName;
        final boolean coup,changed;
        int ownerId=-1;
        UUID attached;
        Vec3d anchor;
        // Height above the intended contact plane. Never query or mutate the world.
        double clearance=4; // Free-floating statuses and the sample orb have no ground contact.
        Cue over(double groundY){clearance=end.y-groundY;return this;}
        boolean emitted,modeled;
        Cue(int type,Vec3d p,Vec3d q,int start,int lead,int tail,double r,int tint,int glyph,String name,float heading,boolean owner,BossStage.State parent){
            kind=type;this.start=p;end=q;at=start;active=lead;duration=lead+tail;radius=r;rgb=tint;mark=glyph;
            boolean numbered=name.startsWith("skill/") || name.startsWith("basic/");
            weapon=numbered?Integer.parseInt(name,6,8,10):0;slot=numbered?Integer.parseInt(name,9,11,10):0;
            key=name;score=EffectScore.find(name);yaw=heading;hero=owner;boss=parent==null?null:parent.uuid;serial=parent==null?0:parent.serial;
            action=parent==null?0:parent.action;
            castName=parent==null?"":parent.key;
            coup=parent!=null && parent.finishing() && parent.executed;
            changed=parent!=null && parent.second;
            wave=parent==null?0:Math.max(0,mark-(parent.id.number()*11+action+8));
        }
        double u(float d){return (now()+d-at-active)/max(1,duration-active);}
        Vec3d point(float d){
            if(attached!=null){
                var world=MinecraftClient.getInstance().world;
                var e=world==null?null:world.getEntityById(ownerId);
                if(e!=null && e.getUuid().equals(attached))return e.getLerpedPos(d).add(anchor);
            }
            if(start==end || now()-at>=active)return end;
            return start.lerp(end,smooth(0,active,now()+d-at));
        }
        void spawn(){
            if(emitted || now()<at+active || now()>at+active+2)return;
            emitted=true;
            GroundImprint.touch(this);
            // Optional editor layer. Keep the character, warning and lighting independent.
            if(SceneOptions.current.photon && attached==null)
                PhotonLayer.emit(key,end,yaw,(float)min(1.04,radius*.67),hero || boss!=null);
        }
    }
    private static void add(Cue c){
        if(!Double.isFinite(c.end.lengthSquared()+c.start.lengthSquared()+c.yaw) || c.duration<=0 || c.duration>210)return;
        if(c.weapon>0)CelestialStage.prepare(c.weapon);
        if(c.boss!=null)EncounterScore.warm(c);
        else if(c.kind==SEA)CelestialStage.prepare(18);
        if(c.hero)CUES.add(0,c);else CUES.add(c);
        if(CUES.size()>46)CUES.remove(CUES.size()-1);
        c.spawn();
    }
    static void tick(){
        int t=now();
        VeilBatch.idle();GroundImprint.tick();
        for(var it=CUES.iterator();it.hasNext();){
            Cue c=it.next();
            if(t>=c.at+c.duration){it.remove();continue;}
            c.spawn();
        }
        if(t%80==0)notices.values().removeIf(v->v<t);
    }
    static void cast(int w,CombatBook.Skill skill,Vec3d p,Vec3d end,float yaw,boolean local){
        int slot=skill.slot(),tag=w*10+slot;
        var g=skill.geometry();
        int rgb=CelestialStage.color(w,slot);
        int type=slot==7?SEAL:STYLE[w];
        double radius=slot==10?1.9:slot>=7?1.61:slot<=2?1.01:1.32;
        Vec3d start=p.add(0,1.11,0),q=end.add(0,.97,0);
        if(g.shape().equals("扇"))q=start.lerp(q,.66);
        if(g.line())q=end.add(0,g.shape().equals("突")?1.11:.95,0);
        if(g.ground())q=end.add(0,.38,0);
        if(!g.travel() && !g.shape().equals("扇") && !g.shape().equals("友"))q=start;
        if(g.shape().equals("扇") && start.squaredDistanceTo(q)<.25)q=start.add(-sin(toRadians(yaw))*1.2,0,cos(toRadians(yaw))*1.2);
        if((w==2 && slot==5) || w==6 && slot==5)radius*=1.24;
        if(w==14 && slot==6)type=SEA;
        if(w==8 && slot==8 || w==10 && slot==5)type=FROST;
        if(slot==7)q=q.add(0,.73,0);
        if((w==5 && slot==4) || (w==11 && slot==3) || (w==1 && slot==4))q=q.add(0,-.53,0);
        String key=String.format(Locale.ROOT,"skill/%02d_%02d",w,slot);
        int passes=skill.damage().hits(),interval=skill.damage().intervalTicks();
        int count=interval>=3?min(5,max(1,passes)):1;
        for(int k=count-1;k>=0;k--){
            int wind=k==0?skill.startupTicks():min(4,interval/2);
            int when=now()+skill.startupTicks()+k*interval-wind;
            int tail=count>1 && k<count-1?max(5,interval+1):slot>=7?21:14;
            add(new Cue(type,k==0?start:q,q,when,wind,tail,radius*(k==0?1:.81),rgb,tag+191*k,key,
                    yaw+(k==0?0:(k%2==0?1:-1)*min(17,k*6)),local,null)
                    .over(g.ground() || g.line() || g.shape().equals("友")?end.y:p.y));
        }
    }
    static void basic(int w,int step,boolean heavy,int wind,Vec3d from,Vec3d to,float yaw,boolean owner){
        Vec3d p=from.add(0,1.16,0);
        double d=to.distanceTo(from);
        Vec3d q=d>.1?p.lerp(to.add(0,1.14,0),min(1,(SpiritStyle.of(w).arc()==0?d:2.22)/d)):p.add(-sin(toRadians(yaw))*2,0,cos(toRadians(yaw))*2);
        String path=String.format(Locale.ROOT,"basic/%02d_%02d",w,step);
        add(new Cue(w==1 && step!=4?SLASH:STYLE[w],p,q,now(),wind,heavy?13:8,heavy?1.21:.76,
                SpiritStyle.of(w).accent(),w*10+step,path,yaw,owner,null));
    }
    private static final int[] BONE_TYPES={SEAL,SEAL,FANG,EARTH,HAZE,PETALS};
    private static final int[] BONE_COLORS={0xAC98FF,0x58E1F0,0xF3C4F7,0xFFA152,0x9B9CFF,0x78F4CC};
    static void bone(int part,int rank,Vec3d feet,float yaw,boolean owner){
        Vec3d p=feet.add(0,part==0?1.68:part>=4?.29:1.10,0);
        double d=part==2?2.8:part==3?1.14:0;
        Vec3d end=p.add(-sin(toRadians(yaw))*d,part==3?-.7:0,cos(toRadians(yaw))*d);
        int wind=com.douluo.ui.SoulBoneData.boneWind(part);
        double scale=(part==4?.71:part==1?.86:1.07)+rank*.081;
        add(new Cue(BONE_TYPES[part],p,end,now(),wind,part==1?19:part==4?10:15,
                scale,BONE_COLORS[part],911+part,"bone/"+part,yaw,owner,null).over(feet.y));
    }
    static void quench(int id,UUID actor,Vec3d pos){
        var mc=MinecraftClient.getInstance();
        if(mc.world==null || !(mc.world.getEntityById(id) instanceof net.minecraft.entity.LivingEntity e) ||
                !actor.equals(e.getUuid()) || mc.player==null || e.isInvisibleTo(mc.player))return;
        CUES.removeIf(c->c.attached!=null && actor.equals(c.attached) && c.mark==BURN);
        int key=id*32+DOUSE;
        if(notices.getOrDefault(key,0)>now())return;
        notices.put(key,now()+11);
        CelestialStage.prepare(24);
        GroundImprint.touch(new Cue(FIRE,pos,pos,now(),0,18,1.28,0x9DDCFF,DOUSE,
                "status/quench",0,true,null));
    }
    static void status(int id,UUID actor,int kind,Vec3d pos,int life){
        if(kind<=0 || kind>=STATUS.length)return;
        int tag=id*32+kind;
        if(notices.getOrDefault(tag,0)>now())return;
        if(notices.size()>450)notices.clear();
        notices.put(tag,now()+(kind==HIT?8:kind==PARRY?2:18));
        int type=switch(kind){
            case ICE,SLOW->FROST;
            case BURN->FIRE;
            case HEAL->PETALS;
            case THUNDER->STORM;
            case POISON->VENOM;
            case GUARD,SHATTER,WARD,STUN,MARK->SEAL;
            case TETHER->WEB;
            case MIST->HAZE;
            default->SLASH;
        };
        int color=switch(kind){
            case ICE,SLOW->0x94E8FF;case POISON->0x97F372;case HEAL,WARD->0x50F3BE;
            case BURN->0xFF8334;case THUNDER,PARRY->0x63D6FF;
            case MIST,TETHER->0xCE95FF;default->0xFFCA6F;
        };
        Vec3d center=pos.add(0,kind==SLOW?.12:kind==STUN?1.94:1,0);
        float heading=0;
        if((kind==PARRY || kind==GUARD) && MinecraftClient.getInstance().world!=null){
            var e=MinecraftClient.getInstance().world.getEntityById(id);
            if(e!=null && e.getUuid().equals(actor)){
                heading=e.getYaw();
                center=e.getPos().add(0,1.19,0).add(e.getRotationVec(1).multiply(.91));
            }
        }
        boolean important=kind==PARRY || kind==EXECUTE || kind==SHATTER;
        int span=kind==HIT?6:kind==GUARD?8:kind==PARRY?10:kind==EVADE?7:min(23,max(12,life));
        Cue cue=new Cue(type,center,center,now(),0,span,kind==HIT?.39:important?1.07:.68,color,kind,
                "status/"+STATUS[kind],heading,important,null);
        if(kind<=STUN || kind==TETHER || kind==MIST || kind==GUARD || kind==MARK){
            cue.ownerId=id;cue.attached=actor;cue.anchor=center.subtract(pos);
        }
        add(cue);
    }
    static void encounter(BossStage.State s){
        CUES.removeIf(c->s.uuid.equals(c.boss) && c.serial!=s.serial && now()<c.at+c.active);
        boolean intro=s.action==INTRO,death=s.finishing(),shift=s.action==SHIFT;
        boolean domain=s.action==DOMAIN,normal=s.action==BASIC_HIT;
        if((!intro && !death && !shift && !domain && !normal && s.action<0) || s.skip)return;
        var id=s.key;
        int type=switch(id){
            case "deep_sea_whale"->s.second && !shift && s.action==5?FROST:SEA;
            case "bo_sai_xi"->SEA;
            case "tang_chen","xie_yue"->SLASH;
            case "gu_rong"->FANG;
            case "tang_hao","titan_ape"->EARTH;
            case "ice_scorpion"->FROST;
            case "hu_lie_na"->s.action==1?FIRE:PETALS;
            case "bi_dong"->s.action==1?VENOM:WEB;
            case "tang_san"->s.action==2?EARTH:s.action==3?STORM:PETALS;
            case "yan"->FIRE;
            case "azure_bull_python"->s.action==3?VENOM:STORM;
            case "garden_guardian"->s.action==0?VENOM:FROST;
            case "trial_01","trial_02","trial_03","trial_04","trial_07","trial_09"->SLASH;
            case "trial_05","trial_06","trial_08","trial_10","trial_15","trial_17"->HAZE;
            case "trial_11","trial_12","trial_13","trial_14","trial_16","trial_19","trial_20"->SEA;
            case "trial_18"->STORM;
            default->SEAL;
        };
        int lead=intro?(int)(s.duration*.60):shift?s.duration/2:death?CUT_TICK:s.wind;
        if(s.age>lead+2)return;
        Vec3d start=s.from.add(0,s.height()*.53,0),q=start;
        double ground=s.from.y;
        if(s.action>=0 && s.move()!=null){
            var g=s.move().geom();
            if(g.ground() || g.reach()>0){q=s.target.add(0,.72,0);ground=s.target.y;}
            else if(g.line() || g.shape().equals("扇"))q=s.from.add(s.axis.multiply(min(4.6,g.extent()*.61))).add(0,.86,0);
        }
        if(intro || shift)q=start.add(s.axis.multiply(1.04));
        if(normal)q=s.from.add(s.axis.multiply(min(s.spec.reach()*.73,2.55))).add(0,1.04,0);
        if(domain)q=s.from.add(0,.71,0);
        if(death)q=s.cut;
        if(death || shift)start=q;
        int rgb=type==SEA?0x299CFF:s.id.tint();
        double r=normal?.91:domain?1.81:intro?min(1.94,s.height()*.52):shift?2.28:death?1.73:1.55;
        float yaw=(float)toDegrees(atan2(-s.axis.x,s.axis.z));
        String suffix=domain?"_domain":normal?"_basic":shift?"_shift":intro?"_intro":death?"_final":
                String.format(Locale.ROOT,"_%02d",s.action+1);
        String fx="boss/"+id+suffix;
        int mark=s.id.number()*11+s.action+8;
        int waves=domain?3:s.action>=0 && s.interval()>=6?min(5,s.hits()):1;
        for(int i=0;i<max(1,waves);i++){
            int windup=i>0?min(7,s.interval()/2):lead;
            int begin=s.start+lead+i*s.interval()-windup;
            if(begin+windup<now()-2)continue;
            int tail=normal?9:death?11:waves>1&&!domain?min(15,s.interval()+3):20;
            add(new Cue(type,i>0?q:start,q,begin,windup,tail,i>0?r*.81:r,rgb,mark+i,fx,yaw,s.member,s).over(ground));
        }
    }
    static void ring(Vec3d at,int rgb,boolean self){
        add(new Cue(SEAL,at,at,now(),0,23,1.12,rgb,0,"status/form",0,self,null));
    }
    /** A local, non-damaging example of the two- and three-dimensional water layers. */
    static void water(Vec3d point,double size){
        add(new Cue(SEA,point,point,now(),54,53,size,0x33A8FF,51,"status/water",0,true,null));
    }
    private static double sat(double v){return max(0,min(1,v));}
    private static double smooth(double a,double b,double x){
        double u=sat((x-a)/max(1.e-6,b-a));
        return u*u*(3-2*u);
    }
    static List<Cue> events(){return CUES;}
    static void render(SceneFrame ctx){
        if(CUES.isEmpty() && !MeditationStage.active())return;
        try(var batch=new VeilBatch(ctx)){
            MeditationStage.veils(ctx,batch);
            for(var c:CUES){
                if(batch.left()<=0)break;
                if(c.at>now() || !c.hero && c.start.squaredDistanceTo(batch.eye)>34*34)continue;
                layers(batch,c,ctx.tickDelta());
            }
        }
        if(!CUES.isEmpty())ReliefScenes.render(ctx,CUES);
    }
    private static void layers(VeilBatch b,Cue c,float dt){
        if(c.modeled || c.weapon>0)return;
        double v=c.u(dt),age=now()+dt-c.at;
        double u=sat(v);
        Vec3d p=c.point(dt);
        double rise=c.active>0?smooth(0,c.active,age):1;
        double amp=(c.hero || c.boss!=null?1:.72)*(v<0?max(0,rise*.67):1-smooth(.26,1,u));
        int col=c.rgb;
        double cameraRange=p.distanceTo(b.eye);
        if(!c.key.equals("status/water"))
            amp*=.38+.62*smooth(.72,max(1.76,c.radius*1.48),cameraRange);
        double yaw=toRadians(c.yaw);
        double rot=toRadians(c.mark*73%179-89);
        double r=c.radius*(.48+.52*rise);
        double advance=1-pow(1-u,3);
        if(c.kind!=SEA && c.kind!=FIRE)SculptedLight.sheets(b,c,p,age,v,u,r,amp,yaw);
        switch(c.kind){
            case SEA -> {
                if(c.key.equals("status/water")){
                    double drop=smooth(.72,1,age/c.active);
                    double ball=r*(.34+.64*rise)*(1-smooth(-.057,.13,v));
                    double y=r*(.33+.09*sin(age*.24)-1.18*drop);
                    if(ball>.02)b.face(p.add(0,y,0),ball,ball,.1,col,.44*amp,0,u);
                    if(v>=0){
                        var origin=p.add(0,-r*.85,0);
                        double ring=r*(.20+2.22*smooth(.01,.42,u));
                        b.plane(origin,ring,ring,rot+u,PI*.5,0x49BDFF,.84*amp,8,u);
                        double jet=r*1.98*smooth(.25,.35,u)*(1-smooth(.78,.93,u));
                        if(jet>.005)b.face(origin.add(0,jet,0),.66*r,jet,0,0x98EEFF,.26*amp,0,u);
                    }
                    return;
                }
                double inflate=(.26+.74*rise)*(1+.041*sin(age*.84));
                double sphere=r*inflate*(1-smooth(.009,.38,u));
                double sheen=sat(age*.156)*(1-smooth(.1,.64,u))*(.38+.62*smooth(.72,1.96,cameraRange));
                b.face(p,sphere,sphere,.14*sin(age*.29),col,sheen,0,u);
                if(v<.16){
                    b.plane(p,r*.98,r*.98,age*.086,.53,0xAEF3FF,.74*sheen,1,age*.027);
                    b.plane(p,r*1.06,r*1.06,-age*.068,1.28,0x69A8FF,.69*sheen,8,age*.032);
                }
                SculptedLight.sheets(b,c,p,age,v,u,r,amp*.66,yaw);
                if(v>=0){
                    double shock=r*(.68+advance*1.93);
                    b.face(p,shock,shock,rot+.57*u,0x94E5FF,.73*amp,1,u);
                    b.plane(p,shock*.95,shock*.79,.67+.92*u,1.13,col,amp,1,u);
                    b.plane(p,shock*.81,shock*.73,-.55-u,.69,0x82C5FF,amp*.57,3,u);
                    b.plane(p.add(0,max(-r*.51,.065-c.clearance),0),shock*1.13,shock*1.13,0,PI*.5,0xB5F8FF,amp,8,u);
                    if(FrameBudget.full())for(int i=0;i<7;i++){
                        double a=i*2.399+rot;
                        var bead=p.add(cos(a)*shock*.68,r*(.1+(i%3)*.27+u-2.3*u*u),sin(a)*shock*.68);
                        b.face(bead,.054*r,.108*r,a-.37,0x7AE9FF,amp*.9,0,u);
                    }
                }
            }
            case FIRE -> {
                b.face(p.add(0,r*.32,0),1.23*r,1.62*r,.01,col,amp,2,u);
                b.face(p,.87*r,1.12*r,.06,col,amp*.78,5,u);
                SculptedLight.sheets(b,c,p,age,v,u,r,amp,yaw);
                for(int i=0;i<=(FrameBudget.full()?3:1);i++){
                    double ox=cos(rot+i*2.4)*r*.32;
                    var fire=p.add(ox,r*(.35*u-.04*i),sin(rot+i*2.4)*r*.22);
                    b.face(fire,.69*r,r*(.82+.2*sin(i*3.31+age*.6)),ox*.41,0xFF7427,amp*(i==0?.99:.66),5,u);
                }
                b.plane(p.add(0,-r*.48,0),r*(.9+advance),r*(.9+advance),rot,PI*.5,0xff973b,amp*.77,1,u);
            }
            case FROST -> {
                b.face(p,r,r,rot+u,0xC7FCFF,amp*.72,4,u);
                b.plane(p.add(0,-.24,0),1.18*r,1.18*r,yaw+u,PI*.5,col,amp,4,u);
                if(v>0)b.face(p,r*advance,r*advance,-u*1.52,col,amp*.74,1,u);
            }
            case STORM -> {
                double d=r*(1.17+advance*.42);
                for(int i=0;i<3;i++)b.face(p,d,r*.72,rot+i*1.05,col,amp*(1-i*.13),11,u);
                if(v>0)b.plane(p,d,d,yaw,PI/2,0xB5E3FF,amp,6,u);
            }
            case SLASH -> {
                double angle=rot+.84*u;double a=r*(1.12+advance*.71);
                b.face(p,a,r*.61,angle,col,amp*.96,3,u);
                if(c.hero)b.plane(p,a*.97,r*.51,yaw,.71,0xC9F6FF,amp*.81,3,u);
                if(v>.08)b.face(p,a*.81,r*.45,angle+PI+.21,0xE6FFFF,amp*.52,3,u);
            }
            case EARTH -> {
                double width=r*(.68+advance*1.51);
                b.plane(p.add(0,max(-.66,.065-c.clearance),0),width,width,rot,PI*.5,col,amp,6,u);
                b.face(p,width,r*(.47+u*.33),rot*.1,0xA7622C,amp*.53,9,u);
                b.face(p,width,width*.76,rot,col,amp,8,u);
            }
            case SEAL -> {
                b.face(p,r,r,rot+u,col,amp,6,u);
                b.plane(p,r*1.3,r*1.3,-rot,1.32,col,amp*.63,6,u);
            }
            case FANG -> {
                b.face(p,r,r*.8,rot*.52,col,amp,12,u);
                b.face(p,r*.91,r*.68,-rot,col,amp*.71,3,u);
            }
            case WEB -> {
                b.face(p,r,r,-rot,col,amp,10,u);
                b.plane(p,r*1.33,r*1.33,yaw+u*.62,1.45,col,amp*.92,10,u);
            }
            case PETALS -> {
                b.face(p,r*.91,r*.91,rot+age*.043,col,amp,7,u);
                b.plane(p,r*1.17,r*1.17,-rot,1.08,col,amp*.76,7,u);
            }
            case HAZE,VENOM -> {
                b.face(p,r,r*1.38,rot+u,col,amp*.92,9,u);
                b.face(p,r*.86,r*.77,-rot,0xC385FF,amp*.85,c.kind==VENOM?8:3,u);
            }
        }
    }
    static int allowance(int total){
        return CUES.isEmpty()?0:min(total/18,42);
    }
    static void sparks(LightBatch b,float dt){
        for(Cue c:CUES){
            // Keep self-centred strike ranges readable without a persistent HUD ring.
            if(!c.hero || c.weapon<1 || !c.key.startsWith("skill/") || c.active<1)continue;
            double elapsed=now()-c.at+dt;
            if(elapsed<0 || elapsed>=c.active+4)continue;
            var geometry=CombatBook.skill(c.weapon,c.slot).geometry();
            if(!geometry.shape().equals("身") || geometry.radius()<=0)continue;
            double gain=smooth(0,min(c.active,2),elapsed)*(1-smooth(c.active,c.active+4,elapsed));
            Vec3d base=c.start.add(0,-1.035,0);
            for(int n=0;n<12;n++){
                double angle=n*PI/6+.033*min(c.active,elapsed);
                b.arc(base,geometry.radius(),.031,c.rgb,.70*gain,4,angle,.384);
            }
            break;
        }
        int left=FrameBudget.full()?17:8;
        for(Cue c:CUES){
            if(c.modeled || c.weapon>0 || c.boss!=null || c.kind!=SEA && c.kind!=FROST && c.kind!=FIRE)continue;
            if(c.at>now() || b.camera.squaredDistanceTo(c.end)>20*20)continue;
            double u=c.u(dt);
            if(u<.02 || u>.41 || c.key.equals("status/water"))continue;
            double t=(u-.02)/.39;
            for(int i=0;i<4;i++){
                if(--left<0 || b.left()<=3)return;
                double a=c.mark*.73+2.4*i,r=c.radius*(.32+.58*t)*(.71+.1*i);
                Vec3d v=new Vec3d(cos(a)*r,c.radius*t*(2.3+.2*i-3.2*t),sin(a)*r);
                var p=c.end.add(v);
                b.ray(p,p.subtract(v.multiply(.115)),.016*c.radius,c.rgb,(1-t)*.62);
            }
        }
    }
    private static double sq(double v){return v*v;}
    private SpiritSurfaces(){}
}
