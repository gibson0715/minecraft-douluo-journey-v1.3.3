# v1.3.4 热修：玩家周围 64 格内同标签势力 NPC 只保留最近 1 个，清理旧存档叠加的 40+ 重复村民
tag @e[type=minecraft:villager,tag=dl_npc_binghuo_herbalist,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_binghuo_herbalist,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_gengxin_smith,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_gengxin_smith,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_haishen_attendant,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_haishen_attendant,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_hanhai_captain,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_hanhai_captain,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_haoshan_smith,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_haoshan_smith,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_jibei_hunter,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_jibei_hunter,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_notting_dean,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_notting_dean,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_qibao_steward,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_qibao_steward,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_shalu_shop,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_shalu_shop,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_shalu_warden,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_shalu_warden,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_shenghun_guide,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_shenghun_guide,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_shrek_frand,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_shrek_frand,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_soto_shrek,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_soto_shrek,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_tiandou_merchant,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_tiandou_merchant,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_wuhun_official,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_wuhun_official,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
tag @e[type=minecraft:villager,tag=dl_npc_xingdou_hunter,distance=..64,sort=nearest,limit=1] add dl_npc_keep
kill @e[type=minecraft:villager,tag=dl_npc_xingdou_hunter,tag=!dl_npc_keep,distance=..64]
tag @e[type=minecraft:villager,tag=dl_npc_keep,distance=..64] remove dl_npc_keep
