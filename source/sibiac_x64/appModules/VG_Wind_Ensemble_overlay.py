# Modified by Wengweng Chen, 2026-12-30.
# Single Image Blob Interface Accessible Control
#
# VG Wind Ensemble overlay for SIBIAC / NVDA
# Initial hand-authored layout based on VG Wind Ensemble v2.7 screenshots.
#
# This is deliberately independent from Auto Overlay.
# Base plug-in client size observed in the supplied REAPER screenshots: 750 x 532.
# Coordinates are expected to need small calibration on the user's actual system.

from __future__ import absolute_import, division, print_function

import io
import os
import tempfile
import time
import wx

from .sibiac import *
from .sibiac import client_capture
from .sibiac.tesseract_runtime import run_tsv


def _ocr(hwnd, rect, whitelist=None):
    """Read one small VG label with the bundled out-of-process OCR."""
    client_width, client_height = client_capture._client_size(hwnd)
    sx = client_width / 750.0
    sy = client_height / 532.0
    left, top, right, bottom = rect
    # A little surrounding space gives Tesseract enough baseline/context for
    # VG's very small bitmap digits, without mixing in adjacent strips.
    crop_rect = (max(0, int((left - 3) * sx)), max(0, int((top - 3) * sy)),
                 min(client_width, int((right + 4) * sx)),
                 min(client_height, int((bottom + 4) * sy)))
    png = client_capture._capture_visible_client_png(hwnd)
    crop = client_capture._crop_png(png, crop_rect) if png else None
    if not crop:
        return ""
    width = crop_rect[2] - crop_rect[0]
    height = crop_rect[3] - crop_rect[1]
    fd, path = tempfile.mkstemp(prefix="sibiact_vg_value_", suffix=".png")
    os.close(fd)
    words = []
    try:
        image = wx.Image(io.BytesIO(crop), wx.BITMAP_TYPE_PNG)
        image = image.Scale(width * 6, height * 6, wx.IMAGE_QUALITY_HIGH)
        image.SaveFile(path, wx.BITMAP_TYPE_PNG)
        config = ({"tessedit_char_whitelist": whitelist} if whitelist else None)
        tsv, meta = run_tsv(path, psm=7, config=config)
        if meta.get("status") == "ok":
            for line in tsv.splitlines()[1:]:
                fields = line.split("\t", 11)
                if len(fields) == 12 and fields[11].strip():
                    text = fields[11].strip()
                    if text not in words:
                        words.append(text)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    return " ".join(words)


