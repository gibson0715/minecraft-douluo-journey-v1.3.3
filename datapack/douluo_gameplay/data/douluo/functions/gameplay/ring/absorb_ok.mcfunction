# v27 吸收成功：右键时 rc_ring 已收掉投射物并把魂环收进 storage（吸收成功即消耗）
data remove storage douluo:tmp ring
# 用年份重新确定档位（十年/百年/千年/万年/十万年）；旧魂环（无年份）沿用 use_N 设定的 dl_tmp_q
execute if score #ring_yr dl_tmp matches 1..99 run scoreboard players set @s dl_tmp_q 1
execute if score #ring_yr dl_tmp matches 100..999 run scoreboard players set @s dl_tmp_q 2
execute if score #ring_yr dl_tmp matches 1000..9999 run scoreboard players set @s dl_tmp_q 3
execute if score #ring_yr dl_tmp matches 10000..99999 run scoreboard players set @s dl_tmp_q 4
execute if score #ring_yr dl_tmp matches 100000.. run scoreboard players set @s dl_tmp_q 5
scoreboard players operation #slot dl_tmp = @s dl_rings
scoreboard players add #slot dl_tmp 1
execute if score #slot dl_tmp matches 1 run function douluo:gameplay/ring/fill_1
execute if score #slot dl_tmp matches 2 run function douluo:gameplay/ring/fill_2
execute if score #slot dl_tmp matches 3 run function douluo:gameplay/ring/fill_3
execute if score #slot dl_tmp matches 4 run function douluo:gameplay/ring/fill_4
execute if score #slot dl_tmp matches 5 run function douluo:gameplay/ring/fill_5
execute if score #slot dl_tmp matches 6 run function douluo:gameplay/ring/fill_6
execute if score #slot dl_tmp matches 7 run function douluo:gameplay/ring/fill_7
execute if score #slot dl_tmp matches 8 run function douluo:gameplay/ring/fill_8
execute if score #slot dl_tmp matches 9 run function douluo:gameplay/ring/fill_9
