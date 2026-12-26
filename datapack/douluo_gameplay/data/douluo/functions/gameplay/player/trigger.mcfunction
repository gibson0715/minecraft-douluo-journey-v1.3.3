execute unless score @s dl_awakened matches 1 if score @s dl_trigger matches 1 run function douluo:gameplay/awaken/choose_1
execute unless score @s dl_awakened matches 1 if score @s dl_trigger matches 2 run function douluo:gameplay/awaken/choose_2
execute unless score @s dl_awakened matches 1 if score @s dl_trigger matches 3 run function douluo:gameplay/awaken/choose_3
execute unless score @s dl_awakened matches 1 if score @s dl_trigger matches 4 run function douluo:gameplay/awaken/choose_4
execute unless score @s dl_awakened matches 1 if score @s dl_trigger matches 5 run function douluo:gameplay/awaken/choose_5
execute if score @s dl_trigger matches 10 run function douluo:gameplay/panel/use
execute if score @s dl_trigger matches 11 run function douluo:gameplay/items/give_book
execute if score @s dl_trigger matches 12 run function douluo:gameplay/items/give_awaken
execute if score @s dl_trigger matches 13 run function douluo:gameplay/help
execute if score @s dl_trigger matches 30 run function douluo:gameplay/meditate/use
execute if score @s dl_trigger matches 31 run function douluo:gameplay/wuhun/toggle
execute if score @s dl_trigger matches 41 run function douluo:gameplay/skills/cast_1
execute if score @s dl_trigger matches 42 run function douluo:gameplay/skills/cast_2
execute if score @s dl_trigger matches 43 run function douluo:gameplay/skills/cast_3
execute if score @s dl_trigger matches 44 run function douluo:gameplay/skills/cast_4
execute if score @s dl_trigger matches 45 run function douluo:gameplay/skills/cast_5
execute if score @s dl_trigger matches 46 run function douluo:gameplay/skills/cast_6
execute if score @s dl_trigger matches 47 run function douluo:gameplay/skills/cast_7
execute if score @s dl_trigger matches 48 run function douluo:gameplay/skills/cast_8
execute if score @s dl_trigger matches 49 run function douluo:gameplay/skills/cast_9
execute if score @s dl_trigger matches 50 run function douluo:gameplay/skills/cast_10
execute if score @s dl_trigger matches 14 run function douluo:gameplay/setup/npc_list
execute if score @s dl_trigger matches 51..76 run function douluo:gameplay/story/talk_dispatch
execute if score @s dl_trigger matches 80..92 run function douluo:gameplay/story/challenge_dispatch
execute if score @s dl_trigger matches 100..109 run function douluo:gameplay/story/service_dispatch
execute if score @s dl_trigger matches 110..113 run function douluo:gameplay/shalu/match_dispatch
# v35_story_begin
execute if score @s dl_trigger matches 15 run function douluo:gameplay/storyline/status
execute if score @s dl_trigger matches 120..134 run function douluo:gameplay/story/talk_dispatch
execute if score @s dl_trigger matches 200..230 run function douluo:gameplay/storyline/dispatch
# v35_story_end
# v130_tangmen_begin
execute if score @s dl_trigger matches 135..143 run function douluo:gameplay/story/talk_dispatch
# v130_tangmen_end
# v1302_shop_trigger_begin
execute if score @s dl_trigger matches 144..145 run function douluo:gameplay/story/talk_dispatch
# v1302_shop_trigger_end
# v133c_dungeon_exit_begin
execute if score @s dl_trigger matches 900 run function douluo:gameplay/dungeon/exit
# v133c_dungeon_exit_end
scoreboard players set @s dl_trigger 0
