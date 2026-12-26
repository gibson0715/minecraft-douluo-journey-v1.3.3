tag @s add dl_caster
execute store result score @s dl_tmp run douluo_scene 11 10
tag @s remove dl_caster
execute if score @s dl_tmp matches 1 run playsound douluo:skill_cast player @a[distance=..32] ~ ~ ~ 0.45 1.25
execute if score @s dl_tmp matches 1 run playsound douluo:skill_poison player @a[distance=..48] ~ ~ ~ 1.15 1.0
execute if score @s dl_tmp matches 1 run advancement grant @s only douluo:gameplay/skill_first
execute if score @s dl_tmp matches 1 run title @s actionbar {"text":"◆ 神技·罗刹魔镰·修罗审判","italic":false,"color":"gold"}
