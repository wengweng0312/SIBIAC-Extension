# Modified by Wengweng Chen, 2026-12-30.
# SIBIAC shared capture helpers, Wengweng Chen, 2026
import ctypes, tempfile, os, wx, json
from ctypes import byref
from logHandler import log
from . import user32, RECT

def _diagnostic(event,**fields):
    try:log.info("SIBIAC capture %s %s" % (event,json.dumps(fields,ensure_ascii=False,sort_keys=True)))
    except Exception:pass

def _crop_png(png_bytes, rect):
    """Return a PNG crop in the same RGB coordinate system, or None."""
    w,h,rgb=_image_rgb_from_png(png_bytes)
    if not rgb:return None
    l,t,r,b=[int(v) for v in rect]
    l=max(0,min(w,l));r=max(l,min(w,r));t=max(0,min(h,t));b=max(t,min(h,b))
    cw,ch=r-l,b-t
    if cw<2 or ch<2:return None
    out=bytearray(cw*ch*3)
    for y in range(ch):
        src=((t+y)*w+l)*3;dst=y*cw*3
        out[dst:dst+cw*3]=rgb[src:src+cw*3]
    image=wx.Image(cw,ch);image.SetData(bytes(out))
    fd,path=tempfile.mkstemp(prefix="sibiact_ao_crop_",suffix=".png");os.close(fd)
    try:
        if not image.SaveFile(path,wx.BITMAP_TYPE_PNG):return None
        with open(path,"rb") as f:return f.read()
    finally:
        try:os.remove(path)
        except OSError:pass

def _client_size(hwnd):
    r = RECT()
    user32.GetClientRect(hwnd, byref(r))
    return max(1, int(r.right)), max(1, int(r.bottom))

def _capture_client_png(hwnd):
    """Capture the current plug-in client area to PNG bytes using Win32 GDI.

    This captures the same HWND coordinate space used by SIBIAC controls, which
    makes the screenshot useful to a later coding agent without user action.
    """
    width, height = _client_size(hwnd)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32),
            ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
            ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32),
            ("biSizeImage", ctypes.c_uint32), ("biXPelsPerMeter", ctypes.c_int32),
            ("biYPelsPerMeter", ctypes.c_int32), ("biClrUsed", ctypes.c_uint32),
            ("biClrImportant", ctypes.c_uint32)]

    class BITMAPINFO(ctypes.Structure):
        _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", ctypes.c_uint32 * 3)]

    gdi32 = ctypes.windll.gdi32
    window_dc = user32.GetDC(hwnd)
    if not window_dc:
        return None
    memory_dc = gdi32.CreateCompatibleDC(window_dc)
    bitmap = gdi32.CreateCompatibleBitmap(window_dc, width, height)
    old_bitmap = gdi32.SelectObject(memory_dc, bitmap)
    pixels = (ctypes.c_ubyte * (width * height * 4))()
    try:
        if not gdi32.BitBlt(memory_dc, 0, 0, width, height, window_dc, 0, 0, 0x00CC0020):
            return None
        info = BITMAPINFO()
        info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        info.bmiHeader.biWidth = width
        info.bmiHeader.biHeight = -height
        info.bmiHeader.biPlanes = 1
        info.bmiHeader.biBitCount = 32
        info.bmiHeader.biCompression = 0
        if not gdi32.GetDIBits(memory_dc, bitmap, 0, height,
                               ctypes.byref(pixels), ctypes.byref(info), 0):
            return None
        # GDI gives BGRA. wx.Image wants tightly packed RGB.
        rgb = bytearray(width * height * 3)
        bgra=bytes(pixels)
        rgb[0::3]=bgra[2::4]
        rgb[1::3]=bgra[1::4]
        rgb[2::3]=bgra[0::4]
        image = wx.Image(width, height)
        image.SetData(bytes(rgb))
        fd, path = tempfile.mkstemp(prefix="sibiact_ao_", suffix=".png")
        os.close(fd)
        try:
            if not image.SaveFile(path, wx.BITMAP_TYPE_PNG):
                return None
            with open(path, "rb") as f:
                return f.read()
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
    except Exception:
        log.exception("SIBIAC capture screenshot capture failed")
        return None
    finally:
        try:
            gdi32.SelectObject(memory_dc, old_bitmap)
            gdi32.DeleteObject(bitmap)
            gdi32.DeleteDC(memory_dc)
            user32.ReleaseDC(hwnd, window_dc)
        except Exception:
            pass

