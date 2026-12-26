package com.douluo.ui.client;

import com.douluo.ui.CombatBook;
import java.util.ArrayList;

public final class SkillEffectInfo {
    private SkillEffectInfo() {}
    private static final String[] ATTRIBUTES = { "金", "雷霆", "火", "金", "金", "圣光", "生命", "毒", "暗影", "圣光", "毒", "暗影", "辅助", "辅助", "食物", "敏攻" };
    private static boolean valid(int w,int k) { return w>=1&&w<=16&&k>=1&&k<=10; }
    public static String attribute(int w) { return valid(w,1)?ATTRIBUTES[w-1]:""; }
    public static int cost(int w,int k){return valid(w,k)?CombatBook.skill(w,k).mp():0;}
    public static int cooldown(int w,int k){return valid(w,k)?CombatBook.skill(w,k).cdTicks():0;}
    public static String breakInfo(int k){return "按原战场保护规则";}
    public static String[] lines(int w,int k){
        if(!valid(w,k))return new String[0];
        var s=CombatBook.skill(w,k);
        var d=s.damage(); var g=s.geometry();
        var lines=new ArrayList<String>();
        if(d.hits()>0)lines.add("本体 "+d.perHit()+" × "+d.hits()+" 段"
            +(d.dotSeconds()>0?"，续伤 "+d.dotPerSecond()+" × "+d.dotSeconds()+" 秒":"")
            +"，合计 "+d.full()+" 基础伤害");
        if(s.echo()>0)lines.add("独立副弹 "+s.echo()+"，只命中一个敌人");
        String range=switch(g.shape()){
            case "点","友" -> "选点 "+g.reach()+" 格，半径 "+g.radius()+" 格";
            case "线","突" -> (g.shape().equals("突")?"突进 ":"直线 ")+g.length()+" 格，半宽 "+g.halfWidth()+" 格";
            case "扇" -> "前方 "+g.angleDeg()+"°，半径 "+g.radius()+" 格";
            case "身","群" -> "身周半径 "+g.radius()+" 格";
            case "链" -> "锁敌 "+g.reach()+" 格，跳转 "+g.jumpRadius()+" 格";
            case "锁" -> "锁敌 "+g.reach()+" 格";
            default -> "作用于自身";
        };
        lines.add(range+"，上限 "+s.targetCap()+" 个目标");
        lines.add("起手 "+s.startupTicks()/20.0+" 秒"+(d.hits()>1?"，段间隔 "+d.intervalTicks()/20.0+" 秒":""));
        if(d.hits()>0&&s.targetCap()>1)lines.add("次目标承受本体的 "+s.secondaryPct()+"%");
        lines.add(s.effects());
        if(k==7) lines.add("第七环解锁，真身 15 秒，后续武魂攻击增伤 20%");
        return lines.toArray(new String[0]);
    }
}
