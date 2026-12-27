# 读取 Boss 当前生命与最大生命（x100 取整），按 66% / 33% 触发阶段
execute store result score #hp dl_boss_hp run data get entity @e[type=!minecraft:player,tag=dl_story_boss,limit=1,sort=nearest] Health 100
execute store result score #max dl_boss_hp run data get entity @e[type=!minecraft:player,tag=dl_story_boss,limit=1,sort=nearest] Attributes[{Name:"minecraft:generic.max_health"}].Base 100
execute unless score #max dl_boss_hp matches 1.. run scoreboard players set #max dl_boss_hp 240000
scoreboard players operation #hp3 dl_boss_hp = #hp dl_boss_hp
scoreboard players operation #hp3 dl_boss_hp *= #3 dl_const
scoreboard players operation #max2 dl_boss_hp = #max dl_boss_hp
scoreboard players operation #max2 dl_boss_hp *= #2 dl_const
scoreboard players operation #max1 dl_boss_hp = #max dl_boss_hp
execute unless entity @e[type=!minecraft:player,tag=dl_story_boss_p2] if score #hp3 dl_boss_hp <= #max2 dl_boss_hp run function douluo:gameplay/storyline/scarlet/final_phase2
execute unless entity @e[type=!minecraft:player,tag=dl_story_boss_p3] if score #hp3 dl_boss_hp <= #max1 dl_boss_hp run function douluo:gameplay/storyline/scarlet/final_phase3
