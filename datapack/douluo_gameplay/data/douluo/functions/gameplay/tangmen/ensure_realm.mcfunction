execute unless entity @s[advancements={douluo:gameplay/tangmen/enter=true}] run advancement grant @s only douluo:gameplay/tangmen/enter
# Once per world, validate legacy saves chunk by chunk. The old completion bit alone was not reliable.
execute if score #tm_verified dl_tmp matches 2 if score #tm_ver dl_tmp matches 2 if score #tm_built dl_tm_built matches 1 run return 0
execute unless score #tm_build dl_tmp matches 1.. run function douluo:gameplay/tangmen/build_all
