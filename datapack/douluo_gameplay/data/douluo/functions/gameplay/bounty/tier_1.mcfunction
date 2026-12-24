scoreboard players set @s dl_bounty 1
scoreboard players operation @s dl_bounty_base = @s dl_mob_kills
scoreboard players set @s dl_bounty_target 10
scoreboard players set @s dl_bounty_gold 25
scoreboard players set @s dl_bounty_crystal 2
playsound minecraft:item.book.page_turn master @s ~ ~ ~ 0.8 1.1
tellraw @s [{"text":"【悬赏令】","italic":false,"color":"gold","bold":true},{"text":"讨伐：击杀 10 名敌人，奖励 25 金魂币 + 2 魂环结晶。","italic":false,"color":"yellow"}]
title @s actionbar {"text":"悬赏已接取：讨伐：击杀 10 名敌人","italic":false,"color":"gold"}
