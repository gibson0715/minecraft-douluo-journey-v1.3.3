# A missing wave (including a pre-upgrade save) may be started again at the clue / camp.
tag @s add dl_hunt_missing
scoreboard players operation #watch dl_hunt_id = @s dl_hunt_id
execute as @e[type=!minecraft:player,tag=dl_story_foe,distance=..160] if score @s dl_hunt_id = #watch dl_hunt_id run tag @s add dl_hunt_seen
execute if entity @e[tag=dl_hunt_seen,distance=..160] run tag @s remove dl_hunt_missing
tag @e[tag=dl_hunt_seen,distance=..160] remove dl_hunt_seen
tellraw @s[tag=dl_hunt_missing] {"text":"战斗已中断，回到线索或营地可重新触发本轮。","color":"yellow"}