def _ocr_numeric(hwnd, rect, whitelist="-+0123456789<>%"):
    """Read only the tight numeric core; surrounding knob rings confuse OCR."""
    client_width, client_height = client_capture._client_size(hwnd)
    sx = client_width / 750.0
    sy = client_height / 532.0
    actual_rect = (int(rect[0] * sx), int(rect[1] * sy),
                   int(rect[2] * sx), int(rect[3] * sy))
    png = client_capture._capture_visible_client_png(hwnd)
    crop = client_capture._crop_png(png, actual_rect) if png else None
    if not crop:
        return ""
    width = actual_rect[2] - actual_rect[0]
    height = actual_rect[3] - actual_rect[1]
    fd, path = tempfile.mkstemp(prefix="sibiact_vg_number_", suffix=".png")
    os.close(fd)
    try:
        image = wx.Image(io.BytesIO(crop), wx.BITMAP_TYPE_PNG)
        image = image.Scale(width * 8, height * 8, wx.IMAGE_QUALITY_HIGH)
        image.SaveFile(path, wx.BITMAP_TYPE_PNG)
        tsv, meta = run_tsv(path, psm=10,
            config={"tessedit_char_whitelist": whitelist})
        if meta.get("status") != "ok":
            return ""
        words = []
        for line in tsv.splitlines()[1:]:
            fields = line.split("\t", 11)
            if len(fields) == 12 and fields[11].strip():
                words.append(fields[11].strip())
        return " ".join(words)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def _instrument_items(hwnd):
    """OCR the currently visible three-column instrument chooser."""
    png = client_capture._capture_visible_client_png(hwnd)
    if not png:
        return []
    width, height = client_capture._client_size(hwnd)
    sx = width / 750.0
    sy = height / 532.0
    # The chooser occupies the right-hand panel. Coordinates are converted to
    # the current responsive scale before cropping, then back to reference
    # coordinates for SIBIAC clicks.
    base = (390, 40, 749, 466)
    actual = (int(base[0] * sx), int(base[1] * sy),
              int(base[2] * sx), int(base[3] * sy))
    crop = client_capture._crop_png(png, actual)
    if not crop:
        return []
    crop_width = actual[2] - actual[0]
    crop_height = actual[3] - actual[1]
    scale = 3
    fd, path = tempfile.mkstemp(prefix="sibiact_vg_instruments_", suffix=".png")
    os.close(fd)
    try:
        image = wx.Image(io.BytesIO(crop), wx.BITMAP_TYPE_PNG)
        image = image.Scale(crop_width * scale, crop_height * scale,
                            wx.IMAGE_QUALITY_HIGH)
        image.SaveFile(path, wx.BITMAP_TYPE_PNG)
        tsv, meta = run_tsv(path, psm=6)
        if meta.get("status") != "ok":
            return []
        cells = {}
        raw_labels = []
        for line in tsv.splitlines()[1:]:
            fields = line.split("\t", 11)
            if len(fields) != 12 or not fields[11].strip():
                continue
            try:
                x, y, w, h = [int(fields[index]) / scale for index in range(6, 10)]
                confidence = float(fields[10])
            except (TypeError, ValueError):
                continue
            if confidence < 35:
                continue
            raw_labels.append(fields[11].strip())
            local_x = (x + w / 2) / sx
            local_y = (y + h / 2) / sy
            col = 0 if local_x < 120 else (1 if local_x < 239 else 2)
            # Rows are 17 reference pixels high, beginning around y=55.
            row = max(0, int(round((base[1] + local_y - 55) / 17.2)))
            if row > 23:
                continue
            key = (row, col)
            cells.setdefault(key, []).append(
                (x, fields[11].strip(), base[0] + local_x, base[1] + local_y))
        # If the popup has not finished painting, OCR sees the background
        # controller page. Never turn those labels into clickable instruments.
        forbidden = {"control", "timbre", "keyboard", "breath", "expression",
                     "vibrato", "growl", "attack", "wah", "select instrument"}
        if any(label.strip().lower() in forbidden for label in raw_labels):
            return []
        items = []
        if (0, 0) not in cells:
            cells[(0, 0)] = [(0, "No Instrument", 445, 55)]
        for (row, col), words in sorted(cells.items()):
            text = " ".join(word[1] for word in sorted(words))
            if not text or text.lower() in ("quick load", "samples", "save"):
                continue
            x_centers = (445, 563, 682)
            y_center = sum(word[3] for word in words) / len(words)
            if text == "No Instrument" and row == 0 and col == 0:
                y_center = 55
            items.append({"row": row, "col": col, "text": text,
                          "point": Pt(x_centers[col], int(round(y_center)))})
        return items
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


class VGScrollValue(Control):
    """A value read from one rectangle, adjusted by scrolling another point.

    This is useful for custom-drawn JUCE-style controls where the visible number
    and the actual slider/knob are in different places.
    """

    def __init__(self, name, sibi, text_lt, text_rb, action_pt, opt=None,
                 empty_value=None):
        super(VGScrollValue, self).__init__(name, sibi, opt or set())
        self.ocr_rect = (text_lt.x, text_lt.y, text_rb.x, text_rb.y)
        self.action = sibi.MXY(action_pt)
        self.empty_value = empty_value

    def getTextInfo(self):
        text = _ocr_numeric(self.sibi.hwnd, self.ocr_rect)
        if not text:
            text = self.empty_value if self.empty_value is not None else "Value unavailable"
        return (self.type, self.name, text)

    def _scroll(self, amount):
        self.action.moveTo()
        MouseScroll(amount)
        self.sibi.speakAfter(self.reactionTime())
        return True

    def onUp(self):
        return self._scroll(120)

    def onDown(self):
        return self._scroll(-120)

    def onRight(self):
        return self._scroll(30)

    def onLeft(self):
        return self._scroll(-30)

    def onEnter(self):
        self.sibi.speakAfter(0)
        return True


