scoreboard players operation #legit dl_tmp = @s dl_power
scoreboard players operation #legit dl_tmp /= #10 dl_const
execute if score #legit dl_tmp matches 10.. run scoreboard players set #legit dl_tmp 9
scoreboard players operation @s dl_rings = #legit dl_tmp
execute if score @s dl_rings matches ..8 run scoreboard players set @s dl_ring9 0
execute if score @s dl_rings matches ..7 run scoreboard players set @s dl_ring8 0
execute if score @s dl_rings matches ..6 run scoreboard players set @s dl_ring7 0
execute if score @s dl_rings matches ..5 run scoreboard players set @s dl_ring6 0
execute if score @s dl_rings matches ..4 run scoreboard players set @s dl_ring5 0
execute if score @s dl_rings matches ..3 run scoreboard players set @s dl_ring4 0
execute if score @s dl_rings matches ..2 run scoreboard players set @s dl_ring3 0
execute if score @s dl_rings matches ..1 run scoreboard players set @s dl_ring2 0
execute if score @s dl_rings matches 0 run scoreboard players set @s dl_ring1 0
scoreboard players set @s dl_exp 0
function douluo:gameplay/train/refresh
tellraw @s [{"text":"检测到旧版本异常魂环数，已按当前魂力修正为合法环数（当前 ","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_rings"},"color":"yellow"},{"text":" 环，上限 Lv.","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_cap"},"color":"yellow"},{"text":"）；每 10 级需重新吸收下一魂环突破。","italic":false,"color":"gold"}]
playsound douluo:ring_absorb master @s ~ ~ ~ 0.8 1.1
