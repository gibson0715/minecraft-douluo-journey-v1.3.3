# 立体技能造型

运行时直接读入 `mod/src/main/resources/assets/douluoui/celestials` 下的 24 个归档。前十六组按武魂顺序编码，其余各组负责特殊造型、状态、首领、附着物和地面接触。实际绘制和粒子预算由客户端控制，不生成负责碰撞的附加实体。

## 离线重建

在仓库根目录运行。需 Python 3.12、NumPy、SciPy、Pillow 和 fast-simplification 0.2.0。按 [素材清单](../../../docs/atelier/资源来源.md) 取得八个静态 GLB，文件名用清单中链接的最后一段加 `.glb`。放入仓库外的 `../sources`，保留写权限供网格缓存使用。哈希见 `transfer.py`，原文件不纳入 Git。导入器会拒绝不同的源文件。移除过时的单项缓存后可单独重建该模型。

```powershell
python -B -X utf8 scripts/motion/celestials/bake.py --sources ../sources --out ../meshes
```

命令末尾可附加编号（例如 `3 19`）。将输出与资源目录核对。归档存储顶点、索引和材质标记。编码器验证索引、面数和每组展开后的容量，客户端使用独立的顶点布局，以免光影扩展的顶点格式改写法线和绑定信息。编辑器中的 Photon 粒子是可选的叠加层，默认关闭。
