# Modified by Wengweng Chen, 2026-12-30.
"""Local transient-value OCR for hand-written controls; no Auto Overlay state."""
import csv
import io
import math
import os
import re
import tempfile
from collections import deque


def find_tooltips(width, height, rgb):
    mask=bytearray(width*height)
    for i in range(width*height):
        r,g,b=rgb[i*3:i*3+3]
        mask[i]=180<=min(r,g,b) and max(r,g,b)<=238 and max(r,g,b)-min(r,g,b)<=8
    found=[]
    for i in range(len(mask)):
        if not mask[i]:continue
        mask[i]=0;queue=deque([i]);left=right=i%width;top=bottom=i//width;count=0
        while queue:
            p=queue.popleft();x=p%width;y=p//width;count+=1
            left=min(left,x);right=max(right,x);top=min(top,y);bottom=max(bottom,y)
            for q in (p-1 if x else -1,p+1 if x<width-1 else -1,p-width if y else -1,p+width if y<height-1 else -1):
                if q>=0 and mask[q]:mask[q]=0;queue.append(q)
        w=right-left+1;h=bottom-top+1
        if 35<=w<=210 and 10<=h<=36 and w>=2*h and count/(w*h)>=.45:
            found.append((max(0,left-1),max(0,top-1),min(width,right+2),min(height,bottom+2)))
    return found


def clean_pixels(width,height,rgb):
    # Scaled by four: trim the rounded border and text leaking from above.
    left=8;top=12;right=width-8;bottom=height-8;pad=20
    w=right-left+2*pad;h=bottom-top+2*pad
    out=bytearray([255])*(w*h*3)
    for y in range(top,bottom):
        for x in range(left,right):
            i=(y*width+x)*3
            value=0 if max(rgb[i:i+3])<110 else 255
            j=((y-top+pad)*w+x-left+pad)*3
            out[j:j+3]=bytes([value])*3
    return w,h,bytes(out)


def has_leading_minus(width,height,rgb):
    """Recognize AD2's thin minus glyph, which Tesseract often drops."""
    mask=bytearray(rgb[i*3]==0 for i in range(width*height))
    components=[]
    for i in range(len(mask)):
        if not mask[i]:continue
        mask[i]=0;queue=[i];left=right=i%width;top=bottom=i//width;count=0
        while queue:
            p=queue.pop();x=p%width;y=p//width;count+=1
            left=min(left,x);right=max(right,x);top=min(top,y);bottom=max(bottom,y)
            for q in (p-1 if x else -1,p+1 if x<width-1 else -1,p-width if y else -1,p+width if y<height-1 else -1):
                if q>=0 and mask[q]:mask[q]=0;queue.append(q)
        w=right-left+1;h=bottom-top+1
        if count>=20:components.append((left,top,w,h,count))
    # The scaled AD2 minus is a separate, wide 2--4 pixel-high component,
    # immediately to the left of the first full-height digit.
    glyphs=[item for item in components if item[3]>=20]
    if not glyphs:return False
    first=min(item[0] for item in glyphs)
    return any(x<first and first-(x+w)<=16 and 10<=w<=28 and 2<=h<=5
               for x,y,w,h,count in components)


def split_unit(width,height,rgb):
    occupied=[x for x in range(width) if any(rgb[(y*width+x)*3]==0 for y in range(height))]
    groups=[]
    for x in occupied:
        if not groups or x>groups[-1][-1]+1:groups.append([x])
        else:groups[-1].append(x)
    gaps=[(groups[i+1][0]-groups[i][-1]-1,i) for i in range(len(groups)-1)]
    if len(gaps)<2:return None
    ranked=sorted(gaps,reverse=True);gap,index=ranked[0]
    if gap<20 or gap<ranked[1][0]*1.8:return None
    split=(groups[index][-1]+groups[index+1][0])//2
    def part(left,right):
        ink=[(x,y) for y in range(height) for x in range(left,right) if rgb[(y*width+x)*3]==0]
        l=min(x for x,y in ink);r=max(x for x,y in ink)+1
        t=min(y for x,y in ink);b=max(y for x,y in ink)+1
        w=r-l+40;h=b-t+40;out=bytearray([255])*(w*h*3)
        for y in range(t,b):
            out[((y-t+20)*w+20)*3:((y-t+20)*w+20+r-l)*3]=rgb[(y*width+l)*3:(y*width+r)*3]
        return w,h,bytes(out)
    return part(0,split),part(split,width)


def ocr_words(tsv,min_conf=45):
    words=[]
    for row in csv.DictReader(io.StringIO(tsv),delimiter='\t'):
        if row.get('level')=='5' and row.get('text','').strip():
            try:
                if float(row.get('conf',-1))<min_conf:return ''
            except ValueError:return ''
            words.append(row['text'].strip())
    return ' '.join(words)


