tellraw @a[tag=dl_shalu_fighting] {"text":"竞技场挑战中止：你离开了战场或倒地，对手已被清理，本场不计胜场。","italic":false,"color":"gray"}
tag @a remove dl_shalu_fighting
kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model]
kill @e[type=!minecraft:player,tag=dl_shalu_opp]
kill @e[type=minecraft:marker,tag=dl_shalu_anchor]
scoreboard players set #shalu_tier dl_arena_busy 0
