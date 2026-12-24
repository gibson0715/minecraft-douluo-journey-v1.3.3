tag @s add dl_bolt_caster
playsound douluo:skill_metal player @a ~ ~ ~ 0.55 1.6
particle minecraft:crit ~ ~1.4 ~ 0.2 0.1 0.2 0.15 12
execute at @s anchored eyes positioned ^ ^ ^2 run particle minecraft:crit ~ ~ ~ 0.12 0.12 0.12 0.01 3
execute at @s anchored eyes positioned ^ ^ ^2 run damage @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..1.5,sort=nearest,limit=1] 7 minecraft:player_attack by @p[tag=dl_bolt_caster]
execute at @s anchored eyes positioned ^ ^ ^5 run particle minecraft:crit ~ ~ ~ 0.12 0.12 0.12 0.01 3
execute at @s anchored eyes positioned ^ ^ ^5 run damage @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..1.6,sort=nearest,limit=1] 7 minecraft:player_attack by @p[tag=dl_bolt_caster]
execute at @s anchored eyes positioned ^ ^ ^8 run particle minecraft:crit ~ ~ ~ 0.12 0.12 0.12 0.01 3
execute at @s anchored eyes positioned ^ ^ ^8 run damage @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..1.7,sort=nearest,limit=1] 7 minecraft:player_attack by @p[tag=dl_bolt_caster]
execute at @s anchored eyes positioned ^ ^ ^11 run particle minecraft:crit ~ ~ ~ 0.12 0.12 0.12 0.01 3
execute at @s anchored eyes positioned ^ ^ ^11 run damage @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..1.8,sort=nearest,limit=1] 7 minecraft:player_attack by @p[tag=dl_bolt_caster]
tag @s remove dl_bolt_caster
