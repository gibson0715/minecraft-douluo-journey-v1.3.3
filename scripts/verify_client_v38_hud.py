# -*- coding: utf-8 -*-
"""v38 隔离副本真机验证：QuickPlay 进入存档，等待任务指引下发，截取 HUD 与 F3 帧率，然后正常关闭。"""
import ctypes, json, os, subprocess, time
from pathlib import Path
from ctypes import wintypes
from PIL import ImageGrab

BASE = Path(r"D:\Program Files (x86)\mcAppData")
GAME = Path(r"D:\Users\32088\桌面\mc\work_gameplay\client_verify_v38")
VJ = BASE / "meta" / "versions" / "1.20.1-0.20.1" / "1.20.1-0.20.1.json"
LIB = BASE / "meta" / "libraries"
NATIVES = BASE / "meta" / "natives" / "1.20.1-0.20.1"
ASSETS = BASE / "meta" / "assets"
JAVA = BASE / "meta" / "java_versions" / "mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad" / "bin" / "javaw.exe"
OUT = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts")


def rules_allow(rules):
    if not rules:
        return True
    allow = False
    for r in rules:
        os_rule = r.get("os", {})
        if os_rule:
            name = os_rule.get("name")
            if name and name != "windows":
                continue
            if os_rule.get("arch") == "x86" and os.environ.get("PROCESSOR_ARCHITECTURE", "") not in ("x86",):
                continue
        feats = r.get("features", {})
        if feats and any(feats.values()):
            continue
        if r.get("action") == "allow":
            allow = True
        elif r.get("action") == "disallow":
            allow = False
    return allow


def build_cmd():
    d = json.loads(VJ.read_text(encoding="utf-8"))
    cp = []
    for lib in d["libraries"]:
        if not rules_allow(lib.get("rules")):
            continue
        if ":natives-" in lib.get("name", ""):
            continue
        path = lib.get("downloads", {}).get("artifact", {}).get("path")
        if not path:
            parts = lib.get("name", "").split(":")
            if len(parts) >= 3:
                extra = f"-{parts[3]}" if len(parts) > 3 else ""
                path = f"{parts[0].replace('.', '/')}/{parts[1]}/{parts[2]}/{parts[1]}-{parts[2]}{extra}.jar"
        if not path:
            continue
        full = LIB / path
        if full.exists():
            cp.append(str(full))
    game_jar = VJ.with_suffix(".jar")
    if game_jar.exists():
        cp.append(str(game_jar))
    return [
        str(JAVA), "-Xmx4G", "-XX:+UseG1GC",
        f"-Djava.library.path={NATIVES}", f"-Djna.tmpdir={NATIVES}",
        f"-Dorg.lwjgl.system.SharedLibraryExtractPath={NATIVES}",
        f"-Dio.netty.native.workdir={NATIVES}",
        "-Dminecraft.launcher.brand=Axolotl", "-Dminecraft.launcher.version=1.0",
        f"-Dlog4j.configurationFile={BASE / 'meta' / 'log_configs' / 'client-1.12.xml'}",
        "-cp", ";".join(cp), d["mainClass"],
        "--username", "Tester", "--version", "1.20.1", "--gameDir", str(GAME),
        "--assetsDir", str(ASSETS), "--assetIndex", "5",
        "--uuid", "ac2db5a7-fbde-3aca-b918-bd4b398e7dc7",
        "--accessToken", "0", "--clientId", "0", "--xuid", "0", "--userType", "legacy",
        "--versionType", "release", "--width", "1920", "--height", "1080",
        "--quickPlaySingleplayer", "斗罗大陆",
    ]


def windows_of(pid):
    user32 = ctypes.windll.user32
    rows = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        wpid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid and user32.IsWindowVisible(hwnd):
            length = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            rc = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rc))
            rows.append((hwnd, buf.value, rc.right - rc.left, rc.bottom - rc.top))
        return True
    user32.EnumWindows(cb, 0)
    return rows


def key(vk, hold=0.09):
    user32 = ctypes.windll.user32
    scan = user32.MapVirtualKeyW(vk, 0)
    user32.keybd_event(vk, scan, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, scan, 2, 0)


def grab(bbox, name):
    img = ImageGrab.grab(bbox=bbox, all_screens=True)
    p = OUT / name
    img.save(p)
    print("saved", p, img.size, bbox, flush=True)
    return p


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    logf = open(OUT / "client_verify_v38_stdout.log", "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(build_cmd(), cwd=str(GAME), stdout=logf, stderr=subprocess.STDOUT)
    print("launched pid", proc.pid, flush=True)
    t0 = time.time()
    hwnd = None
    bbox = None
    while time.time() - t0 < 260:
        time.sleep(1)
        if proc.poll() is not None:
            print("exited early", proc.returncode, flush=True)
            return
        rows = windows_of(proc.pid)
        rows = [r for r in rows if r[2] > 800 and r[3] > 500]
        if rows:
            hwnd, title, w, h = rows[0]
            user32 = ctypes.windll.user32
            pt = wintypes.POINT(); user32.ClientToScreen(hwnd, ctypes.byref(pt))
            cr = wintypes.RECT(); user32.GetClientRect(hwnd, ctypes.byref(cr))
            bbox = (pt.x, pt.y, pt.x + cr.right, pt.y + cr.bottom)
            break
    print("window", hwnd, bbox, "after", round(time.time() - t0, 1), "s", flush=True)
    if hwnd is None:
        print("NO WINDOW")
        return

    # 等待进入世界：client latest.log 出现 joined the game 且任务指引已同步（等待 12 秒稳定 + shader 编译完成）
    latest = GAME / "logs" / "latest.log"
    joined_at = None
    while time.time() - t0 < 320:
        time.sleep(2)
        if proc.poll() is not None:
            print("exited before join", proc.returncode, flush=True)
            return
        txt = ""
        if latest.exists():
            try:
                txt = latest.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                pass
        if "joined the game" in txt:
            if joined_at is None:
                joined_at = time.time()
                print("joined at", round(joined_at - t0, 1), "s", flush=True)
            if time.time() - joined_at >= 14:
                break

    # 聚焦窗口后截图 HUD（不含 F3），再开 F3 采集帧率
    ctypes.windll.user32.SetForegroundWindow(hwnd)
    time.sleep(1.5)
    grab(bbox, "ui_v38_hud_clean.png")
    grab((bbox[0], bbox[1], bbox[0] + 760, bbox[1] + 460), "ui_v38_hud_crop.png")
    key(0x72)  # F3
    time.sleep(2.0)
    grab(bbox, "ui_v38_f3.png")
    grab((bbox[0], bbox[1], bbox[0] + 960, bbox[1] + 600), "ui_v38_f3_crop.png")
    key(0x72)  # F3 off
    time.sleep(1.0)

    # 正常关闭窗口（WM_CLOSE 触发 Minecraft 保存退出）
    user32 = ctypes.windll.user32
    user32.PostMessageW(hwnd, 0x0010, 0, 0)
    for _ in range(40):
        time.sleep(1)
        if proc.poll() is not None:
            print("closed cleanly", proc.returncode, flush=True)
            break
    else:
        print("still alive, terminating", flush=True)
        proc.terminate()
        time.sleep(3)
        if proc.poll() is None:
            proc.kill()
    logf.close()


if __name__ == "__main__":
    main()