def _capture_visible_client_png(hwnd):
    """Capture the *visible, desktop-composited* pixels covering hwnd's client area.

    Manual Scan uses this as ground truth.  Unlike GetDC(hwnd), this samples the
    final screen image after child/owned/GPU surfaces have been composed.  The
    returned image deliberately keeps the base client width/height so stored
    SIBIAC coordinates remain in the same local coordinate system.

    If screen-space capture is unavailable, fall back to the legacy client-HWND
    capture rather than failing a user-requested Scan.
    """
    try:
        width,height=_client_size(hwnd)
        if width<=0 or height<=0:
            return None
        class POINT(ctypes.Structure):
            _fields_=[("x",ctypes.c_long),("y",ctypes.c_long)]
        pt=POINT(0,0)
        if not user32.ClientToScreen(hwnd,ctypes.byref(pt)):
            raise RuntimeError("ClientToScreen failed")

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_=[
                ("biSize",ctypes.c_uint32),("biWidth",ctypes.c_int32),
                ("biHeight",ctypes.c_int32),("biPlanes",ctypes.c_uint16),
                ("biBitCount",ctypes.c_uint16),("biCompression",ctypes.c_uint32),
                ("biSizeImage",ctypes.c_uint32),("biXPelsPerMeter",ctypes.c_int32),
                ("biYPelsPerMeter",ctypes.c_int32),("biClrUsed",ctypes.c_uint32),
                ("biClrImportant",ctypes.c_uint32)]
        class BITMAPINFO(ctypes.Structure):
            _fields_=[("bmiHeader",BITMAPINFOHEADER),("bmiColors",ctypes.c_uint32*3)]
        gdi32=ctypes.windll.gdi32
        desktop_dc=user32.GetDC(0)
        if not desktop_dc:
            raise RuntimeError("GetDC(desktop) failed")
        memory_dc=gdi32.CreateCompatibleDC(desktop_dc)
        bitmap=gdi32.CreateCompatibleBitmap(desktop_dc,width,height)
        old_bitmap=gdi32.SelectObject(memory_dc,bitmap)
        pixels=(ctypes.c_ubyte*(width*height*4))()
        try:
            # CAPTUREBLT includes layered windows where supported.
            rop=0x00CC0020 | 0x40000000
            if not gdi32.BitBlt(memory_dc,0,0,width,height,desktop_dc,pt.x,pt.y,rop):
                raise RuntimeError("desktop BitBlt failed")
            info=BITMAPINFO()
            info.bmiHeader.biSize=ctypes.sizeof(BITMAPINFOHEADER)
            info.bmiHeader.biWidth=width
            info.bmiHeader.biHeight=-height
            info.bmiHeader.biPlanes=1
            info.bmiHeader.biBitCount=32
            info.bmiHeader.biCompression=0
            if not gdi32.GetDIBits(memory_dc,bitmap,0,height,ctypes.byref(pixels),ctypes.byref(info),0):
                raise RuntimeError("GetDIBits failed")
            bgra=bytes(pixels);rgb=bytearray(width*height*3)
            rgb[0::3]=bgra[2::4];rgb[1::3]=bgra[1::4];rgb[2::3]=bgra[0::4]
            image=wx.Image(width,height);image.SetData(bytes(rgb))
            fd,path=tempfile.mkstemp(prefix="sibiact_ao_screen_",suffix=".png");os.close(fd)
            try:
                if not image.SaveFile(path,wx.BITMAP_TYPE_PNG):
                    raise RuntimeError("PNG save failed")
                with open(path,"rb") as f:return f.read()
            finally:
                try:os.remove(path)
                except OSError:pass
        finally:
            try:
                gdi32.SelectObject(memory_dc,old_bitmap)
                gdi32.DeleteObject(bitmap);gdi32.DeleteDC(memory_dc)
                user32.ReleaseDC(0,desktop_dc)
            except Exception:pass
    except Exception as exc:
        _diagnostic("visible_capture_fallback",hwnd=hwnd,error=str(exc))
        return _capture_client_png(hwnd)

def _image_rgb_from_png(png_bytes):
    """Decode PNG bytes with wx and return (width, height, RGB bytes)."""
    if not png_bytes:
        return (0, 0, None)
    fd, path = tempfile.mkstemp(prefix="sibiact_ao_vis_", suffix=".png")
    os.close(fd)
    try:
        with open(path, "wb") as f:
            f.write(png_bytes)
        image = wx.Image(path, wx.BITMAP_TYPE_PNG)
        if not image.IsOk():
            return (0, 0, None)
        return (image.GetWidth(), image.GetHeight(), bytes(image.GetData()))
    finally:
        try:
            os.remove(path)
        except OSError:
            pass