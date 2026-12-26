execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
tag @s remove dl_gt_asura_boss_spawned
tag @s remove dl_gt_angel_boss_spawned
tag @s remove dl_gt_rakshasa_boss_spawned
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss_add]
execute in minecraft:overworld run tp @s -1822 66 542 0 0
tellraw @s {"text":"你已离开神域，回到圣魂村。神位试炼进度保持；回到对应神殿 NPC 处可继续试炼。","color":"gold","italic":false}
