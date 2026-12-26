scoreboard players operation @s dl_form_wid = @s dl_wuhun
scoreboard players set @s dl_zhen_time 300
scoreboard players set @s dl_cd_true 1200
tag @s add dl_zhen_on
advancement grant @s only douluo:gameplay/true_body
playsound douluo:true_body master @a[distance=..64] ~ ~ ~ 0.65 1.15
title @s actionbar {"text":"★ 武魂真身 · 15 秒 · 武魂普攻和直伤魂技 ×1.20","italic":false,"color":"gold","bold":true}
