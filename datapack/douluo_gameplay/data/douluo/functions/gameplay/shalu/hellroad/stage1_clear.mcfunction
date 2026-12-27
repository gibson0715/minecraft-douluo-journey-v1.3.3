tag @s remove dl_hr_defeated
scoreboard players set @s dl_hr_stage 2
tellraw @s {"text":"【地狱路】第一段·血煞已破！第二段「血瞳魔」在桥中段（约 0,40,-730）现身，速速前进！","color":"gold","bold":true}
playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1.0 1.2
execute in douluo:slaughter_city positioned 0.5 40 -730 if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage2
