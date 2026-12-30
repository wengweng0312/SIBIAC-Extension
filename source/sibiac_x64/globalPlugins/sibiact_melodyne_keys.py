# Modified by Wengweng Chen, 2026-12-30.
"""NVDA gesture catalogue only. The foreground Melodyne VST3 object resolves bindings."""
import addonHandler
import globalPluginHandler
import inputCore
import keyboardHandler
import core
import ctypes
import time
import ui

addonHandler.initTranslation()

def _melChinese():
    # Resolve once when NVDA loads the module. No global gettext changes.
    try:
        import languageHandler
        try:
            import config
            code = config.conf["general"]["language"]
        except Exception:
            code = None
        if str(code).lower() in ("windows", "system"):
            code = languageHandler.getWindowsLanguage()
        return str(code or languageHandler.getLanguage()).lower().replace("-", "_").split("_")[0] == "zh"
    except Exception:
        return False

_melZH = _melChinese()

EDIT = ('SIBIACT Melodyne — 音符編輯' if _melZH else 'SIBIACT Melodyne — Note editing')
CUT = ('SIBIACT Melodyne — 精準切割' if _melZH else 'SIBIACT Melodyne — Precision splitting')
PLAY = ('SIBIACT Melodyne — 播放與定位' if _melZH else 'SIBIACT Melodyne — Playback and navigation')
TOOLS = ('SIBIACT Melodyne — 工具與資訊' if _melZH else 'SIBIACT Melodyne — Tools and information')
# Stable ids are persisted by NVDA. Separate commands even when they share a handler.
commands = {
 "separatorLeft": (CUT, ('選擇左分隔線，掃聽後按 S 移動' if _melZH else 'Select left separator, scrub, then press S to move it'), "shift+alt+leftArrow"),
 "separatorRight": (CUT, ('選擇右分隔線，掃聽後按 S 移動' if _melZH else 'Select right separator, scrub, then press S to move it'), "shift+alt+rightArrow"),
 "markFollowFailure": (TOOLS, ('手動保存 Melodyne 定位異常診斷' if _melZH else 'Save Melodyne positioning diagnostics manually'), ""),
 "timeHead": (EDIT, ('Time 鎖定時選擇音頭' if _melZH else 'Select note start while the Time tool is locked'), "shift+leftArrow"),
 "timeTail": (EDIT, ('Time 鎖定時選擇音尾' if _melZH else 'Select note end while the Time tool is locked'), "shift+rightArrow"),
 "timeWhole": (EDIT, ('Time 鎖定時選擇整顆音符' if _melZH else 'Select the whole note while the Time tool is locked'), "shift+upArrow shift+downArrow"),
 "toggleBlobAudition": (EDIT, ('鎖定或解除音符循環試聽' if _melZH else 'Lock or release looped note audition'), "f8"),
 "heldPitchUp": (EDIT, ('鎖定時向上調整目前工具' if _melZH else 'Adjust the locked tool upward'), "upArrow"),
 "heldPitchDown": (EDIT, ('鎖定時向下調整目前工具' if _melZH else 'Adjust the locked tool downward'), "downArrow"),
 "heldFinePitchUp": (EDIT, ('鎖定時向上微調目前工具' if _melZH else 'Fine-tune the locked tool upward'), "alt+upArrow"),
 "heldFinePitchDown": (EDIT, ('鎖定時向下微調目前工具' if _melZH else 'Fine-tune the locked tool downward'), "alt+downArrow"),
 "heldDragFaster": (EDIT, ('加快拖動速度' if _melZH else 'Increase drag speed'), "= equals alt+= alt+equals"),
 "heldDragSlower": (EDIT, ('減慢拖動速度' if _melZH else 'Decrease drag speed'), "- minus alt+- alt+minus"),
 "blobDragFaster": (EDIT, ('加快數字鍵盤拖動速度' if _melZH else 'Increase drag speed with the numeric keypad'), "numpadAdd numpadPlus numLock+numpadPlus"),
 "blobDragSlower": (EDIT, ('減慢數字鍵盤拖動速度' if _melZH else 'Decrease drag speed with the numeric keypad'), "numpadSubtract numpadMinus numLock+numpadMinus"),
 "selectBlobLeft": (EDIT, ('選取上一顆音符並追蹤位置' if _melZH else 'Select previous note and track its position'), "leftArrow"),
 "selectBlobRight": (EDIT, ('選取下一顆音符並追蹤位置' if _melZH else 'Select next note and track its position'), "rightArrow"),
 "precisionMode": (CUT, ('進入或退出精準切割模式' if _melZH else 'Enter or exit precision split mode'), "shift+f8"),
 "heldAuditionLeft": (CUT, ('向左掃聽，請用單鍵或 Alt 組合' if _melZH else 'Scrub left with a single key or an Alt combination'), "alt+leftArrow"),
 "heldAuditionRight": (CUT, ('向右掃聽，請用單鍵或 Alt 組合' if _melZH else 'Scrub right with a single key or an Alt combination'), "alt+rightArrow"),
 "cutHeld": (CUT, ('在鎖定的試聽位置切割' if _melZH else 'Split at the locked audition position'), "s"),
 "escapeBlobAudition": (CUT, ('取消切割或解除試聽' if _melZH else 'Cancel the split or release audition'), "escape"),
 "editorSpace": (PLAY, ('從選取音符或目前位置播放與停止' if _melZH else 'Play or stop from the selected note or current position'), "space"),
 "melPause": (PLAY, ('REAPER 播放或停止並移動編輯游標' if _melZH else 'Play or stop in REAPER and move the edit cursor'), "control+space"),
 "locateTransport": (PLAY, ('定位播放位置' if _melZH else 'Locate playback position'), "alt+space"),
 "createSelectedNoteRange": (PLAY, ('建立所選音符的時間範圍' if _melZH else 'Create a time selection for the selected notes'), "control+f8"),
 "loopSelectedNotes": (PLAY, ('切換所選音符循環播放' if _melZH else 'Toggle looping the selected notes'), ""),
 "reaperNavigation": (PLAY, ('回到專案開頭' if _melZH else 'Go to project start'), "w"),
 "pageUp": (PLAY, ('移至上一小節並同步選音' if _melZH else 'Go to previous measure and follow the note'), "pageUp"),
 "pageDown": (PLAY, ('移至下一小節並同步選音' if _melZH else 'Go to next measure and follow the note'), "pageDown"),
 "activateMainTool": (TOOLS, ('切換主工具並追蹤狀態' if _melZH else 'Switch main tool and track its state'), "f1"),
 "pitchTool": (TOOLS, ('切換音高工具並報讀' if _melZH else 'Switch pitch tool and announce it'), "f2"),
 "formantTool": (TOOLS, ('切換共振峰工具並報讀' if _melZH else 'Switch formant tool and announce it'), "f3"),
 "amplitudeTool": (TOOLS, ('切換音量工具並報讀' if _melZH else 'Switch amplitude tool and announce it'), "f4"),
 "timeTool": (TOOLS, ('切換時間工具並報讀' if _melZH else 'Switch time tool and announce it'), "f5"),
 "separationTool": (TOOLS, ('切換分隔工具並報讀' if _melZH else 'Switch separation tool and announce it'), "f6"),
 "reportSelectedBlob": (TOOLS, ('報讀選取的音符資訊' if _melZH else 'Report selected note information'), "control+b"),
 "reportPitchInspectorGeometry": (TOOLS, ('診斷音高檢查器位置' if _melZH else 'Check pitch inspector position'), "control+shift+p"),
}
defaults = {inputCore.normalizeGestureIdentifier("kb:"+key): name
            for name, (_, _, keys) in commands.items() for key in keys.split()}
