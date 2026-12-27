scoreboard players add @s dl_story 0
scoreboard players add @s dl_story_choice1 0
scoreboard players add @s dl_story_choice2 0
scoreboard players add @s dl_story_path 0
scoreboard players add @s dl_story_final 0
scoreboard players add @s dl_story_end 0
tellraw @s {"text":"===== 主线 · 蚀魂暗线 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 0 run tellraw @s {"text":"主线尚未开启：去圣魂村找村长·老杰克，或到杀戮之都入口小镇的酒馆找酒馆老板·血玛丽。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 1 unless entity @s[tag=dl_ch1_done] run tellraw @s {"text":"第一章「血信」：调查圣魂村村口 3 处痕迹（右键），击退 3 名蚀魂哨兵，再找信使·阿七接信。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 1 if entity @s[tag=dl_ch1_done] run tellraw @s {"text":"第一章「血信」：回到村口老树找信使·阿七，接过染血密函。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=!dl_story_letter_shown] run tellraw @s {"text":"第二章「暗鳞名单」：带着染血密函去诺丁城找守夜人·霍安。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 2 if entity @s[tag=dl_story_letter_shown] run tellraw @s {"text":"第二章「暗鳞名单」：在诺丁城霍安处，选择密函抄本交给谁。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 3 run tellraw @s {"text":"第二章「星湖异动」：去星斗小镇找采药姑娘·阿萝。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 4 unless entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"星斗湖：在湖边","color":"white","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"调查 3 处线索，再回石伯处。"}]}
execute if score @s dl_story matches 4 if entity @s[tag=dl_story_lake_clues_done] run tellraw @s {"text":"星斗湖：回守林人·石伯处，接下三处营地清剿。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 5 run tellraw @s {"text":"第三章前奏「湖畔营地」：依次清剿三处营地（前两处蚀魂卫，第三处精英蚀魂执事）。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 6 run tellraw @s {"text":"回星斗湖向守林人·石伯复命。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 7 run tellraw @s {"text":"第三章「天斗暗潮」：去天斗城找禁卫统领·秦岳。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 8 unless entity @s[tag=dl_story_pharmacy_done] run tellraw @s {"text":"第三章「药庐追迹」：在七宝药庐周围","color":"white","bold":false,"italic":false,"extra":[{"keybind":"key.use"},{"text":"调查 3 处线索，击退精英蚀魂执事，再找青禾。"}]}
execute if score @s dl_story matches 8 if entity @s[tag=dl_story_pharmacy_done] if entity @s[tag=!dl_story_qinghe_heard] run tellraw @s {"text":"第三章「药庐追迹」：回青禾处听取失窃真相。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 8 if entity @s[tag=dl_story_qinghe_heard] run tellraw @s {"text":"第三章「药庐追迹」：在七宝琉璃宗药庐，选择药庐失窃证据的去向。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 9 unless entity @s[tag=dl_story_archive_done] run tellraw @s {"text":"第四章「教皇殿的阴影」：在武魂城档案库周围右键寻找 3 卷蚀魂卷宗，击退 2 名档案守卫，再找沈墨。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 9 if entity @s[tag=dl_story_archive_done] run tellraw @s {"text":"第四章「教皇殿的阴影」：将三卷卷宗交给档案官·沈墨。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 10 run tellraw @s {"text":"第四章「教皇殿的阴影」：去武魂城教皇殿找扫地老仆·陈伯。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 11 run tellraw @s {"text":"真相已明：在陈伯处选择你要走的道路（史莱克 / 武魂殿 / 杀戮之都 / 独行）。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 12 unless entity @s[tag=dl_story_shards_done] unless score @s dl_story_shards matches 3.. run tellraw @s {"text":"终章「腥红之核」：在杀戮之都黑市右键摧毁 3 枚魂核碎片，再找影七进入「腥红祭坛」。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 12 if entity @s[tag=dl_story_shards_done] run tellraw @s {"text":"终章「腥红之核」：回到黑市找密探·影七，进入独立副本「腥红祭坛」。","color":"white","bold":false,"italic":false}
execute if score @s dl_story matches 13 run tellraw @s {"text":"击败三阶段蚀魂化身·夜溟（2400 生命：人形幻影 → 魂核触手 → 狂暴）。","color":"red","bold":false,"italic":false}
execute if score @s dl_story matches 14 run tellraw @s {"text":"蚀魂化身已败：在腥红祭坛中决定魂核的最终归属。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 1 run tellraw @s {"text":"密函抄本：已交给史莱克学院（门卫老周）","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 2 run tellraw @s {"text":"密函抄本：已寄往武魂城档案库（沈墨）","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice1 matches 3 run tellraw @s {"text":"密函抄本：留在自己手中","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice2 matches 1 run tellraw @s {"text":"药庐证据：已交天斗皇室（秦岳）","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice2 matches 2 run tellraw @s {"text":"药庐证据：已交七宝琉璃宗","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_choice2 matches 3 run tellraw @s {"text":"药庐证据：已焚毁","color":"gray","bold":false,"italic":false}
execute if score @s dl_story_path matches 1 run tellraw @s {"text":"所选道路：史莱克并肩","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story_path matches 2 run tellraw @s {"text":"所选道路：武魂殿内应","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story_path matches 3 run tellraw @s {"text":"所选道路：借杀戮之都","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story_path matches 4 run tellraw @s {"text":"所选道路：独行","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story_end matches 1 run tellraw @s {"text":"已达成结局①「破晓之盟」","color":"light_purple","bold":false,"italic":false}
execute if score @s dl_story_end matches 2 run tellraw @s {"text":"已达成结局②「武魂新序」","color":"light_purple","bold":false,"italic":false}
execute if score @s dl_story_end matches 3 run tellraw @s {"text":"已达成结局③「修罗新王」","color":"light_purple","bold":false,"italic":false}
execute if score @s dl_story_end matches 4 run tellraw @s {"text":"已达成结局④「自由之魂」","color":"light_purple","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"主线《蚀魂暗线》已完结。你可以继续自由探索大陆，或回酒馆找血玛丽聊聊结局。","color":"gray","bold":false,"italic":false}
tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
