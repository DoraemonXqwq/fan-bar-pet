"""梵 · 桌宠 (Fan Desktop Pet)

纯标准库实现（ctypes + Win32 分层窗口），逐像素透明、置顶、可拖动。
动画全部来自游戏内的真实序列（敬酒 / 打盹 / 两套表情），外加程序化呼吸。
"""
import ctypes
import json
import os
import random
import sys
import time
from ctypes import wintypes

APP_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
if getattr(sys, "frozen", False):
    ASSETS = os.path.join(getattr(sys, "_MEIPASS", APP_DIR), "assets")
SETTINGS = os.path.join(APP_DIR, "settings.json")

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

try:
    import winsound
except ImportError:
    winsound = None

WS_POPUP = 0x80000000
WS_EX_LAYERED = 0x00080000
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TRANSPARENT = 0x00000020

WM_DESTROY = 0x0002
WM_TIMER = 0x0113
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_MOUSEMOVE = 0x0200
WM_RBUTTONUP = 0x0205
WM_COMMAND = 0x0111
WM_CLOSE = 0x0010

CS_DBLCLKS = 0x0008
SW_SHOWNOACTIVATE = 4
ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01
IDC_ARROW = 32512
SPI_GETWORKAREA = 0x0030

user32.DefWindowProcW.restype = ctypes.c_ssize_t
user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [("style", wintypes.UINT), ("lpfnWndProc", WNDPROC),
                ("cbClsExtra", ctypes.c_int), ("cbWndExtra", ctypes.c_int),
                ("hInstance", wintypes.HINSTANCE), ("hIcon", wintypes.HICON),
                ("hCursor", wintypes.HANDLE), ("hbrBackground", wintypes.HBRUSH),
                ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR)]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD),
                ("biCompression", wintypes.DWORD), ("biSizeImage", wintypes.DWORD),
                ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]


class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [("BlendOp", ctypes.c_ubyte), ("BlendFlags", ctypes.c_ubyte),
                ("SourceConstantAlpha", ctypes.c_ubyte), ("AlphaFormat", ctypes.c_ubyte)]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class SIZE(ctypes.Structure):
    _fields_ = [("cx", wintypes.LONG), ("cy", wintypes.LONG)]


class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]


user32.UpdateLayeredWindow.argtypes = [
    wintypes.HWND, wintypes.HDC, ctypes.POINTER(POINT), ctypes.POINTER(SIZE),
    wintypes.HDC, ctypes.POINTER(POINT), wintypes.COLORREF,
    ctypes.POINTER(BLENDFUNCTION), wintypes.DWORD]
user32.CreateWindowExW.restype = wintypes.HWND
user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                   wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                   ctypes.c_int, wintypes.HWND, wintypes.HMENU,
                                   wintypes.HINSTANCE, wintypes.LPVOID]
gdi32.CreateDIBSection.restype = wintypes.HBITMAP
gdi32.CreateDIBSection.argtypes = [wintypes.HDC, ctypes.POINTER(BITMAPINFO), wintypes.UINT,
                                   ctypes.POINTER(ctypes.c_void_p), wintypes.HANDLE, wintypes.DWORD]
user32.GetDC.restype = wintypes.HDC
user32.GetDC.argtypes = [wintypes.HWND]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]


class Sprite:
    def __init__(self, w, h):
        self.w, self.h = w, h
        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = w
        bmi.bmiHeader.biHeight = -h
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0
        self.bits = ctypes.c_void_p()
        self.hdc = gdi32.CreateCompatibleDC(None)
        self.hbmp = gdi32.CreateDIBSection(self.hdc, ctypes.byref(bmi), 0,
                                           ctypes.byref(self.bits), None, 0)
        gdi32.SelectObject(self.hdc, self.hbmp)
        self.size = w * h * 4

    def blit(self, data):
        ctypes.memmove(self.bits, data, min(len(data), self.size))


class View:
    def __init__(self, name, data, fps, loop):
        self.name = name
        self.frames = []
        for fr in data["frames"]:
            with open(os.path.join(ASSETS, fr), "rb") as f:
                self.frames.append(f.read())
        self.w, self.h = data["w"], data["h"]
        self.fps = fps
        self.loop = loop
        self.sprite = Sprite(self.w, self.h)
        self.sprite.blit(self.frames[0])


