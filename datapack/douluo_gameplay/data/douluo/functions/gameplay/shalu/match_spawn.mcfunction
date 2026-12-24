scoreboard players operation #shalu_tier dl_arena_busy = #shalu_pick dl_tmp
# v132 地狱场主截杀：待触发的截杀会顶替本次对手档位（4/5/6）
execute if score @s dl_shalu_ambush matches 4.. run scoreboard players operation #shalu_tier dl_arena_busy = @s dl_shalu_ambush
tag @s add dl_shalu_fighting
execute if score #shalu_pick dl_tmp matches 1 run tellraw @s {"text":"司仪：“初级对手·血奴已入场，击败他证明你有活下去的资格！”","italic":false,"color":"green"}
execute if score #shalu_pick dl_tmp matches 2 run tellraw @s {"text":"司仪：“中级对手·血斗士已入场，小心他的重剑！”","italic":false,"color":"yellow"}
execute if score #shalu_pick dl_tmp matches 3 run tellraw @s {"text":"司仪：“高级对手·血修罗已入场——要么杀了他，要么死在这里！”","italic":false,"color":"red"}
execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 1 run function douluo:gameplay/shalu/spawn_t1
execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 2 run function douluo:gameplay/shalu/spawn_t2
execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 3 run function douluo:gameplay/shalu/spawn_t3
execute if score #shalu_tier dl_arena_busy matches 4 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"司仪猛然退后：“今、今日不一般……『地狱场主』亲自下场了！”","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 5 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"司仪脸色惨白：“『地狱场主』再度降临……快跑啊！”","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 6 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"血月骤亮——终焉的『地狱场主』亲临杀戮场，这一战注定血染全场！","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 4 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb1
execute if score #shalu_tier dl_arena_busy matches 5 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb2
execute if score #shalu_tier dl_arena_busy matches 6 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb3
execute in douluo:slaughter_city positioned 0.5 40 8.5 run playsound douluo:true_body master @a[distance=..120] ~ ~ ~ 0.9 0.9
title @s title {"text":"地 狱 杀 戮 场","italic":false,"color":"dark_red","bold":true}
title @s subtitle {"text":"击败场地中心的对手 · 赢得百胜","italic":false,"color":"gold"}
title @s times 6 30 10
execute if score @s dl_shalu_ambush matches 4.. run scoreboard players set @s dl_shalu_ambush 0
scoreboard players set #shalu_pick dl_tmp 0
