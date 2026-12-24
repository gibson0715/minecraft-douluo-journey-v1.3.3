# v1.3.4 热修：按右键命中的 NPC 精确分支对话（临时标签 dl_click_<后缀> 由服务端写入）
execute if entity @s[tag=dl_click_bi_dong] run function douluo:gameplay/story/talk_bi_dong
execute if entity @s[tag=dl_click_tang_san] run function douluo:gameplay/story/talk_tang_san
execute if entity @s[tag=dl_click_xiao_wu] run function douluo:gameplay/story/talk_xiao_wu
execute if entity @s[tag=dl_click_dai_mubai] run function douluo:gameplay/story/talk_dai_mubai
execute if entity @s[tag=dl_click_zhu_zhuqing] run function douluo:gameplay/story/talk_zhu_zhuqing
execute if entity @s[tag=dl_click_ning_rongrong] run function douluo:gameplay/story/talk_ning_rongrong
execute if entity @s[tag=dl_click_oscar] run function douluo:gameplay/story/talk_oscar
execute if entity @s[tag=dl_click_ma_hongjun] run function douluo:gameplay/story/talk_ma_hongjun
execute if entity @s[tag=dl_click_yu_xiaogang] run function douluo:gameplay/story/talk_yu_xiaogang
execute if entity @s[tag=dl_click_tang_hao] run function douluo:gameplay/story/talk_tang_hao
execute if entity @s[tag=dl_click_bo_sai_xi] run function douluo:gameplay/story/talk_bo_sai_xi
execute if entity @s[tag=dl_click_hu_lie_na] run function douluo:gameplay/story/talk_hu_lie_na
execute if entity @s[tag=dl_click_xie_yue] run function douluo:gameplay/story/talk_xie_yue
execute if entity @s[tag=dl_click_yan] run function douluo:gameplay/story/talk_yan
execute if entity @s[tag=dl_click_qian_renxue] run function douluo:gameplay/story/talk_qian_renxue
execute if entity @s[tag=dl_click_du_gu_bo] run function douluo:gameplay/story/talk_du_gu_bo
execute if entity @s[tag=dl_click_chen_xin] run function douluo:gameplay/story/talk_chen_xin
execute if entity @s[tag=dl_click_gu_rong] run function douluo:gameplay/story/talk_gu_rong
execute if entity @s[tag=dl_click_tang_chen] run function douluo:gameplay/story/talk_tang_chen
execute if entity @s[tag=dl_click_titan_ape] run function douluo:gameplay/story/talk_titan_ape
execute if entity @s[tag=dl_click_azure_bull_python] run function douluo:gameplay/story/talk_azure_bull_python
execute if entity @s[tag=dl_click_ice_scorpion] run function douluo:gameplay/story/talk_ice_scorpion
execute if entity @s[tag=dl_click_deep_sea_whale] run function douluo:gameplay/story/talk_deep_sea_whale
execute if entity @s[tag=dl_click_shalu_guide] run function douluo:gameplay/story/talk_shalu_guide
execute if entity @s[tag=dl_click_shalu_emcee] run function douluo:gameplay/story/talk_shalu_emcee
execute if entity @s[tag=dl_click_shalu_broker] run function douluo:gameplay/story/talk_shalu_broker
execute if entity @s[tag=dl_click_tavern_bloody] run function douluo:gameplay/story/talk_tavern_bloody
execute if entity @s[tag=dl_click_shenghun_chief] run function douluo:gameplay/story/talk_chief
execute if entity @s[tag=dl_click_shenghun_courier] run function douluo:gameplay/story/talk_courier
execute if entity @s[tag=dl_click_nuoding_watchman] run function douluo:gameplay/story/talk_watchman
execute if entity @s[tag=dl_click_suotuo_storyteller] run function douluo:gameplay/story/talk_teller
execute if entity @s[tag=dl_click_shrek_gatekeeper] run function douluo:gameplay/story/talk_gatekeeper
execute if entity @s[tag=dl_click_xingdou_herbalist] run function douluo:gameplay/story/talk_herbalist
execute if entity @s[tag=dl_click_lake_warden] run function douluo:gameplay/story/talk_warden
execute if entity @s[tag=dl_click_tiandou_captain] run function douluo:gameplay/story/talk_captain
execute if entity @s[tag=dl_click_qibao_apothecary] run function douluo:gameplay/story/talk_apothecary
execute if entity @s[tag=dl_click_wuhun_archivist] run function douluo:gameplay/story/talk_archivist
execute if entity @s[tag=dl_click_pope_servant] run function douluo:gameplay/story/talk_servant
execute if entity @s[tag=dl_click_haishen_lampkeeper] run function douluo:gameplay/story/talk_lampkeeper
execute if entity @s[tag=dl_click_ice_scout] run function douluo:gameplay/story/talk_scout
execute if entity @s[tag=dl_click_shalu_spy] run function douluo:gameplay/story/talk_spy
execute if entity @s[tag=dl_click_lou_gao] run function douluo:gameplay/tangmen/talk_lou_gao
execute if entity @s[tag=dl_click_tangmen_keeper] run function douluo:gameplay/tangmen/talk_keeper
execute if entity @s[tag=dl_click_dugu_garden] run function douluo:gameplay/tangmen/talk_dugu
execute if entity @s[tag=dl_click_mat_merchant] run function douluo:gameplay/shop/talk_mat_merchant
execute if entity @s[tag=dl_click_tool_merchant] run function douluo:gameplay/shop/talk_tool_merchant
tag @s remove dl_click_bi_dong
tag @s remove dl_click_tang_san
tag @s remove dl_click_xiao_wu
tag @s remove dl_click_dai_mubai
tag @s remove dl_click_zhu_zhuqing
tag @s remove dl_click_ning_rongrong
tag @s remove dl_click_oscar
tag @s remove dl_click_ma_hongjun
tag @s remove dl_click_yu_xiaogang
tag @s remove dl_click_tang_hao
tag @s remove dl_click_bo_sai_xi
tag @s remove dl_click_hu_lie_na
tag @s remove dl_click_xie_yue
tag @s remove dl_click_yan
tag @s remove dl_click_qian_renxue
tag @s remove dl_click_du_gu_bo
tag @s remove dl_click_chen_xin
tag @s remove dl_click_gu_rong
tag @s remove dl_click_tang_chen
tag @s remove dl_click_titan_ape
tag @s remove dl_click_azure_bull_python
tag @s remove dl_click_ice_scorpion
tag @s remove dl_click_deep_sea_whale
tag @s remove dl_click_shalu_guide
tag @s remove dl_click_shalu_emcee
tag @s remove dl_click_shalu_broker
tag @s remove dl_click_tavern_bloody
tag @s remove dl_click_shenghun_chief
tag @s remove dl_click_shenghun_courier
tag @s remove dl_click_nuoding_watchman
tag @s remove dl_click_suotuo_storyteller
tag @s remove dl_click_shrek_gatekeeper
tag @s remove dl_click_xingdou_herbalist
tag @s remove dl_click_lake_warden
tag @s remove dl_click_tiandou_captain
tag @s remove dl_click_qibao_apothecary
tag @s remove dl_click_wuhun_archivist
tag @s remove dl_click_pope_servant
tag @s remove dl_click_haishen_lampkeeper
tag @s remove dl_click_ice_scout
tag @s remove dl_click_shalu_spy
tag @s remove dl_click_lou_gao
tag @s remove dl_click_tangmen_keeper
tag @s remove dl_click_dugu_garden
tag @s remove dl_click_mat_merchant
tag @s remove dl_click_tool_merchant
