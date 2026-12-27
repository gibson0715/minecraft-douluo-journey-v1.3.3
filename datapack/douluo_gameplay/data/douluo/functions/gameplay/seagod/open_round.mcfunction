# Associate new actors with this player and wave. Never count a disappearance as a kill.
scoreboard players add #sgRound dl_sg_run 1
scoreboard players operation @s dl_sg_run = #sgRound dl_sg_run
scoreboard players set @s dl_sg_hits 0