class VGDragValue(VGScrollValue):
    """Numeric field adjusted by dragging vertically, as required by VG."""

    def _drag(self, dy):
        self.action.leftDrag(0, dy, timeout=0.05)
        self.sibi.speakAfter(300)
        return True

    def onUp(self):
        return self._drag(-4)

    def onDown(self):
        return self._drag(4)

    def onRight(self):
        return self._drag(-1)

    def onLeft(self):
        return self._drag(1)


class VGStateButton(Clickable):
    """Fixed-label button whose green pixels expose its selected/on state."""

    def __init__(self, name, sibi, left_top, right_bottom, state_kind="selected"):
        super(VGStateButton, self).__init__(name, sibi, left_top, right_bottom,
                                            ("silent_action",))
        self.state_kind = state_kind

    def _active(self):
        box = self.box.getBox()
        if self.state_kind == "onoff":
            # VG paints the active On label nearly white and the inactive Off
            # label medium gray. Inspect the label itself, not the green trim.
            bright = 0
            for y in range(box.top, box.bottom + 1):
                for x in range(box.left, box.right + 1):
                    color = PixelColor(box.hwnd, x, y)
                    red = color & 255
                    value_green = (color >> 8) & 255
                    blue = (color >> 16) & 255
                    if min(red, value_green, blue) >= 225:
                        bright += 1
            return bright >= 3
        green = 0
        for y in range(box.top, box.bottom + 1, 2):
            for x in range(box.left, box.right + 1, 2):
                color = PixelColor(box.hwnd, x, y)
                red = color & 255
                value_green = (color >> 8) & 255
                blue = (color >> 16) & 255
                if value_green > 95 and value_green > red * 1.25 and value_green > blue * 1.15:
                    green += 1
        return green >= 2

    def getTextInfo(self):
        active = self._active()
        if self.state_kind == "onoff":
            state = "On" if active else "Off"
        else:
            state = "Selected" if active else "Not selected"
        return (self.type, self.name, state)

    def onEnter(self):
        self.box.getBox().leftClick()
        self.sibi.speakAfter(self.reactionTime())
        return True


