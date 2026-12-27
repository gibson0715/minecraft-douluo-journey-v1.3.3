package com.douluo.ui;

import static com.douluo.ui.GuardRules.*;
import static com.douluo.ui.GuardRules.Result.*;
import net.minecraft.text.Text;

/** Run with java -ea. Does not require the game or a player save. */
public final class GuardChecks {
    static int checks;
    static void check(boolean ok,String reason){if(!ok)throw new AssertionError(reason);checks++;}
    public static void main(String[] args){
        for(int k=0;k<4;k++){
            for(int tick=0;tick<=24;tick++){
                var g=new Window();g.press(100);
                for(int n=104;n<=100+tick;n+=4)g.hold(n);
                check(g.resolve(100+tick,k,false,true,false)==(k==RED?HIT:tick<4?PARRY:BLOCK),"hold edge");
                check(g.resolve(100+tick,k,true,false,false)==DODGE,"evade");
                check(g.resolve(100+tick,k,false,false,false)==HIT,"back");
            }
        }
        var g=new Window();
        g.press(2);g.release(2);
        check(g.resolve(5,BLUE,false,true,false)==PARRY,"short tap");
        check(g.resolve(5,BLUE,false,true,false)==HIT,"no duplicated reward");
        g.press(7);g.hold(8);
        check(g.resolve(8,BLUE,false,true,false)==PARRY,"re-arm after success");
        check(g.resolve(8,BLUE,false,true,false)==BLOCK,"second target same tick");
        g.release(9);
        for(int i=10;i<61;i+=5){
            g.press(i);
            check(g.resolve(i+2,NORMAL,false,true,false)==PARRY,"one press per attack");
            g.release(i+3);
        }
        g.cancel();g.press(77);g.release(78);g.press(79);
        check(g.resolve(82,BLUE,false,true,false)==BLOCK,"mash cannot extend timing");
        g.hold(90);g.hold(94);
        check(g.resolve(94,YELLOW,false,true,false)==BLOCK,"no renewal while held");
        check(g.resolve(105,NORMAL,false,true,false)==HIT,"disconnected input times out");
        check(g.resolve(105,NORMAL,false,true,true)==BLOCK,"ordinary shield");
        check(facing(Math.cos(Math.toRadians(75))) && !facing(Math.cos(Math.toRadians(75.01))),"cone boundary");
        check(fraction(HIT,RED)==1 && fraction(BLOCK,YELLOW)==.12 && fraction(BLOCK,BLUE)==.20,"no extra fail damage");
        check(preciseEvade(0,RED) && preciseEvade(2,RED) && !preciseEvade(3,RED) && !preciseEvade(0,BLUE),"red window");
        check(DialogBridge.isCommandFeedback(Text.translatable("commands.tp.success", "jianjian000", "-1526.5 70.5 626.5")), "tp feedback must stay in chat");
        check(DialogBridge.isCommandFeedback(Text.translatable("chat.type.admin", "jianjian000", Text.translatable("commands.function.success.single", 65, "douluo:gameplay/train/gain_award"))), "wrapped function feedback must stay in chat");
        check(!DialogBridge.isCommandFeedback(Text.literal("[[DLN]]★ 境界突破 · 魂师！")), "data-pack notice must stay capturable");
        System.out.println("PASS "+checks+" guard cases");
    }
}
