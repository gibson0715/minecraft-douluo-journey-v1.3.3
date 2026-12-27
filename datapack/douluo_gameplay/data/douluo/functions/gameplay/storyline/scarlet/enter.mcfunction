# Trigger 221 and the legacy final boss entry both pass through here.
# Wait at the gate. The ordinary boss cleanup must not see a fight before there is a boss.
execute unless score @s dl_story matches 12..13 run return 0
execute if entity @s[tag=dl_story_boss_fight] run return 0
function douluo:gameplay/storyline/scarlet/ensure_arena
scoreboard players operation @s dl_sc_gate = #sc_job dl_tmp
tag @s remove dl_sc_city
tag @s remove dl_sc_near
execute at @s if dimension douluo:slaughter_city run tag @s add dl_sc_city
execute at @s if dimension douluo:slaughter_city positioned -244 40 257 if entity @s[distance=..24] run tag @s add dl_sc_near
execute unless entity @s[tag=dl_sc_wait] unless score #sc_verified dl_tmp matches 1 run title @s actionbar {"text":"腥红祭坛正在开启……","color":"red"}
tag @s add dl_sc_wait
