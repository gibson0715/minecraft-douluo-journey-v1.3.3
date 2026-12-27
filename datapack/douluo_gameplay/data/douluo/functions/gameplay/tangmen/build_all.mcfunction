# Start or resume one shared construction job. Existing saves keep their built flag.
execute if score #tm_worker dl_tmp matches 1 run return 0
scoreboard players set #tm_build dl_tmp 1
execute if score #tm_resume dl_tmp matches 1..119 run scoreboard players operation #tm_build dl_tmp = #tm_resume dl_tmp
scoreboard players set #tm_resume dl_tmp 0
scoreboard players set #tm_worker dl_tmp 1
scoreboard players set #tm_owned dl_tmp 0
scoreboard players set #tm_asked dl_tmp 0
scoreboard players set #tm_wait dl_tmp 0
scoreboard players set #tm_slice dl_tmp 0
