scoreboard players add #arena dl_arena_retry 1
execute if score #arena dl_arena_retry matches 8.. run function douluo:gameplay/boss/arena_abort
execute if score #arena dl_arena_retry matches ..7 run function douluo:gameplay/boss/arena_spawn_attempt
