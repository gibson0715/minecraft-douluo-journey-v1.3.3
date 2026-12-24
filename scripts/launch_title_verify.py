# -*- coding: utf-8 -*-
"""直接启动正式实例客户端到标题页并截屏，验证 Douluo_Title 资源包真实生效（仅本地 QA）。"""
import ctypes, json, os, subprocess, sys, time
from pathlib import Path
from ctypes import wintypes
from PIL import ImageGrab

BASE = Path(r"D:\Program Files (x86)\mcAppData")
GAME = BASE / "profiles" / "斗罗大陆"
VJ = BASE / "meta" / "versions" / "1.20.1-0.20.1" / "1.20.1-0.20.1.json"
LIB = BASE / "meta" / "libraries"
NATIVES = BASE / "meta" / "natives" / "1.20.1-0.20.1"
ASSETS = BASE / "meta" / "assets"
JAVA = BASE / "meta" / "java_versions" / "mojang-java-runtime-gamma-windows-x64-5d9c7ff216ad" / "bin" / "javaw.exe"
LOG = Path(r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\title\launch_title_verify.log")
SHOT = Path(r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\title\real_title_screenshot.png")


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
    missing = []
    for lib in d["libraries"]:
        name = lib.get("name", "")
        if not rules_allow(lib.get("rules")):
            continue
        if ":natives-" in name:
            continue
        path = lib.get("downloads", {}).get("artifact", {}).get("path")
        if not path:
            parts = name.split(":")
            if len(parts) >= 3:
                group, art, ver = parts[0], parts[1], parts[2]
                extra = f"-{parts[3]}" if len(parts) > 3 else ""
                path = f"{group.replace('.', '/')}/{art}/{ver}/{art}-{ver}{extra}.jar"
        if not path:
            continue
        full = LIB / path
        if full.exists():
            cp.append(str(full))
        else:
            missing.append(path)
    game_jar = VJ.with_suffix(".jar")
    if game_jar.exists():
        cp.append(str(game_jar))
    print("classpath jars:", len(cp), "missing:", missing[:5], "total missing:", len(missing), flush=True)
    cmd = [
        str(JAVA),
        "-Xmx4G", "-XX:+UseG1GC",
        f"-Djava.library.path={NATIVES}",
        f"-Djna.tmpdir={NATIVES}",
        f"-Dorg.lwjgl.system.SharedLibraryExtractPath={NATIVES}",
        f"-Dio.netty.native.workdir={NATIVES}",
        "-Dminecraft.launcher.brand=Axolotl",
        "-Dminecraft.launcher.version=1.0",
        f"-Dlog4j.configurationFile={BASE / 'meta' / 'log_configs' / 'client-1.12.xml'}",
        "-cp", ";".join(cp),
        d["mainClass"],
        "--username", "Tester",
        "--version", "1.20.1",
        "--gameDir", str(GAME),
        "--assetsDir", str(ASSETS),
        "--assetIndex", "5",
        "--uuid", "00000000000040008000000000000001",
        "--accessToken", "0",
        "--clientId", "0",
        "--xuid", "0",
        "--userType", "legacy",
        "--versionType", "release",
        "--width", "1600",
        "--height", "900",
    ]
    return cmd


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
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    time.sleep(1.2)
    pt = wintypes.POINT()
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    crect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(crect))
    bbox = (pt.x, pt.y, pt.x + crect.right, pt.y + crect.bottom)
    img = ImageGrab.grab(bbox=bbox, all_screens=True)
    return bbox, img


def is_mojang_splash(img):
    """采样判断是否还是红底 MOJANG 启动画面。"""
    small = img.convert("RGB").resize((64, 36))
    px = list(small.getdata())
    red = 0
    for r, g, b in px:
        if r > 170 and g < 110 and b < 110 and (r - g) > 80:
            red += 1
    return red / len(px) > 0.45


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    cmd = build_cmd()
    logf = open(LOG, "w", encoding="utf-8", errors="replace")
    proc = subprocess.Popen(cmd, cwd=str(GAME), stdout=logf, stderr=subprocess.STDOUT)
    print("launched pid", proc.pid, flush=True)
    t0 = time.time()
    hwnd = None
    done = False
    last_grab = 0.0
    while time.time() - t0 < 200:
        time.sleep(1.0)
        if proc.poll() is not None:
            print("process exited early rc=", proc.returncode, flush=True)
            break
        if hwnd is None:
            wins = find_window(proc.pid)
            for h, title in wins:
                if "Minecraft" in title:
                    hwnd = h
                    print("window:", title, flush=True)
                    break
        elapsed = time.time() - t0
        if hwnd is not None and elapsed > 45 and elapsed - last_grab >= 7:
            last_grab = elapsed
            try:
                bbox, img = grab(hwnd)
                splash = is_mojang_splash(img)
                print(f"t={elapsed:.0f}s bbox={bbox} size={img.size} mojang_splash={splash}", flush=True)
                if not splash:
                    img.save(SHOT)
                    print("captured", SHOT, flush=True)
                    done = True
                    break
            except Exception as e:
                print("grab error:", e, flush=True)
    if not done:
        print("FAILED to capture title screen; rc=", proc.poll(), flush=True)
        try:
            txt = LOG.read_text(encoding="utf-8", errors="replace")
            print("\n".join(txt.splitlines()[-20:])[:3000])
        except Exception as e:
            print("log read err", e)
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()
    logf.close()
    print("done", flush=True)


if __name__ == "__main__":
    main()