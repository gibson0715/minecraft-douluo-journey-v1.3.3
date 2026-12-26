# 生命百分比阈值。读取属性基值，兼容单人、多人和追阶挑战。
execute store result score #orcaHP dl_boss_hp run data get entity @e[type=!minecraft:player,tag=dl_sg_t4_boss,limit=1,sort=nearest] Health 10
execute store result score #orcaMax dl_boss_hp run data get entity @e[type=!minecraft:player,tag=dl_sg_t4_boss,limit=1,sort=nearest] Attributes[{Name:"minecraft:generic.max_health"}].Base
scoreboard players set #orca7 dl_boss_hp 7
scoreboard players set #orca3 dl_boss_hp 3
scoreboard players operation #orca7 dl_boss_hp *= #orcaMax dl_boss_hp
scoreboard players operation #orca3 dl_boss_hp *= #orcaMax dl_boss_hp
execute if score #orcaMax dl_boss_hp matches 1.. if score #orcaHP dl_boss_hp <= #orca7 dl_boss_hp unless entity @e[type=!minecraft:player,tag=dl_sg_t4_p2] run function douluo:gameplay/seagod/t4_phase2
execute if score #orcaMax dl_boss_hp matches 1.. if score #orcaHP dl_boss_hp <= #orca3 dl_boss_hp unless entity @e[type=!minecraft:player,tag=dl_sg_t4_p3] run function douluo:gameplay/seagod/t4_phase3
