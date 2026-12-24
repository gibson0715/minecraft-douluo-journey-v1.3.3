# v1.3.0 溢出保留：达到当前魂力上限时修为不再清零 / 丢弃，照常累计，吸收魂环提高上限后自动结算升级
function douluo:gameplay/train/refresh
scoreboard players operation @s dl_exp += #gain dl_tmp2
function douluo:gameplay/train/resolve
