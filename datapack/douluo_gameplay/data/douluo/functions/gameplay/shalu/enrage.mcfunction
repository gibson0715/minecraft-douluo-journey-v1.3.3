tag @s add dl_shalu_enraged
effect give @s minecraft:strength 999999 0 true
effect give @s minecraft:speed 999999 0 true
particle minecraft:dust 0.7 0.05 0.05 1.3 ~ ~1 ~ 1.3 1.3 1.3 0.05 60
playsound minecraft:entity.wither.spawn master @a ~ ~ ~ 0.9 1.2
tellraw @a[distance=..80] [{"text":"⚡ 血怒爆发！","color":"red","bold":true},{"text":"对手生命垂危，气息暴涨——小心他的反扑！","color":"gold"}]
