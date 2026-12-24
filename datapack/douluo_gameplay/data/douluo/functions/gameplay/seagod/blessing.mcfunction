# V1.3.3 第三批：海神祝福每秒续期但延长到 7 秒（避免卡顿时闪烁），粒子改为每 5 秒一次以降低开销
effect give @s minecraft:water_breathing 7 0 true
effect give @s minecraft:night_vision 7 0 true
effect give @s minecraft:strength 7 0 true
effect give @s minecraft:resistance 7 0 true
execute if score #v1304_slow dl_tick matches 1 run particle minecraft:glow ~ ~1 ~ 0.8 1.2 0.8 0.02 4