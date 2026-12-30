# Modified by Wengweng Chen, 2026-12-30.
"""NVDA AppModule for the self-drawn XLN Online Installer window."""

import csv
import ctypes
from ctypes import wintypes
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

import api
import appModuleHandler
import ui
import wx
from logHandler import log
from NVDAObjects.window import Window
from scriptHandler import script

from .xln_layout import CLOSE, Item, fixed_page, identify, items_for

TITLE = "XLN Audio - XLN Online Installer"
REF_SIZE = (1002, 706)
USER = ctypes.windll.user32
DWM = ctypes.windll.dwmapi


def geometry(hwnd):
    frame = wintypes.RECT()
    if DWM.DwmGetWindowAttribute(wintypes.HWND(hwnd), 9, ctypes.byref(frame), ctypes.sizeof(frame)):
        return None
    client = wintypes.RECT()
    origin = wintypes.POINT(0, 0)
    if not USER.GetClientRect(wintypes.HWND(hwnd), ctypes.byref(client)):
        return None
    if not USER.ClientToScreen(wintypes.HWND(hwnd), ctypes.byref(origin)):
        return None
    if (frame.right - frame.left, frame.bottom - frame.top) != REF_SIZE:
        return None
    return origin.x - frame.left, origin.y - frame.top, client.right, client.bottom


