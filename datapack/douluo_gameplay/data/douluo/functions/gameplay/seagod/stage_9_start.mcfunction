tag @s add dl_sg_active
tag @s add dl_sg_fresh
tag @s add dl_sg_t9
scoreboard players set @s dl_seagod_p 0
execute as @s at @s in douluo:seagod_realm run tp @s -162.5 -20.0 -45.5 -90.0 0
title @s title {"text":"第九考 · 七情考验与神位传承","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"第九岛 · 依次穿过喜·怒·哀·惧·爱·恶·欲七重心门","color":"gold","italic":false}
title @s times 8 55 16
tellraw @s {"text":"【第九考·七情考验与神位传承】第九岛。七座心门横列于前，沿着心门依次前行，直面每一情而不迷失，七门尽过即得海神传承。","color":"aqua","italic":false}
