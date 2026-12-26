scoreboard players set #god_food_tmp dl_tmp 0
execute store result score #god_food_tmp dl_tmp run clear @s minecraft:golden_apple 0
execute unless score #god_food_tmp dl_tmp matches 1.. run tellraw @s {"text":"五味台尚缺：金苹果 ×1","color":"yellow","italic":false}
execute if score #god_food_tmp dl_tmp matches 1.. run clear @s minecraft:golden_apple 1
execute if score #god_food_tmp dl_tmp matches 1.. run tag @s add dl_gt_food_done_3
execute if score #god_food_tmp dl_tmp matches 1.. run scoreboard players add @s dl_god_trial_p 1
execute if score #god_food_tmp dl_tmp matches 1.. run playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 0.9
execute if score #god_food_tmp dl_tmp matches 1.. run particle minecraft:happy_villager ~ ~1 ~ 0.5 0.5 0.5 0.02 12
execute if score #god_food_tmp dl_tmp matches 1.. run title @s actionbar {"text":"已呈上：金苹果","color":"gold","bold":true}
execute if score @s dl_god_trial matches 5 if score @s dl_god_trial_p matches 5.. run function douluo:gameplay/god/pass_food
