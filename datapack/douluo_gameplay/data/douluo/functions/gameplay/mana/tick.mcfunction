scoreboard players operation @s dl_mana_max = @s dl_power
scoreboard players operation @s dl_mana_max *= #2 dl_const
scoreboard players add @s dl_mana_max 20
execute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max
execute if score @s dl_mana matches ..-1 run scoreboard players set @s dl_mana 0
execute unless score @s dl_mana < @s dl_mana_max run scoreboard players set @s dl_mana_regen 0
execute if score @s dl_mana < @s dl_mana_max run scoreboard players add @s dl_mana_regen 1
execute if score @s dl_mana_regen matches 10.. run scoreboard players add @s dl_mana 1
execute if score @s dl_mana_regen matches 10.. run scoreboard players set @s dl_mana_regen 0
execute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max
# v1.3.3 回蓝：自然 2/s + floor(等级/20)/s（20级+1 40级+2 60级+3 80级+4）
execute if score @s dl_mana < @s dl_mana_max run scoreboard players add @s dl_mana_extra 1
execute if score @s dl_mana_extra matches 20.. run scoreboard players set @s dl_mana_extra 0
execute if score @s dl_mana_extra matches 0 if score @s dl_power matches 20.. run scoreboard players add @s dl_mana 1
execute if score @s dl_mana_extra matches 0 if score @s dl_power matches 40.. run scoreboard players add @s dl_mana 1
execute if score @s dl_mana_extra matches 0 if score @s dl_power matches 60.. run scoreboard players add @s dl_mana 1
execute if score @s dl_mana_extra matches 0 if score @s dl_power matches 80.. run scoreboard players add @s dl_mana 1
execute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max
