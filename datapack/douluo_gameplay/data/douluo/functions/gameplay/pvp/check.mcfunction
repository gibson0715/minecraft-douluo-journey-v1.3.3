execute if entity @s[tag=dl_pvp_on] unless dimension douluo:slaughter_city unless biome ~ ~ ~ douluo:tiandou_arena run function douluo:gameplay/pvp/off
execute unless dimension douluo:slaughter_city unless biome ~ ~ ~ douluo:tiandou_arena unless entity @s[tag=dl_peace_team] run function douluo:gameplay/pvp/peace
execute if dimension douluo:slaughter_city unless entity @s[tag=dl_pvp_on] run function douluo:gameplay/pvp/on
execute if biome ~ ~ ~ douluo:tiandou_arena unless entity @s[tag=dl_pvp_on] run function douluo:gameplay/pvp/on
