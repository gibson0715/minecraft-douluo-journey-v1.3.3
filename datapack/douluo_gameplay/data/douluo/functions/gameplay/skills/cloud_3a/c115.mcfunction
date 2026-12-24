# w8_s6.mcfunction cloud #115  radius=4.8 duration=140t (style 3A)
scoreboard players operation #cl_owner dl_tmp = @s dl_cl_owner
execute as @a[tag=dl_pvp_on] if score @s dl_pid = #cl_owner dl_tmp run tag @s add dl_cl_self
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.8] minecraft:nausea 7 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.8] minecraft:blindness 7 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.8] minecraft:poison 7 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.8] minecraft:slowness 7 3 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.8,gamemode=!spectator] minecraft:nausea 7 2 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.8,gamemode=!spectator] minecraft:blindness 7 2 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.8,gamemode=!spectator] minecraft:poison 7 3 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..4.8,gamemode=!spectator] minecraft:slowness 7 3 true
tag @a[tag=dl_cl_self] remove dl_cl_self