class VGInstrument(Control):
    """Instrument slot plus its live, OCR-discovered three-column chooser."""

    def __init__(self, name, sibi, text_lt, text_rb):
        super(VGInstrument, self).__init__(name, sibi, ())
        self.type = "Instrument"
        self.box = sibi.Box(text_lt, text_rb)
        self.ocr_rect = (text_lt.x, text_lt.y, text_rb.x, text_rb.y)
        self.index = 0
        self.open = False
        self.items = []

    def getTextInfo(self):
        if self.open:
            text = (("%s, %d of %d" % (self.items[self.index]["text"],
                     self.index + 1, len(self.items))) if self.items
                    else "Instrument list unavailable")
            return (self.type, self.name + " chooser", text)
        text = _ocr(self.sibi.hwnd, self.ocr_rect)
        return (self.type, self.name, text or "Select instrument")

    def _loadItems(self):
        """Scan once. Successful results remain cached for later openings."""
        if self.items:
            return True
        self.items = _instrument_items(self.sibi.hwnd)
        return bool(self.items)

    def _selectCurrentInstrument(self, current_text):
        """Position a newly scanned list at the sound already in this slot."""
        wanted = " ".join((current_text or "").lower().split())
        if not wanted or wanted == "select instrument":
            return
        for index, item in enumerate(self.items):
            candidate = " ".join(item["text"].lower().split())
            if candidate == wanted:
                self.index = index
                return

    def _move(self, delta):
        if not self.open or not self.items:
            return False
        self.index = (self.index + delta) % len(self.items)
        self.sibi.speakAfter(0)
        return True

    def onUp(self):
        return self._move(-1)

    def onDown(self):
        return self._move(1)

    def onLeft(self):
        return self._move(-1)

    def onRight(self):
        return self._move(1)

    def onHome(self):
        if not self.open:
            return False
        self.index = 0
        self.sibi.speakAfter(0)
        return True

    def onEnd(self):
        if not self.open:
            return False
        self.index = len(self.items) - 1 if self.items else 0
        self.sibi.speakAfter(0)
        return True

    def onEnter(self):
        if not self.open:
            current_text = _ocr(self.sibi.hwnd, self.ocr_rect)
            had_cached_items = bool(self.items)
            self.box.leftClick()
            self.open = True
            time.sleep(0.22)
            if not self._loadItems():
                # Never leave the control in a half-open logical state. The
                # next Enter must be a fresh open, not the selection branch.
                self.sibi.MXY(Pt(385, 110)).leftClick()
                self.open = False
            elif not had_cached_items:
                # On the first opening, start at the sound already loaded in
                # this slot.  Later openings preserve the last browsed index.
                self.index = 0
                self._selectCurrentInstrument(current_text)
        else:
            if self.items:
                self.sibi.MXY(self.items[self.index]["point"]).leftClick()
                # VG deliberately keeps the chooser open after loading a
                # sound.  Preserve that modal selection session so arrows can
                # audition more sounds; Escape is the sole close command.
                self.open = True
            else:
                self.closeChooser()
        self.sibi.speakAfter(self.reactionTime())
        return True

    def onEscape(self):
        if not self.open:
            return False
        self.closeChooser()
        self.sibi.speakAfter(self.reactionTime())
        return True

    def closeChooser(self):
        """Dismiss the modal chooser before any background control can act."""
        # The small upward triangle above the list is VG's actual collapse
        # control.  Clicking an arbitrary point outside the list does not
        # dismiss this plug-in's chooser.
        self.sibi.MXY(Pt(545, 39)).leftClick()
        self.open = False
        time.sleep(0.05)

    def focusLost(self):
        # The plug-in itself keeps this modal list open.  Closing it merely
        # because NVDA momentarily reports a focus change caused the earlier
        # false recovery and two-Enter workflow.
        pass


