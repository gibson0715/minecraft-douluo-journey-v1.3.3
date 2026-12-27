# No completion on timeout. The next visit resumes this same chunk.
function douluo:gameplay/storyline/scarlet/stream/release
scoreboard players operation #sc_resume dl_tmp = #sc_build dl_tmp
scoreboard players set #sc_build dl_tmp 0
tellraw @a[tag=dl_sc_wait] {"text":"祭坛暂未开启。请稍后再找影七，进度已保留。","color":"yellow"}
function douluo:gameplay/storyline/scarlet/stream/clear
