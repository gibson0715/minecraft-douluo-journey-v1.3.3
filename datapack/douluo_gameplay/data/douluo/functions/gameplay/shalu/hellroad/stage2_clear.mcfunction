tag @s remove dl_hr_defeated
scoreboard players set @s dl_hr_stage 3
tellraw @s {"text":"【地狱路】第二段·血瞳魔已破！最终段「镇路阎将」镇守前方桥尾（约 0,40,-1010），击破它即可走完地狱路！","color":"gold","bold":true}
playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1.0 1.2
execute in douluo:slaughter_city positioned 0.5 40 -1010 if loaded ~ ~ ~ run function douluo:gameplay/shalu/hellroad/spawn_stage3
