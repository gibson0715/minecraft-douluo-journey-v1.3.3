scoreboard players set @s dl_bounty 1
scoreboard players operation @s dl_bounty_base = @s dl_mob_kills
scoreboard players set @s dl_bounty_target 6
scoreboard players set @s dl_bounty_gold 15
scoreboard players set @s dl_bounty_crystal 1
playsound minecraft:item.book.page_turn master @s ~ ~ ~ 0.8 1.1
tellraw @s [{"text":"【悬赏令】","italic":false,"color":"gold","bold":true},{"text":"清剿：击杀 6 名敌人，奖励 15 金魂币 + 1 魂环结晶。","italic":false,"color":"yellow"}]
title @s actionbar {"text":"悬赏已接取：清剿：击杀 6 名敌人","italic":false,"color":"gold"}