def numeric_value(tsv):
    value=ocr_words(tsv).replace('\u2212','-').replace('\u2013','-')
    value=re.sub(r'(?<=\d)\s*[@aA]\s*[sS]\b',' ms',value)
    # Require a complete numeric value; never read labels or neighbouring EQ rows.
    if re.fullmatch(r'[+-]?\d+(?:[.,]\d+)?\s*(?:dB|Hz|kHz|MHz|ms|s|st|%|x|oct|samples?|bpm)?',value,re.I):
        return value
    return ''


def ratio_value(tsv):
    """Recover AD2's fixed ``number : 1`` compressor ratio display."""
    value=ocr_words(tsv,30).replace(',','.')
    direct=re.fullmatch(r'(\d+(?:\.\d+)?)\s*[:/]\s*(\d+)',value)
    if direct:return direct.group(1)+' : '+direct.group(2)
    # Tesseract commonly joins the colon dots into a 5: 2.30 : 1 -> 2.3051.
    joined=re.fullmatch(r'(\d+\.\d{2})5(\d)',value)
    return joined.group(1)+' : '+joined.group(2) if joined else ''


def clean_unit(text):
    text=re.sub(r'\s+','',text).replace('@','m').replace('a','m').replace('A','m')
    return text if re.fullmatch(r'(?:dB|Hz|kHz|MHz|ms|s|st|%|x|oct|samples?|bpm)',text,re.I) else ''


def eq_numeric_value(tsv, control_name):
    """Parse a known single EQ cell without trusting surrounding OCR debris."""
    raw=ocr_words(tsv,0).replace('\u2212','-').replace('\u2013','-')
    raw=re.sub(r'(?i)\bHe\b','Hz',raw)
    parameter=control_name.rsplit(' ',1)[-1].lower()
    if parameter=='frequency':
        raw=re.sub(r'(?i)(?<=\d)\s*H2?\b',' Hz',raw)
        raw=re.sub(r'(?i)(?<=\d)\s*k\b',' kHz',raw)
        # Tesseract repeatedly reads the compact kHz suffix as kH, kk or kt.
        raw=re.sub(r'(?i)(?<=\d)\s*k(?:H|k|t)\.?\b',' kHz',raw)
        # The yellow band-5 separator is sometimes recognized as section sign;
        # the adjacent printed value in this form is 5.02 kHz.
        raw=re.sub(r'§\s*0?2\s*k', '5.02 k', raw, flags=re.I)
        # The coloured left separator is also recognized as a leading 1. For a
        # four-digit compact kHz reading, reconstruct AD2's displayed decimal.
        compact=re.search(r'\b1(\d)(\d{2})\s*kHz\b',raw,re.I)
        if compact:raw=raw[:compact.start()]+compact.group(1)+'.'+compact.group(2)+' kHz'+raw[compact.end():]
        # The same separator precedes integer-Hz values such as 632 Hz.
        compact_hz=re.search(r'\b1(\d{3})\s*Hz\b',raw,re.I)
        if compact_hz:raw=raw[:compact_hz.start()]+compact_hz.group(1)+' Hz'+raw[compact_hz.end():]
        # When the unit alone is clipped, AD2's decimal frequency display is
        # always in kHz.  Integer Hz values still require an OCR-visible unit.
        if re.fullmatch(r'\s*[+-]?\d+[.,]\d+\s*',raw):raw=raw.strip()+' kHz'
        match=re.search(r'[+-]?\d+(?:[.,]\d+)?\s*(?:k?Hz)',raw,re.I)
    elif parameter=='gain':
        raw=re.sub(r'(?i)(?<=\d)\s*(?:4B|aB|af|d)\b',' dB',raw)
        if re.fullmatch(r'\s*[+-]?\d+[.,]\d+\s*',raw):raw=raw.strip()+' dB'
        # The vertical band marker is consistently OCR'd as a leading 1 before
        # one-digit positive gains (0.0, 2.9, 3.2, etc.).
        phantom=re.search(r'(?<!\d)1([0-9][.,][0-9]+)\s*dB\b',raw,re.I)
        if phantom:raw=raw[:phantom.start()]+phantom.group(1)+' dB'+raw[phantom.end():]
        match=re.search(r'[+-]?\d+(?:[.,]\d+)?\s*(?:dB|aB)',raw,re.I)
    else:
        match=re.search(r'[+-]?\d+(?:[.,]\d+)?',raw)
    if not match:return ''
    value=match.group().replace('aB','dB').replace('AB','dB')
    # Reject syntactically valid OCR debris so the caller can try the gray
    # image. AD2 EQ gain is bounded well below 100 dB, and its frequency
    # display never reaches hundreds of kHz.
    try:
        number=float(re.search(r'[+-]?\d+(?:[.,]\d+)?',value).group().replace(',','.'))
        if parameter=='gain' and abs(number)>24:return ''
        if parameter=='frequency':
            if re.search(r'kHz',value,re.I) and abs(number)>30:return ''
            if not re.search(r'kHz',value,re.I) and abs(number)>30000:return ''
    except (AttributeError,ValueError):
        return ''
    return re.sub(r'\s+',' ',value).strip()


