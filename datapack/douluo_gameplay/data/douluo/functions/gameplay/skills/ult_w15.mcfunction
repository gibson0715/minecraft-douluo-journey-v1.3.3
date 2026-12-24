execute at @s anchored eyes positioned ^ ^1.1 ^3 run summon minecraft:item_display ~ ~ ~ {Tags:["dl_ult_vfx"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:1015}},transformation:{translation:[0.0f,0.0f,0.0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.7f,1.7f,1.7f]},view_range:5.0f}
schedule function douluo:gameplay/skills/vfx_cleanup 45t replace
