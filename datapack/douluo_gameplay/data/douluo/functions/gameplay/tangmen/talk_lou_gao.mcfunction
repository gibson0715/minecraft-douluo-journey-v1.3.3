tellraw @s {"text":"===== 铁匠协会会长 · 楼高 =====","color":"gold","bold":true,"italic":false}
tellraw @s {"text":"楼高放下铁锤，炉火映得他满脸通红：“唐门的东西？嘿，三百年前那场大火之后，就只剩传说喽。”","color":"white","bold":false,"italic":false}
execute if score @s dl_tm_story matches 0 run tellraw @s {"text":"“不过老夫前些日子淘到一枚唐门秘境令，里头封着一处秘境坐标。你若肯替我去探探路，这令牌与一份工坊补给就归你。”","color":"white","bold":false,"italic":false}
execute if score @s dl_tm_story matches 0 run tellraw @s [{"text":"[接下委托：探访唐门遗址]","color":"gold","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 136"},"hoverEvent":{"action":"show_text","contents":{"text":"获得唐门·秘境令与工坊补给，开启唐门工坊支线","italic":false}}}]
execute if score @s dl_tm_story matches 1.. run tellraw @s {"text":"“秘境令可以反复使用：拿在手里右键就能进入唐门遗址。正门里有个守碑人，报我的名字。”","color":"gray","bold":false,"italic":false}
execute if score @s dl_tm_story matches 1.. run tellraw @s {"text":"工坊提示：按 ","color":"aqua","bold":false,"italic":false,"extra":[{"keybind":"key.douluoui.panel"},{"text":" 打开魂师面板，点击左侧「工坊」可锻造魂骨匣、唐门暗器与秘籍，也可炼药；点击「魂骨」查看六部位魂骨属性。"}]}
execute if score @s dl_tm_story matches 1.. run tellraw @s {"text":"锻造与炼药可以双修，等级上限 Lv.10；鬼影迷踪闪避按 ","color":"gray","bold":false,"italic":false,"extra":[{"keybind":"keybinds.combatroll.roll"},{"text":"（Combat Roll）。"}]}
tellraw @s [{"text":"[查看工坊与魂骨操作提示]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"打开主线/支线进度面板","italic":false}}}]
