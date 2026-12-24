# v27 记录魂环年份与来源魂兽（先于 unlock/announced 写入，避免被覆盖）
scoreboard players operation @s dl_ringyr7 = #ring_yr dl_tmp
scoreboard players operation @s dl_ringsp7 = #ring_sp dl_tmp
scoreboard players operation @s dl_ring7 = @s dl_tmp_q
scoreboard players set @s dl_rings 7
# v1.3.0 溢出保留：吸环不再清零修为（上限提高后自动结算升级）
function douluo:gameplay/train/refresh
function douluo:gameplay/train/resolve
advancement grant @s only douluo:gameplay/ring_7
function douluo:gameplay/ring/announced
