execute as @a[tag=dl_wuhun_on] at @s unless score @s dl_awakened matches 1 run function douluo:gameplay/wuhun/off
# V1.4.1 双模式：dl_combat 每秒按 dl_wuhun_on 标签自愈同步（防止异常退出导致战斗态残留或丢失）
execute as @a[tag=dl_wuhun_on] run scoreboard players set @s dl_combat 1
execute as @a[tag=!dl_wuhun_on] run scoreboard players set @s dl_combat 0
execute as @a[tag=dl_wuhun_on,gamemode=!spectator] run function douluo:gameplay/wuhun/buff
