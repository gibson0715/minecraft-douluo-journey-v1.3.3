package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import net.minecraft.client.MinecraftClient;
import net.minecraft.util.math.Vec3d;
import java.util.List;
import static java.lang.Math.*;
import static com.douluo.ui.client.SpiritSurfaces.*;
import static com.douluo.ui.client.ReliefBatch.*;
import static com.douluo.ui.client.BossStage.ease;

/** Composition sits on the same clock and aim snapshot as the server attack. */
final class ReliefScenes {
    private final ReliefBatch b;
    private final Cue c;
    private final int mark,w,slot,tone,light,n,edges,q;
    private final boolean basic,before,elevated;
    private final double t,age,spin,life,rise,burst,opening,dissolve,alpha,s;
    private final Vec3d anchor;
    private double ground;

    static void render(SceneFrame ctx,List<Cue> cues){
        try(var b=new ReliefBatch(ctx)){
            int visible=0;
            for(Cue c:cues){
                if(!b.room() || visible>=4+b.quality*2)break;
                if(c.modeled || SceneDirector.time()<c.at || !c.hero && c.point(b.dt).squaredDistanceTo(b.eye)>34*34)continue;
                ReliefScenes scene=new ReliefScenes(b,c);
                if(scene.draw(cues))visible++;
            }
        }
    }
    private ReliefScenes(ReliefBatch b,Cue c){
        this.b=b;this.c=c;
        basic=c.key.startsWith("basic/");
        w=c.weapon;
        slot=c.slot;
        mark=c.mark;
        elevated=slot>=7 || c.key.endsWith("_final") || c.key.endsWith("_shift");
        t=SceneDirector.time()+b.dt;age=t-c.at;
        life=c.u(b.dt);before=life<0;
        double tick=c.active<=0?1:min(1,max(0,age/c.active));
        rise=ease(0,1,tick);
        burst=before?0:ease(0,.39,life);
        opening=before?ease(0,.69,rise):1;
        dissolve=1-ease(.49,1,life);
        s=mark*.78131;
        spin=age*.178+s;
        alpha=(before?.25+.75*opening:1)*dissolve;
        anchor=c.point(b.dt);
        q=b.quality;
        n=13+q*3;edges=q>=2?6:4;
        tone=c.rgb;
        light=w==0?0xCFFAFF:CombatBook.weapon(w).colors()[1];
    }

    private boolean draw(List<Cue> cues){
        boolean demo=c.key.equals("status/water"),status=c.key.startsWith("status/");
        double power=basic?.91:status&&!demo?.84:1.;
        if(c.key.equals("status/slow"))power=1.08;
        if(c.key.equals("status/hit"))power=.72;
        if(c.key.equals("status/evade"))power=.81;
        if(c.key.equals("status/guard"))power=.94;
        double size=c.radius*power*(.58+.42*opening);
        ground=-c.clearance/size;
        double distance=anchor.distanceTo(b.eye);
        double near=1-ease(max(.72,.82*size),max(1.95,size*1.52),distance);
        double gain=.95-near*(status?.31:.39);
        int cap=demo?1000+770*q:status?(c.hero?485:244)+q*83:
                c.hero?min(1660,590+q*384):480+q*137;
        if(FrameBudget.critical() && c.boss!=null){
            // Reserve the next crest's outline when a multi-hit boss attack overlaps.
            for(Cue wave:cues)if(wave!=c && wave.at<=SceneDirector.time() && wave.key.equals(c.key)
                    && c.boss.equals(wave.boss) && wave.serial==c.serial){
                cap=min(cap,195);
                break;
            }
        }
        if(!b.start(anchor,toRadians(c.yaw),size,alpha*gain,mark,cap,near))return false;
        compose(demo,status);
        b.fit();
        compose(demo,status);
        return true;
    }
    private void compose(boolean demo,boolean status){
        if(demo || c.kind==SEA){ocean(demo);return;}
        if(status){condition();return;}
        if(w==0){
            if(c.key.endsWith("_final"))judgment();
            else material();
        }else{
            switch(w){
                case 1->hammer();
                case 2->dragon();
                case 3->phoenix();
                case 4->tiger();
                case 5->sword();
                case 6->angel();
                case 7->emperor();
                case 8->serpent();
                case 9->cat();
                case 10->chrysanthemum();
                case 11->spider();
                case 12->ghost();
                case 13->pagoda();
                case 14->blossom();
                case 15->feast();
                case 16->rabbit();
            }
        }
        if(before && c.start.squaredDistanceTo(anchor)>4.0 && c.start.squaredDistanceTo(anchor)<625)
            trail();
    }

