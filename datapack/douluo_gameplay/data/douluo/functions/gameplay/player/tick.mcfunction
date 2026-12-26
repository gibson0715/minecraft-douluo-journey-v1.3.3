execute if score @s dl_cd_meditate matches 1.. run scoreboard players remove @s dl_cd_meditate 1
execute if score @s dl_cd_possess matches 1.. run scoreboard players remove @s dl_cd_possess 1
execute if score @s dl_cd_true matches 1.. run scoreboard players remove @s dl_cd_true 1
execute if score @s dl_bc0 matches 1.. run scoreboard players remove @s dl_bc0 1
execute if score @s dl_bc1 matches 1.. run scoreboard players remove @s dl_bc1 1
execute if score @s dl_bc2 matches 1.. run scoreboard players remove @s dl_bc2 1
execute if score @s dl_bc3 matches 1.. run scoreboard players remove @s dl_bc3 1
execute if score @s dl_bc4 matches 1.. run scoreboard players remove @s dl_bc4 1
execute if score @s dl_bc5 matches 1.. run scoreboard players remove @s dl_bc5 1
execute if score @s dl_cd_skill1 matches 1.. run scoreboard players remove @s dl_cd_skill1 1
execute if score @s dl_cd_skill2 matches 1.. run scoreboard players remove @s dl_cd_skill2 1
execute if score @s dl_cd_skill3 matches 1.. run scoreboard players remove @s dl_cd_skill3 1
execute if score @s dl_cd_skill4 matches 1.. run scoreboard players remove @s dl_cd_skill4 1
execute if score @s dl_cd_skill5 matches 1.. run scoreboard players remove @s dl_cd_skill5 1
execute if score @s dl_cd_skill6 matches 1.. run scoreboard players remove @s dl_cd_skill6 1
execute if score @s dl_cd_skill7 matches 1.. run scoreboard players remove @s dl_cd_skill7 1
execute if score @s dl_cd_skill8 matches 1.. run scoreboard players remove @s dl_cd_skill8 1
execute if score @s dl_cd_skill9 matches 1.. run scoreboard players remove @s dl_cd_skill9 1
execute if score @s dl_cd_skill10 matches 1.. run scoreboard players remove @s dl_cd_skill10 1
execute unless score @s dl_exp_need matches 1.. run function douluo:gameplay/train/refresh
execute unless score @s dl_exp_cfg matches 412 run function douluo:gameplay/train/refresh
execute if score @s dl_power >= @s dl_cap run function douluo:gameplay/train/refresh
execute if score @s dl_god_done matches 0 if score @s dl_cap matches 100.. run function douluo:gameplay/train/refresh
execute if score @s dl_zhen_time matches 1.. run scoreboard players remove @s dl_zhen_time 1
execute if entity @s[tag=dl_zhen_on] unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/end
scoreboard players operation @s dl_pvp_delta = @s dl_pvp_kills
scoreboard players operation @s dl_pvp_delta -= @s dl_pvp_prev
scoreboard players operation @s dl_pvp_prev = @s dl_pvp_kills
execute if score @s dl_pvp_delta matches 1.. if dimension douluo:slaughter_city run scoreboard players add @s dl_shalu_kills 1
execute if score @s dl_pvp_delta matches 1.. if biome ~ ~ ~ douluo:tiandou_arena run scoreboard players add @s dl_shalu_kills 1
scoreboard players operation @s dl_crouch_delta = @s dl_crouch
scoreboard players operation @s dl_crouch_delta -= @s dl_crouch_prev
scoreboard players operation @s dl_crouch_prev = @s dl_crouch
scoreboard players set @s dl_sneak_flag 0
execute if score @s dl_crouch_delta matches 1.. run scoreboard players set @s dl_sneak_flag 1
execute if entity @s[tag=dl_xuantian] run scoreboard players set @s dl_xtg 1
execute unless entity @s[tag=dl_xuantian] run scoreboard players set @s dl_xtg 0
execute unless entity @s[tag=dl_mana_init] run function douluo:gameplay/mana/init
execute if entity @s[tag=dl_mana_init] run function douluo:gameplay/mana/tick
function douluo:gameplay/player/extra_tick
