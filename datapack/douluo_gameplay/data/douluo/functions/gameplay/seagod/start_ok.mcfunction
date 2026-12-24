function douluo:gameplay/seagod/ensure_realm
advancement grant @s only douluo:gameplay/seagod/start
scoreboard players set @s dl_seagod 1
scoreboard players set @s dl_seagod_affinity 0
scoreboard players set @s dl_seagod_p 0
scoreboard players set @s dl_seagod_t 0
scoreboard players set @s dl_god 0
tag @s remove dl_sg_t1
tag @s remove dl_sg_t2
tag @s remove dl_sg_t3
tag @s remove dl_sg_t4
tag @s remove dl_sg_t5
tag @s remove dl_sg_t6
tag @s remove dl_sg_t7
tag @s remove dl_sg_t8
tag @s remove dl_sg_t9
tag @s remove dl_sg_t8_wait
tag @s remove dl_sg_t8_ready
tag @s remove dl_sg_t8_spawned
tag @s remove dl_sg_t4_spawned
title @s title {"text":"海 神 九 考","color":"aqua","bold":true,"italic":false}
title @s subtitle {"text":"海神岛大祭司波塞西的传承试炼","color":"gold","italic":false}
title @s times 10 70 20
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.9
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 60
tellraw @s {"text":"◈ 波塞西凝视着你：“海神大人的神位，已经等待了太久。海神九考——自此开启！”","color":"aqua","bold":true,"italic":false}
tellraw @s {"text":"海神九考共九关：海神之光、环形封锁、潮汐炼体、巅峰鲨鲸之战、挑战圣柱守护者、坚持一炷香、拔出三叉戟、九环全魂骨复活陪伴者、七情考验与神位传承。","color":"white","italic":false}
tellraw @s {"text":"每通过一考都会提升海神亲和力并给予奖励；九考圆满即可继承海神神位。已开启新的独立维度「海神领域」。","color":"gold","italic":false}
function douluo:gameplay/seagod/enter
