# Modified by Wengweng Chen, 2026-12-30.
"""Vovious 1.0.17, 1002x659 floating editor. Offline-testable RGB geometry."""
import re
from statistics import median
W=1002
STRIDE=W*3
def px(im,x,y):
    return im[STRIDE*y+3*x+1]

def locate(im):
    # Find the three bars of the menu, independent of the DWM title border.
    for y in range(74,95):
        for x in range(22,29):
            if all(sum(px(im,i,j)>120 for i in range(x-6,x+6))>=11 and px(im,x-6,j)>120 for j in (y-5,y,y+5)) and px(im,x-7,y)<120:
                return x-25,y-84
    return None

def mode(im):
    def level(x):
        return median(px(im,u,v) for v in range(75,94,3) for u in range(x-9,x+10,3))
    if level(486)<89 or level(515)>91:return None
    levels=[level(x) for x in (287,315,343,371,399,601)]
    if max(levels)<88:return None
    return ('pitch','timing',None,None,None,None)[levels.index(max(levels))]

def clear(im):
    # UI text and dialog buttons form clusters of bright pixels above the grid.
    for x in (42,200,332,490,664,763):
        dense=0
        for y in range(137,530):
            row=im[y*STRIDE+x*3+1:y*STRIDE+(x+175)*3:3]
            if len(re.findall(b'[\x96-\xff]',row))>23:dense+=1
            if dense>=8:return False
    return True

def edges(im):
    xs=[]
    for x in range(38,950):
        count=0
        for y in range(183,531,17):
            i=STRIDE*y+3*x
            if max(im[i],im[i+2])-im[i+1]>25:count+=1
        if count>=16:xs.append(x)
    return [round((a+b)/2) for a,b in runs(xs) if 2<=b-a+1<=9]

def runs(xs):
    a=b=None
    for x in xs:
        if a is None:a=x
        elif x>b+1:
            yield a,b
            a=x
        b=x
    if a is not None:yield a,b

def outline(im):
    bars=[]
    for y in range(146,601):
        off=STRIDE*y
        for m in re.finditer(b'[\x89-\xff]{9,}',im[off+1:off+STRIDE:3]):
            if not 38<m.start()<942:continue
            xs=[x for x in range(*m.span()) if min(im[off+3*x],im[off+3*x+2])>136]
            bars.extend((y,a,b+1) for a,b in runs(xs) if b-a>=8)
    boxes=[]
    for t,l,r in bars:
        for b,u,v in bars:
            if 11<=b-t<=66 and abs(l-u)<=3 and abs(r-v)<=3:
                if all(sum(max(px(im,x,y) for x in range(k-2,k+3))>130 for y in range(t+4,b-3))>.67*(b-t-7) for k in (l-3,r+3)):
                    boxes.append((l-3,t,r+3,b))
    return boxes

def notes(im,lines):
    pts=[]
    for l,r in zip(lines,lines[1:]):
        if r-l<11:continue
        pixels=set()
        for y in range(160,537):
            i=y*STRIDE
            for m in re.finditer(b'[\x77-\xff]+',im[i+3*(l+2):i+3*(r-1):3]):
                for x in range(l+2+m.start(),l+2+m.end()):
                    j=i+x*3
                    if im[j]-im[j+1]>65:pixels.add((x,y))
            for m in re.finditer(b'[\x77-\xff]+',im[i+3*(l+2)+2:i+3*(r-1)+2:3]):
                for x in range(l+2+m.start(),l+2+m.end()):
                    j=i+x*3
                    if im[j+2]-im[j+1]>65:pixels.add((x,y))
        if len(pixels)<24:continue
        ys=[y for x,y in pixels]
        if max(ys)-min(ys)>65:
            # Reject ambiguous layers but ignore a small rim or cursor halo.
            center=median(ys)
            body={(x,y) for x,y in pixels if abs(y-center)<=30}
            if len(body)<.80*len(pixels) or len(body)<24:continue
            pixels=body
            ys=[y for x,y in pixels]
        if max(ys)-min(ys)<5:continue
        mid=median(ys)
        def score(p):
            x,y=p
            return sum((x+i,y+j) in pixels for i in range(-2,3) for j in range(-2,3))-.65*abs(y-mid)-.28*abs(x-(l+r)/2)
        x,y=max(pixels,key=score)
        if score((x,y))>=4:pts.append((l,r,x,y))
    return pts

