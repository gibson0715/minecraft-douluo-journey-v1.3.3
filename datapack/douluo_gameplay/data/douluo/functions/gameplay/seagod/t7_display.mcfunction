# The client renders the weapon at this server-side hitbox. Keep both tags for the interaction bridge.
execute positioned -95.5 -17 115.5 unless entity @e[type=minecraft:interaction,tag=dl_sg_trident_click,distance=..0.05] run summon minecraft:interaction -95.5 -17 115.5 {Tags:["dl_sg_trident_display","dl_sg_trident_click","dl_sg_decor"],width:1.3f,height:3.8f,response:1b}
