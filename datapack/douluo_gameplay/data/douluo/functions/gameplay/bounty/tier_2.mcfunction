scoreboard players set @s dl_bounty 1
scoreboard players operation @s dl_bounty_base = @s dl_mob_kills
scoreboard players set @s dl_bounty_target 15
scoreboard players set @s dl_bounty_gold 40
scoreboard players set @s dl_bounty_crystal 3
playsound minecraft:item.book.page_turn master @s ~ ~ ~ 0.8 1.1
tellraw @s [{"text":"【悬赏令】","italic":false,"color":"gold","bold":true},{"text":"征伐：击杀 15 名敌人，奖励 40 金魂币 + 3 魂环结晶。","italic":false,"color":"yellow"}]
title @s actionbar {"text":"悬赏已接取：征伐：击杀 15 名敌人","italic":false,"color":"gold"}
