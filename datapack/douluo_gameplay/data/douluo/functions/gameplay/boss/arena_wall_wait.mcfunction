# v1303 等待 forceload 区块全部加载完成（40 tick = 2 秒）
scoreboard players remove #awall_wait dl_tmp 1
execute if score #awall_wait dl_tmp matches ..0 run scoreboard players set #awall_wait dl_tmp 0
