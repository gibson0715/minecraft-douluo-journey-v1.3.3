execute unless score @s dl_story matches 14 run tellraw @s {"text":"现在还不是结局结算的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 14 run tellraw @s {"text":"===== 结局 · 修罗新王 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story_end 3
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story 15
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_done] run tag @s add dl_story_done
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_end_3] run tag @s add dl_story_end_3
execute if score @s dl_story matches 15 run tellraw @s {"text":"你握住了腥红魂核。滚烫的力量顺着经脉涌入，杀戮之都的血雾在你脚下臣服。","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"影七单膝跪地，称你为新的修罗之王。夜溟残余的意志，成了你王座下第一缕回声。","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"力量没有善恶，但握着它的人，从此再也不能回头。","color":"dark_red","bold":false,"italic":false}
execute if score @s dl_story matches 15 run scoreboard players add @s dl_gold 500
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 8
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可锻造魂骨：右键融合为魂骨","italic":false,"color":"gray"}']}} 4
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2214,display:{Name:'{"text":"魂力药剂","italic":false,"color":"aqua"}',Lore:['{"text":"右键饮下：获得 10 点修为（受魂环等级上限限制）","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 15 run tellraw @s {"text":"【结局奖励】金魂币×500、魂环结晶×8、魂骨碎片×4、魂力药剂×2","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.7
execute if score @s dl_story matches 15 run title @s title {"text":"结局 · 修罗新王","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 15 run title @s subtitle {"text":"《蚀魂暗线》完结","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run execute in douluo:slaughter_city run tp @s -243.5 40 259.5 180 0
execute if score @s dl_story matches 15 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
