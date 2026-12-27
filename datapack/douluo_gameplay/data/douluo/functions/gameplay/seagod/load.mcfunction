scoreboard players add @a dl_seagod 0
scoreboard players add @a dl_seagod_affinity 0
scoreboard players add @a dl_seagod_p 0
scoreboard players add @a dl_seagod_t 0
scoreboard players add @a dl_god 0
scoreboard objectives add dl_sg_run dummy
scoreboard objectives add dl_sg_hits dummy
scoreboard objectives add dl_sg_quit minecraft.custom:minecraft.leave_game
scoreboard objectives add dl_sg_dead deathCount
scoreboard objectives add dl_sg_glow dummy
execute as @a[tag=dl_sg_active] run function douluo:gameplay/seagod/reset_attempt
tag @a remove dl_sg_pulled
function douluo:gameplay/seagod/ensure_realm