def recognize(png):
    from .sibiac.tesseract_runtime import run_tsv

    with TemporaryDirectory(prefix="sibiac-xln-") as folder:
        path = Path(folder) / "client.png"
        path.write_bytes(png)
        tsv, result = run_tsv(str(path), timeout=8, psm=11)
    if result["status"] != "ok":
        return None
    groups = {}
    for row in csv.DictReader(tsv.splitlines(), delimiter="\t"):
        if row.get("level") != "5" or not row.get("text", "").strip():
            continue
        left, top, width, height = (int(row[key]) for key in ("left", "top", "width", "height"))
        group = tuple(row[key] for key in ("block_num", "par_num", "line_num"))
        groups.setdefault(group, []).append((left, top, width, height, row["text"]))
    lines = []
    for words in groups.values():
        segments = []
        for word in sorted(words):
            if not segments or word[0] - sum(segments[-1][-1][index] for index in (0, 2)) > 28:
                segments.append([])
            segments[-1].append(word)
        for segment in segments:
            left = segment[0][0]
            right = max(word[0] + word[2] for word in segment)
            y = round(sum(word[1] + word[3] / 2 for word in segment) / len(segment))
            lines.append(((left + right) // 2, y, " ".join(word[4] for word in segment)))
    return sorted(lines, key=lambda line: (line[1], line[0]))


def frame_color(picture, ox, oy, x, y):
    return (
        picture.GetRed(x - ox, y - oy),
        picture.GetGreen(x - ox, y - oy),
        picture.GetBlue(x - ox, y - oy),
    )


class InstallerOverlay(Window):
    def _foreground(self):
        return api.getForegroundObject().windowHandle == self.windowHandle

    def _selected(self):
        entries = getattr(self, "_entries", [])
        return entries[self._index] if entries else None

    def _scan(self, action=None, direction=0):
        if not self._foreground():
            return
        if getattr(self, "_busy", False):
            ui.message("SIBIAC is reading the screen")
            return
        bounds = geometry(self.windowHandle)
        if bounds is None:
            self._entries = []
            ui.message("SIBIAC: unsupported window size")
            return
        try:
            from .sibiac.client_capture import _capture_visible_client_png
        except ImportError:
            ui.message("SIBIAC x64 is unavailable")
            return
        raw = _capture_visible_client_png(self.windowHandle)
        if not raw:
            self._entries = []
            ui.message("SIBIAC could not capture the installer")
            return
        import io
        picture = wx.Image(io.BytesIO(raw), wx.BITMAP_TYPE_PNG)
        ox, oy, width, height = bounds
        if not picture.IsOk() or (picture.GetWidth(), picture.GetHeight()) != (width, height):
            self._entries = []
            ui.message("SIBIAC: captured image size does not match the installer")
            return
        color = lambda x, y: frame_color(picture, ox, oy, x, y)
        page = fixed_page(color)
        if page in ("menu", "account", "formats"):
            self._scanned(None, None, bounds, picture, action, direction)
            return
        # Exclude the account email in the title strip before running OCR.
        dc = wx.MemoryDC()
        bitmap = wx.Bitmap(picture)
        dc.SelectObject(bitmap)
        dc.SetPen(wx.TRANSPARENT_PEN)
        dc.SetBrush(wx.Brush(wx.Colour(48, 48, 48)))
        dc.DrawRectangle(710 - ox, 43 - oy, 193, 23)
        dc.SelectObject(wx.NullBitmap)
        picture = bitmap.ConvertToImage()

        with TemporaryDirectory(prefix="sibiac-xln-mask-") as folder:
            image_path = Path(folder) / "masked.png"
            if not picture.SaveFile(str(image_path), wx.BITMAP_TYPE_PNG):
                self._entries = []
                ui.message("SIBIAC could not read the captured image")
                return
            masked = image_path.read_bytes()
        self._busy = True
        self._serial = getattr(self, "_serial", 0) + 1
        serial = self._serial
        job = self.appModule.worker.submit(recognize, masked)
        job.add_done_callback(
            lambda future: wx.CallAfter(self._scanned, serial, future, bounds, picture, action, direction)
        )

    def _scanned(self, serial, future, bounds, picture, action, direction):
        if serial is not None and serial != self._serial:
            return
        self._busy = False
        if not self._foreground() or geometry(self.windowHandle) != bounds:
            return
        try:
            words = future.result() if future is not None else []
        except Exception:
            log.exception("XLN SIBIAC OCR")
            words = None
        ox, oy, width, height = bounds
        rows = [(x + ox, y + oy, label) for x, y, label in words or ()]


        def color(x, y):
            return frame_color(picture, ox, oy, x, y)

        # Verify that the main window is not dimmed by an unrecognized modal.
        # Tesseract can omit the grey registration button on a valid main page.
        border_samples = sum(
            r >= 147 and g >= 95 and r - b >= 55
            for r, g, b in (
                color(x, y) for x in range(550, 660, 4) for y in range(102, 106)
            )
        )
        page = fixed_page(color) or identify(rows, main_border_visible=border_samples >= 8)
        log.info(
            "XLN-SIBIAC scan result=%s lines=%d main_border_samples=%d client=%dx%d offset=%d,%d",
            page or ("ocr_failed" if words is None else "unknown"),
            len(rows), border_samples, width, height, ox, oy,
        )

        def checked(x, y):
            r, g, b = color(x, y)
            if max(r, g, b) - min(r, g, b) > 12:
                return None
            if min(r, g, b) >= 160:
                return True
            return False if max(r, g, b) <= 75 else None

        positions = getattr(self, "_positions", {})
        self._positions = positions
        previous = self._selected()
        if previous and getattr(self, "_page", None):
            positions[self._page] = previous
        previous = positions.get(page)
        old_page = getattr(self, "_page", None)
        self._page = page
        self._entries = items_for(page, rows, checked)
        if not self._entries:
            self._index = 0
            ui.message("SIBIAC could not identify this screen. Press NVDA plus Shift plus R to try again.")
            return
        self._index = self._entries.index(previous) if previous in self._entries else 0
        if previous and page == "formats" and previous.point:
            self._index = next(
                (index for index, entry in enumerate(self._entries) if entry.point == previous.point),
                self._index,
            )
        if direction == -1:
            self._index = len(self._entries) - 1
        if action is not None:
            if page != old_page or (action not in self._entries and action.point != CLOSE.get(page)):
                ui.message("The screen or control changed. Select the control again.")
                return
            self._click(action, ox, oy)
            return
        ui.message(self._selected().label)

    def _click(self, item, ox, oy):
        from .sibiac import Box

        x, y = item.point
        if self._selected() and getattr(self, "_page", None):
            self._positions[self._page] = self._selected()
        Box(self.windowHandle, x - ox, y - oy).leftClickX()
        self._entries = []
        wx.CallLater(350, self._scan)

    def _move(self, direction):
        self._confirm = None
        if getattr(self, "_busy", False):
            ui.message("SIBIAC is reading the screen")
        elif not self._selected():
            self._scan(direction=direction)
        else:
            self._index = (self._index + direction) % len(self._entries)
            ui.message(self._selected().label)

    @script(gesture="kb:tab")
    def script_nextXln(self, gesture):
        self._move(1)

    @script(gesture="kb:shift+tab")
    def script_previousXln(self, gesture):
        self._move(-1)

    @script(gesture="kb:enter")
    def script_activateXln(self, gesture):
        item = self._selected()
        if item is None:
            self._scan()
        elif item.point is None:
            ui.message(item.label)
        elif item.confirm and getattr(self, "_confirm", None) != item:
            self._confirm = item
            ui.message(f"{item.label}. Press Enter again to confirm or Escape to cancel.")
        else:
            self._confirm = None
            self._scan(action=item)

    @script(gesture="kb:escape")
    def script_closeXln(self, gesture):
        if getattr(self, "_confirm", None) is not None:
            self._confirm = None
            ui.message("Canceled")
            return
        point = CLOSE.get(getattr(self, "_page", None))
        if point:
            self._scan(action=Item("Close", point))
        else:
            gesture.send()

    @script(description="Read the XLN Online Installer screen again", gesture="kb:NVDA+shift+r")
    def script_rescanXln(self, gesture):
        self._confirm = None
        self._scan()

    def _scroll(self, gesture, delta):
        page = getattr(self, "_page", None)
        bounds = geometry(self.windowHandle)
        if page not in ("main", "trials") or not bounds or not self._foreground():
            gesture.send()
            return
        if getattr(self, "_busy", False):
            return
        from .sibiac import Box, MouseScroll

        self._confirm = None
        ox, oy = bounds[:2]
        x = 540 if page == "main" else 710
        Box(self.windowHandle, x - ox, 500 - oy).moveTo()
        MouseScroll(delta)
        self._entries = []
        wx.CallLater(350, self._scan)

    @script(gesture="kb:pageDown")
    def script_scrollDownXln(self, gesture):
        self._scroll(gesture, -360)

    @script(gesture="kb:pageUp")
    def script_scrollUpXln(self, gesture):
        self._scroll(gesture, 360)

    def event_loseFocus(self):
        self._confirm = None
        self._entries = []
        self._serial = getattr(self, "_serial", 0) + 1
        self._busy = False
        super().event_loseFocus()


class AppModule(appModuleHandler.AppModule):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="XLN-SIBIAC")

    def terminate(self):
        self.worker.shutdown(wait=False, cancel_futures=True)
        super().terminate()

    def chooseNVDAObjectOverlayClasses(self, obj, clsList):
        if obj.windowText == TITLE and USER.GetAncestor(wintypes.HWND(obj.windowHandle), 2) == obj.windowHandle:
            clsList.insert(0, InstallerOverlay)


