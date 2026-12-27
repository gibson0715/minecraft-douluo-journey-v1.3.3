# 琉金石刻与魂技印记

适用于 1.4.1 公开整合包和 Minecraft Java 1.20.1。将 `Douluo_Atelier.zip` 放在资源包菜单中 `Douluo_Repair.zip` 上方，确保原有 `Douluo_Gameplay.zip` 也已启用。写入 `options.txt` 时将 Atelier 排在 Repair 后面。

## 构建整合包版本

在仓库根目录执行。示例假定已将官方包的 `overrides` 解出到独立目录。上游压缩包只读，输出位置请另选。复核使用 Python 3.12.8、Pillow 12.2.0 和 NumPy 2.4.6。

```powershell
$base = "build/overrides"
$out = "build/overlay/Douluo_Atelier.zip"
python -B scripts/motion/atelier/prepare.py $out --gameplay "$base/resourcepacks/Douluo_Gameplay.zip"
python -B scripts/motion/atelier/verify_items.py $base $out
```

若仅需 59 种方块材质，可省略 `--gameplay` 与其参数。这种输出不覆盖任何物品模型。两种构建使用相同的方块材质，均不会修改光影包和设置。

## 映射与兼容范围

- 1.4.1 原有 99 条雪球模型映射保持原序。发放和返还的第五至第十魂技使用 3005–3010，原来会全部选中第四魂技。现在使用六枚独立的 64 像素印记，槽位数字按 16 像素物品栏绘制。印记颜色不代表魂环年份。第七、十槽使用带翼边框。
- 1.20.1 对模型条件按阈值匹配。额外的 3011 条目恢复原先未分配区间的选择结果。原包的 4001–4004 首领物品照常解析。上游若自行补入这六个槽位，生成器会终止并提示重新核对。
- 脚本检查同目录的 `Excalibur_V1.20.zip`。仅在其中的 `item/_generated_.json` 与已知损坏内容完全一致时，覆盖为继承标准物品模型的空父层。原包没有模型引用该辅助路径。默认未启用的 `Ashen_16x.zip` 不在修复范围内，手动启用时其 `flowering_azalea_leaves4.json` 仍含多余右括号。
- `verify_items.py` 根据原包的资源启用顺序和最高优先级的 Atelier 检查 JSON、模型选择、十张图标在两种尺寸下的像素差异，以及仓库中 160 条发放和 160 条返还函数。它是静态检查，实际装备画面还需要在游戏中验证。
