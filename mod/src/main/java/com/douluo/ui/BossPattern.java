package com.douluo.ui;

import net.minecraft.util.math.Vec3d;

import java.util.Map;

/** Shared by server and client. Hits use the centre of the feet, never an invisible radius bonus. */
public final class BossPattern {
    public record Identity(int number,String title,String motif,String colors,int tint,int intro,String counters) {}
    public static final Map<String,Identity> IDENTITIES=Map.ofEntries(
        Map.entry("titan_ape",new Identity(1,"森林之王","岩拳","BRYR",0xFFA450,122,"移出拳印，跳过震波。巨猿扑空时反击。")),
        Map.entry("azure_bull_python",new Identity(2,"森林帝皇","角雷","BRYR",0x67D8F7,128,"绕到牛首侧面避尾，贴墙诱导冲撞。")),
        Map.entry("ice_scorpion",new Identity(3,"极北三大天王 · 冰帝","六棱冰","BRYN",0x57F3D3,108,"震爆时找两侧冰缝。破韧可击碎晶甲。")),
        Map.entry("deep_sea_whale",new Identity(4,"魔鲸海域之主","潮眼","YBRRBYRB",0xD598FF,134,"脱离漩涡。两道海啸中间有三格水道。")),
        Map.entry("hu_lie_na",new Identity(5,"武魂殿圣女","狐火","RYBR",0xFFA8B1,116,"见妖瞳就转身，狐影扑空后追击真身。")),
        Map.entry("xie_yue",new Identity(6,"月刃 · 黄金一代","双月","BYBR",0xFF8475,112,"飞刃沿原路返回。双月第二刀向侧面展开。")),
        Map.entry("yan",new Identity(7,"火焰领主","熔岩","YRYR",0xFF9B54,106,"跟着风暴缺口走。领主变身时贴近火心。")),
        Map.entry("gu_rong",new Identity(8,"骨斗罗","龙骨","BYRR",0x91D1EE,122,"尾扫时靠近龙首。骨刺沿十字展开，走斜线。")),
        Map.entry("bo_sai_xi",new Identity(9,"海神岛大祭司","三叉潮","BYRR",0x82D7FF,130,"避开双潮的第二条线，领域背面留两条通道。")),
        Map.entry("tang_chen",new Identity(10,"杀戮之王","修罗血刃","BYBR",0xF87966,126,"看肩膀读三连斩，修罗真身先打内圈再打外圈。")),
        Map.entry("tang_san",new Identity(11,"史莱克七怪","蓝银藤","RYRB",0xF8CB62,112,"跳离蓝银牢笼，侧移避锤，紫极神光可弹。")),
        Map.entry("bi_dong",new Identity(12,"武魂殿教皇","蛛网","RBYRY",0xD7A6FF,124,"脱离蛛网，等内圈爆开再回身贴近。")),
        Map.entry("tang_hao",new Identity(13,"昊天斗罗","锤纹","BRNR",0xFF9965,132,"错开四锤落点，护体时破韧，地震贴身躲。")),
        Map.entry("tangmen_trial",new Identity(14,"唐门试炼","机括","BY",0xEAB473,50,"侧避机括，绕背避开爆破。")),
        Map.entry("garden_guardian",new Identity(15,"药园守卫","冰火","YR",0x9CFEE9,50,"离开毒池，先躲内圈再向内进。"))
    );
    private static final Map<String,Identity> ALL;
    static {
        Map<String,Identity> all=new java.util.HashMap<>(IDENTITIES);
        for(var trial:CombatBook.trials()){
            var s=trial.scene();
            all.put(s.key(),new Identity(s.number(),s.title(),s.action(),s.color(),s.tint(),0,s.counters()));
        }
        ALL=Map.copyOf(all);
    }
    public static Identity identity(String key){return ALL.get(key);}
    public static int kind(String id,int move) {
        if(move<0)return GuardRules.NORMAL;
        return switch(identity(id).colors.charAt(move)){
            case 'R' -> GuardRules.RED;
            case 'B' -> GuardRules.BLUE;
            case 'Y' -> GuardRules.YELLOW;
            default -> GuardRules.NORMAL;
        };
    }
    /** gaps 1 = alternating fire sectors, 2 = the transverse ice lanes, 3 = rear water lanes. */
    public record Zone(Vec3d center,Vec3d axis,double radius,double inner,double degrees,
                       double length,double width,int gaps) {
        public boolean line(){return width>0;}
        public Vec3d at(double x,double z){return center.add(axis.z*x+axis.x*z,0,-axis.x*x+axis.z*z);}
        public boolean contains(Vec3d pos){
            double dx=pos.x-center.x,dz=pos.z-center.z;
            return Math.abs(pos.y-center.y)<=2.5 && local(dx*axis.z-dz*axis.x,dx*axis.x+dz*axis.z);
        }
        public boolean local(double x,double z){
            if(line())return z>=-1.e-5 && z<=length+1.e-5 && Math.abs(x)<=width+1.e-5;
            double d=x*x+z*z;
            if(radius<=0 || d>radius*radius+1.e-5 || d<inner*inner-1.e-5)return false;
            double a=Math.abs(Math.toDegrees(Math.atan2(x,z)));
            if(a>degrees*.5+1.e-5)return false;
            if(gaps==1 && a>60 && a<120)return false;
            if(gaps==2 && Math.abs(z)<1.25)return false;
            return gaps!=3 || z>=0 || Math.abs(Math.abs(x)-3.3)>=1.5;
        }
    }
    public static Vec3d turn(Vec3d f,double degrees){
        double a=Math.toRadians(degrees);
        return new Vec3d(f.x*Math.cos(a)+f.z*Math.sin(a),0,f.z*Math.cos(a)-f.x*Math.sin(a));
    }
    public static Zone zone(CombatBook.Enemy enemy,int move,int pass,Vec3d origin,Vec3d f,Vec3d target,double path) {
        if(move==-2)return new Zone(origin,f,enemy.domainRadius(),enemy.id().equals("trial_11")?2.5:0,360,0,0,0);
        if(move<0)return new Zone(origin,f,enemy.reach(),0,110,0,0,0);
        var skill=enemy.moves()[move];var g=skill.geom();
        Vec3d c=g.ground()?target:origin;
        double radius=g.radius(),inner=0,angle=g.angleDeg()>0?g.angleDeg():360;
        double len=g.line()?Math.min(path,g.length()):0, width=g.halfWidth();
        double side=0,front=0,rotation=0;
        int gaps=0;
        switch(skill.key()){
            case "hu_lie_na_2" -> side=(pass-1)*3;
            case "hu_lie_na_4","tangmen_trial_2" -> angle=270;
            case "xie_yue_2" -> rotation=pass*-60;
            case "yan_2" -> front=(pass-1)*4;
            case "yan_3" -> {rotation=pass*45;gaps=1;}
            case "yan_4" -> inner=3;
            case "gu_rong_2","azure_bull_python_2","deep_sea_whale_2" -> {
                rotation=180; if(skill.key().equals("azure_bull_python_2"))front=-1.6;
            }
            case "gu_rong_4" -> {
                side=pass==1?-4:pass==2?4:0;
                front=pass==3?-4:pass==4?4:0;
            }
            case "tang_hao_1" -> rotation=pass%2==0?-24:24;
            case "tang_hao_4" -> inner=2.5;
            case "bo_sai_xi_2" -> side=(pass-.5)*5;
            case "bo_sai_xi_4" -> gaps=3;
            case "bi_dong_3" -> {
                double a=pass*2*Math.PI/3;side=5*Math.cos(a)/Math.sqrt(3);front=5*Math.sin(a)/Math.sqrt(3);
            }
            case "bi_dong_4","tang_chen_4","garden_guardian_2" -> {
                double split=skill.key().equals("garden_guardian_2")?3:4;
                if(pass==0)radius=split;else inner=split;
            }
            case "bi_dong_5" -> side=4*(1-pass);
            case "tang_chen_2" -> {side=(pass==0||pass==3?-2.5:2.5);front=pass<2?-2.5:2.5;}
            case "tang_chen_3" -> rotation=(pass-1)*45;
            case "ice_scorpion_2" -> gaps=2;
            case "ice_scorpion_3" -> side=pass==0?0:pass%2==0?4:-4;
            case "titan_ape_1" -> c=origin.add(f.multiply(6));
            case "titan_ape_2" -> inner=2;
            case "deep_sea_whale_5" -> side=pass==0?1:-1;
            case "deep_sea_whale_6" -> {
                side=pass==4?0:pass<2?-3:3;
                front=pass==4?0:pass%2==0?3:-3;
            }
            case "deep_sea_whale_7" -> { if(pass==0)radius=4;else inner=4; }
            case "deep_sea_whale_8" -> front=pass*5;
            case "deep_sea_whale_3" -> side=(pass==0?-1:1)*(width+1.5);
        }
        c=c.add(f.z*side+f.x*front,0,-f.x*side+f.z*front);
        return new Zone(c,turn(f,rotation),radius,inner,angle,len,width,gaps);
    }
    private BossPattern(){}
}
