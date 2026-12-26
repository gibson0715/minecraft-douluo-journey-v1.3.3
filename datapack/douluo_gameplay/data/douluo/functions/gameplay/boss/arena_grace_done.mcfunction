execute in douluo:boss_arena unless entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_retry
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run function douluo:gameplay/boss/arena_arm_dispatch
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run scoreboard players set #arena dl_arena_stage 3
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] title {"text":"战 斗 开 始","italic":false,"color":"red","bold":true}
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] subtitle {"text":"击败 Boss 即可获胜","italic":false,"color":"gold"}
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] run title @a[tag=dl_in_arena] times 5 30 10
execute in douluo:boss_arena if entity @e[type=!minecraft:player,tag=dl_boss] as @a[tag=dl_in_arena] at @s run playsound minecraft:block.amethyst_block.resonate master @s ~ ~ ~ 0.9 1.0
