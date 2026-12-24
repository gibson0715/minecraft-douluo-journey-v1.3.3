# -*- coding: utf-8 -*-
"""隔离副本启动 1.20.1 客户端，QuickPlay 进入存档，打开 C 面板并截屏（本地 QA）。"""
import ctypes, json, os, subprocess, time
from pathlib import Path
from ctypes import wintypes
from PIL import ImageGrab

BASE = Path(r"D:\Program Files (x86)\mcAppData")
GAME = Path(r"D:\Users\32088\桌面\mc\work_gameplay\client_verify_v33")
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
        "--versionType", "release", "--width", "1600", "--height", "900",
        "--quickPlaySingleplayer", "斗罗大陆",
    ]

def find_window(pid):
    user32 = ctypes.windll.user32
    found = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        wpid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid:
            length = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if length > 0 or user32.GetWindow(hwnd, 4) == 0:
                found.append((hwnd, buf.value))
        return True
    user32.EnumWindows(cb, 0)
    return found

def grab(hwnd):
    user32 = ctypes.windll.user32
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.8)
    pt = wintypes.POINT(); user32.ClientToScreen(hwnd, ctypes.byref(pt))
    crect = wintypes.RECT(); user32.GetClientRect(hwnd, ctypes.byref(crect))
    bbox = (pt.x, pt.y, pt.x + crect.right, pt.y + crect.bottom)
    return bbox, ImageGrab.grab(bbox=bbox, all_screens=True)

def list_windows(pid):
    user32 = ctypes.windll.user32
    rows = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        wpid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid:
            cls = ctypes.create_unicode_buffer(128); user32.GetClassNameW(hwnd, cls, 128)
            length = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(length + 1); user32.GetWindowTextW(hwnd, buf, length + 1)
            rc = wintypes.RECT(); user32.GetWindowRect(hwnd, ctypes.byref(rc))
            rows.append((hwnd, cls.value, buf.value, bool(user32.IsWindowVisible(hwnd)), rc.left, rc.top, rc.right - rc.left, rc.bottom - rc.top))
        return True
    user32.EnumWindows(cb, 0)
    return rows

def key(vk, hold=0.08):
    user32 = ctypes.windll.user32
    scan = user32.MapVirtualKeyW(vk, 0)
    user32.keybd_event(vk, scan, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, scan, 2, 0)

def shot_full(name):
    img = ImageGrab.grab(all_screens=True)
    p = OUT / name; img.save(p)
    print("saved", p, img.size, flush=True)
    return p

def shot_win(hwnd, name):
    user32 = ctypes.windll.user32
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.7)
    pt = wintypes.POINT(); user32.ClientToScreen(hwnd, ctypes.byref(pt))
    cr = wintypes.RECT(); user32.GetClientRect(hwnd, ctypes.byref(cr))
    bbox = (pt.x, pt.y, pt.x + cr.right, pt.y + cr.bottom)
    img = ImageGrab.grab(bbox=bbox, all_screens=True)
    p = OUT / name; img.save(p)
    print("saved", p, img.size, bbox, flush=True)
    return p

