# No completion on timeout. The next visit resumes this same chunk.
function douluo:gameplay/tangmen/stream/release
scoreboard players operation #tm_resume dl_tmp = #tm_build dl_tmp
scoreboard players set #tm_build dl_tmp 0
scoreboard players set #tm_worker dl_tmp 0
tellraw @a[distance=..256] {"text":"秘境仍在凝聚，稍后将从此处继续。","color":"yellow"}