tools = {"pitchTool","formantTool","amplitudeTool","timeTool"}
scrub = {"heldAuditionLeft","heldAuditionRight"}
holdOnly = scrub | {"heldFinePitchUp","heldFinePitchDown","heldPitchUp","heldPitchDown","cutHeld","escapeBlobAudition"}

import os
import config
import wx
import gui
import globalVars

config.conf.spec["sibiactDiagnostics"] = {"enabled": "boolean(default=False)"}

def _diagLabel(zh,en):
    return zh if _melZH else en

class DiagnosticSettings(gui.settingsDialogs.SettingsPanel):
    title = "SIBIACT Melodyne"
    def makeSettings(self, sizer):
        self.enabled = wx.CheckBox(self,label=_diagLabel(
            "儲存 Melodyne 診斷紀錄（含外掛視窗截圖，預設關閉）(&D)",
            "Save Melodyne &diagnostics including plug-in window screenshots (off by default)"))
        self.enabled.SetValue(config.conf["sibiactDiagnostics"]["enabled"])
        sizer.Add(self.enabled)
        note=_diagLabel(
            "按套用或確定後生效。僅存於本機，不自動上傳。關閉後保留舊紀錄。資料夾為 ",
            "Apply or OK to save. Local only, no automatic upload. Turning off keeps previous files. Folder: ")
        self.folder=os.path.join(os.environ["LOCALAPPDATA"],"SIBIACT","Diagnostics")
        sizer.Add(wx.StaticText(self,label=note+self.folder))
        self.openButton=wx.Button(self,label=_diagLabel("開啟診斷資料夾(&O)","&Open diagnostics folder"))
        self.openButton.Bind(wx.EVT_BUTTON,self.openFolder)
        sizer.Add(self.openButton)
    def openFolder(self,event):
        try:
            os.makedirs(self.folder,exist_ok=True)
            os.startfile(self.folder)
        except OSError:
            ui.message(_diagLabel("無法開啟診斷資料夾。","Cannot open diagnostics folder."))
    def onSave(self):
        enabled=self.enabled.GetValue()
        if enabled!=config.conf["sibiactDiagnostics"]["enabled"]:
            config.conf["sibiactDiagnostics"]["enabled"]=enabled
            message=_diagLabel("已開啟診斷。請在 NVDA 設定的 SIBIACT Melodyne 選擇開啟診斷資料夾。","Diagnostics on. In NVDA settings, choose SIBIACT Melodyne, Open diagnostics folder.") if enabled else _diagLabel("診斷已關閉，保留舊紀錄。","Diagnostics off. Existing files kept.")
            core.callLater(250,ui.message,message)



