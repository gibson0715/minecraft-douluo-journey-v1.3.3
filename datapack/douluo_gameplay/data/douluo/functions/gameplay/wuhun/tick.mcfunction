# V1.4.1 1A：武魂状态自愈。异常残留（未开武魂却带附体/真身/器武魂标记、死亡/睡觉/旁观、未觉醒）一律自动收回。
execute as @a[tag=dl_wuhun_on] at @s unless score @s dl_awakened matches 1 run function douluo:gameplay/wuhun/off
execute as @a[tag=dl_wuhun_on] at @s if entity @s[gamemode=spectator] run function douluo:gameplay/wuhun/off
execute as @a[tag=dl_wuhun_on] at @s if entity @s[nbt={Sleeping:1b}] run function douluo:gameplay/wuhun/off
execute as @a[tag=dl_wuhun_on] at @s if entity @s[nbt={Health:0.0f}] run function douluo:gameplay/wuhun/off
execute as @a[tag=!dl_wuhun_on,tag=dl_possessing] run function douluo:gameplay/wuhun/off
execute as @a[tag=!dl_wuhun_on,tag=dl_zhen_on] run function douluo:gameplay/wuhun/off
execute as @a[tag=!dl_wuhun_on,tag=dl_weapon_on] run function douluo:gameplay/wuhun/off
execute as @a[tag=!dl_wuhun_on,scores={dl_combat=1}] at @s if entity @s[gamemode=!spectator] run function douluo:gameplay/wuhun/off
# V1.4.1 双模式：dl_combat 每秒按 dl_wuhun_on 标签自愈同步（防止异常退出导致战斗态残留或丢失）
execute as @a[tag=dl_wuhun_on] run scoreboard players set @s dl_combat 1
execute as @a[tag=!dl_wuhun_on] run scoreboard players set @s dl_combat 0
execute as @a[tag=dl_wuhun_on,gamemode=!spectator] run function douluo:gameplay/wuhun/buff