class Pet:
    IDLE_BEFORE_SLEEP = float(os.environ.get("FANPET_IDLE_SLEEP", "180"))
    # (动作视图, 语音分类, 权重)
    ACTIONS = (("cheer", "cheer", 3), ("hooray", "cheer", 2), ("lean", "greet", 2),
               ("sip", "click", 2), ("nod", "click", 2), ("turn", "win", 1), ("shy", "talk", 1))
    IDLE_ACTIONS = ("fidget", "nod", "sip", "fidget", "lean")

    def __init__(self):
        with open(os.path.join(ASSETS, "meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
        self.meta = meta
        self.settings = self.load_settings()
        self.views = {}
        for name, data in meta["views"].items():
            self.views[name] = View(name, data, data["fps"], data["loop"])
        self.bubbles = []
        for b in meta["bubbles"]:
            with open(os.path.join(ASSETS, b["file"]), "rb") as f:
                self.bubbles.append((b["text"], f.read(), b["w"], b["h"]))
        self.voices = meta.get("voices", {})
        self.muted = bool(self.settings.get("muted", False))
        self.talk_enabled = bool(self.settings.get("talk_enabled", True))

        self.view = self.views["idle"]
        self.view_name = "idle"
        self.frame_idx = 0
        self.frame_acc = 0.0
        self.revert_at = 0.0
        self.revert_to = None
        self.last_tick = time.time()

        self.dragging = False
        self.drag_origin = (0, 0)
        self.drag_moved = 0
        self.hop_until = 0.0
        self.bubble_until = 0.0
        self.bubble_pos = (0, 0)
        self.bubble_sprite = None
        self.bubble_size = (0, 0)
        self.last_interaction = time.time()
        self.next_idle_talk = time.time() + random.uniform(50, 110)
        self.next_idle_action = time.time() + random.uniform(6, 14)
        self.last_action = None
        self.sleeping = False

        self.hinst = kernel32.GetModuleHandleW(None)
        self.wndproc_ref = WNDPROC(self.wndproc)
        wc = WNDCLASSW()
        wc.style = CS_DBLCLKS
        wc.lpfnWndProc = self.wndproc_ref
        wc.hInstance = self.hinst
        wc.hCursor = user32.LoadCursorW(None, ctypes.c_void_p(IDC_ARROW))
        wc.lpszClassName = "FanPetWnd"
        if not user32.RegisterClassW(ctypes.byref(wc)):
            err = ctypes.get_last_error()
            if err != 1410:
                raise ctypes.WinError(err)

        wa = RECT()
        user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(wa), 0)
        if wa.right <= wa.left:
            wa = RECT(0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))
        self.work = wa
        self.cx = int(self.settings.get("cx", self.settings.get("x", -1)))
        self.top = int(self.settings.get("top", self.settings.get("y", -1)))
        if self.cx < 0 or self.top < 0:
            self.cx = wa.right - self.views["idle"].w // 2 - 80
            self.top = wa.bottom - self.views["idle"].h
        self.clamp()

        self.hwnd = self.create_window(self.cx, self.top, self.view.w, self.view.h,
                                       WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW, "梵")
        self.bubble_hwnd = self.create_window(self.cx, self.top, 10, 10,
                                              WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_TRANSPARENT, "梵")
        user32.ShowWindow(self.hwnd, SW_SHOWNOACTIVATE)
        self.render()
        user32.SetTimer(self.hwnd, 1, 33, None)

    # ------------------------------------------------------------- settings
    def load_settings(self):
        try:
            with open(SETTINGS, encoding="utf-8-sig") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_settings(self):
        try:
            with open(SETTINGS, "w", encoding="utf-8") as f:
                json.dump({"cx": self.cx, "top": self.top, "muted": self.muted,
                           "talk_enabled": self.talk_enabled}, f, ensure_ascii=False, indent=1)
        except Exception:
            pass

    # --------------------------------------------------------------- window
    def create_window(self, x, y, w, h, exstyle, title):
        hwnd = user32.CreateWindowExW(exstyle, "FanPetWnd", title, WS_POPUP, x, y, w, h,
                                      None, None, self.hinst, None)
        if not hwnd:
            raise ctypes.WinError(ctypes.get_last_error())
        return hwnd

    def present(self, hwnd, sprite, x, y):
        screen = user32.GetDC(None)
        dst = POINT(x, y)
        size = SIZE(sprite.w, sprite.h)
        src = POINT(0, 0)
        blend = BLENDFUNCTION(AC_SRC_OVER, 0, 255, AC_SRC_ALPHA)
        user32.UpdateLayeredWindow(hwnd, screen, ctypes.byref(dst), ctypes.byref(size),
                                   sprite.hdc, ctypes.byref(src), 0, ctypes.byref(blend), ULW_ALPHA)
        user32.ReleaseDC(None, screen)

    def render(self):
        x = self.cx - self.view.w // 2
        self.present(self.hwnd, self.view.sprite, x, self.top)

    def clamp(self):
        w = self.views["idle"].w
        h = self.views["idle"].h
        self.cx = max(w // 3, min(self.cx, self.work.right - w // 3))
        self.top = max(4, min(self.top, self.work.bottom - h // 2))

    # ---------------------------------------------------------------- views
    def set_view(self, name, revert_after=None, revert_to="idle"):
        if name not in self.views:
            return
        self.view = self.views[name]
        self.view_name = name
        self.frame_idx = 0
        self.frame_acc = 0.0
        self.view.sprite.blit(self.view.frames[0])
        self.revert_to = revert_to if revert_after else None
        self.revert_at = time.time() + revert_after if revert_after else 0.0
        self.render()

    def play_once(self, name, then="idle"):
        hold = float(os.environ.get("FANPET_HOLD", "0"))
        self.set_view(name, revert_after=max(0.35, len(self.views[name].frames) / self.views[name].fps) + hold, revert_to=then)

    # ---------------------------------------------------------------- sound
    def play(self, key, force=False):
        if self.muted and not force:
            return
        pool = self.voices.get(key) or self.voices.get("click")
        if not pool or winsound is None:
            return
        try:
            winsound.PlaySound(os.path.join(ASSETS, "voices", random.choice(pool)),
                               winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:
            pass

    # ---------------------------------------------------------------- bubble
    def say(self, seconds=3.2):
        if not self.bubbles:
            return
        _text, data, w, h = random.choice(self.bubbles)
        if self.bubble_sprite is None or self.bubble_size != (w, h):
            self.bubble_sprite = Sprite(w, h)
            self.bubble_size = (w, h)
        self.bubble_sprite.blit(data)
        bx = self.cx - w // 2
        by = self.top - h + 30
        bx = max(4, min(bx, self.work.right - w - 4))
        by = max(4, by)
        self.present(self.bubble_hwnd, self.bubble_sprite, bx, by)
        user32.ShowWindow(self.bubble_hwnd, SW_SHOWNOACTIVATE)
        self.bubble_pos = (bx, by)
        self.bubble_until = time.time() + seconds

    def hide_bubble(self):
        user32.ShowWindow(self.bubble_hwnd, 0)
        self.bubble_until = 0.0

    # ---------------------------------------------------------------- events
    def touch(self):
        self.last_interaction = time.time()
        self.next_idle_talk = time.time() + random.uniform(70, 160)
        if self.sleeping:
            self.sleeping = False
            self.set_view("idle")

    def pick_action(self):
        pool = [a for a in self.ACTIONS if a[0] != self.last_action] or list(self.ACTIONS)
        total = sum(a[2] for a in pool)
        r = random.uniform(0, total)
        acc = 0.0
        for a in pool:
            acc += a[2]
            if r <= acc:
                self.last_action = a[0]
                return a[0], a[1]
        self.last_action = pool[-1][0]
        return pool[-1][0], pool[-1][1]

    def on_click(self):
        if self.sleeping:
            self.sleeping = False
            self.set_view("idle")
            self.play("greet")
            self.say(3.0)
            self.touch()
            return
        action, voice = self.pick_action()
        self.play(voice)
        self.say(3.0)
        self.play_once(action)
        self.touch()

    def on_double(self):
        self.play_once("cheer")
        self.play(random.choice(["cheer", "win"]))
        self.say(3.2)
        self.touch()

    def tick(self):
        now = time.time()
        dt = now - self.last_tick
        self.last_tick = now

        if self.revert_at and now >= self.revert_at and self.revert_to:
            self.set_view(self.revert_to)
            self.revert_at = 0.0

        step = self.view.fps
        self.frame_acc += dt * step
        if self.frame_acc >= 1.0:
            advance = int(self.frame_acc)
            self.frame_acc -= advance
            self.frame_idx += advance
            if self.frame_idx >= len(self.view.frames):
                if self.view.loop:
                    self.frame_idx %= len(self.view.frames)
                else:
                    self.frame_idx = len(self.view.frames) - 1
            self.view.sprite.blit(self.view.frames[self.frame_idx])

        if not self.dragging:
            self.render()

        if self.bubble_until and now > self.bubble_until:
            self.hide_bubble()

        # 闲着自己动一动（不配音，纯动作）
        if (not self.sleeping and not self.dragging and not self.revert_at
                and now > self.next_idle_action):
            self.next_idle_action = now + random.uniform(13, 26)
            self.play_once(random.choice(self.IDLE_ACTIONS))

        if not self.sleeping and self.talk_enabled and now > self.next_idle_talk and not self.dragging:
            self.next_idle_talk = now + random.uniform(100, 210)
            if random.random() < 0.55:
                self.say(3.2)
                self.play("talk")

        if (not self.sleeping and not self.dragging and now - self.last_interaction > self.IDLE_BEFORE_SLEEP):
            self.sleeping = True
            self.set_view("sleep")
            self.hide_bubble()

    def show_menu(self):
        menu = user32.CreatePopupMenu()
        if not menu:
            return
        user32.AppendMenuW(menu, 0, 1006, "欢呼一下")
        user32.AppendMenuW(menu, 0, 1001, "敬你一杯")
        user32.AppendMenuW(menu, 0, 1002, "凑近点")
        user32.AppendMenuW(menu, 0, 1003, "害羞一下")
        user32.AppendMenuW(menu, 0, 1004, "转身看看")
        user32.AppendMenuW(menu, 0, 1005, "打个招呼")
        user32.AppendMenuW(menu, 0x00000800, 0, None)
        user32.AppendMenuW(menu, 0, 1010, ("取消静音" if self.muted else "静音"))
        user32.AppendMenuW(menu, 0, 1011, ("关闭闲聊" if self.talk_enabled else "开启闲聊"))
        user32.AppendMenuW(menu, 0x00000800, 0, None)
        user32.AppendMenuW(menu, 0, 1019, "退出")
        pt = POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.SetForegroundWindow(self.hwnd)
        cmd = user32.TrackPopupMenu(menu, 0x0100, pt.x, pt.y, 0, self.hwnd, None)
        user32.DestroyMenu(menu)
        if cmd:
            self.command(cmd)

    def command(self, cmd):
        table = {1001: ("cheer", "cheer"), 1002: ("lean", "greet"), 1003: ("shy", "talk"),
                 1004: ("turn", "win"), 1005: ("nod", "greet"), 1006: ("hooray", "cheer")}
        if cmd in table:
            action, voice = table[cmd]
            self.last_action = action
            self.play(voice)
            self.say(3.2)
            self.play_once(action)
            self.touch()
        elif cmd == 1010:
            self.muted = not self.muted
            self.save_settings()
        elif cmd == 1011:
            self.talk_enabled = not self.talk_enabled
            self.save_settings()
        elif cmd == 1019:
            self.save_settings()
            user32.DestroyWindow(self.hwnd)

    def wndproc(self, hwnd, msg, wparam, lparam):
        try:
            if msg == WM_TIMER:
                self.tick()
                return 0
            if msg == WM_LBUTTONDOWN:
                self.dragging = True
                self.drag_moved = 0
                user32.SetCapture(hwnd)
                pt = POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                self.drag_origin = (pt.x - self.cx, pt.y - self.top)
                return 0
            if msg == WM_MOUSEMOVE and self.dragging:
                pt = POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                nx = pt.x - self.drag_origin[0]
                ny = pt.y - self.drag_origin[1]
                self.drag_moved += abs(nx - self.cx) + abs(ny - self.top)
                self.cx, self.top = nx, ny
                self.render()
                if self.bubble_until:
                    self.hide_bubble()
                return 0
            if msg == WM_LBUTTONUP:
                if self.dragging:
                    self.dragging = False
                    user32.ReleaseCapture()
                    if self.drag_moved < 6:
                        self.on_click()
                    else:
                        self.clamp()
                        self.save_settings()
                        self.touch()
                return 0
            if msg == WM_LBUTTONDBLCLK:
                self.on_double()
                return 0
            if msg == WM_RBUTTONUP:
                self.show_menu()
                return 0
            if msg == WM_COMMAND:
                self.command(wparam & 0xFFFF)
                return 0
            if msg == WM_CLOSE:
                self.save_settings()
                user32.DestroyWindow(hwnd)
                return 0
            if msg == WM_DESTROY:
                self.save_settings()
                user32.PostQuitMessage(0)
                return 0
        except Exception as exc:
            sys.stderr.write("wndproc error: %r\n" % (exc,))
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def run(self):
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))


def main():
    pet = Pet()
    if pet.voices:
        pet.play("greet", force=True)
        pet.say(3.6)
        pet.play_once("cheer")
    pet.run()


if __name__ == "__main__":
    main()
