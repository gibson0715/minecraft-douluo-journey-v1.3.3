tag @s add dl_sg_t9
scoreboard players set @s dl_seagod_p 0
execute as @s at @s in douluo:seagod_realm run tp @s 0.5 -20 7.5 180 0
title @s title {"text":"第九考 · 七情考验与神位传承","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"直面喜、怒、哀、惧、爱、恶、欲 · 重塑海神之心","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第九考·七情考验与神位传承】走入海神开启的门，以你的力量、心、灵魂以及所有的一切，直面七情幻境。","color":"aqua","italic":false}
function douluo:gameplay/seagod/trial9_show
