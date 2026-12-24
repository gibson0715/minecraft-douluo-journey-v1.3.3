# V1.3.0 唐门秘境构建启动（分帧）：这里只登记进度，实际由 build_step 每 tick 执行一段 build_cNNN，避免一次执行上万条命令造成卡顿
scoreboard players set #tm_built dl_tm_built 0
scoreboard players set #tm_build dl_tmp 1
