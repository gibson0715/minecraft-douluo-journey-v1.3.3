package com.douluo.ui.client;

import com.douluo.ui.CustomItems;
import com.douluo.ui.SoulBoneData;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.item.ItemStack;
import java.util.ArrayList;
import java.util.List;
import static com.douluo.ui.SoulBoneData.*;
import static java.lang.Math.*;

public class SoulBoneScreen extends FolioScreen {
    private final CultivatorScreen parent;
    private int part;
    private int current=-1;
    private ItemStack bone=ItemStack.EMPTY;
    private static final int[] X={121,121,55,187,70,172},Y={62,138,101,101,186,186};
    public SoulBoneScreen(CultivatorScreen parent){
        super("魂骨",516,308);this.parent=parent;
    }
    @Override public void close(){client.setScreen(parent);}
    private double[] computeTotal() {
        double[] total = new double[8];
        for (int part = 0; part < SoulBoneData.PART_COUNT; part++) {
            int q = Math.max(0, Math.min(SoulBoneData.QUALITY_TIERS, score("sb_q" + part)));
            if (q <= 0) continue;
            int attr = Math.floorMod(score("sb_a" + part), SoulBoneData.ATTR_COUNT);
            double[] b = SoulBoneData.bonus(part, q, attr);
            for (int i = 0; i < 8; i++) total[i] += b[i];
        }
        long herb = score("herb_mask") & 0x1FL;
        if ((herb & 1) != 0) total[0] += 0.5;
        if ((herb & 2) != 0) total[1] += 1.0;
        if ((herb & 4) != 0) total[3] += 0.5;
        if ((herb & 8) != 0) total[4] += 0.0015;
        if ((herb & 16) != 0) total[0] += 1.0;
        long tm = score("tm_passive") & 0x7L;
        if ((tm & 1) != 0) total[7] += 1.0;
        if ((tm & 2) != 0) { total[2] += 1.0; total[3] += 0.5; }
        if ((tm & 4) != 0) { total[6] += 0.08; total[4] += 0.001; }
        if (total[6] > 0.35) total[6] = 0.35;
        return total;
    }

    private static List<String> bonusLines(double[] b) {
        List<String> out = new ArrayList<>();
        if (b[0] > 0.001) out.add(String.format("生命值 +%.2f", b[0]));
        if (b[1] > 0.001) out.add(String.format("护甲 +%.1f", b[1]));
        if (b[2] > 0.001) out.add(String.format("护甲韧性 +%.1f", b[2]));
        if (b[3] > 0.001) out.add(String.format("攻击伤害 +%.2f", b[3]));
        if (b[4] > 0.00001) out.add(String.format("移动速度 +%.1f%%", b[4] / 0.1 * 100.0));
        if (b[5] > 0.001) out.add(String.format("攻击速度 +%.2f", b[5]));
        if (b[6] > 0.001) out.add(String.format("击退抗性 +%.0f%%", b[6] * 100.0));
        if (b[7] > 0.001) out.add(String.format("气运 +%.2f", b[7]));
        return out;
    }


    private int quality(int i){return min(QUALITY_TIERS,max(0,score("sb_q"+i)));}
    @Override public void render(DrawContext d,int x,int y,float delta){
        start(d,x,y);
        int count=0;
        for(int i=0;i<PART_COUNT;i++)if(quality(i)>0)count++;
        header(d,"魂 骨 谱","已吸收  "+count+" / 6    ·    长按 "+CombatInput.label(DouluoUiClient.KEY_SOULBONE,"B")+" 选择魂骨技");
        orbit(d,SEAL,121,128,178,rotation(),0xB4D2CA);
        for(int i=0;i<PART_COUNT;i++){
            int n=i,q=quality(i),cx=X[i],cy=Y[i];
            boolean hot=over(cx-36,cy-16,72,32);
            int hue=q>0?QUALITY_COLORS[q-1]:DIM;
            d.fillGradient(cx-36,cy-16,cx+36,cy+16,hot?0xFF276162:0xFF133242,0xF5091B2E);
            d.drawBorder(cx-36,cy-16,72,32,hot?GREEN:i==part?GOLD:LINE);
            if(i==part)gem(d,cx-35,cy,3,GOLD);
            centered(d,PART_NAMES[i],cx,cy-11,i==part?GOLD:PAPER);
            centered(d,q>0?QUALITY_NAMES[q-1]:"空",cx,cy+2,hue);
            click(cx-36,cy-16,72,32,()->part=n);
        }
        d.fill(237,48,238,205,LINE);
        int q=quality(part),attr=floorMod(score("sb_a"+part),ATTR_COUNT);
        if(q>0){
            int key=(part*10+q)*10+attr;
            if(key!=current){current=key;bone=CustomItems.makeBone(part,q,attr);}
            d.drawItem(bone,253,49);
            fit(d,boneName(part,q,attr),276,53,222,QUALITY_COLORS[q-1],1.2f,false);
            fit(d,ATTR_DESCS[attr],254,76,235,DIM);
            List<String> list=bonusLines(bonus(part,q,attr));
            for(int i=0;i<list.size();i++)fit(d,list.get(i),254+i%2*123,93+i/2*14,117,PAPER);
        }else{
            fit(d,PART_NAMES[part]+"    /    尚未吸收",254,51,241,GOLD,1.15f,false);
            fit(d,PART_DESCS[part],254,70,241,DIM);
            paragraph(d,"右键融合 5 枚魂骨碎片可得随机魂骨匣。也可前往唐门工坊锻造。高年份魂骨可替换同部位的低年份魂骨，并返还旧骨。",254,88,242,PAPER,4);
        }
        int cd=score("bc"+part);
        section(d,skillName(part)+"   /   "+(q==0?"待解锁":cd>0?"调息 "+SpiritJournal.seconds(cd)+" 秒":
                "冷却 "+SpiritJournal.seconds(COOLDOWN_TICKS)+" 秒"),254,149,242);
        paragraph(d,skillDesc(part),254,167,242,q==0?DIM:GREEN,3);
        section(d,"常驻加成   /   魂骨、仙草与唐门绝学",20,217,476);
        List<String> total=bonusLines(computeTotal());
        if(total.isEmpty())label(d,"暂无加成",20,237,DIM);
        for(int i=0;i<total.size();i++)fit(d,total.get(i),20+120*(i%4),235+15*(i/4),115,GREEN);
        button(d,375,273,122,22,"返回魂师录",false,this::close);
        fit(d,"生命值每 2 点为一颗心。移速按基础值换算。",20,280,335,DIM);
        finish(d);
    }
}