class VGWindEnsemble(SIBINVDA):
    """Preliminary SIBIAC overlay for VG Wind Ensemble v2.7."""

    sname = "VG Wind Ensemble"
    displayText = ""

    def _closeChooserBeforeNavigation(self):
        ctrl = self.sibi.getFocused()
        if isinstance(ctrl, VGInstrument) and ctrl.open:
            ctrl.closeChooser()

    def script_focusNext(self, gesture):
        ctrl = self.sibi.getFocused()
        if isinstance(ctrl, VGInstrument) and ctrl.open:
            ctrl.onDown()
            return
        return super(VGWindEnsemble, self).script_focusNext(gesture)

    def script_focusPrev(self, gesture):
        ctrl = self.sibi.getFocused()
        if isinstance(ctrl, VGInstrument) and ctrl.open:
            ctrl.onUp()
            return
        return super(VGWindEnsemble, self).script_focusPrev(gesture)

    def defineSIBI(self):
        # Screenshot-derived plug-in client area.
        self.sibi = SIBI(self.windowHandle, 750, 532, ("block_arrows", "textout"))

        # A chooser can remain painted if NVDA reloads while it is open. Close
        # that stale modal surface before exposing any background coordinates.
        self.sibi.MXY(Pt(385, 110)).leftClick()

        # ----- Header -----
        self.sibi.add(Clickable("Samples", self.sibi, Pt(388, 12), Pt(432, 29), ("silent_action",)))
        self.sibi.add(Clickable("Quick Load", self.sibi, Pt(438, 12), Pt(505, 29), ("silent_action",)))
        self.sibi.add(Clickable("Save", self.sibi, Pt(511, 12), Pt(552, 29), ("silent_action",)))
        self.sibi.add(Clickable("Quick Load initial", self.sibi, Pt(557, 12), Pt(745, 29), ("silent_action",)))

        # ----- Instrument slots -----
        self.sibi.add(VGInstrument("Instrument slot 1", self.sibi, Pt(10, 71), Pt(126, 89)))
        self.sibi.add(VGInstrument("Instrument slot 2", self.sibi, Pt(136, 71), Pt(253, 89)))
        self.sibi.add(VGInstrument("Instrument slot 3", self.sibi, Pt(261, 71), Pt(378, 89)))

        # ----- Controller mode -----
        self.sibi.add(VGStateButton("Keyboard mode", self.sibi, Pt(394, 66), Pt(466, 84)))
        self.sibi.add(VGStateButton("Wind mode", self.sibi, Pt(495, 66), Pt(568, 84)))
        self.sibi.add(VGStateButton("Breath mode", self.sibi, Pt(599, 66), Pt(672, 84)))

        # ----- Timbre -----
        self.sibi.add(VGStateButton("Timbre dark", self.sibi, Pt(394, 117), Pt(466, 136)))
        self.sibi.add(VGStateButton("Timbre normal", self.sibi, Pt(495, 117), Pt(568, 136)))
        self.sibi.add(VGStateButton("Timbre bright", self.sibi, Pt(599, 117), Pt(672, 136)))

        # ----- Performance controls -----
        # On/Off buttons first. We intentionally use Clickable instead of SwitchBtn
        # until exact state colors are calibrated from the user's running plug-in.
        perf = (
            ("Expression",   394, 419),
            ("Vibrato",      449, 475),
            ("Growl",        503, 529),
            ("Expression 2", 557, 583),
            ("Attack",       623, 650),
            ("Wah",          676, 698),
        )

        for name, x0, xc in perf:
            self.sibi.add(VGStateButton(name, self.sibi, Pt(x0, 160), Pt(x0 + 44, 178), "onoff"))

            # Current parameter value, read at the top and adjusted over the fader.
            self.sibi.add(VGScrollValue(
                name + " value", self.sibi,
                Pt(xc - 7, 189), Pt(xc + 7, 198),
                Pt(xc, 232),
                opt=("slow_reaction",),
                empty_value="0",
            ))

            # MIDI CC assignment shown near the bottom of each strip.
            # Mouse wheel is attempted directly on the CC field; if VG requires
            # click-drag instead, this is one of the first controls to calibrate.
            self.sibi.add(VGDragValue(
                name + " MIDI CC assignment", self.sibi,
                # Read only the assignment digit.  Feeding the full "CC# 2"
                # label to numeric-only OCR made the wider right-hand strips
                # (notably Expression 2 and Wah) intermittently unavailable.
                Pt(xc + 7, 282), Pt(xc + 24, 298),
                # VG's manual specifies click-dragging the number itself.
                Pt(xc + 16, 290),
            ))

            # These controls are part of the same six performance strips but
            # were absent from the original overlay.  They sit below the CC
            # assignment and are visible for the middle strips only.
            if name in ("Vibrato", "Growl", "Expression 2"):
                self.sibi.add(VGStateButton(
                    name + " Aftertouch", self.sibi,
                    Pt(x0, 319), Pt(x0 + 44, 337), "onoff"))
            elif name == "Attack":
                self.sibi.add(Clickable(
                    "Attack Soften", self.sibi,
                    Pt(x0, 319), Pt(x0 + 44, 337), ("silent_action",)))

        # Wah has five vertically stacked selector buttons beside its fader.
        for number, y in enumerate((174, 199, 224, 249, 274), 1):
            self.sibi.add(Clickable(
                "Wah selector %d" % number, self.sibi,
                Pt(714, y), Pt(739, y + 17), ("silent_action",)))

        # ----- Left-side FX -----
        self.sibi.add(VGStateButton("Delay", self.sibi, Pt(23, 186), Pt(67, 203), "onoff"))
        self.sibi.add(VGScrollValue("Delay level", self.sibi, Pt(38, 229), Pt(52, 240), Pt(45, 233)))

        self.sibi.add(VGStateButton("Reverb", self.sibi, Pt(23, 275), Pt(67, 292), "onoff"))
        self.sibi.add(VGScrollValue("Reverb level", self.sibi, Pt(17, 317), Pt(31, 326), Pt(24, 320)))
        self.sibi.add(VGScrollValue("Reverb size", self.sibi, Pt(57, 317), Pt(71, 326), Pt(64, 320)))
        self.sibi.add(VGScrollValue("Reverb damp", self.sibi, Pt(37, 355), Pt(51, 369), Pt(45, 361)))

        self.sibi.add(VGStateButton("Stereo", self.sibi, Pt(23, 393), Pt(67, 411), "onoff"))
        self.sibi.add(VGScrollValue("Stereo spread", self.sibi, Pt(37, 444), Pt(51, 454), Pt(45, 442)))

        # ----- Detune and FX -----
        self.sibi.add(VGStateButton("Detune", self.sibi, Pt(91, 369), Pt(145, 390), "onoff"))
        self.sibi.add(Clickable("FX 1", self.sibi, Pt(90, 399), Pt(145, 421), ("silent_action",)))
        self.sibi.add(Clickable("FX 2", self.sibi, Pt(149, 399), Pt(205, 421), ("silent_action",)))
        self.sibi.add(Clickable("Open player", self.sibi, Pt(90, 441), Pt(156, 461), ("silent_action",)))

        # ----- Articulation / performance buttons -----
        # Coordinates are approximate from the supplied screenshot and are meant
        # to provide an immediately testable first navigation layer.
        articulations = (
            ("Soft Attack",      Pt(263, 389), Pt(317, 421)),
            ("Accent",           Pt(321, 389), Pt(377, 421)),
            ("Short Squeeze",    Pt(391, 389), Pt(448, 421)),
            ("Long Squeeze",     Pt(452, 389), Pt(507, 421)),
            ("Bend",             Pt(512, 389), Pt(569, 421)),
            ("Short End",        Pt(242, 421), Pt(294, 458)),
            ("Long End",         Pt(295, 421), Pt(349, 458)),
            ("Fall",             Pt(350, 421), Pt(403, 458)),
            ("Growl articulation", Pt(391, 421), Pt(443, 458)),
            ("Vibrato light",    Pt(444, 421), Pt(496, 458)),
            ("Vibrato neo",      Pt(497, 421), Pt(548, 458)),
            ("Vibrato intense",  Pt(549, 421), Pt(600, 458)),
        )
        for name, lt, rb in articulations:
            self.sibi.add(Clickable(name, self.sibi, lt, rb, ("silent_action",)))

        # ----- Master controls -----
        self.sibi.add(VGScrollValue("Coarse tune", self.sibi, Pt(592, 372), Pt(619, 397), Pt(605, 383)))
        self.sibi.add(VGScrollValue("Fine tune", self.sibi, Pt(648, 372), Pt(675, 397), Pt(662, 383)))
        self.sibi.add(VGScrollValue("Transpose", self.sibi, Pt(704, 372), Pt(731, 397), Pt(718, 383)))
        self.sibi.add(VGScrollValue("Volume", self.sibi, Pt(637, 406), Pt(651, 416), Pt(644, 421)))
        self.sibi.add(VGScrollValue("Panorama", self.sibi, Pt(626, 447), Pt(664, 464), Pt(644, 461)))
        self.sibi.add(Clickable("Panic", self.sibi, Pt(714, 482), Pt(746, 518), ("silent_action",)))


