# -*- coding: utf-8 -*-
import subprocess, threading, time
from pathlib import Path

SRV = Path(r"D:\Users\32088\桌面\mc\work_gameplay\server_test")
JAVA = r"D:\Program Files (x86)\mcAppData\meta\java_versions\mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad\bin\java.exe"
lines = []


def main():
    p = subprocess.Popen([JAVA, "-Xmx2G", "-jar", "fabric-server-launch.jar", "nogui"], cwd=str(SRV),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="gbk", errors="replace", bufsize=1)

    def reader():
        for line in p.stdout:
            lines.append(line.rstrip("\n"))
    threading.Thread(target=reader, daemon=True).start()
    t0 = time.time()
    while time.time() - t0 < 240 and not any("Done (" in l for l in lines):
        time.sleep(0.5)
    print("started in", round(time.time() - t0, 1), "s")
    time.sleep(5)

    def send(cmd, wait=0.6):
        idx = len(lines)
        p.stdin.write(cmd + "\n")
        p.stdin.flush()
        time.sleep(wait)
        out = lines[idx:]
        print(">>>", cmd)
        for l in out[:5]:
            print("   |", l[:240])
        return out

    send("player v37bot spawn", 2.5)
    send("gamemode creative v37bot", 0.5)
    send("execute in douluo:tangmen_realm run tp v37bot 0.5 -16 24.5", 0.8)
    time.sleep(12)
    send("execute in douluo:tangmen_realm if block -56 40 -74 minecraft:chiseled_polished_blackstone run say CHK_CHISELED40")
    send("execute in douluo:tangmen_realm if block -56 43 -74 minecraft:chiseled_polished_blackstone run say CHK_CHISELED43")
    send("execute in douluo:tangmen_realm if block -56 40 -74 minecraft:polished_blackstone run say CHK_POL40")
    send("execute in douluo:tangmen_realm if block -56 40 -74 minecraft:polished_blackstone_bricks run say CHK_BRICKS40")
    send("execute in douluo:tangmen_realm if block -56 40 -74 minecraft:air run say CHK_AIR40")
    send("execute in douluo:tangmen_realm if block -56 43 -74 minecraft:polished_blackstone run say CHK_POL43")
    send("execute in douluo:tangmen_realm if block -56 43 -74 minecraft:air run say CHK_AIR43")
    send("execute in douluo:tangmen_realm if block -56 -13 -74 minecraft:polished_blackstone_bricks run say CHK_LOW")
    send("execute in douluo:tangmen_realm run forceload query -56 -74", 0.6)
    send("scoreboard players get #tm_build dl_tmp", 0.5)
    send("scoreboard players get #tm_built dl_tm_built", 0.5)
    send("scoreboard players get #tm_ver dl_tmp", 0.5)
    p.stdin.write("stop\n")
    p.stdin.flush()
    try:
        p.wait(timeout=25)
    except Exception:
        p.kill()


if __name__ == "__main__":
    main()