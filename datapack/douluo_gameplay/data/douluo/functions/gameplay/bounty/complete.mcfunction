scoreboard players set @s dl_bounty 0
scoreboard players add @s dl_bounty_done 1
execute store result score #g dl_tmp run scoreboard players get @s dl_bounty_gold
execute if score #g dl_tmp matches 1.. run function douluo:gameplay/bounty/give_gold
execute store result score #c dl_tmp run scoreboard players get @s dl_bounty_crystal
execute if score #c dl_tmp matches 1.. run function douluo:gameplay/bounty/give_crystal
playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.8 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.0 1.2 1.0 0.15 50
tellraw @s {"text":"【悬赏令】完成！奖励已发放，可继续向各地势力 NPC 购买悬赏令。","italic":false,"color":"green","bold":true}
execute if score @s dl_bounty_done matches 5 run function douluo:gameplay/bounty/bonus
