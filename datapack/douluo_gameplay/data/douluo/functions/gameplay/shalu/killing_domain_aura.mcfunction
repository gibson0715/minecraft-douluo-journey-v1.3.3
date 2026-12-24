effect give @s minecraft:strength 2 0 true
effect give @s minecraft:speed 2 0 true
execute if entity @s[tag=dl_killing_domain_awakened] run effect give @s minecraft:strength 2 1 true
effect give @e[type=!minecraft:player,tag=!dl_story_npc,tag=!dl_story_model,tag=!dl_npc,tag=!dl_boss_model,tag=!dl_soulbeast_model,tag=!dl_sg_decor,distance=..12] minecraft:weakness 2 0 true
effect give @e[type=!minecraft:player,tag=!dl_story_npc,tag=!dl_story_model,tag=!dl_npc,tag=!dl_boss_model,tag=!dl_soulbeast_model,tag=!dl_sg_decor,distance=..12] minecraft:slowness 2 0 true
execute if entity @s[tag=dl_killing_domain_awakened] run effect give @e[type=!minecraft:player,tag=!dl_story_npc,tag=!dl_story_model,tag=!dl_npc,tag=!dl_boss_model,tag=!dl_soulbeast_model,tag=!dl_sg_decor,distance=..16] minecraft:weakness 2 1 true
particle minecraft:dust 0.55 0.02 0.02 1.2 ~ ~1 ~ 4 1.5 4 0.02 25
