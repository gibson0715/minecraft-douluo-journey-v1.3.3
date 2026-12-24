# w8_s10.mcfunction cloud #117  radius=5.5 duration=200t (style 3A)
scoreboard players operation #cl_owner dl_tmp = @s dl_cl_owner
execute as @a[tag=dl_pvp_on] if score @s dl_pid = #cl_owner dl_tmp run tag @s add dl_cl_self
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.5] minecraft:poison 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.5] minecraft:wither 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.5] minecraft:slowness 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.5] minecraft:weakness 10 4 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..5.5,gamemode=!spectator] minecraft:poison 10 4 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..5.5,gamemode=!spectator] minecraft:wither 10 4 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..5.5,gamemode=!spectator] minecraft:slowness 10 4 true
effect give @a[tag=dl_pvp_on,tag=!dl_cl_self,distance=..5.5,gamemode=!spectator] minecraft:weakness 10 4 true
tag @a[tag=dl_cl_self] remove dl_cl_self
