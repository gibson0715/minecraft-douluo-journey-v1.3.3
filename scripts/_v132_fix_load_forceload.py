p = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\load.mcfunction"
s = open(p, encoding="utf-8").read()
if "forceload remove 0 -430" not in s:
    s = s.rstrip("\n") + "\n# v132：清理地狱路可能残留的临时强加载区块（试炼中离线/崩服兜底）\nexecute in douluo:slaughter_city run forceload remove 0 -430 0 -430\nexecute in douluo:slaughter_city run forceload remove 0 -730 0 -730\nexecute in douluo:slaughter_city run forceload remove 0 -1010 0 -1010\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("load patched")