def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    logf = open(OUT / "client_verify_v33_stdout.log", "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(build_cmd(), cwd=str(GAME), stdout=logf, stderr=subprocess.STDOUT)
    print("launched pid", proc.pid, flush=True)
    t0 = time.time(); hwnd = None
    while time.time() - t0 < 200:
        time.sleep(1)
        if proc.poll() is not None:
            print("exited early", proc.returncode, flush=True); break
        if hwnd is None:
            for h, title in find_window(proc.pid):
                if "Minecraft" in title:
                    hwnd = h; print("window:", title, flush=True); break
        if hwnd and time.time() - t0 > 55:
            break
    if not hwnd:
        print("no window", flush=True); return
    latest = GAME / "logs" / "latest.log"
    # 等资源加载完成、实验性设置确认页出现（日志出现地图缓存初始化即已到确认页附近）
    for _ in range(180):
        time.sleep(1)
        try:
            txt = latest.read_text(encoding="utf-8", errors="replace")
            if "New world map region cache hash code" in txt:
                break
        except Exception:
            pass
    time.sleep(5)
    user32 = ctypes.windll.user32
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.8)
    pt = wintypes.POINT(); user32.ClientToScreen(hwnd, ctypes.byref(pt))
    cr = wintypes.RECT(); user32.GetClientRect(hwnd, ctypes.byref(cr))
    # 点击实验性设置确认页右侧“我知道我在做什么！”（窗口模式下按钮位于 70%, 60.6%）
    cx = pt.x + int(cr.right * 0.700)
    cy = pt.y + int(cr.bottom * 0.606)
    user32.SetCursorPos(cx, cy); time.sleep(0.25)
    for _ in range(2):
        user32.mouse_event(2, 0, 0, 0, 0); time.sleep(0.09)
        user32.mouse_event(4, 0, 0, 0, 0); time.sleep(0.45)
    print("clicked confirm at", cx, cy, "client", cr.right, cr.bottom, flush=True)
    time.sleep(5)
    pconf = shot_win(hwnd, "ui_v33_after_confirm.png")
    # 等待集成服务器启动（日志出现 Started 10 worker threads）
    started = False
    for _ in range(160):
        time.sleep(1)
        try:
            txt = latest.read_text(encoding="utf-8", errors="replace")
            if "Started 10 worker threads" in txt:
                started = True
                break
        except Exception:
            pass
    print("server threads started:", started, "elapsed", round(time.time() - t0, 1), flush=True)
    if not started:
        # 再点一次确认按钮
        user32.SetCursorPos(cx, cy); time.sleep(0.2)
        user32.mouse_event(2, 0, 0, 0, 0); time.sleep(0.09); user32.mouse_event(4, 0, 0, 0, 0)
        for _ in range(120):
            time.sleep(1)
            txt = latest.read_text(encoding="utf-8", errors="replace")
            if "Started 10 worker threads" in txt:
                started = True
                break
        print("retry server threads started:", started, "elapsed", round(time.time() - t0, 1), flush=True)
    joined = False
    for _ in range(90):
        time.sleep(1)
        try:
            txt = latest.read_text(encoding="utf-8", errors="replace")
            if "logged in with entity id" in txt or "Tester joined the game" in txt:
                joined = True
                break
        except Exception:
            pass
    print("client joined:", joined, "elapsed", round(time.time() - t0, 1), flush=True)
    time.sleep(8)
    for row in list_windows(proc.pid):
        print("WIN", row, flush=True)
    # 重新定位游戏主窗口（GLFW30 且可见）
    for row in list_windows(proc.pid):
        if row[1] == "GLFW30" and row[3]:
            hwnd = row[0]; break
    shot_win(hwnd, "ui_v33_before_c.png")
    # 点击窗口内空白处确保游戏窗口处于激活/输入焦点
    user32 = ctypes.windll.user32
    user32.SetForegroundWindow(hwnd); user32.BringWindowToTop(hwnd); time.sleep(0.4)
    pt = wintypes.POINT(); user32.ClientToScreen(hwnd, ctypes.byref(pt))
    cr = wintypes.RECT(); user32.GetClientRect(hwnd, ctypes.byref(cr))
    user32.SetCursorPos(pt.x + int(cr.right * 0.5), pt.y + int(cr.bottom * 0.15)); time.sleep(0.2)
    user32.mouse_event(2, 0, 0, 0, 0); time.sleep(0.08); user32.mouse_event(4, 0, 0, 0, 0)
    time.sleep(0.5)
    key(0x43, hold=0.18)  # 打开魂师/魂技面板 C
    time.sleep(2.5)
    shot_win(hwnd, "ui_v33_c_panel.png")
    # 再按一次 C 关闭面板并截一张对照
    key(0x43); time.sleep(0.8)
    shot_win(hwnd, "ui_v33_after_c_close.png")
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
    logf.close()
    try:
        lines = latest.read_text(encoding="utf-8", errors="replace").splitlines()
        print("--- latest.log tail ---")
        print("\n".join(lines[-12:]))
    except Exception as e:
        print("log tail err", e)

if __name__ == "__main__":
    main()