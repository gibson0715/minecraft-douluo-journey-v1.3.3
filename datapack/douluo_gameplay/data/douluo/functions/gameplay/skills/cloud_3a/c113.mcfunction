# w8_s2.mcfunction cloud #113  radius=4.2 duration=160t (style 3A)
scoreboard players operation #cl_owner dl_tmp = @s dl_cl_owner
execute as @a[tag=dl_pvp_on] if score @s dl_pid = #cl_owner dl_tmp run tag @s add dl_cl_self
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] minecraft:poison 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] minecraft:slowness 8 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] minecraft:weakness 8 1 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.2,gamemode=!spectator] minecraft:poison 8 2 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.2,gamemode=!spectator] minecraft:slowness 8 1 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.2,gamemode=!spectator] minecraft:weakness 8 1 true
tag @a[tag=dl_cl_self] remove dl_cl_self
