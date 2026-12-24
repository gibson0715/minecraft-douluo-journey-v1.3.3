# v1.3.0 战力平衡：魂环生命被动档位改由 GrowthManager 以持久最大生命修饰符实现（1~3 环 +4、4~6 环 +8、7~8 环 +12、9 环 +16）
# 注意：不要再用 health_boost 给魂环加最大生命——每秒续时会触发原版移除钳制，导致血条反复回血回不满
effect give @a[scores={dl_bone=1..}] minecraft:resistance 4 0 true
effect give @a[scores={dl_bone=1..}] minecraft:strength 4 0 true