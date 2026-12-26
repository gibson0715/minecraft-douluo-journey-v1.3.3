execute if score @s dl_god_done matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","color":"red","italic":false}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","color":"red","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 unless score @s dl_story matches 15.. run tellraw @s {"text":"神位试炼在主线《蚀魂暗线》完结后才会开启，请先完成主线。","color":"yellow","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. unless score @s dl_power matches 90.. run tellraw @s {"text":"神位试炼需魂力达到 90 级。","color":"yellow","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"神位试炼需九环圆满（吸收九枚魂环）。","color":"yellow","italic":false}
function douluo:gameplay/god/trial_has_food
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_god_ready] run tellraw @s {"text":"食神考：请先备齐 面包、熟牛排、金苹果、蛋糕、蜂蜜瓶 各 1。","color":"yellow","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_god_ready] run function douluo:gameplay/god/begin_trial_food
tag @s remove dl_god_ready
