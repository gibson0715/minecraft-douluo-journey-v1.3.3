scoreboard players add #tick dl_tick 1
scoreboard players enable @a dl_trigger
execute as @a unless score @s dl_joined matches 1 run function douluo:gameplay/player/first_join
execute as @a at @s run function douluo:gameplay/player/tick
execute as @a[scores={dl_trigger=1..999}] at @s run function douluo:gameplay/player/trigger
execute as @a[scores={dl_rc=1..}] at @s run function douluo:gameplay/items/right_click
execute if score #tick dl_tick matches 5 run function douluo:gameplay/god/trial_tick_all
execute if score #tick dl_tick matches 10 run function douluo:gameplay/god/trial_tick_all
execute if score #tick dl_tick matches 15 run function douluo:gameplay/god/trial_tick_all
execute if score #tick dl_tick matches 20.. run function douluo:gameplay/global/second_tick
function douluo:gameplay/models_tick
execute if score #tick dl_tick matches 10 run function douluo:gameplay/wuhun/cleanup
execute if score #arena dl_arena_busy matches 0 run scoreboard players set #arena dl_arena_stage 0
execute if score #arena dl_arena_busy matches 1 run function douluo:gameplay/boss/arena_tick
scoreboard players add #v17_dedupe dl_tick 1
execute if score #v17_dedupe dl_tick matches 40 run function douluo:gameplay/story/dedupe_v17_apply
execute if score #v17_dedupe dl_tick matches 80 run function douluo:gameplay/story/dedupe_v17_apply
execute if score #v17_dedupe dl_tick matches 120 run function douluo:gameplay/story/dedupe_v17_apply
execute if score #v17_dedupe dl_tick matches 160 run function douluo:gameplay/story/dedupe_v17_unload
# v130_tangmen_build_begin
execute if score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_step
# v130_tangmen_build_end
# v1301_arena_wall_begin
execute if score #awall dl_tmp matches 1.. if score #awall_wait dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_wait
execute if score #awall dl_tmp matches 1.. unless score #awall_wait dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_step
execute in douluo:boss_arena positioned 0 26 0 if entity @a[distance=..150] unless score #awall dl_tmp matches 1.. unless score #awall_done dl_tmp matches 1.. run function douluo:gameplay/boss/arena_wall_start
# v1301_arena_wall_end
