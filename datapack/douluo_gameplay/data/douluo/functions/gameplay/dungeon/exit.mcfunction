# V1.3.3 第三批：客户端右侧「离开副本」按钮 / L 键 / ESC 菜单按钮统一入口（/trigger dl_trigger set 900）
execute if dimension douluo:boss_arena run function douluo:gameplay/dungeon/exit_boss
execute if dimension douluo:seagod_realm run function douluo:gameplay/dungeon/exit_seagod
execute if dimension douluo:tangmen_realm run function douluo:gameplay/tangmen/leave_realm
execute if dimension douluo:slaughter_city run function douluo:shalu/leave
execute if dimension douluo:scarlet_altar run function douluo:gameplay/storyline/scarlet/exit_scarlet
execute if dimension douluo:god_realm run function douluo:gameplay/dungeon/exit_god_realm
