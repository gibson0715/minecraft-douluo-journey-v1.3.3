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