def request_box_value(control, delay=100):
    """Read one permanently printed EQ value with isolated Tesseract 5."""
    import wx
    sibi=control.sibi;token=object();sibi.ad_value_token=token
    def active():
        try:return getattr(sibi,'ad_value_token',None) is token and sibi.getFocused() is control
        except Exception:return False
    def capture():
        from ctypes import windll,byref
        from ctypes.wintypes import POINT
        from logHandler import log
        paths=[]
        try:
            if not active():return
            origin=POINT(0,0)
            if not windll.user32.ClientToScreen(sibi.hwnd,byref(origin)):return
            box=control.box.getBox();pad=3
            full_width=box.right-box.left+1
            # AD2 prints Freq/Gain/Q to the left of each value.  The legacy
            # symmetric box includes the label tail and coloured separator,
            # producing strings such as "$100 Hz" and "(0.0 dB".  Keep the
            # same action point, but OCR only the right-hand value cell.
            # Keep a sliver more of the leading digit/decimal and enough room for
            # the full kHz/dB suffix.  The 5-band cells are 60+ px apart, so this
            # remains inside the current value cell.
            left=max(0,box.left+int(full_width*.30));top=max(0,box.top-pad)
            width=box.right-left+1+18;height=box.bottom-box.top+1+2*pad
            screen=wx.ScreenDC();bitmap=wx.Bitmap(width,height);dc=wx.MemoryDC();dc.SelectObject(bitmap)
            try:dc.Blit(0,0,width,height,screen,origin.x+left,origin.y+top)
            finally:dc.SelectObject(wx.NullBitmap)
            source=bitmap.ConvertToImage().Scale(width*5,height*5,wx.IMAGE_QUALITY_HIGH)
            original=bytes(source.GetData());w=source.GetWidth();h=source.GetHeight()
            binary=bytes(0 if value<150 else 255 for value in original)
            def save(rgb):
                image=wx.Image(w,h);image.SetData(rgb)
                fd,path=tempfile.mkstemp(prefix='sibiac_eq_',suffix='.png');os.close(fd);paths.append(path)
                if not image.SaveFile(path,wx.BITMAP_TYPE_PNG):raise RuntimeError('EQ crop save failed')
                return path
            binary_path=save(binary);gray_path=save(original)
            def worker():
                from .tesseract_runtime import run_tsv
                try:
                    tsv,meta=run_tsv(binary_path,timeout=3,psm=7,
                        cancel_check=lambda:not active())
                    raw_binary=ocr_words(tsv,0) if meta.get('status')=='ok' else ''
                    value=eq_numeric_value(tsv,control.name) if meta.get('status')=='ok' else ''
                    raw_gray=''
                    if not value:
                        tsv,meta=run_tsv(gray_path,timeout=3,psm=7,
                            cancel_check=lambda:not active())
                        raw_gray=ocr_words(tsv,0) if meta.get('status')=='ok' else ''
                        value=eq_numeric_value(tsv,control.name) if meta.get('status')=='ok' else ''
                    log.info('AD2EQ5 raw_binary=%r raw_gray=%r parsed=%r control=%s',
                        raw_binary,raw_gray,value,control.name)
                    wx.CallAfter(deliver,value)
                except Exception:
                    log.exception('AD2 EQ Tesseract 5 failed');wx.CallAfter(deliver,'')
                finally:
                    for path in paths:
                        try:os.remove(path)
                        except OSError:pass
            def deliver(value):
                if not active():return
                import speech
                control._numeric_value=value
                log.info('AD2EQ5 result=%r control=%s',value,control.name)
                speech.speakMessage(control.name+', '+(value or 'value unavailable'))
            import threading
            threading.Thread(target=worker,name='SIBIAC-eq5',daemon=True).start()
        except Exception:
            log.exception('AD2 EQ local capture failed')
            for path in paths:
                try:os.remove(path)
                except OSError:pass
    wx.CallLater(delay,capture)


