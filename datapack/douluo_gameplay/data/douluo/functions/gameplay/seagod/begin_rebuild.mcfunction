# Keep the current page and ticket receipt across reloads. Upgrade interrupted pre-141 builds.
execute if data storage douluo:seagod {loading:1b} if data storage douluo:seagod page run return 0
data remove storage douluo:seagod built
data modify storage douluo:seagod loading set value 1b
data modify storage douluo:seagod page set value -2
scoreboard players set #sgStrip dl_tick 0
scoreboard players set #sgWait dl_tick 0
schedule function douluo:gameplay/seagod/finish_rebuild 2t replace
