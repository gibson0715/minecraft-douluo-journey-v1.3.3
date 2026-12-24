execute in minecraft:overworld run tp @s 1150 88 -2981 180 0
effect clear @s minecraft:glowing
tellraw @s {"text":"血色褪去，你重新回到了杀戮之都的小镇。","color":"gray"}
title @s times 10 50 20
title @s title {"text":"重返人间","color":"gold"}
playsound minecraft:block.respawn_anchor.deplete master @s ~ ~ ~ 0.8 0.8
playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.7 0.8
