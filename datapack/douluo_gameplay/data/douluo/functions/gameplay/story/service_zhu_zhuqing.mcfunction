execute if entity @s[tag=dl_gift_zhu_zhuqing] run tellraw @s {"text":"这份赠礼已经领取过了，继续你的魂师之路吧。","italic":false,"color":"gray"}
execute unless entity @s[tag=dl_gift_zhu_zhuqing] run function douluo:gameplay/story/service_zhu_zhuqing_do
