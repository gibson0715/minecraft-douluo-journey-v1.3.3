execute unless score @s dl_story matches 14 run tellraw @s {"text":"现在还不是结局结算的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 14 run tellraw @s {"text":"===== 结局 · 破晓之盟 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story_end 1
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story 15
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_done] run tag @s add dl_story_done
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_end_1] run tag @s add dl_story_end_1
execute if score @s dl_story matches 15 run tellraw @s {"text":"你击碎了腥红魂核。星光从裂缝中倾泻而出，夜溟的嘶吼在黎明里消散。","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"史莱克与唐门将蚀魂计划公之于众，大陆上被夺走的魂力，终于回到了原本的主人身边。","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"老杰克说，圣魂村今年的麦子长得格外好。","color":"green","bold":false,"italic":false}
execute if score @s dl_story matches 15 run scoreboard players add @s dl_gold 300
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 5
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 3
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2220,display:{Name:'{"text":"仙草·绮罗郁金香","italic":false,"color":"light_purple"}',Lore:['{"text":"冰火两仪眼孕育的仙品药草","italic":false,"color":"gray"}','{"text":"右键服用：获得 30 点修为与护盾","italic":false,"color":"gray"}']}} 1
execute if score @s dl_story matches 15 run tellraw @s {"text":"【结局奖励】金魂币×300、魂环结晶×5、魂骨碎片×3、仙草·绮罗郁金香×1","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.7
execute if score @s dl_story matches 15 run title @s title {"text":"结局 · 破晓之盟","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 15 run title @s subtitle {"text":"《蚀魂暗线》完结","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run execute in douluo:slaughter_city run tp @s -243.5 40 259.5 180 0
execute if score @s dl_story matches 15 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
