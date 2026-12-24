tag @s add dl_mana_init
scoreboard players operation @s dl_mana_max = @s dl_power
scoreboard players operation @s dl_mana_max *= #2 dl_const
scoreboard players add @s dl_mana_max 20
scoreboard players operation @s dl_mana = @s dl_mana_max
scoreboard players set @s dl_mana_regen 0