class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        # Input Gestures enumerates class functions and the default map. Runtime
        # user-map lookup instead reads the instance, bypassing getScript.
        for name in commands:
            setattr(self,"script_"+name,None)
        self._gestureMap = {key:getattr(type(self),"script_"+name) for key,name in defaults.items()}

        panels=gui.settingsDialogs.NVDASettingsDialog.categoryClasses
        if not globalVars.appArgs.secure and DiagnosticSettings not in panels:
            panels.append(DiagnosticSettings)

    def terminate(self):
        panels=gui.settingsDialogs.NVDASettingsDialog.categoryClasses
        if DiagnosticSettings in panels:
            panels.remove(DiagnosticSettings)
        super().terminate()

    def getScript(self,gesture):
        return None

def publish(name,category,label):
    def metadata(self,gesture):
        return None
    metadata.__name__ = "script_"+name
    metadata.__doc__ = label
    metadata.category = category
    setattr(GlobalPlugin,metadata.__name__,metadata)

for name,(category,label,keyList) in commands.items():
    publish(name,category,label)

def resolve(gesture):
    for key in gesture.normalizedIdentifiers:
        for cls,name in inputCore.manager.userGestureMap.getScriptsForGesture(key):
            if cls is GlobalPlugin:
                return name if name in commands else None
    return False

def dispatch(obj,name,gesture):
    if not obj._melEditor():return
    held = getattr(obj,"_blobAuditionActive",False)
    if name in holdOnly and not held and not (name=="escapeBlobAudition" and getattr(obj,"_cutJob",None)):
        return
    if name=="loopSelectedNotes" and held:return
    handler = "speakTool" if name in tools else name
    default = commands[name][2].split()
    original = keyboardHandler.KeyboardInputGesture.fromName(default[0]) if default and name in (
        tools | {"activateMainTool","separationTool","selectBlobLeft","selectBlobRight","pageUp","pageDown","reaperNavigation"}) else gesture
    if name in scrub:
        mods=set(getattr(gesture,"modifierNames",()))
        if mods-{"alt"} or not getattr(gesture,"vkCode",None):
            ui.message(('掃聽請指定單鍵或 Alt 組合鍵' if _melZH else 'Assign a single key or an Alt combination for scrubbing'))
            return
    if name=="loopSelectedNotes":original=keyboardHandler.KeyboardInputGesture.fromName("space")
    generation=(getattr(obj,"_blobSelectionGeneration",0),getattr(obj,"_vst3HoldGeneration",0),obj.location)
    deadline=time.monotonic()+.8
    token=obj._melGestureToken=object()
    def invoke():
        if token is not obj._melGestureToken or not obj._melEditor():return
        if generation!=(getattr(obj,"_blobSelectionGeneration",0),getattr(obj,"_vst3HoldGeneration",0),obj.location):return
        if name not in holdOnly-{"cutHeld"} and any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (16,17,18,91,92)):
            if time.monotonic()<deadline:core.callLater(25,invoke)
            return
        return getattr(obj,"script_"+handler)(original)
    return invoke()