C4=('......#####......#.......','.....##...##....##.......','.....#.........#.#.......','.....#........#..#.......','.....#........#..#.......','.....#.....#.######......','.....##...##.....#.......','......#####......#.......')
def pitch(im,y):
    glyph=[''.join('#' if px(im,x,j)>135 else '.' for x in range(4,29)) for j in range(645)]
    hits=[]
    for j in range(146,635):
        if glyph[j].count('#')<4:continue
        if sum(a!=b for a,b in zip(''.join(glyph[j:j+8]),''.join(C4)))<=6:hits.append(j+3)
    if len(hits)!=1:return '音名未確認'
    c=hits[0]
    # Confirm the row spacing before using the calibrated scale.
    divs=[j for j in range(180,531) if median(im[j*STRIDE+121:j*STRIDE+2791:51])<47]
    if len(divs)<5 or sum(abs((j-c)%37.5-18.75)<2 for j in divs)<5:return '音名未確認'
    delta=(c-y)/37.5
    n=round(delta)
    name=('C','升 C','D','升 D','E','F','升 F','G','升 G','A','升 A','B')[n%12]
    return '約 '+name+' '+str(4+n//12)

def ruler(im):
    return b''.join(im[y*STRIDE+150:y*STRIDE+2780:6] for y in range(111,126,2))

def select(im,lines,direction):
    possible=notes(im,lines)
    if not possible:raise ValueError("這一頁沒有可辨識的音符")
    frames=outline(im)
    if len(frames)>1:raise ValueError("請先取消多選")
    if not frames:return possible[0 if direction>0 else -1],possible
    l,_,r,_=frames[0]
    if not any(abs(l-a)<=4 and abs(r-b)<=4 for a,b in zip(lines,lines[1:])):
        raise ValueError("選取框與分界不符，請重新掃描")
    wanted=[p for p in possible if (p[0]>=r-4 if direction>0 else p[1]<=l+4)]
    if not wanted:raise ValueError("已到本頁最後一顆" if direction>0 else "已到本頁第一顆")
    return wanted[0 if direction>0 else -1],possible

def report(im,target,possible):
    frames=outline(im)
    if len(frames)!=1:return None
    x,y,r,b=frames[0]
    if abs(target[0]-x)>4 or abs(target[1]-r)>4:return None
    return f"{possible.index(target)+1}，{pitch(im,(y+b)/2)}"

def headphone(im,box):
    # Require BOTH glyphs. Only click the left one. Clipped tools are skipped.
    l,t,r,b=box
    cx=(l+r)//2-12
    cy=b+37
    if cx<47 or cx>912 or cy>591:return None
    template=(
        '......#####....................####......',
        '.....##....##..................#####.....',
        '....##......#......................##....',
        '....#........#..............##......##...',
        '....#........#..............##......##...',
        '...####....###..............##......##...',
        '...####....###..............##......##...',
        '....###....###...............##..........',
        '.....##....##.................#####......',
        '.....#.....##..................####......')
    best=(999,None)
    for x in range(cx-2,cx+3):
        for y in range(cy-2,cy+3):
            errs=[sum((px(im,x+i-8,y+j-5)>125)!=(row[i]=='#')
                      for j,row in enumerate(template) for i in cols)
                  for cols in (range(1,16),range(26,40))]
            if max(errs)<=17 and sum(errs)<best[0]:
                best=sum(errs),(x,y)
    return best[1]

# NVDA adapter. Defer non-standard imports so the detector can be replayed offline.
import ctypes
from ctypes import wintypes as wt
import time

def active():
    import winUser
    h=winUser.getForegroundWindow()
    return h if h and winUser.getWindowText(h).startswith("VST3: Vovious (Vovious)") else 0

def origin(h):
    u=ctypes.windll.user32
    rect=wt.RECT()
    start=wt.POINT()
    if not u.GetClientRect(h,ctypes.byref(rect)) or not u.ClientToScreen(h,ctypes.byref(start)):
        raise ValueError("讀不到視窗位置")
    if not (998<=rect.right<=1002 and 600<=rect.bottom<=659):
        raise ValueError("僅支援 1002 乘 659 的浮動視窗")
    return start.x+(rect.right-W)//2,start.y+rect.bottom-658

def screen(pos):
    import wx
    bmp=wx.Bitmap(W,659)
    dc=wx.MemoryDC()
    dc.SelectObject(bmp)
    try:
        if not dc.Blit(0,0,W,659,wx.ScreenDC(),*pos):
            raise ValueError("畫面擷取失敗")
    finally:
        dc.SelectObject(wx.NullBitmap)
    return bytes(bmp.ConvertToImage().GetData())

def tell(s):
    import ui
    ui.message(s)

class Navigation:
    def __init__(self,h):
        self.h=h
        self.busy=False
        self.enabled=True
        self.last=None
        self.header=None
        self.pending=0

    def valid(self):
        return self.enabled and self.h==active()

    def stop(self,msg=None):
        self.enabled=False
        self.busy=False
        if msg:tell(msg)

    def run(self,fn,*args):
        from logHandler import log
        try:
            if not self.valid():
                self.stop()
                return
            fn(*args)
        except ValueError as e:
            log.info("Vovious navigation: %s",e)
            self.stop(str(e)+"，本次未選音")
        except Exception:
            log.exception("Vovious navigation aborted")
            self.stop("導覽已關閉，請查看紀錄")

    def later(self,delay,fn,*args):
        import core
        core.callLater(delay,self.run,fn,*args)

    def guard(self):
        import api,controlTypes
        obj=api.getFocusObject()
        if not self.valid() or origin(self.h)!=self.base or obj.role in (
            controlTypes.Role.EDITABLETEXT,controlTypes.Role.COMBOBOX,controlTypes.Role.SLIDER,
            controlTypes.Role.MENUITEM,controlTypes.Role.BUTTON,controlTypes.Role.LISTITEM):
            raise ValueError("焦點或視窗已改變")
        if any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,18)):
            raise ValueError("請放開滑鼠與修飾鍵")

    def read(self,expect):
        self.guard()
        im=screen(self.pos)
        if locate(im)!=(0,0) or mode(im)!=expect or not clear(im):
            raise ValueError("請關閉面板並回到音高模式與音符檢視")
        if self.header is not None and sum(abs(a-b)>24 for a,b in zip(self.header,ruler(im)))>10:
            raise ValueError("時間軸已改變")
        return im

    def click(self,x,y):
        import winUser
        self.guard()
        sx,sy=self.pos[0]+x,self.pos[1]+y
        u=ctypes.windll.user32
        for i,j in ((0,0),(-3,0),(3,0),(0,3),(0,-3)):
            if u.GetAncestor(u.WindowFromPoint(wt.POINT(sx+i,sy+j)),2)!=self.h:
                raise ValueError("目標被遮住")
        if self.last:
            t,a,b=self.last
            if (time.monotonic()-t)*1000<=u.GetDoubleClickTime()+40 and abs(x-a)<10 and abs(y-b)<10:
                raise ValueError("已阻止連點")
        if not u.SetCursorPos(sx,sy):raise ValueError("無法移動游標")
        self.guard()
        winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN,0,0,0,0)
        winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP,0,0,0,0)
        self.last=time.monotonic(),x,y

    def arrow(self,gesture):
        # Only take over plain arrows in a calibrated, unobstructed pitch editor.
        if self.busy:return
        try:
            self.base=origin(self.h)
            self.guard()
            off=locate(screen(self.base))
            if off is None:raise ValueError("toolbar")
            pos=tuple(a+b for a,b in zip(self.base,off))
            im=screen(pos)
            if mode(im)!="pitch" or not clear(im):raise ValueError("panel")
        except ValueError:
            self.stop()
            if active()==self.h:gesture.send()
            return
        direction=1 if gesture.mainKeyName.lower()=="rightarrow" else -1
        if self.header is not None and pos==self.pos and sum(abs(a-b)>24 for a,b in zip(self.header,ruler(im)))<=10:
            self.step(direction)
            return
        # A blank intro needs native horizontal paging, not automatic tool clicks.
        count=0
        for y in range(160,537,2):
            for i in range(y*STRIDE+120,y*STRIDE+2820,3):
                peak=max(im[i],im[i+2])
                if peak>118 and peak-im[i+1]>62:count+=1
            if count>=10:break
        if count<10:
            self.stop()
            if active()==self.h:gesture.send()
            return
        self.pending=direction
        self.start()

    def start(self,retries=12):
        self.busy=True
        if retries and any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (16,17,18,45,20,96)):
            self.later(65,self.start,retries-1)
            return
        self.base=origin(self.h)
        self.header=None
        self.guard()
        off=locate(screen(self.base))
        if off is None:raise ValueError("找不到 Vovious 工具列")
        self.pos=tuple(a+b for a,b in zip(self.base,off))
        im=self.read('pitch')
        self.header=ruler(im)
        self.click(315,84)
        self.later(160,self.scan)

    def scan(self):
        im=self.read('timing')
        self.lines=edges(im)
        self.click(287,84)
        self.later(160,self.ready)

    def ready(self):
        im=self.read('pitch')
        self.busy=False
        if len(self.lines)<2 or not notes(im,self.lines):
            raise ValueError("本頁沒有足夠的音符分界")
        if self.pending:
            direction,self.pending=self.pending,0
            self.step(direction)
        else:
            tell("已重新掃描，左右鍵選音")

    def step(self,direction):
        if self.busy:return
        self.busy=True
        self.guard()
        # Move off note tools before reading the selection and targeting a neighbor.
        ctypes.windll.user32.SetCursorPos(self.pos[0]+745,self.pos[1]+84)
        self.later(90,self.go,direction)

    def go(self,direction):
        im=self.read('pitch')
        try:target,possible=select(im,self.lines,direction)
        except ValueError as e:
            self.busy=False
            tell(str(e))
            return
        _,_,x,y=target
        self.click(x,y)
        self.later(130,self.confirm,target,possible)

    def confirm(self,target,possible):
        im=self.read('pitch')
        result=report(im,target,possible)
        self.busy=False
        if not result:
            tell("未確認選取")
            return
        try:
            box=outline(im)[0]
            point=headphone(im,box)
            if point and self.last:
                pos=wt.POINT()
                if (ctypes.windll.user32.GetCursorPos(ctypes.byref(pos))
                        and (pos.x,pos.y)==self.last[1:]
                        and time.monotonic()-self.last[0]<0.6):
                    self.click(*point)
        except ValueError:
            pass  # Preview is optional. Keep the verified selection report.
        if self.valid():tell(result)
