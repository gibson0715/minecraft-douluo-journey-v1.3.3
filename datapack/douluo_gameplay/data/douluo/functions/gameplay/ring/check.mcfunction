# v27 魂环吸收校验：魂力门槛 + 越级吸收上限（第1~3环 ≤9999年，第4~6环 ≤99999年，第7环起不限）
# #ring_yr / #ring_sp 已在 items/rc_ring.mcfunction 里从魂环物品 NBT 读好（无年份的旧魂环为 0）
scoreboard players operation #need dl_tmp = @s dl_rings
scoreboard players add #need dl_tmp 1
scoreboard players operation #need dl_tmp *= #10 dl_const
scoreboard players operation #slot dl_tmp = @s dl_rings
scoreboard players add #slot dl_tmp 1
execute if score @s dl_power < #need dl_tmp run function douluo:gameplay/ring/too_low
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 1..3 if score #ring_yr dl_tmp matches 10000.. run function douluo:gameplay/ring/overcap
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 4..6 if score #ring_yr dl_tmp matches 100000.. run function douluo:gameplay/ring/overcap
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 1..3 if score #ring_yr dl_tmp matches ..9999 run function douluo:gameplay/ring/absorb_ok
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 4..6 if score #ring_yr dl_tmp matches ..99999 run function douluo:gameplay/ring/absorb_ok
execute if score @s dl_power >= #need dl_tmp if score #slot dl_tmp matches 7.. run function douluo:gameplay/ring/absorb_ok
