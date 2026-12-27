# v27 越级吸收拒绝：不消耗魂环、不占魂环位
playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 0.8 0.6
particle minecraft:smoke ~ ~1 ~ 1.2 1.0 1.2 0.05 40
execute if score #slot dl_tmp matches 1..3 run tellraw @s [{"text":"[[DLN]]✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"9999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！请先提升魂力，或换一枚年份更低的魂环。","italic":false,"color":"gray"}]
execute if score #slot dl_tmp matches 4..6 run tellraw @s [{"text":"[[DLN]]✖ 越级吸收失败！","italic":false,"color":"red","bold":true},{"text":"第 ","italic":false,"color":"gray"},{"score":{"name":"#slot","objective":"dl_tmp"},"color":"gold"},{"text":" 魂环位最多只能承受 ","italic":false,"color":"gray"},{"text":"99999","italic":false,"color":"yellow"},{"text":" 年的魂环，这枚魂环高达 ","italic":false,"color":"gray"},{"score":{"name":"#ring_yr","objective":"dl_tmp"},"color":"red"},{"text":" 年！只有第 7 魂环起才能吸收十万年魂环。","italic":false,"color":"gray"}]
tellraw @s [{"text":"[[DLN]]（吸收上限：第1~3环 ≤9999年 ｜ 第4~6环 ≤99999年 ｜ 第7~9环 不限）","italic":false,"color":"dark_gray"}]
function douluo:gameplay/ring/return_ring
