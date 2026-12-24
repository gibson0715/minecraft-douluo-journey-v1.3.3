execute unless score @s dl_story matches 14 run tellraw @s {"text":"现在还不是结局结算的时候。","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 14 run tellraw @s {"text":"===== 结局 · 自由之魂 =====","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story_end 4
execute if score @s dl_story matches 14 run scoreboard players set @s dl_story 15
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_done] run tag @s add dl_story_done
execute if score @s dl_story matches 15 unless entity @s[tag=dl_story_end_4] run tag @s add dl_story_end_4
execute if score @s dl_story matches 15 run tellraw @s {"text":"你没有把魂核交给任何势力。腥红魂核被海神岛的海灯封印，或被你亲手沉入无人知晓的深海。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"史莱克、武魂殿、杀戮之都都在找你，可你早已背着行囊，走在下一段旅途上。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run tellraw @s {"text":"自由魂师不问归处——天大地大，哪里都能是新的起点。","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run scoreboard players add @s dl_gold 350
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} 5
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2220,display:{Name:'{"text":"仙草·绮罗郁金香","italic":false,"color":"light_purple"}',Lore:['{"text":"冰火两仪眼孕育的仙品药草","italic":false,"color":"gray"}','{"text":"右键服用：获得 30 点修为与护盾","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 15 run give @s minecraft:snowball{CustomModelData:2215,display:{Name:'{"text":"疗伤药","italic":false,"color":"red"}',Lore:['{"text":"右键饮下：恢复大量生命并清除中毒与凋零","italic":false,"color":"gray"}']}} 2
execute if score @s dl_story matches 15 run tellraw @s {"text":"【结局奖励】金魂币×350、魂环结晶×5、仙草·绮罗郁金香×2、疗伤药×2","color":"yellow","bold":false,"italic":false}
execute if score @s dl_story matches 15 run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.7
execute if score @s dl_story matches 15 run title @s title {"text":"结局 · 自由之魂","color":"gold","bold":true,"italic":false}
execute if score @s dl_story matches 15 run title @s subtitle {"text":"《蚀魂暗线》完结","color":"gray","bold":false,"italic":false}
execute if score @s dl_story matches 15 run execute in douluo:slaughter_city run tp @s -243.5 40 259.5 180 0
execute if score @s dl_story matches 15 run tellraw @s [{"text":"[查看主线进度]","color":"aqua","bold":true,"italic":false,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 15"},"hoverEvent":{"action":"show_text","contents":{"text":"查看《蚀魂暗线》当前阶段与下一步目标","italic":false}}}]
