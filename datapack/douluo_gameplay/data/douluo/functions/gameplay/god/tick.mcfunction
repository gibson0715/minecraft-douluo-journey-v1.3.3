scoreboard players add @s dl_god_id 0
scoreboard players add @s dl_god_done 0
scoreboard players add @s dl_god_ring 0
scoreboard players add @s dl_god_skill 0
execute if score @s dl_god matches 1.. if score @s dl_god_id matches 0 if entity @s[tag=dl_god_seagod] run function douluo:gameplay/god/migrate_seagod
execute if score @s dl_god_trial matches 1.. at @s if dimension douluo:god_realm run function douluo:gameplay/god/trial_tick
execute if score @s dl_god_trial matches 2..4 at @s if dimension douluo:god_realm run function douluo:gameplay/god/trial_boss_phase
