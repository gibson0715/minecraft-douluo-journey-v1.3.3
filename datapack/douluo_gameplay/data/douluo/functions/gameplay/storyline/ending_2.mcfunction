execute unless score @s dl_story matches 14 run tellraw @s {"text":"现在还不是结局结算的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 14 run tellraw @s {"text":"===== 结局 · 武魂新序 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story_end 2
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story 15
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_done] run tag @s add dl_story_done
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_end_2] run tag @s add dl_story_end_2
execute if score @s dl_story matches 15 run tellraw @s {"text":"你击碎了腥红魂核，也击碎了武魂殿高墙里的旧秩序。沈墨把档案公之于众，陈伯亲眼看着黑袍内务官被逐出教皇殿。","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"新的武魂殿不再以血脉论高低，平民魂师第一次走进了议事厅。","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"有人说这是背叛，有人说这是新生。你只是把剑收了回去。","color":"aqua","bold":false,"italic":false}
execute if score @s dl_story matches 15 run scoreboard players add @s dl_gold 400
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 6
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 15 run tellraw @s {"text":"【结局奖励】金魂币×400、魂环结晶×6、魂骨碎片×2、魂力药剂×2","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.7
execute if score @s dl_story matches 15 run title @s title {"text":"结局 · 武魂新序","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 15 run title @s subtitle {"text":"《蚀魂暗线》完结","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run execute in douluo:slaughter_city run tp @s -243.5 40 259.5 180 0
execute if score @s dl_story matches 15 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