def request_value(control, delay=180):
    import wx
    sibi=control.sibi
    token=object();sibi.ad_value_token=token
    def active():
        import api
        try:
            focus=api.getFocusObject()
            return (getattr(sibi,'ad_value_token',None) is token
                    and getattr(focus,'windowHandle',None)==sibi.hwnd
                    and sibi.getFocused() is control)
        except Exception:return False
    def capture():
        from ctypes import windll,byref
        from ctypes.wintypes import POINT,RECT
        from logHandler import log
        try:
            if not active():return
            point=POINT(0,0);client=RECT()
            if not windll.user32.ClientToScreen(sibi.hwnd,byref(point)):return
            if not windll.user32.GetClientRect(sibi.hwnd,byref(client)):return
            box=control.kbox.getBox();x=box.left;y=box.top
            left=max(0,x-125);top=max(0,y-55)
            right=min(client.right,x+125);bottom=min(client.bottom,y+225)
            if right<=left or bottom<=top:return
            screen=wx.ScreenDC();bitmap=wx.Bitmap(right-left,bottom-top)
            dc=wx.MemoryDC();dc.SelectObject(bitmap)
            try:dc.Blit(0,0,right-left,bottom-top,screen,point.x+left,point.y+top)
            finally:dc.SelectObject(wx.NullBitmap)
            image=bitmap.ConvertToImage()
            regions=find_tooltips(image.GetWidth(),image.GetHeight(),bytes(image.GetData()))
            # Multiple candidate bubbles are uncertain; do not choose another value.
            if len(regions)!=1:
                log.info('AD2VALUE tooltip_candidates=%d',len(regions))
                if active():
                    import speech
                    speech.speakMessage(control.name+', value unavailable')
                return
            l,t,r,b=regions[0]
            crop=image.GetSubImage(wx.Rect(l,t,r-l,b-t))
            crop=crop.Scale(crop.GetWidth()*4,crop.GetHeight()*4,wx.IMAGE_QUALITY_HIGH)
            w,h,rgb=clean_pixels(crop.GetWidth(),crop.GetHeight(),bytes(crop.GetData()))
            paths=[]
            def save_pixels(pixels):
                w,h,rgb=pixels;img=wx.Image(w,h);img.SetData(rgb)
                fd,path=tempfile.mkstemp(prefix='sibiac_value_',suffix='.png');os.close(fd);paths.append(path)
                if not img.SaveFile(path,wx.BITMAP_TYPE_PNG):raise RuntimeError('Value crop save failed')
                return path
            path=save_pixels((w,h,rgb));parts=split_unit(w,h,rgb)
            split_paths=[save_pixels(part) for part in parts] if parts else []
            def worker():
                from .tesseract_runtime import run_tsv
                try:
                    text,meta=run_tsv(path,timeout=3,psm=7,cancel_check=lambda:getattr(sibi,'ad_value_token',None) is not token)
                    value=numeric_value(text) if meta.get('status')=='ok' else ''
                    if 'ratio' in control.name.lower() and not value:
                        value=ratio_value(text)
                    if value and has_leading_minus(w,h,rgb) and not value.startswith(('-', '+')):
                        value='-'+value
                    if split_paths:
                        # A wide printed gap can distinguish '4.8 s' from a
                        # misrecognized '4.85'. Verify the isolated unit first.
                        unit_tsv,unit_meta=run_tsv(split_paths[1],timeout=3,psm=10,cancel_check=lambda:getattr(sibi,'ad_value_token',None) is not token)
                        unit=clean_unit(ocr_words(unit_tsv,20))
                        if unit:
                            number_tsv,number_meta=run_tsv(split_paths[0],timeout=3,psm=7,cancel_check=lambda:getattr(sibi,'ad_value_token',None) is not token)
                            number=numeric_value(number_tsv)
                            if number and has_leading_minus(w,h,rgb) and not number.startswith(('-', '+')):
                                number='-'+number
                            split_value=number+' '+unit if re.fullmatch(r'[+-]?\d+(?:[.,]\d+)?',number) else ''
                            if split_value:value=split_value
                    wx.CallAfter(deliver,value)
                except Exception:
                    log.exception('AD2VALUE OCR failed')
                    wx.CallAfter(deliver,'')
                finally:
                    for item in paths:
                        try:os.remove(item)
                        except OSError:pass
            def deliver(value):
                if not active():return
                import speech
                log.info('AD2VALUE result=%r control=%s',value,control.name)
                speech.speakMessage(control.name+', '+(value or 'value unavailable'))
            import threading
            threading.Thread(target=worker,name='SIBIAC-value',daemon=True).start()
        except Exception:
            for item in locals().get('paths',[]):
                try:os.remove(item)
                except OSError:pass
            log.exception('AD2VALUE local capture failed')
    wx.CallLater(delay,capture)