    private void halo(double x,double y,double r,double phase,double tilt,double width,int type){
        b.sweep(type,tone,x,y,0,r,phase,TAU,tilt,0,width,width*.41,0,n+4,4);
    }
    private void jewel(int mat,int color,double x,double y,double z,double r,double h){
        b.shell(mat,color,0,x,y,z,r,h,spin,8+q,5+q);
    }
    private void trail(){
        Vec3d d=c.start.subtract(anchor);
        double a=toRadians(c.yaw),k=min(1,4.8/d.length())/max(.3,c.radius);
        double x=(d.x*cos(a)+d.z*sin(a))*k,y=d.y*k,z=(-d.x*sin(a)+d.z*cos(a))*k;
        b.vane(c.kind,tone,1,0,0,0,.4*sin(spin)+x*.53,.19+y*.48,z*.54,x,y,z,.12,.037,2.4,8,4);
    }
    private void material(){
        if(c.boss!=null){
            if(c.key.startsWith("boss/gu_rong_")){dragonBone();return;}
            if(c.key.startsWith("boss/xie_yue_")){moonBlades();return;}
            if(c.key.startsWith("boss/tang_chen_")){asura();return;}
            if(c.key.startsWith("boss/trial_") && c.kind==SLASH){trialBlade();return;}
            if(c.key.startsWith("boss/bi_dong_") && c.kind==WEB){empress();return;}
        }
        switch(c.kind){
            case FIRE->blaze(4,.81);
            case FROST->crystals(6,.98);
            case STORM->bolt(4,1.53);
            case SLASH->cut(.44,-.57,1.4,0,STEEL);
            case EARTH->quarry(6,1.12);
            case PETALS->flower(7,1,.9,.25);
            case VENOM->coils(2,1.14);
            case WEB->web(6,1.37);
            case HAZE->veil(5,1.14);
            case FANG->claws(4,1.41,-.26);
            default->seal(6,.94);
        }
    }
    private void dragonBone(){
        double base=max(-.54,ground+.02);
        switch(c.key){
            case "boss/gu_rong_01","boss/gu_rong_04"->{
                boolean cross=c.key.endsWith("_04");
                int arms=cross?4:3;
                for(int j=0;j<arms;j++){
                    double a=j*TAU/arms,x=cos(a),z=sin(a);
                    for(int i=0;i<(cross && q>0?3:2);i++){
                        double d=.25+i*.63,h=(1.72-.43*i)*(.37+.63*opening);
                        b.vane(IVORY,0xE4DBDA,3,d*x,base,d*z,x*(d+.33),base+h*.59,z*(d+.33),
                                x*(d-.11),base+h,z*(d-.11),.26,.19,a,7,5);
                        b.bar(ARC,tone,x*d,base,d*z,x*(d+.22),base+h*.77,z*(d+.22),.065,3);
                    }
                }
            }
            case "boss/gu_rong_02"->{
                double sweep=rise*2.14+burst*.91;
                for(int i=0;i<7;i++){
                    double a=sweep+.36*i,x=cos(a),z=sin(a),r=.31+.24*i,y=.34-.062*i;
                    b.vane(IVORY,0xD4DEE1,7,x*r,y,z*r,x*(r+.17),y+.04,z*(r+.17),
                            cos(a+.36)*(r+.24),y-.062,sin(a+.36)*(r+.24),.28-.021*i,.21,.33,8,5);
                    b.bar(IVORY,tone,x*r,y,z*r,x*(r+.31),y+.48,z*(r+.31),.17,3);
                }
                b.sweep(ARC,tone,0,.02,0,1.84,sweep,2.81,.05,.17,.142,.049,.04,n,4);
            }
            case "boss/gu_rong_03"->{
                for(int d:new int[]{-1,1}){
                    b.vane(IVORY,0xD5D7DE,4,d*.28,.19,-.49,d*.68,.91,.08,d*.17,.39,.68,.29,.28,d*.47,8,6);
                    b.vane(IVORY,light,3,d*.39,.59,.14,d*.81,1.13,.31,d*.69,1.48,-.68,.19,.13,d*.16,8,6);
                    b.bar(IVORY,tone,d*.23,.34,.56,d*.19,-.24,.64,.16,3);
                }
                for(int i=0;i<3;i++)b.sweep(ARC,tone,0,.25,.67+i*.42,.39+i*.19+burst*.26,spin,TAU,PI*.5,0,.069,.034,0,n,4);
            }
            case "boss/gu_rong_basic"->claws(3,1.12,-.64);
            default->{
                boolean domain=c.key.endsWith("_domain");
                int pairs=domain?7:4;
                for(int j=0;j<pairs;j++)for(int d:new int[]{-1,1}){
                    double z=(j-(pairs-1)*.5)*.41,x=d*(.76+.43*sin((j+1)*PI/(pairs+1)));
                    b.vane(IVORY,0xB3D5E1,3,x,base,z,x*1.3,1.53,z-.18,d*.14,1.23,z-.21,.21,.14,d*.51,9,5);
                }
                if(domain)halo(0,base+.085,1.64,spin,.02,.081,ARC);
                else wings(3,1.04,.9,IVORY);
            }
        }
    }
    private void moonBlades(){
        boolean eclipse=c.key.endsWith("_04") || c.key.endsWith("_domain");
        if(eclipse)jewel(GLASS,0xAD203D,0,.72,-.18,.82,.82);
        int moons=switch(c.key){
            case "boss/xie_yue_basic","boss/xie_yue_01"->1;
            case "boss/xie_yue_03"->3;
            case "boss/xie_yue_domain"->4;
            default->2;
        };
        boolean cast=c.key.endsWith("_01"),step=c.key.endsWith("_03");
        for(int j=0;j<moons;j++){
            double a=TAU*j/moons+spin*.39,r=cast?1.22:step?.54:eclipse?1.12:.84;
            double x=step?.56*j-.56:moons==1?0:cos(a)*.52,y=eclipse?.72:.21+j*.13,z=step?-.62*j:0;
            double tilt=cast?.34:step?.81:eclipse?PI*.5:1.04,roll=c.key.endsWith("_02")?.73*(1-2*j):.06;
            b.sweep(STEEL,tone,x,y,z,r,a,3.76,tilt,roll,.25,.077,.09,n+4,edges);
            b.sweep(OBSIDIAN,0x6F1043,x,y,z,r-.17,a+.28,3.19,tilt,roll,.11,.057,.09,n,4);
            b.sweep(ARC,0xFFC996,x,y,z,r+.21,a+.44,2.81,tilt,roll,.043,.029,.09,n,4);
        }
        if(c.key.endsWith("_intro"))wings(3,.73,.84,STEEL);
    }
    private void asura(){
        switch(c.key){
            case "boss/tang_chen_01"->{blade(-.67,-.38,0,.57,2.3,2.17);cut(1.18,-.52,1.47,.21,STEEL);}
            case "boss/tang_chen_02","boss/tang_chen_domain"->{
                int spikes=c.key.endsWith("_02")?6:9;
                for(int i=0;i<spikes;i++){
                    double a=i*TAU/spikes+spin*.23;
                    blade(cos(a)*1.27,-.32,sin(a)*1.27,.53*cos(a),1.28+.49*burst,1.14);
                }
                halo(0,-.21,1.48,spin,.04,.095,OBSIDIAN);
            }
            case "boss/tang_chen_03"->{
                for(int j=-1;j<=1;j++)b.sweep(j==0?STEEL:MOLTEN,tone,0,.21,-.22,1.43,
                        .19+j*.31,3.31,.32,j*.87,.17,.084,.27,n,6);
            }
            case "boss/tang_chen_04","boss/tang_chen_shift"->{
                blade(0,-.38,.08,0,2.52,2.68);
                wings(c.key.endsWith("_04")?5:7,1.04,1.22,OBSIDIAN);
                halo(0,.56,.93+burst,spin,.77,.14,MOLTEN);
            }
            case "boss/tang_chen_basic"->cut(.73,-.53,1.38,.18,STEEL);
            default->{blade(0,-.41,0,0,2.24,2.39);halo(0,.39,1.16,spin,1.32,.097,MOLTEN);}
        }
    }
    private void trialBlade(){
        boolean basic=c.key.endsWith("_basic"),intro=c.key.endsWith("_intro"),domain=c.key.endsWith("_domain");
        double reach=basic?.84:intro?.96:1.41;
        int id=Integer.parseInt(c.key,11,13,10);
        if(domain)halo(0,-.24,1.41,spin,.08,.087,OBSIDIAN);
        if(intro)blade(0,-.37,-.12,0,1.68,1.81);
        switch(id){
            case 1->cut(.04,-.19,reach,.17,STEEL);
            case 2->{
                double z=reach*(.34+rise+.56*burst);
                b.vane(STEEL,tone,0,0,.19,-1.48,0,.24,-.31,0,.17,z,.18,.127,1.1,11,6);
                b.sweep(ARC,light,0,.19,z*.43,.49,spin,TAU,1.57,0,.081,.036,0,n,4);
            }
            case 3->{
                b.vane(OBSIDIAN,tone,0,0,.03,-1.27,0,1.17,-.11,0,-.21,reach,.37,.18,.19,12,6);
                cut(1.48,.04,reach,.14,STEEL);
            }
            case 4->{
                for(int d:new int[]{-1,1})
                    b.vane(STEEL,d>0?tone:light,0,-d*reach,-.41,.03*d,d*.19,.16,.31*d,d*reach,.92,0,.19,.071,d*.57,9,6);
            }
            case 7->{cut(.19,.54,reach,.04,STEEL);cut(.31,-.38,reach*.76,.21,OBSIDIAN);}
            case 9->{
                b.bar(OBSIDIAN,tone,0,-.37,0,0,reach*1.74,0,.12,4);
                for(int d:new int[]{-1,1})b.sweep(STEEL,tone,0,reach*.85,0,.71,d<0?2.19:-.95,1.91,
                        PI*.5,0,.32,.15,0,n,6);
            }
        }
    }
    private void empress(){
        switch(c.key){
            case "boss/bi_dong_01"->web(8,1.46);
            case "boss/bi_dong_03"->{cut(.91,-.73,1.52,.29,OBSIDIAN);cut(-.48,.39,1.73,.17,GLASS);}
            case "boss/bi_dong_04","boss/bi_dong_intro"->{
                boolean form=c.key.endsWith("_04");
                jewel(OBSIDIAN,tone,0,.41,0,.67,.79);
                for(int d:new int[]{-1,1})for(int j=0;j<4;j++){
                    double z=(j-1.5)*.41,x=d*(1.21+.31*sin(j));
                    b.vane(IVORY,light,3,d*.26,.28,z*.61,x*1.77,1.94,z,x,-.31,z*1.48,.18,.13,d*.49,9,5);
                }
                if(form)web(6,1.63);
            }
            case "boss/bi_dong_05"->{web(5,1.51);blade(0,1.94,0,PI,2.23,2.21);}
            case "boss/bi_dong_basic"->claws(4,1.01,.31);
            default->{web(9,1.67);halo(0,-.22,1.78,spin,.03,.12,OBSIDIAN);}
        }
    }
    /** Orb contracts into a shallow lens, ripples race out, crown and fluted jet rise at different speeds. */
    private void ocean(boolean demo){
        double sink=demo?ease(.72,1.,age/c.active):.1*rise;
        double top=demo?.33+.09*sin(age*.24)-1.18*sink:.09;
        double k=(.27+.44*opening)*(1-ease(-.057,.13,life));
        if(k>.02){
            b.shell(WATER,0x50BDFF,0,0,top,0,k,k*(1+.093*sin(spin)-.36*sink),spin,
                    14+q*4,8+q*2);
            for(int i=0;i<2+(q>=2?1:0);i++){
                double dir=(i&1)==0?1:-1,phase=spin*dir+i*2.68;
                double radius=(.89+.21*i)*(.44+.56*rise);
                b.sweep(WATER,i==0?0xB2F5FF:0x2992F9,0,top+.15,0,radius,phase,
                        dir*4.95,.96+.48*i+.22*sin(spin*.35),-.71+i*.89,
                        .112+.016*i,.058+.015*i,.23*dir,n+3,edges);
            }
            // Droplet cores stay physically separated from the arcing water films.
            for(int j=0;j<(q==0?2:3+q);j++){
                double a=j*2.39996-spin,h=sin(a+spin*.34);
                jewel(WATER,0xA0EAFF,cos(a)*(.94+.17*h),top+.76*h,sin(a)*.85,.068+.04*h,.11+.025*h);
            }
        }
        if(before && sink<.62)return;
        double floor=demo?-.85:max(-.49,ground+.12);
        double swell=ease(.01,.54,life),ripples=.18+2.11*ease(-.03,.43,life);
        boolean signature=c.boss!=null && tide(floor,swell);
        double jet=ease(demo?.255:.03,demo?.35:.16,life)*(1-ease(.78,.94,life));
        double volume=(.18+.82*ease(demo?.37:.13,.62,life))*(1-ease(.68,.93,life));
        if(w==14){
            for(int j=0;j<6;j++){
                double a=TAU*j/6+.11*spin,x=cos(a),z=sin(a),r=.67+.81*swell;
                b.vane(j%2==0?SILK:WATER,j%2==0?light:0x96E5FF,2,x*.16,floor+.04,z*.16,
                        x*.67,floor+1.19,z*.67,x*r,floor+.69-.53*swell,z*r,.34,.094,1.34,9,5);
            }
        }
        if(jet>.01 && !signature){
            double h=(demo?3.96:2.39)*jet,r=.43*volume;
            b.shell(WATER,0x89EDFF,2,0,floor,0,r,h,spin*1.92,13+q*3,10+q*3);
            b.sweep(WATER,0x4FB9FF,0,floor,0,.70*r,spin*.67,TAU*1.74,0,0,.082*volume,.057,h*.98,n*2,4);
            b.shell(WATER,0x62D6FF,1,0,floor,0,.49+.37*volume,jet*(1.44-.69*swell),spin,21+q*3,4);
        }
        b.sweep(WATER,0x75E8FF,0,floor,0,ripples,-spin*.41,TAU,.015,.023,.106*dissolve,.052,0,n+8,4);
        b.sweep(WATER,0xC5F7FF,0,floor+.04,0,.82*ripples,spin*.43,TAU,.015,.022,.028,.029,0,n+6,4);
        double spray=ease(.01,.39,life);
        int sprays=q==0?4:7+q*2;
        for(int i=0;i<sprays;i++){
            double a=i*2.39996,d=.31+spray*(1.24+sin(i*9.3)*.37);
            double y=floor+(1.24+.26*sin(i))*(4*spray*(1-spray));
            b.vane(WATER,0xA1EDFF,2,d*cos(a)*.85,y-.17,d*sin(a)*.85,d*cos(a),y+.17,d*sin(a),
                    d*cos(a)*1.19,max(floor+.11,y-.09),d*sin(a)*1.19,.065,.038,a,5,4);
        }
    }
    /** Use the same advancing water front with a different mass displaced by each hit. */
    private boolean tide(double y,double swell){
        int foam=0xABEFFF,deep=0x2076D8;
        double crest=.65+1.14*ease(-.08,.27,life);
        switch(c.key){
            case "boss/bo_sai_xi_01","boss/bo_sai_xi_intro"->{
                double h=y+crest;
                b.bar(STEEL,0xFFD78B,0,y,0,0,h+.27,0,.094,4);
                b.vane(STEEL,0xFFE9AA,0,0,h,0,0,h+.43,0,0,h+.94,0,.22,.14,.23,6,6);
                for(int d:new int[]{-1,1}){
                    b.vane(STEEL,0xFFBC5B,0,0,h-.25,0,d*.87,h-.14,0,d*.53,h+.71,0,.12,.11,.58,9,5);
                    b.vane(WATER,foam,2,d*.47,y,0,d*1.37,y+.92,.18,d*.87,h+.32,-.43,.41,.17,d*1.29,9,6);
                }
            }
            case "boss/deep_sea_whale_01","boss/deep_sea_whale_04"->{
                boolean abyss=c.key.endsWith("_04");
                for(int i=0;i<3;i++){
                    double r=abyss?1.56-.37*i:.57+.39*i;
                    b.sweep(WATER,i==1?deep:foam,0,y+.37*i,0,r,spin+i*1.33,TAU*1.31,.08,.07,.28,.13,.62,n+8,edges);
                }
                if(abyss)jewel(OBSIDIAN,0x4C2E7D,0,y+.84,0,.57,.66);
            }
            case "boss/deep_sea_whale_02"->{
                b.vane(WATER,deep,1,0,y,0,-.35,y+.56,.11,.28,y+crest,.43,.42,.33,.59,10,6);
                for(int d:new int[]{-1,1})
                    b.vane(WATER,foam,2,.21,y+crest*.72,.29,d*.76,y+crest+.32,.41,d*1.81,y+crest+.17,-.53,.44,.24,d*.62,12,6);
            }
            case "boss/bo_sai_xi_02","boss/deep_sea_whale_03"->{
                boolean split=c.key.endsWith("_02");
                for(int i=-2;i<=2;i++){
                    if(split && i==0)continue;
                    double x=i*.63,h=crest*(1+.17*cos(i*2.38)),z=swell*1.21;
                    b.vane(WATER,i%2==0?deep:foam,2,x,y,-.51,x,y+1.44*h,z-.81,x,y+h,z+.59,
                            .58,.31,1.53,11,6);
                    b.vane(WATER,foam,3,x,y+h,z+.59,x,y+h+.13,z+.87,x,y+h*.56,z+1.02,.21,.14,.38,8,5);
                }
            }
            case "boss/deep_sea_whale_05","boss/deep_sea_whale_08"->{
                boolean twin=c.key.endsWith("_08");
                for(int i=0;i<(twin?2:1);i++){
                    double x=twin?i*1.56-.78:0,h=y+.46+1.21*(1-rise);
                    b.bar(STEEL,foam,x,h,0,x,h+.89,-.47,.097,4);
                    b.vane(GLACIER,0x976CD9,4,x-.49,h,0,x,h,0,x+.49,h,0,.39,.41,.07,4,8);
                    b.shell(WATER,foam,1,x,y,0,.79,crest*.47,spin,21,4);
                }
            }
            case "boss/bo_sai_xi_03","boss/deep_sea_whale_07"->{
                int count=c.key.endsWith("_03")?3:5;
                for(int j=0;j<count;j++){
                    double a=TAU*j/count+spin*.16;
                    b.shell(WATER,foam,2,.89*cos(a),y,.89*sin(a),.27,crest*(1.2+.26*cos(a)),spin,9,7);
                }
                jewel(GLASS,0xD1BBFF,0,y+.91,0,.54,.64);
            }
            default->{return false;}
        }
        return true;
    }
    private void condition(){
        switch(c.key){
            case "status/parry","status/guard"->{
                boolean parry=c.key.endsWith("parry");
                double k=.54+.64*burst;
                if(parry){
                    double a=PI*.21-life*.32;
                    for(int sign:new int[]{-1,1}){
                        double x=cos(a)*sign,y=sin(a);
                        b.vane(STEEL,sign>0?0xFFCF62:0x6CC7FF,0,-x*.75,-y*.84,.07,0,0,.20,x*k,y*k,-.04,.095,.043,-sign*.46,6,4);
                    }
                    b.sweep(ARC,0xffc76a,0,.02,0,k,spin,TAU,PI*.5,.09,.042,.019,0,n+4,4);
                    for(int i=0;i<8;i++){
                        double p=i*.785+.28,d=k*(1.48+.57*sin(i*4.56));
                        b.bar(ARC,i%2==0?0xfed275:0x90edff,cos(p)*.25,sin(p)*.25,0,d*cos(p),d*sin(p),.26,.039,3);
                    }
                }else{
                    b.shell(GLASS,0x7BD1FF,0,0,0,0,.56,.78,spin,12,7);
                    b.sweep(STEEL,0xc8efff,0,0,0,.78,spin,TAU,PI*.5,0,.046,.019,0,n,4);
                }
            }
            case "status/ice"->crystals(7,1.33);
            case "status/slow"->crystals(5,.50);
            case "status/shatter"->crystals(6,.71+burst*.72);
            case "status/hit"->claws(3,.79,.72);
            case "status/heal"->flower(7,.78,1.12,.19);
            case "status/evade"->cut(.14,.19,1.47,.07,SMOKE);
            case "status/ward"->seal(6,1.04);
            case "status/stun"->halo(0,.12,.86,spin,.2,.097,GLASS);
            case "status/thunder"->bolt(3,1.18);
            case "status/execute"->judgment();
            case "status/form"->seal(9,1.31);
            default->material();
        }
    }
    private void cut(double tilt,double roll,double span,double y,int mat){
        double sweep=.08+(.33+.48*rise+.19*burst)*PI,offset=1.57-sweep*.5;
        double end=before?.57+.43*rise:1+life*.34;
        b.sweep(mat,tone,0,y,-span*.46,span*end,offset,sweep,tilt,roll,.221,.056,.21,n+5,edges);
        b.sweep(STEEL,light,0,y+.043,-span*.46,span*end+.17,offset+.07,sweep*.87,tilt,roll,
                .046,.021,.21,n,4);
    }
    private void claws(int count,double r,double lean){
        for(int j=0;j<count;j++){
            double x=(j-(count-1)*.5)*.29,a=lean+.041*j;
            b.vane(IVORY,j%2==0?tone:light,3,x-a,r*.58,.04,x+.40,r*.23,.84,
                    x+a*.83,-r*.64,.21,.098,.031,.63+lean,7,4);
        }
    }
    private void crystals(int count,double h){
        double grow=(.39+.61*opening)*(1-.32*burst);
        for(int i=0;i<count;i++){
            double a=s+i*TAU/count,d=.44+burst*.42+sin(i*7.1)*.23;
            double y=c.key.endsWith("slow")?-.11:max(-.68,ground-.04);
            double x=cos(a)*d,z=sin(a)*d,top=h*(1.12+.39*sin(2.74*i))*grow;
            b.shell(GLACIER,i%2==0?0x83B7FC:0x42E0FF,3,x,y,z,.27+grow*.12,top,a,6,3);
            b.bar(GLACIER,0xBEF6FF,x,y,z,x*1.51,y+top*.89,z*1.51,.128,3);
        }
        halo(0,max(-.46,ground+.16),1.1+.29*burst,spin*.26,.09,.044,GLACIER);
    }
    private void blaze(int count,double h){
        for(int i=0;i<count;i++){
            double a=s+i*TAU/count+.41*sin(spin),e=i==0?0:.42+.33*burst;
            b.shell(MOLTEN,i%2==0?0xFF4B18:0xFFAA32,4,cos(a)*e,-.48,sin(a)*e,
                    i==0?.77:.38,h*(i==0?2.4:1.22+.31*sin(i*2+spin)),spin*1.48+a,8+q,6);
        }
        b.sweep(MOLTEN,0xFF711C,0,-.43,0,.75+.42*burst,spin*.75,5.57,.41,.17,.11,.048,.59,n,4);
    }
    private void bolt(int count,double length){
        if(FrameBudget.critical())count=min(3,count);
        for(int lane=0;lane<count;lane++){
            double a=lane*TAU/count+spin*.16;
            double x=0,y=.04,z=0;
            for(int i=1;i<=6;i++){
                double k=i/6.,a1=a+.28*sin(i*45.1+lane*1.2+floor(age/2)*1.38);
                double nx=cos(a1)*k*length,nz=sin(a1)*k*length,ny=.48*sin(lane*3.71+i*2+spin)+.54*k;
                b.bar(ARC,i%2==0?0xB1F2FF:tone,x,y,z,nx,ny,nz,.079-.039*k,4);
                if(i==3)b.bar(ARC,light,x,y,z,x+.34,nz+ny*.54,z-.41,.039,3);
                x=nx;y=ny;z=nz;
            }
        }
        jewel(ARC,0x7BDCFF,0,.13,0,.31,.41);
    }
    private void quarry(int count,double r){
        double d=(.62+.54*burst)*r;
        double base=max(-.68,ground-.045);
        for(int j=0;j<count;j++){
            double a=s+j*TAU/count,h=(.66+sin(2.52*j)*.38)*(.6+.4*opening);
            double l=d*(1+.21*cos(a*4));
            b.shell(BASALT,j%2==1?0x9C6251:0x413958,3,l*cos(a),base,l*sin(a),.31,h,0,5,3);
            b.bar(MOLTEN,tone,l*cos(a)*.9,base+.04,l*sin(a)*.9,l*cos(a)*1.26,base+h+.29,l*sin(a)*1.26,.08,3);
        }
        halo(0,max(-.58,ground+.09),d+.17,spin,.018,.084,MOLTEN);
    }
    private void flower(int count,double r,double lift,double offset){
        if(q==0)count=min(9,count);
        for(int i=0;i<count;i++){
            double a=TAU*i/count+offset+.26*spin,dx=cos(a),dz=sin(a);
            double h=(i%2==1?.93:1.24)*lift,radius=r*(.47+.44*rise+.58*burst);
            b.vane(SILK,i%2==0?tone:light,2,.05*dx,-.41,.05*dz,.34*dx,h*(.51+.18*sin(spin)),.34*dz,
                    radius*dx,h*(.72-.72*burst),radius*dz,r*.29,r*.078,PI*.56,8,4);
            if(q>0 || i%3==0)b.bar(GLASS,light,dx*.05,0,dz*.05,dx*.2,.46*h,dz*.2,.032,1);
        }
        jewel(GLASS,0xFFF0A3,0,.13,0,.22,.17);
    }
    private void coils(int strands,double r){
        for(int j=0;j<strands;j++){
            double a=spin+j*TAU/strands;
            b.sweep(JADE,j==0?tone:light,0,-.54,0,r*(.63+.26*j),a,8.81,
                    .23*sin(a)*.38,.16,.137,.108,1.46,n+8,edges);
        }
        jewel(JADE,tone,0,.28,0,.36,.45);
    }
    private void web(int spokes,double r){
        int loops=1+(q>0?1:0)+(elevated?1:0);
        for(int j=0;j<spokes;j++){
            double a=s+TAU*j/spokes,dx=cos(a),dz=sin(a);
            b.vane(OBSIDIAN,tone,5,0,-.37,0,r*dx*.47,.46,r*dz*.47,
                    r*dx,.74,r*dz,.059,.046,.33,5,4);
            for(int k=1;k<=loops;k++){
                double l=k*r/(loops+.31),h=k/(double)loops-.34;
                b.bar(SILK,light,l*dx,h,l*dz,l*cos(a+TAU/spokes),h,l*sin(a+TAU/spokes),.025,4);
            }
        }
    }
    private void veil(int count,double r){
        for(int j=0;j<count;j++){
            double a=s+j*TAU/count+.36*spin;
            b.vane(SMOKE,j%2==0?tone:0x453164,2,r*cos(a),-.69,r*sin(a),.24*cos(a+.71),
                    .42,.22*sin(a+.71),cos(a-1.5)*r*.51,1.27+.45*cos(j*1.23),sin(a-1.5)*r*.51,
                    .41,.104,-1.42,9,4);
        }
    }
    private void seal(int count,double size){
        halo(0,-.48,size,spin,.04,.064,GLASS);
        for(int i=0;i<count;i++){
            double a=TAU*i/count+spin*.4,dx=cos(a)*size,dz=sin(a)*size;
            b.vane(GLASS,i%2==0?light:tone,2,dx*.82,-.33,dz*.82,dx*1.27,.18,dz*1.27,
                    dx*.97,.81,dz*.97,.26,.074,.47,5,4);
        }
        halo(0,.48,size*.87,-spin,-.14,.039,STEEL);
    }
    private void judgment(){
        double h=.36+1.68*opening;
        double y=max(0,ground+.81*h);
        b.vane(STEEL,tone,0,-h,.91*h+y,0,.03,.28+y,.15,h,y-.82*h,0,.16,.073,.18,11,edges);
        b.vane(STEEL,0xffd481,0,-h,y-.68*h,.25,.04,y-.13,.25,h,y+.88*h,0,.079,.052,.28,11,edges);
        b.sweep(ARC,0xffb652,0,y,.1,1.07+.53*burst,spin,TAU,1.39,.73,.043,.046,.0,28,4);
    }
    private void blade(double x,double y,double z,double a,double length,double broad){
        double dx=sin(a)*length,dy=cos(a)*length,ox=cos(a)*broad,oy=-sin(a)*broad;
        b.vane(STEEL,tone,0,x+.12*dx,y+.12*dy,z,x+.63*dx,y+.63*dy,z+.018,x+dx,y+dy,z,
                .108*broad,.046*broad,.11,6,4);
        b.bar(STEEL,0xffd186,x+.15*dx-.237*ox,y+.15*dy-.237*oy,z,x+.15*dx+.237*ox,y+.15*dy+.237*oy,z,.047*broad,4);
        b.bar(OBSIDIAN,0x6E90AB,x-dx*.051,y-dy*.051,z,x+.14*dx,y+.14*dy,z,.043*broad,4);
        b.bar(ARC,light,x+.21*dx,y+.21*dy,z+.053,x+.94*dx,y+.94*dy,z+.02,.021*broad,3);
    }
    private void wings(int pairs,double width,double height,int type){
        for(int dir:new int[]{-1,1}){
            for(int i=0;i<pairs;i++){
                double f=(i+.53)/pairs,dx=dir*(.65+1.56*sin(f*PI*.84))*width;
                double y=height*(1.67-f*2.06)+(burst-.39)*abs(dx)*.46;
                b.vane(type,i%3==0?light:tone,2,dir*.10,.18,-.01,dir*.88*width,.84+y*.34,-.27,
                        dx,y,.29-.63*f,.19+.19*f,.057,dir*(.28+.27*f),7,4);
            }
        }
    }
    private void hammer(){
        if(basic){
            switch(slot){
                case 1->cut(.012,.07,1.32,.11,STEEL);
                case 2->cut(1.31,.61,1.24,-.19,STEEL);
                case 3->quarry(5,1.12);
                case 4->quarry(8,1.65);
            }
            return;
        }
        switch(slot){
            case 2->seal(6,1.15);
            case 3->{
                for(int j=0;j<3;j++)b.sweep(STEEL,j==1?light:tone,0,-.23+j*.38,0,1.38+j*.22,spin+j*2,4.92,
                        .16+j*.09,.25,.19,.057,.23,n,4);
            }
            case 4,8->{
                int count=slot==4?3:6;
                double base=max(-.32,ground+.14);
                for(int i=0;i<count;i++){
                    double a=i*TAU/count+burst,r=1.08+burst*.97;
                    b.sweep(MOLTEN,tone,0,base,0,r,a,TAU*.82/count,.034,.016,.18,.093,.36+burst*.38,n,4);
                    b.vane(BASALT,0x716184,3,.39*cos(a),base,.39*sin(a),r*cos(a),base+.05,r*sin(a),
                            1.29*r*cos(a),base+.93+sin(i*1.41)*.37,1.29*r*sin(a),.24,.18,a,5,5);
                }
                quarry(5,1.43);
            }
            case 5->{
                for(int i=0;i<3;i++)halo(0,-.29-i*.05,.73+i*.48+burst*.63,s,.06,.075,BASALT);
            }
            case 6,9->{
                int count=slot==6?5:9;
                for(int i=0;i<count;i++){
                    double a=i*TAU/count;
                    b.bar(MOLTEN,tone,.17*cos(a),-.4,.17*sin(a),1.64*cos(a),slot==9?1.78:-.22,1.64*sin(a),.14,3);
                }
                cut(.21,.76,1.39,.1,STEEL);
            }
            default->{
                double h=(slot==10?2.29:1.26)*(1-rise)+.19;
                b.bar(OBSIDIAN,0x4C4065,0,h,0,0,h+1.64,-.2,.093,4);
                b.vane(BASALT,0x655886,4,-.92,h,0,0,h-.04,0,.92,h,0,.43,.34,0,3,8);
                for(int dir:new int[]{-1,1}){
                    b.vane(STEEL,tone,4,dir*.62,h,0,dir*.68,h,0,dir*.78,h,0,.46,.39,0,2,8);
                    b.bar(ARC,0xFFC989,dir*.28,h+.27,.31,dir*.51,h-.28,.31,.04,4);
                }
                if(!before)quarry(7,slot==10?1.93:1.1);
            }
        }
    }
    private void dragon(){
        if(basic){
            if(slot==1)claws(3,.81,.4);
            if(slot==2){claws(3,.92,.68);claws(2,1.1,-.57);}
            if(slot==3)snout(1.09);
            if(slot==4)bolt(5,1.63);
            return;
        }
        switch(slot){
            case 1->{claws(3,1.54,-.29);bolt(2,.9);}
            case 2,8,10->{
                int n=slot==2?3:slot==8?6:9;
                for(int i=0;i<n;i++){
                    double a=TAU*i/n+s,x=cos(a)*(n/6.),z=sin(a)*(n/6.);
                    double h=slot==2?1.81:slot==8?3.64:4.82;
                    double dx=x+.26*sin(i*2.61+floor(age*.5));
                    b.bar(ARC,tone,x+.32,h,z,dx,h*.57,z+.31,.073,4);
                    b.bar(ARC,light,dx,h*.57,z+.31,x-.28,h*.46,z-.21,.054,4);
                    b.bar(ARC,tone,x-.28,h*.46,z-.21,x,-.51,z,.068,4);
                    if(i%2==0){
                        double base=max(-.49,ground-.025);
                        b.shell(GLACIER,light,3,x,base,z,slot==8?.34:.23,slot==8?1.27:.73,spin,6,3);
                        if(slot==8)b.sweep(ARC,0xA0F3FF,x,base+.06,z,.37,a+spin,5.7,.03,.09,.073,.039,1.51,13,4);
                    }
                }
                if(slot==10)snout(.98);
                else bolt(3,1.19);
            }
            case 3->{coils(2,.97);bolt(3,1.47);}
            case 4->{seal(8,1.14);claws(2,.98,-.19);}
            case 5->{snout(1.28);bolt(3,1.46);}
            case 6->{
                b.vane(ARC,tone,0,0,0,-2.38,0,.37,-.6,.0,.04,.96,.46,.32,1.23,12,7);
                for(int i=0;i<3;i++)b.sweep(ARC,light,0,0,-1.32+i*.89,.41+i*.16,spin+i*2,5.78,1.57,0,.079,.034,.02,n,4);
            }
            case 7->{wings(6,1.36,1.23,GLACIER);snout(.8);}
            case 9->{snout(1.39);coils(q==0?1:2,1.59);bolt(q==0?3:6,1.88);}
        }
    }
    private void snout(double a){
        double f=.31+.65*opening;
        b.vane(GLACIER,0x2165CE,4,0,.14,-.59*a,0,.32,.12*a,0,.0,.66*a,.42*a,.51*a,.2,5,8);
        b.vane(STEEL,tone,0,0,.36,0,0,.21,.58*a,0,.09,.98*a,.15,.29*a,.08,6,6);
        for(int d:new int[]{-1,1}){
            b.vane(IVORY,0xBEE9FF,3,d*.27,.42,-.12,d*.47,.91,-.44,d*.61,1.08,-.9,.19,.128,d*.14,6,5);
            b.bar(ARC,0xC7FAFF,d*.48,.42,.16*a,d*.24,.24,.58*a,.09,0);
            b.bar(STEEL,light,d*.34,.08,.63*a,d*.16,-.39*f,.93*a,.074,3);
            b.vane(ARC,tone,3,d*.3,.0,.71*a,d*1.53,-.91,.18,d*1.54,.24,-.49,.061,.025,.61,10,4);
        }
    }
    private void phoenix(){
        if(basic){
            if(slot==1)wings(3,.77,.71,MOLTEN);
            if(slot==2 || slot==3)for(int j=0;j<slot-1;j++){
                double a=slot==2?0:(j==0?.45:-.45);
                b.vane(MOLTEN,tone,2,-a,-.21,-1.21,a,.49,-.29,a,.07,1.14,.23,.18,.96,7,6);
            }
            if(slot==4){blaze(3,.71);cut(.42,.11,1.29,-.05,MOLTEN);}
            return;
        }
        switch(slot){
            case 1->{
                b.vane(MOLTEN,tone,1,0,.0,.71,0,.31,-1.3,0,-.06,-3.35,.38,.31,1.03,12,8);
                jewel(MOLTEN,0xFFBA42,0,.0,.45,.41,.36);
                for(int d:new int[]{-1,1}){
                    double flare=.71+.27*burst;
                    b.vane(MOLTEN,light,1,d*.16,.19,.4,d*flare,.23,-.73,d*.54,.46,-2.51,.24,.14,d*1.81,11,6);
                    b.vane(SILK,0xffce56,2,d*.23,.14,.36,d*flare*1.2,.7,-.29,d*.79,.21,-1.58,.21,.082,d*.81,8,4);
                }
            }
            case 2->{blaze(5,1.44);wings(3,.84,.76,MOLTEN);}
            case 3->{jewel(MOLTEN,tone,0,.18,0,.52,.89);wings(6,.86,1.32,SILK);}
            case 4,9->{
                int count=slot==4?2:4;
                for(int i=0;i<count;i++)b.sweep(MOLTEN,tone,0,-.31+.16*i,0,.62+.29*i+burst,
                        spin+i*2.,TAU,.11*i,.1,.095+.04*i,.145,0,n+3,edges);
                if(slot==9)blaze(5,1.22);
            }
            case 5,8->{
                for(int i=0;i<(slot==8?10:5);i++){
                    double a=s+TAU*i/(slot==8?10:5),x=cos(a),z=sin(a),k=slot==8?1.94:1.17;
                    b.vane(MOLTEN,i%2==0?tone:light,1,x*k,-.38+.26*sin(i+spin),z*k,x*1.35*k,1.1,z*k-.3,
                            x*k*.73,2.44+.52*cos(i),z*k-1.26,.19,.14,1.2,7,5);
                }
            }
            case 6->{wings(4,1.19,.7,MOLTEN);cut(1.14,.87,1.51,.4,MOLTEN);}
            default->{
                wings(slot==10?9:7,slot==10?1.57:1.09,1.14,MOLTEN);
                b.vane(MOLTEN,light,2,0,-.7,0,0,.58,.81,0,1.49,.44,.39,.21,.53,9,6);
                for(int j=-1;j<=1;j++)
                    b.vane(SILK,tone,1,.18*j,.21,0,.41*j,-.27,-.92,.91*j,-.65,-2.13,.14,.081,.84*j,8,4);
                if(slot==10)blaze(5,1.13);
            }
        }
    }
    private void tiger(){
        if(basic){
            if(slot==1)claws(3,.95,.66);
            if(slot==2)cut(1.2,.53,1.16,.11,IVORY);
            if(slot==3)cut(.02,.09,1.47,-.05,IVORY);
            if(slot==4){claws(4,1.3,.0);quarry(5,1.2);}
            return;
        }
        switch(slot){
            case 1,9,10->{
                int count=slot==1?3:slot==9?5:7;
                for(int i=0;i<count;i++)
                    b.sweep(GLASS,i%2==0?tone:light,0,0,(i*.42-.91)+burst,.32+i*.16,
                            .26*spin,TAU,1.57,0,.099,.039,0,n,4);
                if(slot!=1)claws(slot==9?3:5,1.45,.07);
                else {
                    b.vane(GLASS,tone,1,0,.04,.85+burst,0,.13,.25,0,0,-1.59,.34,.31,1.06,9,6);
                    for(int d:new int[]{-1,1})
                        b.vane(IVORY,light,3,d*.38,.29,.04,d*.61,.01,.43,d*.21,-.29,.85+burst,.17,.12,d*.4,7,5);
                }
            }
            case 4->crystals(9,1.72);
            case 6->{claws(4,1.21,.73);claws(4,1.43,-.53);}
            case 8->{seal(7,1.48);quarry(6,1.09);}
            default->{
                seal(slot==2?4:slot==3?5:slot==5?7:9,.81+slot*.074);
                for(int d:new int[]{-1,1})
                    b.vane(IVORY,tone,3,d*.4,.42,.61,d*.51,.03,1.1,d*.29,-.5,.86,.14,.11,0,7,6);
                if(slot==7)claws(6,1.73,.39);
            }
        }
    }
    private void sword(){
        double angle=spin*.28;
        if(basic){
            switch(slot){
                case 1->{
                    b.vane(STEEL,tone,0,.05,0,-1.39,0,.17,.29,0,.0,1.47,.11,.074,1.1,7,6);
                    b.sweep(ARC,0xb6fcff,0,0,.19,.39,angle,TAU,PI/2,0,.045,.018,0,n,4);
                }
                case 2->cut(1.09,-.72,1.28,.08,STEEL);
                case 3->{cut(.15,-.22,1.49,.21,STEEL);cut(.17,.26,.94,-.26,GLASS);}
                case 4->{
                    cut(.04,.0,1.83,.15,STEEL);
                    b.bar(ARC,light,-1.88,.21,.92,1.88,.21,.92,.067,0);
                    blade(.04,-.73,.25,PI*.45,1.97,.82);
                }
            }
            return;
        }
        switch(slot){
            case 1->{
                double swing=1.51-.78*rise-.33*burst;
                blade(-.69,-.63,-.24,swing,2.31,1.87);
                b.sweep(GLASS,light,0,.09,-.83,1.47,spin*.23,2.55,.17,.64,.32,.067,.06,n,6);
                cut(.26,.69,1.66,.02,STEEL);
            }
            case 2->{
                for(int d:new int[]{-1,1}){
                    blade(-d*.67,-.49,.41*d,d*(.89-.26*burst),2.09,1.39);
                    cut(d*.74,d*.43,1.31,.33+.11*d,STEEL);
                }
            }
            case 3->{
                blade(0,-.56,0,0,2.28,1.42);
                for(int d:new int[]{-1,1})blade(d*.51,.0,-.29,-d*.59,1.32,.77);
                halo(0,.51,.87,angle,.97,.039,GLASS);
            }
            case 4,6->{
                int count=slot==4?6:11;
                for(int i=0;i<count;i++){
                    double a=TAU*i/count+angle*(slot==4?.46:1.04),r=slot==4?1.19:.67+.92*(1-burst);
                    double y=slot==4?1.27-rise*.66:2.37+sin(i*3.88)*.49-burst;
                    blade(cos(a)*r,y,sin(a)*r,PI+(slot==6?cos(a)*.68:0),slot==4?1.49:1.82,slot==6?1.12:.78);
                }
                halo(0,max(-.36,ground+.09),1.38,spin,.02,.059,GLASS);
            }
            case 5->{
                for(int i=0;i<4;i++){
                    double a=i*PI*.5;
                    b.vane(STEEL,tone,0,0,.22,0,.76*cos(a),.37,.76*sin(a),1.84*cos(a),.01,1.84*sin(a),.21,.09,.53,5,4);
                }
                halo(0,.03,1.24+burst*.85,spin,.0,.062,ARC);
            }
            case 7->{blade(0,-.61,-.33,0,3.18,2.28);wings(4,1.19,.91,STEEL);}
            case 8->{quarry(5,1.43);cut(1.37,.63,1.65,.47,STEEL);crystals(4,1.29);}
            case 9->{
                for(int d:new int[]{-1,1}){
                    b.sweep(d>0?OBSIDIAN:STEEL,d>0?0x63509B:0xA2EEFF,d*.09,.21,0,1.74,spin*.19,PI*1.33,
                            d*.84,d*.58,.23,.082,.19,n+4,6);
                    blade(-d*.96,-.68,d*.23,d*.71,2.49,1.23);
                }
            }
            case 10->{
                blade(0,-.55,0,0,2.89,1.73);
                for(int i=0;i<7;i++){
                    double a=TAU*i/7+angle;
                    blade(.39*sin(a),.57+.39*cos(a),-.16,a,1.73,.98);
                }
                b.sweep(GLASS,light,0,.53,-.23,1.52,spin,TAU,PI*.5,.04,.089,.034,0,n+7,4);
            }
        }
    }
    private void angel(){
        if(basic){cut(.43*slot,.83-slot*.41,.82+slot*.15,.14,GLASS);if(slot>=3)wings(slot-1,.65,.71,SILK);return;}
        switch(slot){
            case 1->{
                cut(.27,-.44,1.63,.03,GLASS);
                blade(-.27,-.38,.4,.67,1.84,1.42);
                for(int i=0;i<3;i++)
                    b.vane(IVORY,0xFFDF8D,2,-.19,.08,.43,-.82,.85-i*.32,.29,-1.42+i*.17,
                            1.26-i*.47,.14,.22-i*.026,.092,.55,8,6);
            }
            case 2->wings(7,1.26,1.08,SILK);
            case 3,8->{
                halo(0,1.22,1.21,spin,.17,.08,GLASS);
                int count=slot==3?5:10;
                for(int i=0;i<count;i++){
                    double a=TAU*i/count+spin*.21,r=slot==3?.78:1.58;
                    b.shell(GLASS,tone,2,cos(a)*r,-.49,sin(a)*r,.16,2.43,spin,6,3);
                }
            }
            case 4->{seal(6,.81);wings(3,.86,1.09,IVORY);}
            case 5->{blade(0,.53,0,PI,1.47,1.97);halo(0,.03,.77+burst,.2,.0,.071,ARC);}
            case 6->{wings(3,1.19,.68,IVORY);bolt(4,1.72);}
            case 7,9,10->{
                if(slot==10)blade(0,-.72,0,0,3.,1.37);
                for(int i=0;i<3;i++){
                    for(int side:new int[]{-1,1}){
                        double dx=side*(1.04+i*.48),dy=1.84-i*1.31;
                        b.vane(IVORY,i%2==0?tone:light,2,side*.21,.46,0,dx*.71,dy+1.04,.08,dx,dy,-.34,.33,.12,side*.9,8,6);
                        if(slot==9)blade(dx,dy+1.04,.24,PI+side*.25,1.21,.65);
                    }
                }
                halo(0,1.79,.69,spin,.14,.061,STEEL);
                if(slot==10)seal(9,1.73);
            }
        }
    }
    private void emperor(){
        if(basic || slot==3){
            int num=basic?slot:3;
            for(int i=0;i<num;i++){
                double a=i*TAU/num+spin*.29;
                b.vane(JADE,i==0?tone:light,1,cos(a)*.41,-.33,-1.51,cos(a)*.89,.73*sin(a),-.19,
                        cos(a)*.11,.24,slot==3?1.81:.96,.13,.08,1.77,9,5);
            }
            if(!basic)blade(.0,.09,.27,PI*.6,1.37,.86);
            return;
        }
        if(slot==4){web(8,1.32);return;}
        if(slot==6){jewel(GLACIER,light,0,.41,0,.81,.92);crystals(6,1.14);return;}
        int branches=switch(slot){case 1->3;case 2->6;case 5->7;case 8->5;case 9->8;case 10->11;default->4;};
        for(int j=0;j<branches;j++){
            double a=TAU*j/branches+spin*.13,bend=(slot==2?.14:slot==5?-.51:1.13);
            double h=slot==1?.99:slot==5?1.44+.71*sin(j*2.1):1.7;
            double outer=slot==2?.89:slot==5?1.41:slot==10?1.94:.97;
            double tip=slot==2?.26:slot==1?.39:slot==10?2.09:1.21;
            b.vane(JADE,j%2==0?tone:light,1,cos(a)*outer,-.61,sin(a)*outer,
                    cos(a+bend)*outer*1.48,.99,sin(a+bend)*outer*1.48,
                    cos(a+.89)*tip,h,sin(a+.89)*tip,.162,.071,2.39,9,5);
            if(slot==1 || slot==5){
                double x=cos(a+bend)*outer,z=sin(a+bend)*outer;
                b.vane(JADE,0x51DDBA,2,x,.21,z,x*1.46,.97,z*1.46,1.47*cos(a+.67),h+.27,1.47*sin(a+.67),
                        .24,.086,1.23,8,4);
                b.bar(ARC,light,x,.21,z,x*1.31,.87,z*1.31,.043,3);
            }
        }
        if(slot==7)flower(6,.82,.72,.19);
        if(slot==8)snout(.74);
        if(slot==9)coils(2,1.24);
        if(slot==10)halo(0,-.35,1.81,spin,.04,.11,JADE);
    }
    private void serpent(){
        if(basic){
            if(slot==1 || slot==3)claws(slot+1,.66+slot*.11,.26);
            else b.vane(JADE,tone,3,0,0,.34,.51,.35,-.27,-.37,.27,-1.52,.23,.18,slot*.34,8,5);
            if(slot==4)seal(4,1.19);
            return;
        }
        switch(slot){
            case 1->{
                for(int d:new int[]{-1,1}){
                    double close=.46-.35*burst;
                    b.vane(IVORY,light,3,d*.34,.79,0,d*.66,.0,.77,d*close,-.49,.59,.24,.18,.83,9,6);
                    b.vane(JADE,tone,2,d*.16,.67,-.14,d*.86,1.07,.33,d*.86,.01,-.41,.34,.19,d*.44,9,6);
                    jewel(JADE,0xA7F445,d*close,-.41,.58,.085,.18);
                }
            }
            case 2->{veil(5,1.03);coils(1,.81);}
            case 3->{coils(2,1.19);halo(0,.29,.78,spin,PI*.5,.071,OBSIDIAN);}
            case 4->{
                for(int i=0;i<3;i++)halo(0,-.19+i*.33,.67+i*.21+burst,spin,.17*i,.116,JADE);
            }
            case 5->{seal(8,1.11);coils(1,1.41);}
            case 6->{web(7,1.32);veil(4,.84);}
            case 7->{coils(3,1.46);claws(2,1.22,.04);}
            case 8->{
                for(int i=0;i<4;i++)halo(0,.21,.86+.16*i,.19,i*.72,.042,GLACIER);
                crystals(5,.91);
            }
            case 9->{bolt(5,1.5);b.shell(JADE,light,2,0,-.43,0,.45,2.68,spin,12,6);}
            case 10->{coils(3,1.81);veil(8,1.53);flower(6,1.26,1.09,.14);}
        }
    }
    private void cat(){
        if(basic){claws(slot<3?3:5,.71+.13*slot,slot%2==1?.41:-.76);if(slot==4)cut(.48,-.47,1.35,-.12,OBSIDIAN);return;}
        switch(slot){
            case 1->{
                double reach=.72+.93*rise+.36*burst;
                for(int i=-1;i<=1;i++){
                    double side=i*(.57-.31*burst);
                    b.vane(OBSIDIAN,tone,0,i*.38,-.17,-1.41,side*1.83,.54,.04,side,-.13,reach,
                            i==0?.23:.17,.12,i*.47,10,6);
                    b.vane(ARC,light,3,i*.39,-.04,-1.03,side*1.84,.67,.14,side,-.12,reach,.053,.037,.1,8,4);
                }
                for(int d:new int[]{-1,1})
                    b.vane(SMOKE,tone,2,d*.19,.21,.17,d*.89,.77,-.61,d*.57,.21,-1.77,.31,.14,d*.83,9,5);
            }
            case 2->{claws(5,1.15,-.73);claws(6,1.06,.74);}
            case 3->{
                double gap=.09+.28*burst;
                for(int d:new int[]{-1,1}){
                    b.vane(OBSIDIAN,tone,2,-.74+gap*d,-.59,.26,.17+d*.69,.32,.17,.74+d*gap,1.39,.29,
                            .34,.18,d*.61,11,6);
                    b.vane(GLASS,light,2,-.71,-.59,.28,.17+d*.59,.45,.29,.76,1.39,.31,.11,.07,.28,9,4);
                }
                cut(-.38,.17,1.53,.26,OBSIDIAN);
                claws(3,1.28,-.84);
            }
            case 4,5->{
                int loops=slot==4?2:3;
                for(int j=0;j<loops;j++)b.sweep(SMOKE,j%2==0?light:tone,j*.21-.39,j*.16-.13,-j*.19,1.21,
                        spin-j*.37,4.25,.17+j*.31,.24,.21,.073,.16,n,4);
            }
            case 6->{web(5,1.25);cut(-.91,.6,1.32,-.22,OBSIDIAN);}
            case 7->{claws(5,1.26,.26);veil(5,1.13);}
            case 8->{
                double base=max(-.54,ground+.09);
                for(int j=0;j<5;j++){
                    double a=j*TAU/5+spin*.38,x=cos(a),z=sin(a),h=.95+.39*sin(2*a+spin);
                    b.vane(SMOKE,tone,2,x*.87,base,z*.87,x*1.79,base+h,z*.78,
                            .78*cos(a+1.09),base+h+.48,.78*sin(a+1.09),.35,.17,1.13,9,6);
                    b.sweep(OBSIDIAN,light,0,base,0,1.07+burst*.51,a,1.06,0,0,.13,.065,h*.69,9,4);
                }
            }
            case 9->{
                for(int j=0;j<9;j++){
                    double a=TAU*j/9+spin*.34;
                    b.vane(OBSIDIAN,tone,3,cos(a)*1.89,sin(a)*1.67,0,.61*cos(a+.43),.31*sin(a+.43),.47,
                            0,.17,.21,.108,.066,a,7,4);
                }
            }
            case 10->{claws(6,1.84,.74);claws(6,1.62,-.41);wings(3,.97,1.13,OBSIDIAN);}
        }
    }
    private void chrysanthemum(){
        if(basic || slot==1){
            int count=basic?slot+1:9;
            for(int i=0;i<count;i++){
                double a=TAU*i/count+spin*.18;
                b.bar(STEEL,i%2==0?tone:light,.11*cos(a),.24,-.4,.91*cos(a),.91*sin(a)+.24,1.71,.054,0);
                if(!basic)
                    b.vane(SILK,tone,2,.07*cos(a),.24,-.41,.71*cos(a),.24+.71*sin(a),-.72,
                            .61*cos(a),.24+.61*sin(a),.92,.17,.073,a,7,4);
            }
            if(!basic)jewel(STEEL,0xFFBA52,0,.24,-.31,.26,.23);
            return;
        }
        switch(slot){
            case 2->{seal(5,.83);flower(7,.91,.83,.23);}
            case 3->{flower(8,1.2,.31,-.17);halo(0,-.39,1.38,spin,.0,.07,GLASS);}
            case 4->flower(15,1.41,1.17,.42);
            case 5->{crystals(6,1.31);flower(8,1.41,.89,.61);}
            case 6->{flower(6,.86,.97,.27);cut(-.47,.68,1.41,.16,SILK);}
            case 7->{flower(11,1.34,1.24,.23);flower(7,.91,.73,.17);}
            case 8->{flower(9,1.74,.04,.11);quarry(7,1.3);}
            case 9->{flower(8,1,.87,.32);halo(0,.19,1.26,spin,1.57,.086,OBSIDIAN);veil(4,.78);}
            case 10->{flower(11,1.73,.91,.41);wings(5,1.17,1.23,STEEL);}
        }
    }
    private void spider(){
        if(basic){if(slot==1 || slot==3)claws(slot+1,1.16,.08);else web(slot+2,1.17);return;}
        if(slot==1 || slot==2){
            double spread=slot==1?.84:.48;
            b.shell(OBSIDIAN,tone,0,0,.23,-.31,.38,.47,spin,10,6);
            for(int d:new int[]{-1,1}){
                b.vane(OBSIDIAN,light,3,d*.19,.27,-.19,d*spread,.71,.57,d*.17,.06,.97+.24*burst,
                        .21,.14,d*.41,8,6);
                jewel(JADE,0xA4ED44,d*.17,.35,-.02,.088,.096);
            }
        }
        if(slot==1 || slot==3 || slot==7 || slot==8 || slot==10)web(slot==1?5:slot==7?8:7,slot==3?1.57:1.11);
        if(slot==4)seal(8,.98);
        if(slot==5){veil(4,1.16);coils(2,1.24);}
        if(slot==9){jewel(OBSIDIAN,tone,0,.33,0,.68,.91);flower(7,1.31,1.23,.51);}
        if(slot==2 || slot==4 || slot==6 || slot==7 || slot==8 || slot==10){
            int cnt=slot==2?2:slot==8?6:4;
            for(int i=0;i<cnt;i++){
                double a=TAU*i/cnt+s,x=cos(a),z=sin(a),d=slot==7?1.62:.96;
                b.bar(OBSIDIAN,tone,.29*x,.21,.29*z,d*x,1.09,d*z,.127,0);
                b.vane(IVORY,light,3,d*x,1.09,d*z,1.65*d*x,.76,1.65*d*z,1.19*d*x,-.42,1.19*d*z,
                        .127,.08,.53,6,5);
            }
        }
        if(slot==6 || slot==10)cut(slot==10?1.21:-.17,.37,1.81,.21,OBSIDIAN);
    }
    private void ghost(){
        if(basic){cut(slot*.26,.13-.34*slot,.83+slot*.14,.08,SMOKE);if(slot>=3)claws(3,1.03,.2);return;}
        switch(slot){
            case 1->{
                for(int i=-2;i<=2;i++){
                    double x=i*.29,l=1-.14*abs(i),hook=.48+.41*burst;
                    b.vane(SMOKE,tone,5,x*.32,-.51,-.39,x*1.08,l,-.17,x,l,.38,.19,.12,x,8,5);
                    b.vane(OBSIDIAN,light,3,x,l,.38,x,l,hook+.36,x*.82,l-.75,hook,.14,.09,x,7,5);
                }
            }
            case 2->veil(3,.74);
            case 3->{veil(5,1.24);bolt(2,1.35);}
            case 4->{veil(6,1.44);b.shell(SMOKE,tone,0,0,.23,0,.98,1.43,spin,10,6);}
            case 5,7->{
                for(int i=-2;i<=2;i++){
                    double d=.29*i,k=slot==7?2.19:1.48;
                    b.vane(OBSIDIAN,tone,1,d*.47,-.49,.07,d*1.61,k,.21,d*1.13,k-.42-.16*abs(i),1.13,.197,.121,d,7,5);
                }
                if(slot==7)veil(4,1.12);
            }
            case 6->{halo(0,.48,1.12,spin,PI*.5,.23,OBSIDIAN);veil(4,.68);}
            case 8->{veil(6,1.32);claws(3,.93,-.68);}
            case 9->{veil(9,1.69);web(5,1.42);}
            case 10->{seal(8,1.41);veil(7,1.5);cut(1.24,.56,1.64,-.21,OBSIDIAN);}
        }
    }
    private static final int[] FACETS={0xFF678E,0xFF9A51,0xFFD575,0x6DF6BB,0x51CDFF,0x7783FF,0xC887FF,0xFCA1E2,0xFFEFAB};
    private void pagoda(){
        if(basic){
            int k=FACETS[(slot+2)%7];
            b.shell(GLASS,k,3,0,-.44,0,.54,1.24,spin,7,4);
            for(int j=0;j<slot;j++)halo(0,.23,.65+j*.11,spin,j*.89+.21,.035,GLASS);
            return;
        }
        int levels=slot>=8?9:7;
        double height=slot==7 || slot==10?.31:.176;
        for(int i=0;i<levels;i++){
            double r=(.75-i*.049)*(.79+.21*rise);
            int tint=i==slot-1 || slot>=7?FACETS[i]:0x82BDD7;
            b.shell(GLASS,tint,5,0,-.43+i*height,0,r,height*.93,spin,7,3);
            if((i==slot-1 || slot==7 || slot==10) && (q>0 || i==0))
                b.sweep(STEEL,0xffda94,0,-.41+i*height,0,r,spin*.05,TAU,.0,0,.033,.023,0,7,4);
        }
        b.bar(STEEL,light,0,-.37,0,0,levels*height-.14,0,.061,0);
        if(slot>=7){
            double top=levels*height-.44;
            b.shell(GLASS,0xFFCF7A,3,0,top,0,.23,.57,spin,7,3);
            if(q>0)for(int j=0;j<4;j++){
                double a=spin*.09+j*TAU/4,x=cos(a),z=sin(a);
                b.vane(STEEL,0xFBC176,3,x*.32,top,z*.32,x*.58,top-.41,z*.58,
                        x*.81,-.37,z*.81,.058,.043,.15,6,4);
            }
        }
        double a=spin*.19;
        switch(slot){
            case 1->{quarry(3,.82);halo(0,-.42,.84,a,.16,.072,STEEL);}
            case 2->wings(4,.89,.65,SILK);
            case 3->seal(5,.87);
            case 4->web(7,1.41);
            case 5->cut(.47,.14,1.36,.34,GLASS);
            case 6->flower(7,1.32,.82,a);
            case 7->wings(4,1.17,1.26,GLASS);
            case 8->{halo(0,.28,1.43,spin,.48,.08,GLASS);halo(0,.28,1.32,spin,-.48,.07,GLASS);}
            case 9->jewel(GLASS,tone,0,.4,0,1.17,1.42);
            case 10->seal(q==0?5:9,1.47);
        }
    }
    private void blossom(){
        if(basic){flower(3+slot,.81+slot*.11,.52+slot*.16,.34);return;}
        int count=slot==9?11:slot==1?6:slot==5?7:9;
        flower(count,slot==9?1.68:slot==7?1.42:1.04,slot==4?1.63:slot==2?.43:1.04,s);
        switch(slot){
            case 1,8->{
                int drops=q==0?4:slot==1?5:9;
                for(int i=0;i<drops;i++){
                    double angle=TAU*i/drops+spin,r=slot==1?.68:1.39;
                    jewel(SILK,i%2==0?light:tone,cos(angle)*r,1.24-.98*burst+.39*cos(i*1.41),sin(angle)*r,.109,.17);
                }
            }
            case 2->coils(1,.84);
            case 3->b.shell(WATER,0x7CDDFF,1,0,-.36,0,1.43,1.73,spin,21,5);
            case 4->veil(4,.92);
            case 5->seal(5,1.2);
            case 7->flower(8,.79,1.34,0);
            case 9->wings(4,1.14,1.67,SILK);
            case 10->{flower(8,1.76,.44,.67);b.shell(GLASS,0xFFDFB1,2,0,-.24,0,.54,2.5,spin,9,4);}
        }
    }
    private void feast(){
        int mat=slot>7?GLACIER:slot==2 || slot==6?JADE:GLAZE;
        int count=basic?slot:slot==4?6:slot==7?2:slot==10?9:1;
        for(int i=0;i<count;i++){
            double a=spin*.36+i*TAU/count,r=count==1?.0:.74;
            double x=cos(a)*r,z=sin(a)*r,y=.37+.24*sin(a);
            int rgb=slot==6?0x69CA89:slot==9?0xACEEFF:i%2==0?0xFF9154:light;
            double scale=basic || count>1?1:1.48;
            b.vane(mat,rgb,6,x-.42*scale,y-.13*scale,z,x-.04,y+.27*scale,z+.04,x+.42*scale,y+.13*scale,z,
                    .187*scale,.179*scale,a,count==1?14:8,8);
            for(int sign:new int[]{-1,1})
                b.bar(GLAZE,0xE08147,x+sign*.42*scale,y+.13*scale*sign,z,x+sign*.51*scale,y+.17*scale*sign,z,.08*scale,3);
        }
        if(basic){halo(0,-.22,.68+.19*slot,s,.21*slot,.033,mat);return;}
        switch(slot){
            case 1->{
                b.shell(GLASS,0x8BD6F6,1,0,-.34,0,.89,.26,spin,23,4);
                halo(0,-.17,.82,s,.018,.061,STEEL);
                for(int j=-1;j<=1;j++)
                    b.vane(SILK,0xFFF5C7,2,j*.27,.67,.01,j*.28+.22*sin(spin+j),.89,.07,
                            j*.29-.14,1.27+.13*cos(spin+j),.13,.053,.029,1.8,8,4);
            }
            case 4,10->halo(0,-.27,slot==4?1.22:1.67,s,.09,.057,GLASS);
            case 2->coils(1,.78);
            case 3->blaze(4,.65);
            case 5->wings(4,.84,.61,IVORY);
            case 6->seal(6,1.12);
            case 7->jewel(GLASS,0xFFB155,0,.33,0,.98,.96);
            case 8->wings(2,.76,.55,STEEL);
            case 9->crystals(6,.88);
        }
    }
    private void rabbit(){
        if(basic){cut(slot*.31,.43-slot*.41,.89+slot*.12,.19,IVORY);if(slot==4)quarry(4,.97);return;}
        switch(slot){
            case 1->cut(1.37,-.77,1.48,.37,IVORY);
            case 2,7->{
                for(int d:new int[]{-1,1})b.vane(SILK,tone,2,d*.17,.0,.0,d*.33,1.23,-.28,d*.61,1.51,-.54,.24,.067,-d*.36,9,6);
                if(slot==7)cut(.94,-.54,1.56,.11,IVORY);else flower(5,.91,.77,.24);
            }
            case 3,8->{
                for(int i=0;i<8;i++){
                    double a=TAU*i/8;
                    b.sweep(IVORY,i%2==0?tone:light,cos(a)*.64,i*.17-.28,sin(a)*.58,.71+slot*.049,a+spin,2.72,
                            a*.47,.59,.09,.042,.21,9,4);
                }
                if(slot==8)quarry(5,1.37);
            }
            case 4->{
                cut(.0,.16,1.54,-.37,SILK);cut(.04,-.13,1.42,.19,IVORY);
                for(int d:new int[]{-1,1}){
                    double a=spin*.76+(d>0?PI:0);
                    b.sweep(SILK,0xFFACC9,0,-.37,0,1.29,a,4.61,.12,.08,.21,.096,.92,n,6);
                    b.vane(IVORY,light,2,0,.04,0,d*.82,.89,.35,d*1.17,.52,.21,.23,.11,.37,7,5);
                }
            }
            case 5->{veil(3,1.19);flower(4,.77,.24,.43);}
            case 6->{seal(9,.88);jewel(GLASS,0xFFC43E,0,.26,0,.86,1.16);}
            case 9,10->{
                b.sweep(GLASS,0xffddac,0,.81,0,1.17,1.13,4.56,PI*.5,.61,.28,.094,0,n+6,edges);
                if(slot==10)web(9,1.72);else flower(6,1.18,.49,.22);
            }
        }
    }
}
