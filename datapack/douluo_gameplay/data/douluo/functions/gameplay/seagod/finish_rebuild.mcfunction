# Global second_tick is also the watchdog after reload. Never depend on a fixed chunk load delay.
execute unless data storage douluo:seagod {loading:1b} run return 0
execute unless data storage douluo:seagod page run function douluo:gameplay/seagod/begin_rebuild
execute in douluo:seagod_realm positioned 0 -20 0 run function douluo:gameplay/seagod/build_realm
execute if data storage douluo:seagod {loading:1b} run schedule function douluo:gameplay/seagod/finish_rebuild 2t replace
