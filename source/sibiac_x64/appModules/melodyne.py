# -*- coding: utf-8 -*-
# Single Image Blob Interface Accessible Control
#
# SIBIAC based NVDA Application Module
# Melodyne
#
# AZ (www.azslow.com), 2018 - 2023
# Modified by Wengweng Chen, 2026-12-30.
# Accessibility implementation assistance provided by OpenAI Codex.
from __future__ import absolute_import
from __future__ import division
from __future__ import print_function

import appModuleHandler
from NVDAObjects.window import Window
from NVDAObjects.IAccessible import IAccessible
import speech
from logHandler import log
import eventHandler
import time
import queueHandler
import core
import oleacc
import controlTypes
import winUser
import keyboardHandler
import winBindings
import api
import ctypes
import re

from .sibiac import *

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

_melEnglish = {'診斷儲存忙碌，請稍後再試': 'Diagnostic storage busy. Try again later',
 '定位診斷儲存失敗': 'Could not save positioning diagnostics',
 '已儲存定位診斷': 'Positioning diagnostics saved',
 '音符或工具已改變': 'Note or tool changed',
 '位置改變，未調整': 'Position changed. No adjustment made',
 '請放開修飾鍵並確認 Attack Speed，未調整': 'Release modifiers and check Attack Speed. No adjustment made',
 '調整中斷，請檢查': 'Adjustment interrupted. Please check',
 '時間位置改變，請檢查': 'Timing changed. Please check',
 'Attack Speed 變化未確認，請檢查': 'Attack Speed change unconfirmed. Please check',
 'Attack Speed 方向未確認，請檢查': 'Attack Speed direction unconfirmed. Please check',
 'Attack Speed 顯示已變更，數值未辨識': 'Attack Speed display changed. Value unreadable',
 '，請重新選音': '. Reselect the note',
 '請單按 F5 選 Time，或快按三次並確認 Attack Speed 百分比': 'Press F5 once for Time or three times quickly and verify '
                                            'the Attack Speed percentage',
 '請放開修飾鍵並確認時間工具': 'Release modifiers and confirm the Time tool',
 '畫面改變，請用左右鍵重新選音': 'View changed. Reselect with Left or Right',
 '未確認選取的音符，請用左右鍵重新選音': 'Selected note unconfirmed. Reselect with Left or Right',
 '時間鎖定，整顆音符': 'Time locked, whole note',
 '，Alt 加左右鍵調整': '. Adjust with Alt plus Left or Right',
 'Attack Speed 鎖定，數值未辨識': 'Attack Speed locked, value unreadable',
 '調整中，請稍候': 'Adjusting. Please wait',
 '音頭': 'Note start',
 '音尾': 'Note end',
 '整顆音符': 'Whole note',
 '畫面已變，請重新選音': 'View changed. Reselect the note',
 '無法安全拖動，仍然鎖定': ' cannot be dragged safely. Still locked',
 '音符中心': 'Note center',
 '位置改變，已解除時間鎖定': 'Position changed. Time unlocked',
 '位置改變，未拖動': 'Position changed. No drag performed',
 '時間調整取消': 'Timing adjustment canceled',
 '時間調整中斷，請檢查': 'Timing adjustment interrupted. Please check',
 '提前': ' earlier by ',
 '延後': ' later by ',
 ' 像素': ' pixels',
 '未偵測到移動，仍鎖定': 'No movement detected. Still locked on ',
 '未偵測到移動，已解除時間鎖定': 'No movement detected. Time unlocked',
 '未見移動': ' unchanged',
 '，已解除鎖定': '. Unlocked',
 '已拖動，未確認兩端位置，已解除鎖定': 'Dragged. Endpoints unconfirmed. Unlocked',
 '請確認 Melodyne 編輯器位於前景且未遮擋': 'Bring Melodyne editor to the foreground and keep it unobstructed',
 '無法擷取定位診斷': 'Cannot capture positioning diagnostics',
 ' 數值未辨識': ' value unreadable',
 'Attack Speed，請用 Alt 加左右鍵': 'Attack Speed. Use Alt plus Left or Right',
 '時間鎖定解除': 'Time unlocked',
 '請先放開 Alt': 'Release Alt first',
 '分隔線未移動': 'Separator not moved',
 '選音已變，未移動': 'Selection changed. Not moved',
 '分隔線未確認，未移動': 'Separator unconfirmed. Not moved',
 '移動結果未確認，請檢查': 'Move unconfirmed. Please check',
 '位置改變，未移動': 'Position changed. Not moved',
 '分隔線已移動': 'Separator moved',
 '工具已變，未移動': 'Tool changed. Not moved',
 '已取消': 'Canceled',
 '左分隔線': 'Left separator',
 '右分隔線': 'Right separator',
 '切割請使用音高工具': 'Use the pitch tool to split',
 '掃聽位置未確認，未切割': 'Scrub position unconfirmed. Not split',
 '請先放開方向鍵': 'Release the arrow keys first',
 '未切割，請用音高工具重新鎖定，僅水平試聽': 'Not split. Lock again with the pitch tool and audition horizontally only',
 '請先重新選音並鎖定': 'Reselect and lock the note first',
 '無法確認音符，已解除鎖定': 'Note unconfirmed. Unlocked',
 '位置未確認，未切割': 'Position unconfirmed. Not split',
 '切割結果未確認，請檢查': 'Split unconfirmed. Please check',
 '太靠近分隔線，未切割': 'Too close to a separator. Not split',
 '已偵測到新分隔線': 'New separator detected',
 '未確認音符，未調整音高': 'Note unconfirmed. Pitch unchanged',
 '時間未鎖定，請先選音再按 F8': 'Time not locked. Select a note and press F8',
 '請放開修飾鍵，再按 F8': 'Release modifiers, then press F8',
 '修音模式': 'Pitch editing mode',
 '位置未確認，已退出': 'Position unconfirmed. Exited',
 '已退出，請重新選音': 'Exited. Reselect the note',
 '請先選 F2 音高工具': 'Select the pitch tool with F2 first',
 '請確認主工具、音高、共振峰或音量工具': 'Confirm the main, pitch, formant or amplitude tool',
 '請重新選音，未確認音符主體': 'Reselect the note. Note body unconfirmed',
 '請確認音高工具與時間尺': 'Check the pitch tool and time ruler',
 '精準切割模式': 'Precision split mode',
 '音高調變試聽': 'Pitch modulation audition',
 '音高漂移試聽': 'Pitch drift audition',
 '共振峰試聽': 'Formant audition',
 '音量試聽': 'Amplitude audition',
 '時間步幅 ': 'Time step ',
 'Attack Speed 鎖定 ': 'Attack Speed locked at ',
 '，': ', '}
_melChineseLabels = {'Algorithm item position not verified. No action taken.': '演算法項目位置未確認，未執行',
 'Algorithm menu not detected. Press Escape and reopen it.': '未偵測到演算法選單，請按 Esc 再開啟',
 'Audition failed; mouse released': '試聽失敗，滑鼠已放開',
 'Audition position recorded for checking. No split performed': '已記錄試聽位置供檢查，未切割',
 'Blob drag temporarily disabled': '音符拖動暫時停用',
 'Blob held': '音符已鎖定',
 'Blob held, press F8 to release': '音符已鎖定，按 F8 解除',
 'Blob released': '音符已放開',
 'Blob released. Select a note before preparing the view': '音符已放開，請先選音再調整檢視',
 'Blob released: editor context changed': '編輯區狀態改變，已放開音符',
 'Blob released: editor edge reached': '已到編輯區邊緣，已放開音符',
 'Blob view prepared': '音符檢視已就緒',
 'Boundary check failed. No split performed': '邊界檢查失敗，未切割',
 'Category not verified. No click performed': '分類未確認，未點擊',
 'Chords and Keys. Up and Down select an item. Enter runs analysis. Left returns.': '和弦與調性。上下鍵選擇，Enter '
                                                                                    '分析，左鍵返回',
 'Cut position expired. Record it again with F8': '切割位置已過期，請按 F8 重新記錄',
 'Default item position not verified. No action taken.': '預設項目位置未確認，未執行',
 'Diagnostic: no current verified candidate. In Editor, press Left or Right once.': '診斷未找到可確認的音符，請在編輯區按一次左或右鍵',
 'Edit menu not detected. Press Escape and reopen it.': '未偵測到編輯選單，請按 Esc 再開啟',
 'Edit menu not detected. Press Escape and reopen with Down arrow.': '未偵測到編輯選單，請按 Esc 再按下方向鍵開啟',
 'Edit menu. Press Down arrow to browse. Commands are not connected yet.': '編輯選單。按下方向鍵瀏覽，尚未支援執行指令',
 'Editor layout changed': '編輯區配置已變更',
 'Import Tempo activation is not supported by this overlay yet.': '尚未支援匯入速度',
 'In Editor, press Shift F8 to fit the pitch range': '在編輯區按 Shift 加 F8 調整音高顯示範圍',
 'Item label not verified. No click performed': '項目標籤未確認，未點擊',
 'Item unavailable or availability unknown. No click performed': '項目不可用或狀態不明，未點擊',
 'Key context menu requested. Press Down to browse, Enter to activate, Escape to close': '已請求開啟調性快顯選單，下方向鍵瀏覽，Enter '
                                                                                         '執行，Esc 關閉',
 'Key menu not detected. Press Enter to open, or Escape to close': '未偵測到調性選單，按 Enter 開啟或 Esc 關閉',
 'Key track not detected. Enable Show Keys in Options': '未偵測到調性軌，請在選項開啟顯示調性',
 'Looping selected notes': '循環播放所選音符',
 'Macro position could not be verified. No action taken.': '巨集位置未確認，未執行',
 'Macros. Press Down to select an item, Enter to open its dialog, or Left to return.': '巨集。下方向鍵選擇，Enter '
                                                                                       '開啟對話框，左鍵返回',
 'Main Tool active': '主工具已啟用',
 'Menu closure could not be verified. No key was sent to REAPER.': '無法確認選單已關閉，未轉送按鍵給 REAPER',
 'Note Editor submenu not detected. Press Escape to return': '未偵測到音符編輯器子選單，按 Esc 返回',
 'Open Scale requested': '已請求開啟音階',
 'Option label not verified. No click performed': '選項標籤未確認，未點擊',
 'Options menu not detected. Press Escape and reopen it.': '未偵測到選項選單，請按 Esc 再開啟',
 'Pitch deviation is read only': '音高偏差唯讀',
 'Pitch drag test complete': '音高拖動測試完成',
 'Pitch geometry recorded': '已記錄音高欄位位置',
 'Pitch scrollbar not detected. View unchanged': '未偵測到音高捲軸，檢視未變更',
 'Pitch value is read only': '音高值唯讀',
 'Pitch view fit requested. Press Left or Right to locate a note again': '已請求調整音高範圍，請用左右鍵重新定位音符',
 'Position not recorded: view changed': '檢視改變，未記錄位置',
 'Position recording failed. Mouse is released': '記錄位置失敗，已放開滑鼠',
 'Prepared blob center not found': '找不到調整後的音符中心',
 'Press Down arrow to open the menu': '按下方向鍵開啟選單',
 'Press Down arrow to select a Settings item first.': '請先按下方向鍵選擇設定項目',
 'Press Down to select a detected menu item, or Escape to close': '按下方向鍵選擇已偵測的項目，或按 Esc 關閉',
 'Press Down to select a verified default item first.': '請先按下方向鍵選擇已確認的預設項目',
 'Press Down to select a verified submenu item first.': '請先按下方向鍵選擇已確認的子選單項目',
 'Press Down to select an Algorithm item first.': '請先按下方向鍵選擇演算法',
 'Press Enter to toggle this option': '按 Enter 切換此選項',
 'Press F8 to prepare the selected blob first': '請先按 F8 準備所選音符',
 'Press Left or Right once to locate the selected blob': '按一次左或右鍵定位所選音符',
 'REAPER navigation unavailable. No key forwarded': 'REAPER 導覽不可用，未轉送按鍵',
 'Release Alt and try again': '放開 Alt 後再試',
 'Release Control first': '請先放開 Control',
 'Release F8 and select Pitch tool for audition position': '放開 F8 並選擇音高工具以定位試聽位置',
 'Release modifiers and press Space to play': '放開修飾鍵，按空白鍵播放',
 'Release mouse and modifier keys first': '請先放開滑鼠和修飾鍵',
 'Release the mouse hold before selecting another note.': '請先放開滑鼠再選其他音符',
 'Select a blob with left or right first': '請先用左右鍵選音',
 'Select a detected Note Editor item first': '請先選擇已偵測的音符編輯器項目',
 'Select a detected Options item with Up or Down first': '請先用上下鍵選擇已偵測的選項',
 'Select a menu item first': '請先選擇選單項目',
 'Select a submenu with Up or Down first. Direct commands are not connected yet.': '請先用上下鍵選擇子選單，尚不支援直接指令',
 'Selected blob found': '已找到所選音符',
 'Selected blob not found': '找不到所選音符',
 'Selected note loop stopped': '已停止循環播放所選音符',
 'Selected note range ready': '所選音符範圍已就緒',
 'Set Default menu not detected. Press Escape and reopen it.': '未偵測到設為預設值選單，請按 Esc 再開啟',
 'Set Default. Up and Down select an item. Enter changes the default. Left returns.': '設為預設值。上下鍵選擇，Enter '
                                                                                      '更改預設值，左鍵返回',
 'Settings menu not detected. Press Escape and reopen with Down arrow.': '未偵測到設定選單，請按 Esc 再按下方向鍵開啟',
 'Settings menu. Press Down arrow to select an item.': '設定選單。按下方向鍵選擇項目',
 'Submenu item activation is not connected yet. Press Left to return.': '尚不支援執行子選單項目，按左鍵返回',
 'Submenu item controls are not connected yet. Press Escape to return to Options.': '尚不支援操作子選單，按 Esc '
                                                                                    '返回選項',
 'Submenu items are not connected yet. Press Escape to return to Options.': '尚不支援子選單項目，按 Esc 返回選項',
 'Submenu not detected. Press Left and reopen it.': '未偵測到子選單，請按左鍵再開啟',
 'Submenu position could not be verified. No action taken.': '子選單位置未確認，未執行',
 'Too close to a possible note boundary. Choose another audition position. No split performed': '太靠近可能的音符邊界，請另選試聽位置，未切割',
 'Use DAW activation is not supported by this overlay yet.': '尚不支援使用編曲軟體的分析結果',
 'Use Up and Down to select an item. Press Escape to return to the menu bar.': '用上下鍵選擇項目，Esc 返回選單列',
 'Blob held. F8 or Escape to release': '音符已鎖定，按 F8 或 Esc 解除',
 'Enable Show Keys in Options first. Press Enter to right-click the displayed key track. Opening the menu does not change the key. Use Up and Down to browse, Enter to activate. Escape is passed to Melodyne.': '先在選項開啟顯示調性。按 '
                                                                                                                                                                                                                 'Enter '
                                                                                                                                                                                                                 '在調性軌按滑鼠右鍵，開啟選單不會改變調性。上下鍵瀏覽，Enter '
                                                                                                                                                                                                                 '執行，Esc '
                                                                                                                                                                                                                 '交由 '
                                                                                                                                                                                                                 'Melodyne '
                                                                                                                                                                                                                 '處理。',
 'Up and Down choose a category. Right or Enter expands it. Tab reaches Cancel. Scale selection and OK are not connected yet.': '上下鍵選擇分類，右鍵或 '
                                                                                                                                'Enter '
                                                                                                                                '展開，Tab '
                                                                                                                                '移至取消。尚不支援選擇音階與確認。',
 'Left and Right select a menu. Down opens it. In Settings, Up and Down select an item and Enter activates it. In Edit, Up and Down browse the outer menu. Right or Enter opens a submenu. Left returns. In Macros, Up and Down select an item and Enter opens its dialog. Other submenu item speech and direct Edit commands are not connected yet. Escape returns. Other popup menus are not supported yet.': '左右鍵選擇選單，下方向鍵開啟。設定選單內上下鍵選擇，Enter '
                                                                                                                                                                                                                                                                                                                                                                                                                '執行。編輯選單內上下鍵瀏覽，右鍵或 '
                                                                                                                                                                                                                                                                                                                                                                                                                'Enter '
                                                                                                                                                                                                                                                                                                                                                                                                                '開啟子選單，左鍵返回。巨集內上下鍵選擇，Enter '
                                                                                                                                                                                                                                                                                                                                                                                                                '開啟對話框。尚不支援其他子選單項目報讀及直接編輯指令。Esc '
                                                                                                                                                                                                                                                                                                                                                                                                                '返回，尚不支援其他快顯選單。'}
# Translate only at the speech boundary. Never change tool identifiers,
# accessibility object names, gesture ids, log strings or cut guard comparisons.
_melWords = _melChineseLabels if _melZH else _melEnglish
_melTokens = re.compile("|".join(map(re.escape, sorted(_melEnglish, key=len, reverse=True))))
_melNeutral = re.compile(r"(?:[0-9.+%#–-]+|[,\s]|[A-G](?:b|#)?(?=\s|[-0-9]|$)|F8|Shift|Control|Alt)")

def _melText(text):
    if not text or not isinstance(text, str):
        return text
    if _melZH:
        if text in _melWords:
            return _melWords[text]

        for pattern, fmt in (
            (r"Drag speed (\d+) of (\d+)", "拖動速度第 {} 級，共 {} 級"),
            (r"Drag speed (\d+) percent", "拖動速度 {}%"),

            (r"Possible boundaries: left (\d+) pixels, right (\d+) pixels\. Awaiting verification\. No split performed", "可能邊界，左 {} 像素，右 {} 像素。待確認，未切割"),
            (r"Note boundaries not verified: (.+)\. No split performed", "音符邊界未確認，未切割。{}"),
            (r"View unchanged\. Still detected as held: (.+)\. Release, then try Shift F8 again", "檢視未改變。請先放開 {}，再按 Shift 加 F8"),
        ):
            match = re.fullmatch(pattern, text)
            if match:
                return fmt.format(*match.groups())
    if _melZH or not re.search("[一-龥]", text):
        return text
    # Accept a compound message only when the complete string is understood.
    # Unrecognized OCR or user content must survive intact.
    parts = []
    pos = 0
    while pos < len(text):
        token = _melTokens.match(text, pos)
        if token:
            parts.append(_melWords[token.group()])
        else:
            token = _melNeutral.match(text, pos)
            if not token:
                if text.startswith(("Attack Speed ", "Attack speed "), pos):
                    parts.append(text[pos:pos+12])
                    pos += 12
                    continue
                return text
            parts.append(token.group())
        pos = token.end()
    return "".join(parts)

class _MelSpeech:
    def __init__(self, original):
        self.original = original

    def __getattr__(self, attr):
        return getattr(self.original, attr)

    def speakMessage(self, text, *args, **kwargs):
        return self.original.speakMessage(_melText(text), *args, **kwargs)

speech = _MelSpeech(speech)

def _melControlSpeak(self, text, cancel=True):
    if _melZH:
        for suffix, label in _melHints.items():
            if text.endswith(suffix):
                text = text[:-len(suffix)] + label
                break
    return Control.speak(self, _melText(text), cancel)

_melHints = {
    ", press Enter to click":"，按 Enter 點擊",
    ", press Right or Enter to expand":"，按右鍵或 Enter 展開",
    ", press Enter to activate":"，按 Enter 執行",
    ", press Enter to toggle":"，按 Enter 切換",
    ", submenu, press Right or Enter to open":"，子選單，按右鍵或 Enter 開啟",
    ", Enter changes the default":"，按 Enter 變更預設值",
    ", Enter changes the algorithm":"，按 Enter 變更演算法",
    ", press Enter to analyze":"，按 Enter 分析",
    ", press Down arrow to open the menu":"，按下方向鍵開啟選單",
    ", opens dialog":"，開啟對話框",
    ", activation not supported yet":"，尚不支援執行",
    ", activation not supported by this overlay yet":"，尚不支援執行",
    " clicked. Reopen Options to check its state.":"，已點擊，請重新開啟 Options 確認狀態",
    " clicked. Reopen the submenu to check its state":"，已點擊，請重新開啟子選單確認狀態",
    " clicked":"，已點擊",
    " expansion requested. Scale list is not connected yet":"，已請求展開，尚不支援音階清單",
    " submenu requested. Up and Down browse, Enter activates, Escape returns.":"，已請求開啟子選單，上下鍵瀏覽，Enter 執行，Esc 返回",
    " submenu requested. Press Escape to return. Submenu items are not connected yet.":"，已請求開啟子選單，按 Esc 返回，尚不支援子選單項目",
    ". Submenu opening requested. Item speech is not connected yet. Press Left to return.":"，已請求開啟子選單，尚不支援報讀項目，按左鍵返回",
}



class Fader(Label):
	def __init__(self, name, sibi, left_top, right_bottom, scroll_pt, opt):
		super(Fader,self).__init__( name, sibi, left_top, right_bottom, opt )
		self.fader = Box(sibi.hwnd, sibi.xScale(scroll_pt), sibi.yScale(scroll_pt))
		self.type = "Fader"

	def onUp(self):
		self.fader.getBox().moveTo()
		MouseScroll(120)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		self.fader.getBox().moveTo()
		MouseScroll(-120)
		self.sibi.speakAfter(self.reactionTime())
		return True


class MelodyneEditText(Label):
	def __init__(self, name, sibi, left_top, right_bottom, opt = None, getShift = None):
		super(MelodyneEditText,self).__init__(name, sibi, left_top, right_bottom, ("dynamic_text",), getShift)
	
	def _isEditing(self):
		box = self.box.getBox()
		i = FindNearestColor(box.hwnd, box.right, box.bottom, (0xc2c2c2, 0xf4c295))
		return i == 1
	
	def onEnter(self):
		if self._isEditing():
			self.sibi.speakAfter(self.reactionTime())
			return False
		box = self.box.getBox()
		box.leftClick()
		box.leftClick()
		speech.cancelSpeech()
		speech.speakMessage("Text edit")
		return True
	
	def focusLost(self):
		if self._isEditing():
			box = self.box.getBox()
			outside = Box(box.hwnd, box.right + 5, box.bottom + 5)
			outside.leftClick()

class MelodyneEditFilter(MelodyneEditText):

	def _isEditing(self):
		box = self.box.getBox()
		i = FindNearestColor(box.hwnd, box.left + 10, box.top - 2, (0xc1c1c1, 0xdcc1a9))
		return i == 1

	def focusLost(self):
		if self._isEditing():
			box = self.box.getBox()
			outside = Box(box.hwnd, box.left - 10, box.top)
			outside.leftClick()

	def getTextInfo(self):
		type, name, text = super(MelodyneEditFilter, self).getTextInfo()
		if text == "Q":
			text = "Not set"
		return ( type, name, text )
			
class MelodyneToolEdit(MelodyneEditText):

	def isFocusable(self):
		i = self.sibi.tools._getCurrentTab()
		return i is not None and i > 0 and i != 7
	
	def getTextInfo(self):
		i = self.sibi.tools._getCurrentTab()
		if i is None or i == 0 or i == 7:
			return ("", "", "")
		type, name, text = super(MelodyneToolEdit,self).getTextInfo()
		if i == 1:
			name = "Selected note"
		else:
			name = self.sibi.tools.ctrl[i].name
		return (type, name, text)

class MelodyneToolEdit2(MelodyneEditText):

	def isFocusable(self):
		i = self.sibi.tools._getCurrentTab()
		return i == 1
	
	def getTextInfo(self):
		i = self.sibi.tools._getCurrentTab()
		if i is None or i < 1 or i > 2:
			return ("", "", "")
		type, name, text = super(MelodyneToolEdit2,self).getTextInfo()
		name = "Pitch deviation"
		return (type, name, text)

class MelodyneVST3ToolEdit(MelodyneToolEdit):
	"""Read-only hosted inspector until its exact clickable HWND is verified."""
	def isFocusable(self):
		i = self.sibi.tools._getCurrentTab()
		return i in (1, 2, 3, 4) or (i is not None and self.sibi.tools.ctrl[i].name == "Attack speed")

	def getTextInfo(self):
		i = self.sibi.tools._getCurrentTab()
		# The first inspector changes from a note name to a percentage for
		# the two Pitch subtools. Keep the shared/standalone parser unchanged.
		if i is not None and self.sibi.tools.ctrl[i].name in ("Note separation", "Separation type"):
			return ("", "", "")
		self.box.kind = "percent" if i in (3, 4) or (i is not None and self.sibi.tools.ctrl[i].name == "Attack speed") else "note"
		type, name, text = super(MelodyneVST3ToolEdit, self).getTextInfo()
		if self.sibi.tools._getCurrentTab() == 2:
			name = "Selected note"
		if text in ("", "Empty"):
			text = "Value unavailable"
		return (type, name, text)

	def onEnter(self):
		speech.speakMessage("Pitch value is read only")
		return True

	def focusLost(self):
		pass

class MelodyneVST3ToolEdit2(MelodyneToolEdit2):
	def isFocusable(self):
		i = self.sibi.tools._getCurrentTab()
		return i in (1, 2)

	def getTextInfo(self):
		if self.sibi.tools._getCurrentTab() not in (1, 2):
			# There is no cent-deviation readout for modulation or drift.
			return ("", "", "")
		type, name, text = super(MelodyneVST3ToolEdit2, self).getTextInfo()
		# A failed crop is not evidence of zero deviation. Read an explicit zero.
		if text in ("", "Empty"):
			text = "Pitch deviation unavailable"
		return (type, name, text)

	def onEnter(self):
		speech.speakMessage("Pitch deviation is read only")
		return True

	def focusLost(self):
		pass

class MelodynePitchValueBox(Box):
	"""OCR a short Melodyne inspector value using nearby vertical samples.

	The hosted UI renders these fields only about 13 pixels high. A one-pixel
	baseline difference can turn a valid note name into border-like glyphs, so
	accept only values that match the known note/deviation formats.
	"""
	def __init__(self, hwnd, left, top, right, bottom, kind):
		super(MelodynePitchValueBox, self).__init__(hwnd, left, top, right, bottom)
		self.kind = kind

	def invalidate(self):
		pass

	def _normalise(self, text):
		text = text.replace("\u2212", "-").replace("\u2013", "-").strip()
		if self.kind == "note":
			compact = re.sub(r"\s+", "", text)
			match = re.search(r"(?i)([A-G])([#b]?)(-?\d)", compact)
			if match:
				letter = match.group(1).upper()
				accidental = match.group(2)
				return letter + accidental + " " + match.group(3)
			return ""
		match = re.search(r"([+-]?\d{1,3})\s*(?:c(?:en)?t?s?)?", text, re.I)
		if match:
			value = match.group(1)
			return value + " ct"
		return ""

	def getText(self, ch=None):
		# Prefer the tight measured crop, then tolerate a slightly different
		# baseline/antialiasing position without admitting field borders.
		for dy, dt, db in ((0, 0, 0), (-1, -1, 1), (1, -1, 1), (0, -2, 2)):
			box = Box(self.hwnd, self.left, self.top + dy + dt,
				self.right, self.bottom + dy + db)
			for mode in (None, 0):
				value = self._normalise(box.getText(mode))
				if value:
					return value
		return ""
		
class MelodyneVST3ResponsivePitchBox(MelodynePitchValueBox):
	"""Follow the hosted toolbar's compact/centered layout, not desktop position.

	The measured toolbar is left-clamped in compact windows and shifts by half
	the extra client width above roughly 950 pixels. This is a layout model,
	not general image recognition; reject unrecognised text rather than guess.
	"""
	def __init__(self, hwnd, left, top, right, bottom, kind):
		super(MelodyneVST3ResponsivePitchBox, self).__init__(hwnd, left, top, right, bottom, kind)
		self._compactBounds = (left, top, right, bottom)

	@staticmethod
	def _toolbarShift(width):
		return max(0, (width - 950) // 2)

	def _normalise(self, text):
		# Full-field matching excludes stray digits from neighbouring controls.
		text = text.replace("\u2212", "-").replace("\u2013", "-").strip()
		if self.kind == "percent":
			match = re.fullmatch(r"([+-]?\d{1,4}(?:[.,]\d+)?)\s*%", text)
			return match.group(1).replace(",", ".") + " percent" if match else ""
		if self.kind == "note":
			match = re.fullmatch(r"([A-Ga-g])([#b]?)\s*(-?\d)", text)
			return (match.group(1).upper() + match.group(2) + " " + match.group(3)) if match else ""
		match = re.fullmatch(r"([+-]?\d{1,3})\s*ct", text, re.I)
		return match.group(1) + " ct" if match else ""

	def getText(self, ch=None):
		from ctypes import wintypes
		# Private function signatures do not change NVDA's shared user32 binding.
		u32 = ctypes.WinDLL("user32", use_last_error=True)
		u32.GetClientRect.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.RECT))
		u32.GetClientRect.restype = wintypes.BOOL
		rect = wintypes.RECT()
		if not u32.GetClientRect(self.hwnd, ctypes.byref(rect)):
			return ""
		left, top, right, bottom = self._compactBounds
		shift = self._toolbarShift(rect.right - rect.left)
		# Small edge rounding differences are tolerated, but never search the
		# whole toolbar for a number that could belong to tempo or another field.
		for dx in (0, -3, 3):
			self.left, self.right = left + shift + dx, right + shift + dx
			if self.left < 0 or self.right >= rect.right or bottom >= rect.bottom:
				continue
			value = super(MelodyneVST3ResponsivePitchBox, self).getText(ch)
			if value:
				return value
		return ""

class MelodyneMain(Control):

	def onEnter(self):
		type, name, text1 = self.sibi.tool_edit.getTextInfo()
		if text1 != "":
			type, name, text2 = self.sibi.tool_edit2.getTextInfo()
			speech.cancelSpeech()
			speech.speakMessage(text1 + " " + text2)
		return True
		
	def onUp(self):
		return False

	def onDown(self):
		return False

	def onShiftUp(self):
		return False

	def onShiftDown(self):
		return False

	def onLeft(self):
		return False

	def onRight(self):
		return False

class MelodyneOpenBtn(OpenBtn):
	"""
	Welcome buttons in Melodyne take quite some time
	"""
	def reactionTime(self):
		return 1000

class MelodyneSimpleTab(Container):

	def __init__(self, name, sibi, pt, getShift = None):
		super(MelodyneSimpleTab,self).__init__(name, sibi, None)
		self.box = Box(sibi.hwnd, sibi.xScale(pt), sibi.yScale(pt), getShift)
			
	def isActive(self):
		box = self.box.getBox()
		i = FindNearestColor(box.hwnd, box.left, box.top, (0xdadada, 0xfdfdfd))
		return i == 1
		
	def isFocusable(self):
		return self.isActive()

	def getTabName(self):
		return self.name

	def activate(self):
		self.box.getBox().leftClick()

class MelodyneVST3SeparationTab(Container):
	"""Virtual separation tool tab activated only with native keyboard input."""
	def __init__(self, name, sibi, count, key="f6"):
		super(MelodyneVST3SeparationTab, self).__init__(name, sibi, None)
		self.count = count
		self.key = key

	def isActive(self):
		i = getattr(self.sibi.tools, "command_active", None)
		return i is not None and self.sibi.tools.ctrl[i] is self

	def isFocusable(self):
		return self.isActive()

	def getTabName(self):
		return self.name

	def activate(self):
		for unused in range(self.count):
			keyboardHandler.KeyboardInputGesture.fromName(self.key).send()
		i = self.sibi.tools.ctrl.index(self)
		self.sibi.tools.command_active = i
		self.sibi.tools.last_active = i

class MelodyneToolTabControl(FixedTabControl):
	"""Tool tabs with an authoritative keyboard-command fallback.

	Melodyne 5's current toolbar no longer matches all of the colors used by
	the original overlay.  A successful F1 command is nevertheless an
	unambiguous Main Tool selection, so retain that known state whenever the
	legacy pixel probe cannot identify an active tab.
	"""

	def _getCurrentTab(self):
		active = super(MelodyneToolTabControl, self)._getCurrentTab()
		if active is not None:
			self.command_active = active
			return active
		return getattr(self, "command_active", None)

class MelodynePitchTimeTab(MelodyneSimpleTab):

	def __init__(self, name, sibi, pt, black_pt1, black_pt2,  getShift = None):
		super(MelodynePitchTimeTab,self).__init__(name, sibi, pt)
		self.black_1 = Box(sibi.hwnd, sibi.xScale(black_pt1), sibi.yScale(black_pt1), getShift)
		self.black_2 = Box(sibi.hwnd, sibi.xScale(black_pt2), sibi.yScale(black_pt2), getShift)
			
	def isActive(self):
		if not super(MelodynePitchTimeTab,self).isActive():
			return False
		box = self.black_1.getBox()
		if FindNearestColor(box.hwnd, box.left, box.top, (0xfdfdfd, 0x000000)) != 1:
			return False
		box = self.black_2.getBox()
		return FindNearestColor(box.hwnd, box.left, box.top, (0xfdfdfd, 0x000000)) == 1

class MelodynePitchModulationTab(MelodynePitchTimeTab):

	def activate(self):
		box = self.box.getBox()
		drag = Box(box.hwnd, box.left, box.top, box.left, box.top + 24)
		drag.leftDrag()
		
class MelodynePitchDriftAttackTab(MelodynePitchModulationTab):
	
	def activate(self):
		box = self.box.getBox()
		drag = Box(box.hwnd, box.left, box.top, box.left, box.top + 48)
		drag.leftDrag()		

class MelodyneAmplitudeTab(MelodyneSimpleTab):

	def __init__(self, name, sibi, pt, black_pt1, getShift = None):
		super(MelodyneAmplitudeTab,self).__init__(name, sibi, pt)
		self.black_1 = Box(sibi.hwnd, sibi.xScale(black_pt1), sibi.yScale(black_pt1), getShift)
			
	def isActive(self):
		if not super(MelodyneAmplitudeTab,self).isActive():
			return False
		box = self.black_1.getBox()
		return FindNearestColor(box.hwnd, box.left, box.top, (0xfdfdfd, 0x000000)) == 1

class MelodyneSibilantBalanceTab(MelodyneAmplitudeTab):

	def activate(self):
		box = self.box.getBox()
		drag = Box(box.hwnd, box.left, box.top, box.left, box.top + 48)
		drag.leftDrag()
				
class MelodyneVST3KeyInfo(Label):
	"""Read the visible key track; Enter opens its context menu, never edits it."""
	speak = _melControlSpeak

	def __init__(self, sibi):
		super(MelodyneVST3KeyInfo, self).__init__("Key / Scale", sibi,
			Pt(85, 53), Pt(137, 66), ("dynamic_text",))
		lt, rb = Pt(300, 95), Pt(395, 580)
		self.scaleBox = TextBox(sibi.hwnd, sibi.xScale(lt), sibi.yScale(lt),
			sibi.xScale(rb), sibi.yScale(rb))
		# Expanded key track below the time ruler, observed in the hosted UI.
		# Client y=98..112 becomes design y=114..128 with the VST3 adapter.
		lt, rb = Pt(443, 114), Pt(785, 128)
		self.keyTrackBox = TextBox(sibi.hwnd, sibi.xScale(lt), sibi.yScale(lt),
			sibi.xScale(rb), sibi.yScale(rb))
		# Collapsed scale-ruler layout: the key label begins at client x=45.
		# Keep all coordinates relative to the plugin, not the FX-chain window.
		lt, rb = Pt(45, 114), Pt(280, 128)
		self.compactKeyTrackBox = TextBox(sibi.hwnd, sibi.xScale(lt), sibi.yScale(lt),
			sibi.xScale(rb), sibi.yScale(rb))

	def _visibleKeyTrack(self):
		for box, point in ((self.compactKeyTrackBox, Pt(85, 121)),
			(self.keyTrackBox, Pt(480, 121))):
			value = self._fullKeyTrackText(box.getText())
			if value:
				return value, point
		return None

	def _keyMenu(self):
		"""Validate the live popup and read candidate keys instead of hardcoding them."""
		pt = getattr(self, "_keyMenuPoint", None)
		if pt is None:
			return None
		hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
		if not hwnd or winUser.getClassName(hwnd) != "GNWindowMenu":
			self._keyMenuCache = None
			return None
		r = RECT(); user32.GetClientRect(hwnd, byref(r))
		if not (150 <= r.right <= 450 and 105 <= r.bottom <= 450):
			return None
		cached = getattr(self, "_keyMenuCache", None)
		if cached and cached[0] == (hwnd, r.right, r.bottom):
			return cached
		scale = getattr(self.sibi, "mag_factor", 1.0)
		h = r.bottom / scale
		count = int(round((h - 105) / 15))
		if not (0 <= count <= 20) or abs(h - (105 + count * 15)) > 3:
			return None
		centers = [int((7 + i * 15) * scale) for i in range(count)]
		centers += [int((h - d) * scale) for d in (93, 78, 63, 43, 23, 8)]
		# Keep the full glyph height, including flats, inside each 15-pixel row.
		labels = [TextBox(hwnd, 2, max(1,y-int(7*scale)), r.right-2,
			min(r.bottom-1,y+int(7*scale))).getText().strip() for y in centers]
		if not ("analy" in labels[count+1].lower() and "key" in labels[count+1].lower()
			and "open" in labels[count+3].lower() and "scale" in labels[count+3].lower()):
			return None
		# Snapshot once per opening. Repeated crops did not recover accidentals
		# reliably and made every arrow press slow. Never use OCR confidence to
		# prevent the user from clicking a row in this validated key popup.
		self._keyMenuCache = ((hwnd, r.right, r.bottom), centers, labels)
		log.info("Melodyne key menu snapshot: labels=%r" % labels)
		return self._keyMenuCache

	@staticmethod
	def _resolveKeyTonic(label, samples):
		"""Require independent agreement; never infer a flat from the key name."""
		def tonic(text):
			text = text.strip().replace("♭", "b").replace("♯", "#")
			match = re.match(r"^([A-G])\s*([b#]?)(?=\s|$)", text)
			return match[1]+match[2] if match else None
		votes = [tonic(s) for s in samples]
		valid = [v for v in votes if v]
		winner = next((v for v in valid if valid.count(v) >= 2), None)
		original = tonic(label)
		# Conflicting accidentals are unsafe even when a bare tonic wins.
		if not winner or any(v != winner for v in valid):
			return label, False
		if original and original[0] != winner[0]:
			return label, False
		if original and len(original) > 1 and original != winner:
			return label, False
		mode = re.search(r"\b(Major|Minor)(?:\s+Blues)?$", label, re.I)
		if not mode:
			return label, False
		return winner + " " + mode[0], True

	@staticmethod
	def _keyInkEnabled(values):
		"""Distinguish selected white ink from disabled gray ink; fail closed."""
		if not values:
			return None
		bg = sorted(values)[len(values)//2]
		if bg >= 200:
			if sum(v < 60 for v in values) >= 3:
				return True
			if sum(65 <= v < bg-35 for v in values) >= 3:
				return False
		elif 100 <= bg <= 190 and sum(v > 235 for v in values) >= 3:
			return True
		return None

	def _keyEnabled(self, popup, index, centers):
		if index in getattr(self, "_keyUncertainRows", set()):
			return None
		try:
			hwnd, width, height = popup
			scale = getattr(self.sibi, "mag_factor", 1.0)
			values = []
			for x in range(int(17*scale), min(width-12, int(120*scale))):
				for y in range(max(1, centers[index]-int(5*scale)), min(height-1, centers[index]+int(5*scale)+1)):
					c = sibiac.PixelColor(hwnd, c_int(x), c_int(y))
					if c < 0 or c == 0xffffffff:
						return None
					values.append(sum((c>>s)&255 for s in (0,8,16))/3.0)
			return self._keyInkEnabled(values)
		except Exception:
			return None

	@staticmethod
	def _spokenKey(text):
		# Expand only an actually recognized accidental; never invent one.
		text = text.replace("♭", "b").replace("♯", "#")
		return re.sub(r"^([A-G])([b#])(?=\s)",
			lambda m: m[1] + (" flat" if m[2] == "b" else " sharp"), text)

	def _browseKeyMenu(self, step):
		menu = self._keyMenu()
		if not menu:
			self.speak("Key menu not detected. Press Enter to open, or Escape to close")
			return True
		popup, centers, labels = menu
		i = max(0, min(len(labels)-1, getattr(self, "_keyMenuIndex", -1) + step))
		self._keyMenuIndex = i
		self._keyMenuLabel = labels[i]
		log.info("Melodyne key menu: row=%d label=%r" % (i, labels[i]))
		self.speak(self._spokenKey(labels[i] or "Item %d" % (i+1)) + ", press Enter to click")
		return True

	@staticmethod
	def _fullKeyTrackText(text):
		text = " ".join(text.replace("♭", "b").replace("♯", "#").split())
		# Preserve the entire visible scale name, including qualifiers such as
		# Blues. Reject truncated text or unrelated note/time-ruler content.
		if ".." in text or "…" in text:
			return ""
		if re.fullmatch(r"[A-G](?:b|#)?\s+[A-Za-z]+(?:[ -][A-Za-z]+)*", text):
			return text
		return ""

	def getTextInfo(self):
		track = self._visibleKeyTrack()
		if track:
			return ("Button", self.name,
				track[0] + ", key track, press Enter to open the context menu")
		# The toolbar abbreviates long names. Prefer a full tonic/mode label
		# from the expanded scale ruler, but never infer a missing mode suffix.
		text = self.scaleBox.getText().replace("♭", "b").replace("♯", "#")
		matches = re.findall(r"\b([A-G](?:b|#)?\s+(?:Major|Minor)(?:\s+Blues)?)\b", text, re.I)
		values = list(dict.fromkeys(" ".join(value.split()) for value in matches))
		if len(values) == 1:
			value = values[0]
		else:
			value = self.box.getText().strip()
			if not value:
				value = "Not readable"
			elif ".." in value or "…" in value:
				value += ", abbreviated on screen"
		return ("Button", self.name, value + ", key track not detected. Enable Show Keys in Options")

	def onEnter(self):
		if getattr(self, "_keyMenuOpen", False):
			menu = self._keyMenu()
			i = getattr(self, "_keyMenuIndex", -1)
			if not menu or i < 0:
				self.speak("Press Down to select a detected menu item, or Escape to close")
				return True
			popup, centers, labels = menu
			if i >= len(centers):
				self.speak("Select a menu item first")
				return True
			Box(popup[0], popup[1]//2, centers[i]).leftClick()
			self._keyMenuOpen = False
			self._keyMenuCache = None
			if "open" in labels[i].lower() and "scale" in labels[i].lower():
				self.speak("Open Scale requested")
				self.sibi.speakAfter(450)
			else:
				self.speak(self._spokenKey(labels[i] or "Item %d" % (i+1)) + " clicked")
			return True
		# Re-read the label before every click. Missing text must never trigger
		# a guessed click in the note canvas or the toolbar key field.
		track = self._visibleKeyTrack()
		if not track:
			self.speak("Key track not detected. Enable Show Keys in Options")
			return True
		value, pt = track
		x, y = self.sibi.xScale(pt), self.sibi.yScale(pt)
		Box(self.sibi.hwnd, x, y).rightClick()
		self._keyMenuPoint = pt
		self._keyMenuCache = None
		self._keyMenuOpen = True
		self._keyMenuIndex = -1
		log.info("Melodyne VST3 key track: right-click key=%r client=(%d,%d)" % (value, x, y))
		self.speak("Key context menu requested. Press Down to browse, Enter to activate, Escape to close")
		return True

	def onEscape(self):
		self._keyMenuCache = None
		self._keyMenuOpen = False
		self._keyMenuIndex = -1
		return False

	def onHelp(self, prefix="", suffix=""):
		self.speak(prefix + "Enable Show Keys in Options first. Press Enter to right-click the displayed key track. "
			"Opening the menu does not change the key. Use Up and Down to browse, Enter to activate. "
			"Escape is passed to Melodyne." + suffix)
		return True

	def onLeft(self):
		return True

	def onRight(self):
		return True

	def onUp(self):
		return self._browseKeyMenu(-1) if getattr(self, "_keyMenuOpen", False) else True

	def onDown(self):
		return self._browseKeyMenu(1) if getattr(self, "_keyMenuOpen", False) else True


class MelodyneVST3ScaleDialog(Dialog):
	"""First-stage Open Scale overlay; never applies a scale automatically."""
	def __init__(self, sibi, xoff):
		super(MelodyneVST3ScaleDialog, self).__init__("Open Scale", sibi,
			Pt(xoff+12, 38), 0, 0xbfbfbf, set())
		def textBox(left, top, right, bottom):
			lt, rb = Pt(xoff+left, top), Pt(xoff+right, bottom)
			return TextBox(sibi.hwnd, sibi.xScale(lt), sibi.yScale(lt), sibi.xScale(rb), sibi.yScale(rb))
		self.categoryAnchor = textBox(12, 31, 160, 63)
		self.folderAnchor = textBox(14, 418, 185, 434)

	def isFocusable(self):
		if getattr(getattr(self,"editorOwner",None),"_precision",False):return False
		category = self.categoryAnchor.getText().lower()
		folder = self.folderAnchor.getText().lower()
		state = (category, folder)
		# Log changed recognition only, bounded per overlay instance.
		if state != getattr(self, "_lastAnchorState", None) and getattr(self, "_anchorLogCount", 0) < 20:
			self._lastAnchorState = state
			self._anchorLogCount = getattr(self, "_anchorLogCount", 0) + 1
			log.info("Melodyne Open Scale anchors: hwnd=%s category=%r folder=%r" % (self.sibi.hwnd, category, folder))
		return "western" in category and "scales" in folder


class MelodyneVST3ScaleCategories(Label):
	"""Navigate only the nine visible category rows, validating each click."""
	items = ("Western", "Greek", "Turkish", "Arabian", "Indian", "Indonesian",
		"Chinese", "Japanese", "Experimental")
	speak = _melControlSpeak

	def __init__(self, sibi, xoff):
		super(MelodyneVST3ScaleCategories, self).__init__("Scale category", sibi,
			Pt(xoff+14, 31), Pt(xoff+165, 44), set())
		self.xoff = xoff
		self.index = 0

	def getTextInfo(self):
		return ("List", self.name, self.items[self.index] + ", press Right or Enter to expand")

	def onDown(self):
		self.index = min(len(self.items)-1, self.index+1)
		self.speak(self.getTextInfo()[2])
		return True

	def onUp(self):
		self.index = max(0, self.index-1)
		self.speak(self.getTextInfo()[2])
		return True

	def onEnter(self):
		y = 38 + self.index * 18
		lt, rb = Pt(self.xoff+14, y-6), Pt(self.xoff+164, y+7)
		text = TextBox(self.sibi.hwnd, self.sibi.xScale(lt), self.sibi.yScale(lt),
			self.sibi.xScale(rb), self.sibi.yScale(rb)).getText().strip().lower()
		if self.items[self.index].lower() not in text:
			self.speak("Category not verified. No click performed")
			return True
		pt = Pt(self.xoff+185, y)
		Box(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt)).leftClick()
		self.speak(self.items[self.index] + " expansion requested. Scale list is not connected yet")
		return True

	def onRight(self):
		return self.onEnter()

	def onLeft(self):
		return True

	def onHelp(self, prefix="", suffix=""):
		self.speak(prefix + "Up and Down choose a category. Right or Enter expands it. Tab reaches Cancel. Scale selection and OK are not connected yet." + suffix)
		return True


class MelodyneVST3QuantizeDialog(Dialog):
	"""Recognize the embedded macro by its heading, not a shared gray pixel."""
	def __init__(self, sibi, xoff):
		super(MelodyneVST3QuantizeDialog, self).__init__(
			"Quantize Time", sibi, Pt(xoff + 15, 34), 0, 0xbfbfbf, set())
		lt, rb = Pt(xoff + 10, 27), Pt(xoff + 220, 42)
		self.heading = TextBox(sibi.hwnd, sibi.xScale(lt), sibi.yScale(lt),
			sibi.xScale(rb), sibi.yScale(rb))

	def isFocusable(self):
		text = self.heading.getText().lower()
		return "groove" in text and "reference" in text


class MelodyneVST3MenuBar(Label):
	"""Hosted menu row only; never used by the standalone overlay.

	Selection is virtual until Down. Settings uses validated popup coordinates;
	other popup menus still pass navigation through to Melodyne.
	"""
	items = (("Settings", 35), ("Edit", 75), ("Algorithm", 116),
		("Options", 172), ("Help", 212))

	speak = _melControlSpeak

	def __init__(self, sibi):
		super(MelodyneVST3MenuBar, self).__init__("Top menu", sibi,
			Pt(35, 25), Pt(35, 25), None)
		self.index = 0
		self.popupRequested = False
		self.settingsIndex = -1
		self.editIndex = -1
		self.editSubmenuRequested = False
		self.macroIndex = -1
		self.algorithmIndex = -1
		self.algorithmSubmenu = False
		self.defaultIndex = -1

	defaultItems = ("Automatic", "Universal", "Percussive", "Percussive Pitched",
		"Melodic", "Polyphonic Sustain", "Polyphonic Decay")
	defaultCenters = (7, 27, 42, 57, 72, 87, 102)

	# Observed Options popup: eleven rows, with separators between groups.
	optionsItems = ("Follow Selection in DAW", "Zoom to Selection in DAW",
		"Note Editor", "Scale Editor", "Pitch Grid", "Time Grid",
		"Show Info Pane", "Show Tempo Editor", "Show Keys", "Show Chords", "Auto scroll")
	optionsCenters = (7, 22, 42, 57, 77, 92, 112, 127, 142, 157, 177)
	editorOptionsItems = optionsItems
	editorOptionsCenters = optionsCenters
	studioOptionsItems = ("Show Track List", "Follow Selection in DAW", "Zoom to Selection in DAW",
		"Note Editor", "Scale Editor", "Show Sound Editor", "Pitch Grid", "Time Grid",
		"Show Info Pane", "Show Tempo Editor", "Show Keys", "Show Chords", "Auto scroll")
	studioOptionsCenters = (7, 22, 37, 57, 72, 87, 107, 122, 142, 157, 172, 187, 207)
	optionsReferenceHeight = 185.0

	def _isNoteEditorOption(self):
		i = getattr(self, "optionsIndex", -1)
		return 0 <= i < len(self.optionsItems) and self.optionsItems[i] == "Note Editor"

	def _setOptionsLayout(self, text):
		# Detect the two observed editions from content, never the project key.
		studio = "track list" in text and "sound editor" in text
		if ("track list" in text) != ("sound editor" in text):
			return False
		self.optionsItems = self.studioOptionsItems if studio else self.editorOptionsItems
		self.optionsCenters = self.studioOptionsCenters if studio else self.editorOptionsCenters
		self.optionsReferenceHeight = 215.0 if studio else 185.0
		return True
	noteEditorItems = ("Track Mode", "Clip Mode", "Note Assignment Mode",
		"Show Pitch Curve", "Show Note Separations", "Show Tails", "Show Sibilants",
		"Show Fades", "Show Blob Info", "Show Intended Notes",
		"Highlight Notes During Playback", "Monitor When Editing Blobs", "Show Clip Borders")
	noteEditorCenters = (7, 22, 37, 57, 72, 87, 102, 117, 132, 147, 162, 177, 192)

	def _noteEditorPopup(self):
		parent = self._optionsPopup()
		if not parent:
			return None
		ph, width, height = parent
		for x in (width+10, -10):
			y = self.optionsCenters[self.optionsItems.index("Note Editor")]
			hwnd = WindowFromPoint(ph, x, int(y*height/self.optionsReferenceHeight))
			if not hwnd or hwnd == ph or winUser.getClassName(hwnd) != "GNWindowMenu":
				continue
			r = RECT(); user32.GetClientRect(hwnd, byref(r))
			if not (170 <= r.right <= 500 and 190 <= r.bottom <= 330):
				continue
			text = TextBox(hwnd,14,1,r.right-2,r.bottom-2).getText().lower()
			if all(s in text for s in ("track", "assignment", "separations", "monitor", "borders")):
				return hwnd, r.right, r.bottom
		return None

	def _noteEditorText(self, popup):
		i = getattr(self, "noteEditorIndex", -1)
		if i < 0:
			return "Note Editor submenu. Up and Down select an item. Enter activates. Escape returns"
		hwnd, width, height = popup
		scale = height/200.0
		state = "check state unknown"
		try:
			values = []
			for dx in range(3,13):
				for dy in range(-4,5):
					c = sibiac.PixelColor(hwnd,c_int(int(dx*scale)),c_int(int((self.noteEditorCenters[i]+dy)*scale)))
					if c < 0 or c == 0xffffffff:
						raise ValueError("Pixel unavailable")
					values.append(sum((c>>s)&255 for s in (0,8,16))/3.0)
			bg = sorted(values)[len(values)//2]
			ink = sum(abs(v-bg)>85 for v in values)
			state = "checked" if 6 <= ink <= 40 else ("not checked" if ink <= 2 else state)
		except Exception:
			log.exception("Note Editor check state unavailable")
		enabled = self._optionsEnabled(popup,i,self.noteEditorCenters,200.0)
		suffix = ", unavailable" if enabled is False else (", availability unknown" if enabled is None else ", press Enter to activate")
		return self.noteEditorItems[i] + ", " + state + suffix

	def _noteEditorMove(self, direction):
		popup = self._noteEditorPopup()
		if not popup:
			self.speak("Note Editor submenu not detected. Press Escape to return")
			return True
		i = getattr(self,"noteEditorIndex",-1)
		self.noteEditorIndex = (0 if direction>0 else 12) if i<0 else max(0,min(12,i+direction))
		self.speak(self._noteEditorText(popup))
		return True

	def _noteEditorActivate(self):
		popup = self._noteEditorPopup()
		i = getattr(self,"noteEditorIndex",-1)
		if not popup or i<0:
			self.speak("Select a detected Note Editor item first")
			return True
		if self._optionsEnabled(popup,i,self.noteEditorCenters,200.0) is not True:
			self.speak("Item unavailable or availability unknown. No click performed")
			return True
		hwnd,width,height = popup
		y = int(self.noteEditorCenters[i]*height/200.0)
		text = TextBox(hwnd,14,max(1,y-7),width-2,min(height-2,y+7)).getText().lower()
		if not all(word in text for word in self.noteEditorItems[i].lower().split()):
			self.speak("Item label not verified. No click performed")
			return True
		Box(hwnd,width//2,y).leftClick()
		self.optionsSubmenu = False
		self.popupRequested = False
		self.speak(self.noteEditorItems[i] + " clicked. Reopen the submenu to check its state")
		return True

	def _optionsPopup(self):
		"""Require the live Options window and text anchors before using rows."""
		pt = Pt(172, 40)
		hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
		if not hwnd or hwnd == self.sibi.hwnd or winUser.getClassName(hwnd) != "GNWindowMenu":
			return None
		r = RECT(); user32.GetClientRect(hwnd, byref(r))
		if not (140 <= r.right <= 400 and 170 <= r.bottom <= 300):
			return None
		cacheKey = (hwnd, r.right, r.bottom)
		if getattr(self, "_optionsCache", None) == cacheKey:
			return cacheKey
		text = TextBox(hwnd, 14, 1, r.right-2, r.bottom-2).getText().lower()
		if not all(s in text for s in ("selection", "pitch", "grid", "scroll")):
			return None
		if not self._setOptionsLayout(text):
			return None
		self._optionsCache = cacheKey
		self._optionsSpeechCache = {}
		return cacheKey

	def _optionsText(self, popup):
		i = getattr(self, "optionsIndex", -1)
		if i < 0:
			return "Options menu. Press Down to browse"
		name = self.optionsItems[i]
		enabled = self._optionsEnabled(popup, i)
		if enabled is not True:
			return name + (", unavailable" if enabled is False else ", availability unknown")
		if name in ("Note Editor", "Scale Editor", "Pitch Grid", "Time Grid"):
			return name + ", submenu, press Right or Enter to open"
		state = "check state unknown"
		try:
			hwnd, width, height = popup
			scale = height / self.optionsReferenceHeight
			pixels = []
			for dx in range(3, 13):
				for dy in range(-4, 5):
					color = sibiac.PixelColor(hwnd, c_int(int(dx*scale)), c_int(int((self.optionsCenters[i]+dy)*scale)))
					if color < 0 or color == 0xffffffff:
						raise ValueError("Pixel unavailable")
					pixels.append(sum((color >> shift) & 255 for shift in (0,8,16))/3.0)
			bg = sorted(pixels)[len(pixels)//2]
			ink = sum(abs(p-bg) > 85 for p in pixels)
			if 6 <= ink <= 40:
				state = "checked"
			elif ink <= 2:
				state = "not checked"
		except Exception:
			log.exception("Melodyne Options check state unavailable")
		return name + ", " + state + ", press Enter to toggle"

	def _optionsEnabled(self, popup, index, centers=None, referenceHeight=185.0):
		"""Compare label ink with its background; ambiguous pixels fail closed."""
		try:
			hwnd, width, height = popup
			scale = height/(self.optionsReferenceHeight if centers is None else referenceHeight)
			y = int((centers or self.optionsCenters)[index]*scale)
			values = []
			for x in range(int(17*scale), min(width-12, int(120*scale))):
				for ry in range(y-4, y+5):
					c = sibiac.PixelColor(hwnd, c_int(x), c_int(ry))
					if c < 0 or c == 0xffffffff:
						return None
					values.append(sum((c>>s)&255 for s in (0,8,16))/3.0)
			bg = sorted(values)[len(values)//2]
			contrast = max(abs(v-bg) for v in values)
			return True if contrast > 180 else (False if 35 < contrast < 175 else None)
		except Exception:
			return None

	def _optionsActivate(self, submenuOnly=False):
		if getattr(self, "optionsSubmenu", False):
			if self._isNoteEditorOption():
				return self._noteEditorActivate() if not submenuOnly else True
			self.speak("Submenu item controls are not connected yet. Press Escape to return to Options.")
			return True
		popup = self._optionsPopup()
		i = getattr(self, "optionsIndex", -1)
		if not popup or i < 0:
			self.speak("Select a detected Options item with Up or Down first")
			return True
		if self._optionsEnabled(popup, i) is not True:
			self.speak("Item unavailable or availability unknown. No click performed")
			return True
		submenu = self.optionsItems[i] in ("Note Editor", "Scale Editor", "Pitch Grid", "Time Grid")
		if submenuOnly and not submenu:
			self.speak("Press Enter to toggle this option")
			return True
		hwnd, width, height = popup
		y = int(self.optionsCenters[i]*height/self.optionsReferenceHeight)
		# Validate the chosen label separately before acting on its row.
		text = TextBox(hwnd, 14, max(1,y-7), width-2, min(height-2,y+7)).getText().lower()
		if not all(word in text for word in self.optionsItems[i].lower().split()):
			self.speak("Option label not verified. No click performed")
			return True
		Box(hwnd, width//2, y).leftClick()
		self.optionsSubmenu = submenu
		self.noteEditorIndex = -1
		self.popupRequested = submenu
		self.speak(self.optionsItems[i] + ((" submenu requested. Up and Down browse, Enter activates, Escape returns." if self._isNoteEditorOption() else " submenu requested. Press Escape to return. Submenu items are not connected yet.") if submenu else " clicked. Reopen Options to check its state."))
		return True

	def _optionsMove(self, direction):
		if getattr(self, "optionsSubmenu", False):
			if self._isNoteEditorOption():
				return self._noteEditorMove(direction)
			self.speak("Submenu items are not connected yet. Press Escape to return to Options.")
			return True
		popup = self._optionsPopup()
		if not popup:
			self.speak("Options menu not detected. Press Escape and reopen it.")
			return True
		i = getattr(self, "optionsIndex", -1)
		last = len(self.optionsItems)-1
		self.optionsIndex = (0 if direction > 0 else last) if i < 0 else max(0, min(last, i+direction))
		cache = self._optionsSpeechCache
		if self.optionsIndex not in cache:
			cache[self.optionsIndex] = self._optionsText(popup)
		self.speak(cache[self.optionsIndex])
		return True

	def _defaultPopup(self):
		try:
			parent = self._algorithmPopup()
			if not parent:
				log.info("Melodyne Set Default: parent Algorithm validation failed")
				return None
			ph, width, height = parent
			y = int(102 * height / 110.0)
			for x in (width + 10, -10):
				hwnd = WindowFromPoint(ph, x, y)
				if not hwnd or hwnd == ph or winUser.getClassName(hwnd) != "GNWindowMenu":
					log.info("Melodyne Set Default: no submenu at x=%d y=%d" % (x, y))
					continue
				r = RECT(); user32.GetClientRect(hwnd, byref(r))
				text = TextBox(hwnd, 14, 1, r.right-2, r.bottom-2).getText().lower()
				log.info("Melodyne Set Default: size=%dx%d text=%r" % (r.right, r.bottom, text))
				if all(word in text for word in ("automatic", "universal", "polyphonic")):
					return hwnd, r.right, r.bottom
		except Exception:
			log.exception("Melodyne Set Default detection failed")
		return None

	def _defaultMove(self, direction):
		popup = self._defaultPopup()
		if not popup:
			self.speak("Set Default menu not detected. Press Escape and reopen it.")
			return True
		if self.defaultIndex < 0:
			self.defaultIndex = 0 if direction > 0 else 6
		else:
			self.defaultIndex = max(0, min(6, self.defaultIndex + direction))
		checked = self._algorithmChecked(popup, self.defaultCenters)
		state = "check state unknown" if checked is None else ("checked" if checked == self.defaultIndex else "not checked")
		self.speak(self.defaultItems[self.defaultIndex] + ", " + state + ", Enter changes the default")
		return True

	def _defaultActivate(self):
		popup = self._defaultPopup()
		if not popup or self.defaultIndex < 0:
			self.speak("Press Down to select a verified default item first.")
			return True
		hwnd, width, height = popup
		y = int(self.defaultCenters[self.defaultIndex] * height / 110.0)
		margin = max(3, int(6 * height / 110.0))
		text = TextBox(hwnd, 14, max(1,y-margin), width-2, min(height-2,y+margin)).getText().lower()
		name = self.defaultItems[self.defaultIndex]
		if not all(word.lower() in text for word in name.split()):
			self.speak("Default item position not verified. No action taken.")
			return True
		self.popupRequested = False
		self.algorithmSubmenu = False
		self.defaultIndex = -1
		Box(hwnd, width//2, y).leftClick()
		return True

	algorithmItems = ("Universal", "Percussive", "Percussive Pitched",
		"Melodic (Standard)", "Polyphonic Sustain", "Polyphonic Decay", "Set Default")

	def _algorithmPopup(self):
		try:
			pt = Pt(115, 40)
			hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
			if not hwnd or hwnd == self.sibi.hwnd or winUser.getClassName(hwnd) != "GNWindowMenu":
				return None
			r = RECT(); user32.GetClientRect(hwnd, byref(r))
			text = TextBox(hwnd, 14, 1, r.right - 2, r.bottom - 2).getText().lower()
			# Set Default is inverted while its submenu is open. Validate the
			# unaffected algorithm labels instead of requiring that highlighted row.
			if all(word in text for word in ("universal", "polyphonic", "percussive")):
				return hwnd, r.right, r.bottom
			log.info("Melodyne Algorithm: OCR anchors missing, text=%r" % text)
		except Exception:
			log.exception("Melodyne Algorithm popup detection failed")
		return None

	def _algorithmMove(self, direction):
		if self.algorithmSubmenu:
			return self._defaultMove(direction)
		if not self._algorithmPopup():
			self.speak("Algorithm menu not detected. Press Escape and reopen it.")
			return True
		if self.algorithmIndex < 0:
			self.algorithmIndex = 0 if direction > 0 else 6
		else:
			self.algorithmIndex = max(0, min(6, self.algorithmIndex + direction))
		checked = self._algorithmChecked()
		status = ""
		if self.algorithmIndex < 6:
			status = ", check state unknown" if checked is None else (", checked" if checked == self.algorithmIndex else ", not checked")
		self.speak(self.algorithmItems[self.algorithmIndex] + status +
			(", submenu" if self.algorithmIndex == 6 else ", Enter changes the algorithm"))
		return True

	def _algorithmChecked(self, popup=None, centers=(7, 22, 37, 52, 67, 82)):
		"""Read contrast in the check gutter; do not confuse hover with a check."""
		popup = popup or self._algorithmPopup()
		if not popup:
			return None
		try:
			hwnd, width, height = popup
			scale = height / 110.0
			counts = []
			def brightness(x, y):
				color = sibiac.PixelColor(hwnd, c_int(x), c_int(y))
				if color < 0 or color == 0xffffffff:
					raise ValueError("Pixel unavailable")
				return ((color & 255) + ((color >> 8) & 255) + ((color >> 16) & 255)) / 3.0
			for center in centers:
				pixels = []
				for dx in range(3, 13):
					for dy in range(-4, 5):
						pixels.append(brightness(int(dx * scale), int((center + dy) * scale)))
				# A single reference pixel can land on the check stroke, making
				# 73 background pixels look like ink. The gutter's majority is
				# background, including when the row is highlighted.
				bg = sorted(pixels)[len(pixels) // 2]
				count = sum(abs(pixel - bg) > 85 for pixel in pixels)
				counts.append(count)
			candidates = [i for i, count in enumerate(counts) if 6 <= count <= 40]
			log.info("Melodyne Algorithm check gutter: %r" % counts)
			return candidates[0] if len(candidates) == 1 else None
		except Exception:
			log.exception("Melodyne Algorithm check state unavailable")
			return None

	def _algorithmActivate(self, submenuOnly=False):
		if self.algorithmSubmenu:
			return self._defaultActivate() if not submenuOnly else True
		popup = self._algorithmPopup()
		if not popup or self.algorithmIndex < 0:
			self.speak("Press Down to select an Algorithm item first.")
			return True
		if submenuOnly and self.algorithmIndex != 6:
			return True
		hwnd, width, height = popup
		y = int((7, 22, 37, 52, 67, 82, 102)[self.algorithmIndex] * height / 110.0)
		margin = max(3, int(6 * height / 110.0))
		text = TextBox(hwnd, 14, max(1,y-margin), width-10, min(height-2,y+margin)).getText().lower()
		name = self.algorithmItems[self.algorithmIndex]
		if not all(word.lower().strip("()") in text for word in name.split()):
			self.speak("Algorithm item position not verified. No action taken.")
			return True
		if self.algorithmIndex == 6:
			Box(hwnd, width-8, y).moveTo()
			self.algorithmSubmenu = True
			self.defaultIndex = -1
			self.speak("Set Default. Up and Down select an item. Enter changes the default. Left returns.")
		else:
			self.popupRequested = False
			self.algorithmIndex = -1
			Box(hwnd, width//2, y).leftClick()
		return True

	macroItems = ("Correct Pitch", "Quantize Time", "Note Leveling")
	chordItems = ("Use DAW Chords", "Analyze Chords", "Use DAW Keys", "Analyze Keys")

	def _submenuItems(self):
		return self.chordItems if self.editIndex == 12 else self.macroItems

	def _macroPopup(self):
		"""Find and validate the live three-row submenu next to Macros."""
		try:
			parent = self._editPopupPresent()
			if not parent:
				log.info("Melodyne Macros detection: parent Edit OCR validation failed")
				return None
			parentHwnd, width, height = parent
			y = int((207 if self.editIndex == 12 else 137) * height / 244.0)
			# Probe both sides: Windows can place a submenu to the left at an edge.
			for x, probeY in ((width + 10, y), (-10, y), (width + 10, y + 8), (-10, y + 8)):
				hwnd = WindowFromPoint(parentHwnd, x, probeY)
				if not hwnd or hwnd == parentHwnd or winUser.getClassName(hwnd) != "GNWindowMenu":
					log.info("Melodyne Macros detection: no popup at x=%d y=%d" % (x, probeY))
					continue
				r = RECT()
				user32.GetClientRect(hwnd, byref(r))
				if r.right < 50 or r.bottom < 24:
					continue
				text = TextBox(hwnd, 1, 1, r.right - 2, r.bottom - 2).getText().lower()
				log.info("Melodyne Macros detection: size=%dx%d text=%r" % (r.right, r.bottom, text))
				anchors = ("analyze", "chords", "keys") if self.editIndex == 12 else ("pitch", "quantize", "leveling")
				if all(word in text for word in anchors):
					return hwnd, r.right, r.bottom
		except Exception:
			log.exception("Melodyne VST3 Macros popup validation failed")
		return None

	def _macroMove(self, direction):
		if not self._macroPopup():
			self.speak("Submenu not detected. Press Left and reopen it.")
			return True
		items = self._submenuItems()
		if self.macroIndex < 0:
			self.macroIndex = 0 if direction > 0 else len(items) - 1
		else:
			self.macroIndex = max(0, min(len(items) - 1, self.macroIndex + direction))
		suffix = ", opens dialog"
		if self.editIndex == 12:
			suffix = ", activation not supported yet" if self.macroIndex in (0, 2) else ", press Enter to analyze"
		self.speak(items[self.macroIndex] + suffix)
		return True

	def _activateMacro(self):
		if self.editIndex == 12 and self.macroIndex in (0, 2):
			self.speak("Use DAW activation is not supported by this overlay yet.")
			return True
		popup = self._macroPopup()
		if not popup or self.macroIndex < 0:
			self.speak("Press Down to select a verified submenu item first.")
			return True
		hwnd, width, height = popup
		y = int((self.macroIndex + 0.5) * height / 3)
		margin = max(3, int(height / 3 * 0.4))
		if self.editIndex == 12:
			# Four rows with a five-pixel separator between Chords and Keys.
			y = int((7, 22, 42, 57)[self.macroIndex] * height / 65.0)
			margin = max(3, int(6 * height / 65.0))
		row = TextBox(hwnd, 1, max(1, y - margin), width - 2,
			min(height - 2, y + margin)).getText().lower()
		name = self._submenuItems()[self.macroIndex]
		if not all(word.lower() in row for word in name.split()):
			self.speak("Macro position could not be verified. No action taken.")
			return True
		# Clear menu state before opening the dialog so focusLost cannot dismiss it.
		self.popupRequested = False
		self.editSubmenuRequested = False
		self.macroIndex = -1
		Box(hwnd, width // 2, y).leftClick()
		return True

	# Outer rows observed in the user's Edit-menu screenshot. Separators are
	# excluded. Direct commands remain read-only; submenus can be opened.
	# and no disabled/enabled status is inferred from a stored screenshot.
	editItems = (
		("Undo", False), ("Redo", False), ("Cut", False),
		("Copy", False), ("Paste", False), ("Delete", False),
		("Restore Original", True), ("Add Random Deviations", True),
		("Macros", True), ("Select All", False), ("Select Special", True),
		("Tempo", True), ("Chords and Keys", True),
		("Copy Song Data To Note Assignment", False),
		("Copy Note Assignment Data to Song", False),
	)

	def _editPopupPresent(self):
		"""Check the live popup, not just the requested-open flag."""
		try:
			pt = Pt(80, 40)
			hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
			if not hwnd or hwnd == self.sibi.hwnd or winUser.getClassName(hwnd) != "GNWindowMenu":
				return False
			r = RECT()
			user32.GetClientRect(hwnd, byref(r))
			if r.right < 100 or r.bottom < 150:
				return False
			text = TextBox(hwnd, 1, 1, r.right - 2, r.bottom - 2).getText().lower()
			# Opening Macros highlights its parent row. Do not require OCR of
			# that inverted row to discover the already-open submenu.
			if "undo" in text and "tempo" in text and "select" in text:
				return hwnd, r.right, r.bottom
			log.info("Melodyne Edit detection: OCR anchors missing, text=%r" % text)
			return False
		except Exception:
			log.exception("Melodyne VST3 Edit popup validation failed")
			return False

	def _editItemText(self):
		name, submenu = self.editItems[self.editIndex]
		return name + (", submenu" if submenu else "")

	def _openEditSubmenu(self):
		if self.editSubmenuRequested:
			self.speak("Submenu item activation is not connected yet. Press Left to return.")
			return True
		if self.editIndex < 0 or not self.editItems[self.editIndex][1]:
			self.speak("Select a submenu with Up or Down first. Direct commands are not connected yet.")
			return True
		popup = self._editPopupPresent()
		if not popup:
			self.speak("Edit menu not detected. Press Escape and reopen it.")
			return True
		hwnd, width, height = popup
		# Measured row centers from the 244-pixel popup, including separators.
		centers = {6: 107, 7: 122, 8: 137, 10: 172, 11: 192, 12: 207}
		y = int(centers[self.editIndex] * height / 244.0)
		row = TextBox(hwnd, 2, max(1, y - 6), width - 14, min(height - 2, y + 6)).getText().lower()
		name = self.editItems[self.editIndex][0]
		if not all(word.lower() in row for word in name.split()):
			self.speak("Submenu position could not be verified. No action taken.")
			return True
		# Hover over the verified arrow: this opens a submenu without executing
		# any editing command or relying on the native keyboard selection.
		Box(hwnd, width - 8, y).moveTo()
		self.editSubmenuRequested = True
		self.macroIndex = -1
		if self.editIndex == 8:
			self.speak("Macros. Press Down to select an item, Enter to open its dialog, or Left to return.")
		elif self.editIndex == 12:
			self.speak("Chords and Keys. Up and Down select an item. Enter runs analysis. Left returns.")
		else:
			self.speak(name + ". Submenu opening requested. Item speech is not connected yet. Press Left to return.")
		return True

	def _editMove(self, direction):
		if not self._editPopupPresent():
			self.speak("Edit menu not detected. Press Escape and reopen with Down arrow.")
			return True
		last = len(self.editItems) - 1
		if self.editIndex < 0:
			self.editIndex = 0 if direction > 0 else last
		else:
			self.editIndex = max(0, min(last, self.editIndex + direction))
		self.speak(self._editItemText())
		return True

	def _settingsPopup(self):
		"""Validate the observed three-row Settings popup before mouse actions."""
		if self.index != 0:
			return None
		pt = Pt(30, 40)
		hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
		if not hwnd or hwnd == self.sibi.hwnd:
			return None
		if winUser.getClassName(hwnd) != "GNWindowMenu":
			return None
		r = RECT()
		user32.GetClientRect(hwnd, byref(r))
		if r.right < 50 or r.bottom < 24:
			return None
		text = TextBox(hwnd, 1, 1, r.right - 2, r.bottom - 2).getText().lower()
		if "preferences" not in text or "midi" not in text:
			return None
		return hwnd, r.right, r.bottom

	settingsItems = ("Preferences", "Save as MIDI", "Import Tempo")

	def _settingsMove(self, direction):
		popup = self._settingsPopup()
		if popup is None:
			self.speak("Settings menu not detected. Press Escape and reopen with Down arrow.")
			return True
		if self.settingsIndex < 0:
			self.settingsIndex = 0 if direction > 0 else 2
		else:
			self.settingsIndex = max(0, min(2, self.settingsIndex + direction))
		text = self.settingsItems[self.settingsIndex]
		if self.settingsIndex == 2:
			text += ", activation not supported by this overlay yet"
		self.speak(text)
		return True

	def getTextInfo(self):
		if self.popupRequested and self.index == 1 and self.editSubmenuRequested and self.editIndex in (8, 12) and self.macroIndex >= 0:
			return ("Menu item", self.editItems[self.editIndex][0], self._submenuItems()[self.macroIndex])
		if self.popupRequested and self.index == 3:
			if getattr(self,"optionsSubmenu",False) and self._isNoteEditorOption():
				popup = self._noteEditorPopup()
				return ("Menu item", "Note Editor", self._noteEditorText(popup) if popup else "Submenu not detected")
			popup = self._optionsPopup()
			return ("Menu item", "Options", self._optionsText(popup) if popup else "Menu not detected")
		if self.popupRequested and self.index == 1 and self.editIndex >= 0:
			return ("Menu item", "Edit", self._editItemText())
		return ("Menu bar", self.name,
			self.items[self.index][0] + ", press Down arrow to open the menu")

	def _move(self, direction):
		if self.popupRequested:
			if self.index in (0, 1, 3):
				self.speak("Use Up and Down to select an item. Press Escape to return to the menu bar.")
				return True
			return False
		self.index = (self.index + direction) % len(self.items)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onLeft(self):
		if self.popupRequested and self.index == 3 and getattr(self, "optionsSubmenu", False):
			return self.onEscape()
		if self.popupRequested and self.index == 2 and self.algorithmSubmenu:
			return self.onEscape()
		if self.popupRequested and self.index == 1 and self.editSubmenuRequested:
			return self.onEscape()
		return self._move(-1)

	def onRight(self):
		if self.popupRequested and self.index == 3:
			return self._optionsActivate(True)
		if self.popupRequested and self.index == 2:
			return self._algorithmActivate(True)
		if self.popupRequested and self.index == 1:
			return self._openEditSubmenu()
		return self._move(1)

	def onEnter(self):
		if self.popupRequested:
			if self.index == 3:
				return self._optionsActivate()
			if self.index == 2:
				return self._algorithmActivate()
			if self.index == 1:
				if self.editSubmenuRequested and self.editIndex in (8, 12):
					return self._activateMacro()
				return self._openEditSubmenu()
			if self.index == 0:
				if self.settingsIndex == 2:
					self.speak("Import Tempo activation is not supported by this overlay yet.")
					return True
				popup = self._settingsPopup()
				if popup is None or self.settingsIndex < 0:
					self.speak("Press Down arrow to select a Settings item first.")
					return True
				hwnd, width, height = popup
				# The observed popup has three equal-height rows and no separator.
				y = int((self.settingsIndex + 0.5) * height / 3)
				self.popupRequested = False
				self.settingsIndex = -1
				Box(hwnd, width // 2, y).leftClick()
				return True
			self.popupRequested = False
			return False
		self.speak("Press Down arrow to open the menu")
		return True

	def onDown(self):
		if self.popupRequested and self.index == 3:
			return self._optionsMove(1)
		if self.popupRequested and self.index == 2:
			return self._algorithmMove(1)
		if self.popupRequested and self.index == 1 and self.editSubmenuRequested:
			if self.editIndex in (8, 12):
				return self._macroMove(1)
			return False
		if self.popupRequested:
			if self.index == 1:
				return self._editMove(1)
			if self.index == 0:
				return self._settingsMove(1)
			return False
		name, x = self.items[self.index]
		# Hosted client begins below this row's surrounding REAPER chrome.
		# VST3 yScale removes 16: design y=25 becomes client y=9.
		pt = Pt(x, 25)
		Box(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt)).leftClick()
		self.popupRequested = True
		self.optionsIndex = -1
		self._optionsCache = None
		self._optionsSpeechCache = {}
		self.optionsSubmenu = False
		self.settingsIndex = -1
		self.algorithmIndex = -1
		self.algorithmSubmenu = False
		self.editIndex = -1
		self.editSubmenuRequested = False
		if self.index == 1:
			self.speak("Edit menu. Press Down arrow to browse. Commands are not connected yet.")
		if self.index == 0:
			self.speak("Settings menu. Press Down arrow to select an item.")
		log.info("Melodyne VST3 menu: requested %s" % name)
		return True

	def onUp(self):
		if self.popupRequested and self.index == 3:
			return self._optionsMove(-1)
		if self.popupRequested and self.index == 2:
			return self._algorithmMove(-1)
		if self.popupRequested and self.index == 1 and self.editSubmenuRequested:
			if self.editIndex in (8, 12):
				return self._macroMove(-1)
			return False
		if self.popupRequested and self.index == 1:
			return self._editMove(-1)
		if self.popupRequested and self.index == 0:
			return self._settingsMove(-1)
		return not self.popupRequested

	def _visibleTopPopup(self):
		# Probe the root menus rather than OCR: selection inversion must not
		# prevent dismissal. None means inspection failed, not "closed".
		try:
			for name, x in self.items:
				pt = Pt(x, 40)
				hwnd = WindowFromPoint(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt))
				if hwnd and hwnd != self.sibi.hwnd and winUser.getClassName(hwnd) == "GNWindowMenu":
					return True
			return False
		except Exception:
			log.exception("Melodyne menu exit: visibility check failed")
			return None

	def onEscape(self):
		returnToOptions = self.index == 3 and getattr(self, "optionsSubmenu", False)
		visible = self._visibleTopPopup()
		if visible is True:
			# Blank space on Melodyne's own menu bar, after Help. Never click
			# the editor canvas or send Escape into REAPER's shortcut handling.
			pt = Pt(300, 25)
			Box(self.sibi.hwnd, self.sibi.xScale(pt), self.sibi.yScale(pt)).leftClick()
			time.sleep(0.06)
			visible = self._visibleTopPopup()
		if visible is not False:
			self.speak("Menu closure could not be verified. No key was sent to REAPER.")
			return True
		self.popupRequested = False
		self.algorithmIndex = -1
		self.algorithmSubmenu = False
		self.editSubmenuRequested = False
		self.macroIndex = -1
		self.settingsIndex = -1
		self.editIndex = -1
		self.defaultIndex = -1
		self.optionsSubmenu = False
		if returnToOptions:
			# Close all menus safely, then reopen the verified root menu.
			return self.onDown()
		self.speak("Top menu, " + self.items[self.index][0])
		log.info("Melodyne menu exit: no root popup visible; virtual state reset")
		return True

	def focusLost(self):
		# Focus can move to another app or a newly opened dialog. Do not send
		# an unsolicited Escape there. Explicit menu exit handles dismissal.
		pass

	def onHelp(self, prefix="", suffix=""):
		self.speak(prefix + "Left and Right select a menu. Down opens it. "
			"In Settings, Up and Down select an item and Enter activates it. "
			"In Edit, Up and Down browse the outer menu. Right or Enter opens a submenu. Left returns. "
			"In Macros, Up and Down select an item and Enter opens its dialog. "
			"Other submenu item speech and direct Edit commands are not connected yet. "
			"Escape returns. Other popup menus are not supported yet." + suffix)
		return True


def _melLayout(strip, previous=None):
	"""Native Melodyne 5 toolbar, ruler and note lane in client coordinates.
	Only geometry is cached. Read active tool and panel edges on every probe.
	"""
	if not strip:return None
	_,top,w,h,data=strip
	if top!=30 or h!=86 or len(data)!=4*w*h:return None
	def row(y):
		i=(y-top)*w*4
		return data[i:i+w*4:4]
	a,b,c=row(34),row(37),row(46)
	def bar(x):
		return 0<=x<w-138 and all(112<=a[k]<=175 and 112<=b[k]<=175 and 110<=c[k]<=178 for k in range(x,x+139,23))
	if previous is not None and bar(previous):
		left=previous
	else:
		found=[x for x in range(120,w-138) if 112<=a[x]<=175 and bar(x)]
		if len(found)!=1:return None
		left=found[0]
	active=[]
	for k in range(6):
		x=left+17+23*k
		values=[]
		for y in (34,35,36):
			i=4*((y-top)*w+x)
			rgb=data[i:i+3]
			# A faint blue cursor halo tints the white separation button.
			halo=k==5 and min(rgb)>=225 and rgb[1]>=237 and rgb[0]>=245 and max(rgb)-min(rgb)<=28
			if not halo and max(rgb)-min(rgb)>20:return None
			values.append(240 if halo else min(rgb))
		v=sorted(values)[1]
		if v>=237:active.append(k)
		elif not 176<=v<=233:return None
	if len(active)!=1:return None
	# Header divider and vertical borders, independent of the tool origin.
	p,q=row(99),row(113)
	edges=[x for x in range(30,w-160) if 112<=p[x]<=176 and 112<=q[x]<=176
		and 200<=p[x-2]<=236 and 200<=q[x-2]<=236 and min(p[x+2],q[x+2],p[x+4])>=237]
	if len(edges)!=1:return None
	edge=edges[0]
	if not any(110<=p[x]<=180 and 110<=q[x]<=180 and p[x-2]>=232 for x in range(w-24,w-16)):return None
	probes=range(edge+12,w-26,17)
	def line(y,lo,hi):
		r=row(y)
		return sum(lo<=r[x]<=hi for x in probes)*4>=len(probes)*3
	if not (any(line(y,55,135) for y in range(60,66)) and line(68,165,220)
		and any(line(y,110,180) for y in range(92,99)) and line(99,230,255)):return None
	return left,edge,active[0]


def _melCursor(frame,absent=None):
	if not frame:return None
	ox,oy,w,h,data=frame
	if ox<32 or oy not in (115,145) or w<140 or h<223 or len(data)!=w*h*4:return None
	rows=range(21,h-51,20)
	counts={}
	for y in rows:
		line=data[y*w*4:(y+1)*w*4:4]
		for m in re.compile(b'[\x00-\x90]').finditer(line,15):
			x=m.start()
			i=(y*w+x)*4
			if data[i+1]<145 and data[i+2]<145:
				counts[x]=counts.get(x,0)+1
	hits=[x for x,count in counts.items() if count*35>30*len(rows)]
	if not hits:return None if any(n*2>=len(rows) for n in counts.values()) else absent
	if max(hits)-min(hits)>1:return None
	return min(hits,key=lambda x:sum(data[4*(y*w+x)] for y in rows))


def _melSelectedHere(frame,x):
	"""Dense selected fill on both sides of a potentially occluding playhead."""
	l,t,w,h,p=frame
	if not 16<=x<w-8:return None
	ys=[]
	for y in range(6,h-6):
		j=4*(y*w+x)
		if all(p[k+2]>100 and p[k+1]<110 and p[k+2]-p[k+1]>75
			for k in (j-12,j+12)):
			ys.append(y)
	if len(ys)<6 or ys[-1]-ys[0]>26:return None
	y=ys[len(ys)//2]
	if sum(abs(v-y)<=4 for v in ys)<6:return None
	return l+x,t+y


def _melGrayNote(frame,x):
	"""Muted/grey notes need two red outlines around a broad grey fill.
	Use a limited neighbourhood. Reject curves, grid lines and competing lanes.
	"""
	l,t,w,h,p=frame
	lo,hi=max(16,x-83),min(w-10,x+84)
	if hi-lo<8:return None
	rims={}
	votes={}
	for y in range(6,h-6):
		i=4*(w*y+lo)
		for match in re.finditer(b'[\x00-\x9a]',p[i:i+4*(hi-lo):4]):
			c=lo+match.start()
			j=4*(y*w+c)
			b,g,r=p[j:j+3]
			if not (68<=r<=212 and r-max(g,b)>=35):continue
			prev=rims.setdefault(c,[])
			for a in reversed(prev):
				if y-a>24:break
				if y-a<10:continue
				mid=(a+y)//2
				fill=0
				for v in range(mid-3,mid+4):
					k=(v*w+c)*4
					color=p[k:k+3]
					if 156<=min(color) and max(color)<=210 and max(color)-min(color)<23:fill+=1
				if fill>=5:votes.setdefault(c,set()).add(mid)
			prev.append(y)
	best=[]
	for c,ys in votes.items():
		for y in ys:
			cols=[u for u in range(c-6,c+7) if any(abs(y-v)<=2 for v in votes.get(u,()))]
			if len(cols)>=6 and cols[0]<c<cols[-1] and abs(c-x)<=72:
				best.append((abs(c-x),c,y))
	if not best:return None
	dist,c,y=min(best)
	if any(d<=dist+5 and abs(y-v)>5 for d,u,v in best):return None
	return c+l,y+t



def _melNearest(frame,x,wide=False,cache=None):
	"""Look for paired purple rims around filled bodies, not pitch lines."""
	ox,oy,w,h,data=frame
	left,right=max(15,x-115),min(w,x+116)
	if wide:left,right=15,w
	# Share full-grid geometry, never a ranking, across the three offsets.
	if wide and cache is not None and "wide" in cache:
		if cache["wide"] is None:return None
		spans,thin=cache["wide"]
	else:
		if wide and cache is not None:cache["wide"]=None
		rims={}
		points=[]
		thin={}
		for y in range(5,h-1):
			i=(y*w+left)*4
			# Use a compiled byte search for coloured pixels on a neutral background.
			row=data[i:i+4*(right-left):4]
			for m in re.finditer(b'[\x00-\xdb]',row):
				col=m.start()+left
				j=(y*w+col)*4
				b,g,r=data[j],data[j+1],data[j+2]
				if b<=g+8 or r<=135 or r<=b+15:
					continue
				ys=rims.setdefault(col,[])
				for previous in reversed(ys):
					d=y-previous
					if d>28:break
					if d>17:
						# Thick notes need a continuous warm interior, never two separated notes.
						if wide or abs(x-col)>32:continue
						if any(data[k+2]-data[k]<20 or data[k+2]<100 for k in
							range(((previous+1)*w+col)*4,(y*w+col)*4,w*4)):continue
					if d==2 and (wide or abs(col-x)<=24):
						thin.setdefault(y-1,[]).append(col)
					if d<8:continue
					mid=(previous+y)//2
					k=(mid*w+col)*4
					if data[k+2]>158 and data[k+2]-data[k]>34:
						points.append((col,mid))
						if len(points)>6500:return None
				ys.append(y)
		groups=[]
		for px,py in sorted(points):
			for group in reversed(groups):
				if px-group[-1][0]<=6 and abs(py-group[0][1])<=4:
					group.append((px,py))
					break
			else:groups.append([(px,py)])
			if len(groups)>300:return None
		spans=[]
		for group in groups:
			if len({p[0] for p in group})<3:continue
			l,r=group[0][0],group[-1][0]
			ys=sorted(p[1] for p in group)
			y=(ys[len(ys)//2]+ys[(len(ys)-1)//2])//2
			if spans:
				u,v,z=spans[-1]
				if 0<l-v<=26 and abs(y-z)<=2:
					bridge=0
					for col in range(v,l+1):
						for row in range(y-3,y+4):
							k=(row*w+col)*4
							if data[k+2]>120 and data[k+2]-data[k]>25:
								bridge+=1
								break
					if bridge>.88*(l-v+1):
						spans[-1]=(u,r,(y+z)//2)
						continue
			spans.append((l,r,y))
		if wide and cache is not None:cache["wide"]=(spans,thin)
	rank=sorted((abs(l+r-2*x),round((l+r)/2),y,l,r) for l,r,y in spans)
	# A very quiet note has matching upper and lower edges only
	# two pixels apart. Require a horizontal run with a coloured core.
	narrow=[]
	for y,cols in thin.items():
		if wide:cols=[c for c in cols if abs(c-x)<=24]
		if not 12<=y<h-10:continue
		for c in cols:
			if not 25<=c<w-10:continue
			if sum(abs(j-c)<=5 for j in cols)<3:continue
			support=0
			for j in range(c-6,c+7):
				k=(y*w+j)*4
				if (data[k+2]-data[k]>24 and data[k+2]>150
					and data[k-4*w:k-4*w+3]==data[k+4*w:k+4*w+3]
					and data[k-4*w+2]-data[k-4*w+1]>40):
					support+=1
			if support>=7:narrow.append((abs(c-x),c,y))
	if narrow:
		d,c,y=min(narrow)
		if (not rank or rank[0][0]>2*d+6) and not any(abs(v-y)>3 and dist<=d+3 for dist,u,v in narrow):
			return c+ox,y+oy
	# Vibrato can obscure the matching rims in a single column.
	# Require a filled body straddling the cursor with offset rims.
	if not wide and 25<x<w-20 and (not rank or rank[0][0]>=10):
		core=set()
		for c in range(x+4,x+11):
			for top in rims.get(c,()):
				if not 10<top<h-30:continue
				for other in range(c-4,c+5):
					for bottom in rims.get(other,()):
						if not 13<=bottom-top<=17:continue
						cy=(top+bottom)//2
						def filled(cx):
							return sum(data[k+2]-data[k+1]>35 and data[k+2]-data[k]>20
								for row in range(cy-4,cy+5) for k in range((row*w+cx-5)*4,(row*w+cx+6)*4,4))
						if cy not in core and filled(x)>=80 and filled(x+8)>=87:core.add(cy)
		if core and max(core)-min(core)<=4 and (not rank or abs(rank[0][2]-min(core))>=16 or (len(rank)>1 and rank[1][0]-rank[0][0]<=6 and abs(rank[0][2]-rank[1][2])>=16 and abs(rank[0][2]-min(core))<4)):
			return x+8+ox,sorted(core)[len(core)//2]+oy
	if not rank and not wide:return _melNearest(frame,x,True,cache)
	if not rank or (len(rank)>1 and rank[1][0]-rank[0][0]<=6):
		return None
	_,cx,cy,l,r=rank[0]
	# Keep ranking by centre. If the winning span is broad,
	# avoid clicking across a shared edge into an adjoining note.
	if r-l>=20:
		if x<=l-5:cx=l+4
		elif x>=r+5:cx=r-4
	if not (22<=cx<w-8 and 12<=cy<h-10):return None
	# Do not click a gap or a pitch stroke alone.
	body=0
	for row in range(cy-3,cy+4):
		for col in range(cx-3,cx+4):
			i=(row*w+col)*4
			body+=data[i+2]>100 and data[i+2]-data[i]>30
	return (cx+ox,cy+oy) if body>=14 else None






def _diagEnabled():
    try:
        import config, globalVars
        return not globalVars.appArgs.secure and config.conf["sibiactDiagnostics"]["enabled"] is True
    except Exception:
        return False

def _diagRoot():
    import os
    return os.path.join(os.environ["LOCALAPPDATA"],"SIBIACT","Diagnostics")


class _FollowRecord:
    """Capture on the NVDA thread. Compress immutable snapshots off-thread."""
    import threading as _thread
    slots = _thread.BoundedSemaphore(2)
    lock = _thread.Lock()

    @staticmethod
    def snapshot(obj):
        from ctypes import wintypes
        if not obj.isVST3 or not obj._melEditor():return
        u=ctypes.windll.user32
        hwnd=obj.windowHandle
        rc=wintypes.RECT()
        if not u.GetClientRect(hwnd,ctypes.byref(rc)):return
        w,h=rc.right,rc.bottom
        if not 480<=w<=8192 or h<300 or w*h>9000000:return
        if u.IsIconic(hwnd) or u.GetAncestor(hwnd,2)!=u.GetForegroundWindow():return
        if not all(WindowFromPoint(hwnd,x,y)==hwnd for x,y in
            ((12,14),(w-13,14),(w//2,h//2),(12,h-15),(w-13,h-15))):return
        layout=obj._melFollowLayout()
        tools=getattr(obj.sibi,'tools',None)
        idx=getattr(tools,'command_active',None)
        name=None
        if isinstance(idx,int) and 0<=idx<len(tools.ctrl):
            name=getattr(tools.ctrl[idx],'name',None)
        dpi=u.GetDpiForWindow(hwnd) if hasattr(u,'GetDpiForWindow') else 0
        pixels=obj._melBitmap(0,0,w,h)
        if not pixels or not obj._melEditor() or u.GetAncestor(hwnd,2)!=u.GetForegroundWindow():return
        return (dict(stamp=time.time(),size=[w,h],dpi=dpi,scalePercent=round(dpi*100/96) if dpi else None,
            layout=layout,tool=name,toolIndex=idx,slot=layout[2] if layout else None),pixels)

    @classmethod
    def save(cls,info,frames,encoder,manual):
        import tempfile,os,json,zipfile
        if not cls.slots.acquire(False):
            if manual:speech.speakMessage("診斷儲存忙碌，請稍後再試")
            return
        def write():
            tmp=None
            message="定位診斷儲存失敗"
            try:
                folder=os.path.join(_diagRoot(),"sibiac-melodyne-follow")
                os.makedirs(folder,exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=folder,suffix=".tmp",delete=False) as f:
                    tmp=f.name
                with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as z:
                    info["frames"]={}
                    for label,item in frames.items():
                        if item:
                            info["frames"][label]=item[0]
                            z.writestr(label+".bmp",encoder(item[1]))
                    z.writestr("info.json",json.dumps(info,ensure_ascii=False,indent=2).encode("utf8"))
                with cls.lock:
                    paths=[os.path.join(folder,"follow-%02d.zip"%i) for i in range(10)]
                    dest=min(paths,key=lambda p:os.stat(p).st_mtime_ns if os.path.exists(p) else -1)
                    os.replace(tmp,dest)
                    tmp=None
                log.info("Melodyne follow evidence %s %s",info["reason"],dest)
                message="已儲存定位診斷"
            except Exception:
                log.exception("Melodyne follow evidence write")
            finally:
                cls.slots.release()
                if tmp:
                    try:os.unlink(tmp)
                    except OSError:pass
                if manual:core.callLater(0,speech.speakMessage,message)
        try:cls._thread.Thread(target=write,daemon=True,name="MelodyneDiagnostic").start()
        except Exception:
            cls.slots.release()
            raise


class Melodyne(SIBINVDA):
	name = "Melodyne"

	def initOverlayClass(self):
		super(Melodyne, self).initOverlayClass()
		if getattr(self, "isVST3", False):
			# Instance-only bindings leave standalone gesture resolution intact.
			for key, script in (("upArrow", "heldPitchUp"), ("downArrow", "heldPitchDown"),
				("alt+upArrow", "heldFinePitchUp"), ("alt+downArrow", "heldFinePitchDown"),
				("alt+leftArrow", "heldAuditionLeft"), ("alt+rightArrow", "heldAuditionRight"),
				("control+leftArrow", "nativeHorizontalGesture"), ("control+rightArrow", "nativeHorizontalGesture"),
				("=", "heldDragFaster"), ("equals", "heldDragFaster"),
				("-", "heldDragSlower"), ("minus", "heldDragSlower"),
				("alt+=", "heldDragFaster"), ("alt+equals", "heldDragFaster"),
				("alt+-", "heldDragSlower"), ("alt+minus", "heldDragSlower"),
				("shift+alt+leftArrow","separatorLeft"), ("shift+alt+rightArrow","separatorRight"),
				("w", "reaperNavigation"), ("f6", "separationTool")):
				self.bindGesture("kb:" + key, script)
	
	def _get_value(self):
		return self.windowText

	@staticmethod
	def _cutSmallSpan(frame,x,y):
		# Short selected notes in vertically compressed lanes. No gap bridging.
		l,t,w,h,p=frame
		if w>=800 or h>=500:return None
		if not (l+20<=x<l+w-20 and t+8<=y<t+h-8):return None
		def red(k,v):
			i=4*((v-t)*w+k-l)
			return p[i+2]>100 and p[i+1]<110 and p[i+2]-p[i+1]>75
		def count(k):return sum(red(k,v) for v in range(y-3,y+4))
		if count(x)<4:return None
		a=b=x
		while x-a<16 and count(a-1)>=3:a-=1
		while b-x<16 and count(b+1)>=3:b+=1
		if not (7<=b-a<=15 and a+2<=x<=b-2):return None
		if sum(count(k)>=4 for k in range(a,b+1))<7:return None
		if sum(red(k,y) for k in range(a,b+1))*2<b-a+1:return None
		if any(sum(red(k,y+j) for k in range(a,b+1))>=5 for j in (-6,6)):return None
		return a,b

	def _timeEdges(self,frame,x,y):
		if not frame:return None
		traced=self._cutTraceSpan(frame,x,y)
		if traced:return traced
		pt=_melSelectedHere(frame,x-frame[0])
		if pt and abs(pt[1]-y)<=3 and self._cutBody(frame,x,y):
			span=self._cutLimits(frame,x,y)
			if span[1]-span[0]>=6:return span
			return self._cutSmallSpan(frame,x,y) or span
		if not pt:return self._cutSmallSpan(frame,x,y) or self._cutNativeCore(frame,x,y)
		return None

	@staticmethod
	def _cutNativeCore(frame,x,y):
		l,t,w,h,p=frame
		if not l+10<x<l+w-10 or not t+8<y<t+h-8:return None
		def red(k,v):
			i=4*((v-t)*w+k-l)
			return p[i+2]>100 and p[i+1]<110 and p[i+2]-p[i+1]>75
		def hit(k):
			return red(k,y) and sum(red(k,v) for v in range(y-3,y+4))>=5
		if not hit(x):return None
		a=b=x
		while x-a<7 and hit(a-1):a-=1
		while b-x<7 and hit(b+1):b+=1
		if not (2<=b-a<=6 and a<x<b):return None
		if any(sum(red(k,y+j) for k in range(a,b+1))>=b-a for j in (-6,6)):return None
		return a,b

	def _cutTraceSelection(self,before,after,points,lighter,changed,wideExit=False):
		# Only a completed native arrow transition may seed this witness.
		if not (8<=len(points)<=180 and 6<=lighter and changed<=(5000 if wideExit else 1200)):return None
		if getattr(self,'_diagnosticSelectionKey',None) not in ('leftArrow','rightArrow'):return None
		l,t,w,h,p=after
		old=before[4]
		pts=set(points)
		# Discard isolated redraw pixels. Keep both rims of a tiny filled note.
		pts={q for q in pts if any((q[0]+dx,q[1]+dy) in pts for dx in (-1,0,1)
			for dy in (-1,0,1) if dx or dy)}
		if len(pts)<8 or len(pts)*5<len(points)*4:return None
		xs,ys=zip(*pts)
		a,b,c,d=min(xs),max(xs),min(ys),max(ys)
		if not (3<=b-a<=40 and 2<=d-c<=22 and l+8<a<b<l+w-8 and t+8<c<d<t+h-8):return None
		if any(k not in xs and k+1 not in xs for k in range(a,b)):return None
		group={next(iter(pts))}
		for _ in range(len(pts)):
			more={q for q in pts-group if any(abs(q[0]-x)<=1 and abs(q[1]-y)<=1 for x,y in group)}
			if not more:break
			group.update(more)
		if len(group)!=len(pts) and not (b-a<=6 and d-c<=6):
			# Attack Speed paints dots and pitch lines through the selected fill.
			if not (20<=len(pts) and b-a<=22 and 3<=d-c<=12 and
				getattr(self,'_timeToolPressCount',0)==3 and self._timeAttackIcon(self._cutLayout())):return None
			# Require one compact patch even after bridging one obscured column.
			for _ in range(len(pts)):
				more={q for q in pts-group if any(abs(q[0]-x)<=2 and abs(q[1]-y)<=1 for x,y in group)}
				if not more:break
				group.update(more)
			if len(group)!=len(pts) or len(pts)*4<(b-a+1)*(d-c+1):return None
		def red(x,y):
			i=4*((y-t)*w+x-l)
			return p[i+2]>100 and p[i+2]-p[i+1]>75 and p[i+1]<125
		ink=[(x,y) for x,y in pts if red(x,y)]
		if len(ink)<5:return None
		# A small old selection has to brighten separately, not just blink.
		def faded(x,y):
			i=4*((y-t)*w+x-l)
			return old[i+2]>95 and old[i+2]-old[i+1]>65 and sum(p[i:i+3])-sum(old[i:i+3])>55
		if sum(faded(x,y) for y in range(max(t,c-48),min(t+h,d+49))
			for x in range(max(l,a-100),min(l+w,b+101))
			if x<a or x>b or y<c or y>d)<4:return None
		x,y=min(ink,key=lambda q:((2*q[0]-a-b)**2+(2*q[1]-c-d)**2,q))
		if not a<x<b:return None
		self._nativeTrace=(self._blobSelectionGeneration,after,(a,b),x,y,tuple(ink))
		return x,y,len(ink)

	def _cutTraceSpan(self,f,x,y):
		proof=getattr(self,'_nativeTrace',None)
		if not proof or not f:return None
		gen,original,span,px,py,ink=proof
		if (gen!=getattr(self,'_blobSelectionGeneration',None) or f!=original
			or abs(py-y)>2 or not span[0]<=x<=span[1]):return None
		return span

	def _cutTraceMove(self,original,f,x,y,dx,dy):
		if not self._cutTraceSpan(original,x,y) or not f or original[:4]!=f[:4]:return None
		gen,_,(lo,hi),px,py,ink=self._nativeTrace
		l,t,w,h,p=f
		if not (l+2<lo+dx<=hi+dx<l+w-2 and t+24<py+dy<t+h-24):return None
		if not all(t<=v+dy<t+h for u,v in ink):return None
		def same(u,v):
			i=4*((v-t)*w+u-l)
			j=i+4*(dy*w+dx)
			return max(abs(original[4][i+k]-p[j+k]) for k in range(3))<=18
		if sum(same(u,v) for u,v in ink)*5<4*len(ink) or not same(px,py):return None
		return gen,f,(lo+dx,hi+dx),px+dx,py+dy,tuple((u+dx,v+dy) for u,v in ink)

	def _cutNativeSpan(self,f,x,y):
		if not f:return None
		traced=self._cutTraceSpan(f,x,y)
		if traced:return traced
		if not self._cutBody(f,x,y):
			return self._cutSmallSpan(f,x,y) or self._cutNativeCore(f,x,y)
		span=self._cutLimits(f,x,y)
		if span[1]-span[0]>=6:return span
		return self._cutSmallSpan(f,x,y) or self._cutNativeCore(f,x,y) or span

	def _cutReanchor(self,f,original,x,y,oy):
		if not original or not f or original[:4]!=f[:4] or not f[0]+4<=x<f[0]+f[2]-4:return None
		traced=self._cutTraceSpan(original,x,oy)
		if traced:
			proof=self._cutTraceMove(original,f,x,oy,0,y-oy)
			if proof and self._captureBlobGrid()==f:
				self._nativeTrace=proof
				return x,y,0
		old=self._cutNativeSpan(original,x,oy)
		if not old or old[1]-old[0]<2:return None
		options=[]
		for dy in (0,-1,1,-2,2,-3,3):
			span=self._cutNativeSpan(f,x,y+dy)
			if not span or span[1]-span[0]<2:continue
			if max(abs(a-b) for a,b in zip(span,old))>3:continue
			if not span[0]<x<span[1]:continue
			if span[1]-span[0]>15:
				pt=_melSelectedHere(f,x-f[0])
				if not pt or abs(pt[1]-y-dy)>3:continue
			options.append((x,y+dy,0))
		if options and self._captureBlobGrid()==f:return options[0]
		return None

	def _timeTarget(self,s,dx):
		# A colour witness near an end is not a drag handle. Keep the
		# contact near the boundary, even when the witness is further in.
		f=s['frame']
		l,t,w,h,p=f
		lo,hi=s['edges']
		y,side=s['y'],s['side']
		mid=(lo+hi)//2
		def selected(k):
			point=_melSelectedHere(f,k-l)
			return point and abs(point[1]-y)<=4 and self._cutBody(f,k,y)
		def contact(k):
			i=((y-t)*w+k-l)*4
			return (l+6<=k<l+w-6 and l+6<=k+dx<l+w-6 and
				p[i+2]>100 and p[i+2]-p[i+1]>75 and p[i+1]<110 and
				self._cutBody(f,k,y) and any(self._cutBody(f,k,y+j) for j in (-1,1)))
		if side==2:
			if self._cutTraceSpan(f,s['x'],y)==(lo,hi) and l+6<=s['x']+dx<l+w-6:return s['x']
			if hi-lo<=6 and self._cutNativeCore(f,s['x'],y)==(lo,hi) and l+6<=mid+dx<l+w-6:return mid
			for k in (mid,mid-1,mid+1):
				if not lo<k<hi:continue
				if contact(k) and selected(k):return k
				if hi-lo<=15 and self._cutSmallSpan(f,k,y)==(lo,hi):
					i=4*((y-t)*w+k-l)
					if l+6<=k+dx<l+w-6 and p[i+2]>100 and p[i+2]-p[i+1]>75 and p[i+1]<110:return k
			return None
		sign=1 if side==0 else -1
		edge=(lo,hi)[side]
		# Keep the two end zones distinct after shortening.
		if min(hi-lo,hi-lo-sign*dx)<12:
			if hi-lo<5 or hi-lo-sign*dx<5 or abs(dx)>2 or not l+6<lo<hi<l+w-7:return None
			k=edge+sign
			if self._timeEdges(f,s['x'],y)!=(lo,hi):return None
			# Require a real contact inside the chosen end, not just the pitch line.
			def solid(col):
				def red(v):
					i=4*((v-t)*w+col-l)
					return p[i+2]>100 and p[i+2]-p[i+1]>75 and p[i+1]<110
				return red(y) and sum(red(v) for v in range(y-3,y+4))>=3
			if not (solid(k) and solid(k+sign) and solid(hi-sign if side==0 else lo-sign)):return None
			if not contact(k) and self._cutSmallSpan(f,s['x'],y)!=(lo,hi):return None
			return k
		if not (l+5<edge<l+w-6):return None
		if not any(selected(edge+sign*d) for d in range(3,min(12,(hi-lo)//3)+1)):return None
		for d in (2,3,1):
			k=edge+sign*d
			if (abs(mid-k)>=4 and contact(k) and
				any(abs(self._cutLimits(f,k,y+j)[side]-edge)<=3
					for j in (-1,1) if self._cutBody(f,k,y+j))):
				return k
		return None

	def _timeBase(self,layout):
		if not layout or layout[2]!=4:return False
		box=self._melBitmap(layout[0]+95,35,17,14)
		if not box or len(box[4])!=952:return False
		def dark(x,y):
			i=(17*y+x)*4
			return max(box[4][i:i+3])<115
		return (all(dark(x,6) for x in range(3,15)) and dark(8,4) and dark(8,8)
			and not dark(6,4) and not dark(10,8))

	def _timeUnlock(self,message=None):
		log.info("Melodyne Time unlock %s",message)
		self._timeLock=None
		if message:speech.speakMessage(message)

	def _timeAnchor(self,frame,found):
		if not frame:return None
		if found:
			x,y=found[:2]
			if self._timeEdges(frame,x,y):return x,y
		proof=getattr(self,"_timeWitness",None)
		if proof and proof[0]==getattr(self,"_blobSelectionGeneration",None) and proof[1]==frame:
			x,y=proof[2][:2]
			if (not found or (abs(found[0]-x)<=5 and abs(found[1]-y)<=3)) and self._timeEdges(frame,x,y):
				return x,y
		if found and found[2]>=12 and self._cutBody(frame,*found[:2]):
			x,y=found[:2]
			span=self._cutLimits(frame,x,y)
			for k in (x-1,x+1,x-2,x+2):
				if self._timeEdges(frame,k,y)==span:return k,y
		return None

	def _timeDense(self,points,frame):
		# Ignore thin, disconnected pitch curves. A second dense component
		# still fails the dominance check in _recoverSelectedBody.
		l,t,w,h,p=frame
		fill=set()
		for x,y in points:
			i=4*((y-t)*w+x-l)
			b,g,r=p[i:i+3]
			if r>100 and r-g>75 and g<110:fill.add((x,y))
		core=[(x,y) for x,y in sorted(fill) if sum((k,v) in fill
			for k in range(x-2,x+3) for v in range(y-2,y+3))>=14]
		return self._recoverSelectedBody(core,frame)

	def _timeAttackIcon(self,layout):
		if not layout or layout[2]!=4:return False
		box=self._melBitmap(layout[0]+95,35,17,14)
		if not box or len(box[4])!=952:return False
		mask=sum(1<<i for i in range(238) if max(box[4][4*i:4*i+3])<115)
		ref=sum(row<<(17*i) for i,row in enumerate((512,1792,512,512,3072,3840,4032,3840,3072,512,512,1792,512)))
		return any(bin(mask^(ref<<k)).count("1")<=5 for k in (0,1)) or bin(mask^(ref>>1)).count("1")<=5

	def _timeAttackField(self,layout):
		if getattr(self,"_timeToolPressCount",0)!=3 or not self._timeAttackIcon(layout):return None
		box=self._melBitmap(layout[0]+149,36,65,13)
		if not box or len(box[4])!=3380:return None
		ink=bytes(int(max(box[4][i:i+3])<130) for i in range(0,3380,4))
		return ink if 12<=sum(ink)<=175 else None

	def _timeAttackValue(self,layout):
		if not layout or layout[2]!=4 or self._timeBase(layout):return None
		tools=getattr(self.sibi,"tools",None)
		index=getattr(tools,"command_active",None)
		if (getattr(self,"_timeToolPressCount",0)!=3 or not isinstance(index,int)
			or not 0<=index<len(tools.ctrl) or tools.ctrl[index].name!="Attack speed"):return None
		box=self._melBitmap(layout[0]+95,35,17,14)
		if not box or len(box[4])!=952 or not 8<=sum(max(box[4][i:i+3])<115 for i in range(0,952,4))<=145:return None
		if not self._timeAttackIcon(layout):return None
		edit=self.sibi.tool_edit
		# Use the live toolbar origin instead of the compact pitch field.
		if hasattr(edit.box,"_normalise"):
			x=layout[0]+149
			edit.box.kind="percent"
			for mode in (None,0):
				raw=Box(self.windowHandle,x,36,x+64,48).getText(mode)
				text=edit.box._normalise(raw or "")
				if text.endswith(" percent"):return float(text.split()[0])
			return None
		edit.box.invalidate()
		value=edit.getTextInfo()[2]
		if not value.endswith(" percent"):return None
		try:return float(value.split()[0])
		except (ValueError,IndexError):return None

	def _timeAttackCore(self,frame,x,y):
		# A vertical drag needs selected fill, not two timing boundaries.
		if not frame:return None
		l,t,w,h,p=frame
		if not (l+7<x<l+w-7 and t+12<y<t+h-12 and len(p)==4*w*h):return None
		def red(u,v):
			i=4*((v-t)*w+u-l)
			b,g,r=p[i:i+3]
			return r>110 and r-g>72 and g<125 and r-b>35
		hits=[]
		for u in range(x-3,x+4):
			for v in range(y-2,y+3):
				if not red(u,v):continue
				if not all(red(u+dx,v+dy) for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):continue
				if sum(red(i,j) for i in range(u-2,u+3) for j in range(v-2,v+3))>=16:
					hits.append(((u-x)**2+(v-y)**2,u,v))
		if hits:return min(hits)[1:]

	def _timeAttackSameCenter(self,s,frame,edges):
		# The painted attack taper changes by a pixel. Never follow a drifting span.
		base=s.setdefault("firstEdges",s["edges"])
		x,y=s['x'],s['y']
		if not (base and edges[0]<x<edges[1] and max(abs(a-b) for a,b in zip(base,edges))<=2):return False
		l,t,w,h,p=frame
		if not l+2<=x<l+w-2 or not t+2<=y<t+h-2:return False
		old=s['frame'][4]
		def red(q,i):return q[i+2]>100 and q[i+2]-q[i+1]>75 and q[i+1]<125
		indices=[4*((v-t)*w+u-l) for v in range(y-2,y+3) for u in range(x-2,x+3)]
		return sum(red(old,i) and red(p,i) for i in indices)>=8

	def _timeAttackMove(self,direction):
		s=getattr(self,"_timeLock",None)
		if not s or not s.get("attack") or s['busy']:return
		if not self._timeValid(s) or self._captureBlobGrid()!=s['frame']:
			return self._timeUnlock("音符或工具已改變")
		x,y=s['x'],s['y']
		dy=direction*(2,3,4,5,6,8)[getattr(self,'_timeSpeed',2)]
		if not self._cutAt(x,y+dy) or not self._cutScrubPoint(x,y,True):
			return self._timeUnlock("位置改變，未調整")
		s["busy"]=True
		core.callLater(180,self._timeAttackCommit,s,dy,0)

	def _timeAttackCommit(self,s,dy,retry):
		if getattr(self,"_timeLock",None) is not s:return
		u=ctypes.windll.user32
		x,y=s['x'],s['y']
		def busy():return any(u.GetAsyncKeyState(k)&32768 for k in (2,4,16,17,18,91,92))
		try:
			if u.GetAsyncKeyState(18)&32768 and retry<16:
				core.callLater(30,self._timeAttackCommit,s,dy,retry+1)
				return
			if (busy() or not self._timeValid(s) or (self._timeAttackField(s['layout'])!=s['field'] if s.get('field') else
				self._timeAttackValue(s['layout'])!=s['value'])
				or self._captureBlobGrid()!=s['frame'] or not self._cutScrubPoint(x,y)
				or busy() or u.GetAsyncKeyState(1)&32768):
				return self._timeUnlock("請放開修飾鍵並確認 Attack Speed，未調整")
			self._trackedSelectedBlob=self._diagnosticBlobFrame=None
			sign=1 if dy>0 else -1
			try:
				u.mouse_event(2,0,0,0,0)
				time.sleep(.06)
				for n in range(abs(dy)):
					k=y+n*sign
					if busy() or not self._cutScrubPoint(x,k) or not self._cutScrubPoint(x,k+sign,True):break
					time.sleep(.014)
			finally:u.mouse_event(4,0,0,0,0)
			core.callLater(250,self._timeAttackVerify,s,dy)
		except Exception:
			log.exception("Melodyne Attack Speed drag")
			self._timeUnlock("調整中斷，請檢查")

	def _timeAttackVerify(self,s,dy):
		if getattr(self,"_timeLock",None) is not s:return
		value=self._timeAttackValue(s['layout']) if self._timeValid(s) else None
		log.info("Melodyne Attack Speed old=%s new=%s dy=%d",s['value'],value,dy)
		if not self._timeValid(s):return self._timeUnlock("時間位置改變，請檢查")
		frame=self._captureBlobGrid()
		point=self._cutReanchor(frame,s['frame'],s['x'],s['y'],s['y'])
		if point:
			self._trackedSelectedBlob=point
			self._diagnosticBlobFrame=frame
		field=self._timeAttackField(s['layout']) if s.get('field') else None
		if s.get('field') and (not field or field==s['field']):
			return self._timeUnlock("Attack Speed 變化未確認，請檢查")
		if value is None or s['value'] is None:
			if not field:return self._timeUnlock("Attack Speed 變化未確認，請檢查")
		elif (value-s['value'])*dy>=0:return self._timeUnlock("Attack Speed 方向未確認，請檢查")
		msg="Attack Speed %g%%"%value if value is not None else "Attack Speed 顯示已變更，數值未辨識"
		if frame and frame!=s['frame']:
			trace=self._cutTraceMove(s['frame'],frame,s['x'],s['y'],0,0)
			if trace:self._nativeTrace=trace
		edges=self._timeEdges(frame,s['x'],s['y']) if frame and frame[:4]==s['frame'][:4] else None
		if s.get("coreOnly"):
			if (not frame or frame[:4]!=s['frame'][:4] or
				self._timeAttackCore(frame,s['x'],s['y'])!=(s['x'],s['y'])):
				return self._timeUnlock(msg+"，請重新選音")
		elif not edges or (edges!=s['edges'] and not self._timeAttackSameCenter(s,frame,edges)):
			return self._timeUnlock(msg+"，請重新選音")
		s['edges']=edges
		s.update(frame=frame,value=value,busy=False,field=field)
		self._trackedSelectedBlob=(s['x'],s['y'],0)
		self._diagnosticBlobFrame=frame
		speech.speakMessage(msg)


	def _timeStart(self,layout):
		self._failedF8Until=0
		self._timeAttempted=True
		if not self._melEditor():return
		attack=not self._timeBase(layout)
		value=self._timeAttackValue(layout) if attack else None
		field=self._timeAttackField(layout) if attack and getattr(self,"_timeToolPressCount",0)==3 else None
		if attack and value is None and not field:
			return speech.speakMessage("請單按 F5 選 Time，或快按三次並確認 Attack Speed 百分比")
		if not self._melReady() or getattr(self,"_melPauseQueue",None):return speech.speakMessage("請放開修飾鍵並確認時間工具")
		found=getattr(self,"_trackedSelectedBlob",None)
		frame=self._captureBlobGrid()
		resume=getattr(self,'_toolReturn',None)
		self._toolReturn=None
		if resume and (not found or frame!=getattr(self,"_diagnosticBlobFrame",None)):
			target,where,bar,px,py,bounds,original,oy,previous=resume
			loc=self.location
			if layout==bar+(target,) and where==(loc.left,loc.top,loc.width,loc.height):
				found=self._cutReanchor(frame,original,px,py,oy)
				if found:self._diagnosticBlobFrame=frame
		if found and frame!=getattr(self,"_diagnosticBlobFrame",None):
			return speech.speakMessage("畫面改變，請用左右鍵重新選音")
		point=self._timeAnchor(frame,found)
		coreOnly=False
		if (not point and not resume and attack and field and found and found[2]>=12
			and getattr(self,"_nativeArrowPoint",None)==(getattr(self,"_blobSelectionGeneration",None),found)
			and getattr(self,"_diagnosticSelectionKey",None) in ("leftArrow","rightArrow")):
			point=self._timeAttackCore(frame,*found[:2])
			coreOnly=bool(point)
		if not point:
			log.info("Melodyne Time no confirmed center candidate=%r attack=%s",found,attack)
			if frame and hasattr(self,"_saveLocateFailure"):
				self._saveLocateFailure("time_center",None,frame,point=found,attack=attack)
			return speech.speakMessage("未確認選取的音符，請用左右鍵重新選音")
		x,y=point
		edges=self._timeEdges(frame,x,y)
		self._melSource("note")
		self._trackedSelectedBlob=(x,y,found[2] if found else 0)
		self._diagnosticBlobFrame=frame
		self._timeLock=dict(layout=layout,loc=self.location,token=self._melToken,edges=edges,
			frame=frame,x=x,y=y,side=2,busy=False,attack=attack,value=value,field=field,coreOnly=coreOnly)
		log.info("Melodyne Time locked edges=%s center=%s attack=%s",edges,point,attack)
		speech.speakMessage(("Attack Speed 鎖定 %g%%"%value if value is not None else "Attack Speed 鎖定，數值未辨識") + "，Alt 加左右鍵調整" if attack else "時間鎖定，整顆音符")

	def _timeValid(self,s):
		return (s is getattr(self,"_timeLock",None) and s['token'] is self._melToken
			and self.location==s['loc'] and self._melEditor() and self._cutLayout()==s['layout']
			and (s.get("attack") or self._timeBase(s['layout']))
			and not any(getattr(self,n,None) for n in
			("_blobAuditionActive","_blobDragActive","_cutJob","_scrubToken","_melPauseQueue")))

	def _timeSelect(self,side):
		s=getattr(self,"_timeLock",None)
		if not s:return
		if s['busy']:return speech.speakMessage("調整中，請稍候")
		s['side']=side
		log.info('Melodyne Time target=%s',side)
		speech.speakMessage(("音頭","音尾","整顆音符")[side])

	def script_timeHead(self,g):self._timeSelect(0)
	def script_timeTail(self,g):self._timeSelect(1)
	def script_timeWhole(self,g):self._timeSelect(2)

	def _timeMove(self,direction):
		s=getattr(self,"_timeLock",None)
		if not s or s['busy']:return
		if not self._timeValid(s) or self._captureBlobGrid()!=s['frame']:
			return self._timeUnlock("畫面已變，請重新選音")
		if s.get('attack'):return self._timeAttackMove(-direction)
		lo,hi=s['edges']
		side=s['side']
		y=s['y']
		dx=direction*(1,2,4,5,6,8)[getattr(self,'_blobDragSpeedIndex',0)]
		if side!=2 and abs(dx)>2 and min(hi-lo,hi-lo-(1 if side==0 else -1)*dx)<12:
			dx=direction*2
		start=self._timeTarget(s,dx)
		log.info("Melodyne Time side=%d bounds=%s start=%s step=%d",side,s['edges'],start,dx)
		if start is None:
			return speech.speakMessage(("音頭","音尾","音符中心")[side]+"無法安全拖動，仍然鎖定")
		if not self._cutAt(start+dx,y) or not self._cutScrubPoint(start,y,True):
			return self._timeUnlock("位置改變，已解除時間鎖定")
		s['busy']=True
		core.callLater(320,self._timeCommit,s,start,dx)

	def _timeCommit(self,s,start,dx):
		if getattr(self,"_timeLock",None) is not s:return
		u=ctypes.windll.user32
		y=s['y']
		def down(k):return bool(u.GetAsyncKeyState(k)&32768)
		def blocked():return any(down(k) for k in (2,4,16,17,91,92))
		try:
			if (not self._timeValid(s) or down(1) or blocked() or self._captureBlobGrid()!=s['frame']
				or not self._cutScrubPoint(start,y) or not self._cutAt(start+dx,y)):
				return self._timeUnlock("位置改變，未拖動")
			# A physical Alt belongs to the user. Only release a modifier we pressed.
			synthetic=not down(18)
			try:
				if synthetic:u.keybd_event(18,0,0,0)
				time.sleep(.05)
				if blocked() or down(1) or not down(18) or not self._cutScrubPoint(start,y):
					return self._timeUnlock("時間調整取消")
				self._trackedSelectedBlob=self._diagnosticBlobFrame=None
				try:
					u.mouse_event(2,0,0,0,0)
					time.sleep(.08)
					sign=1 if dx>0 else -1
					for i in range(abs(dx)):
						k=start+sign*i
						if (blocked() or not down(18) or not self._cutScrubPoint(k,y)
							or not self._cutScrubPoint(k+sign,y,True)):break
						time.sleep(.014)
				finally:
					u.mouse_event(4,0,0,0,0)
					time.sleep(.03)
			finally:
				if synthetic:u.keybd_event(18,0,2,0)
			core.callLater(350,self._timeVerify,s,dx)
		except Exception:
			log.exception("Melodyne Time drag failed")
			self._timeUnlock("時間調整中斷，請檢查")

	def _timeVerify(self,s,dx,retry=False):
		if getattr(self,"_timeLock",None) is not s:return
		if not self._timeValid(s):return self._timeUnlock("時間位置改變，請檢查")
		frame=self._captureBlobGrid()
		lo,hi=s['edges']
		side=s['side']
		x=(lo+hi)//2+(dx if side==2 else dx//2)
		if side==2 and self._cutTraceSpan(s['frame'],s['x'],s['y']):
			matches=[v for delta in (0,dx) if (v:=self._cutTraceMove(s['frame'],frame,s['x'],s['y'],delta,0))]
			if len(matches)==1:
				self._nativeTrace=matches[0]
				x=matches[0][3]
		new=self._timeEdges(frame,x,s['y'])
		if not new and frame and self._cutBody(frame,x,s['y']):
			span=self._cutLimits(frame,x,s['y'])
			for offset in (-1,1,-2,2):
				if self._timeEdges(frame,x+offset,s['y'])==span:
					x+=offset
					new=span
					break
		if not new and frame and frame[:4]==s['frame'][:4]:
			# Reacquire only a single dense core between the old and requested positions.
			cores=set()
			for k in range(min(x,s['x'])-1,max(x,s['x'])+2):
				span=self._cutNativeCore(frame,k,s['y'])
				if span:cores.add(span)
			if len(cores)==1:
				new=cores.pop()
				x=sum(new)//2
		if new and frame and frame[:4]==s['frame'][:4]:
			mid=sum(new)//2
			if self._timeEdges(frame,mid,s['y'])==new:x=mid
			self._trackedSelectedBlob=(x,s['y'],0)
			self._diagnosticBlobFrame=frame
			a,b=new[0]-lo,new[1]-hi
			log.info("Melodyne Time side=%d requested=%d observed=(%d,%d)",side,dx,a,b)
			step=(a,b,round((a+b)/2))[side]
			if ((side==2 and a*dx>0 and b*dx>0 and abs(a-b)<=1) or
				(side!=2 and abs((b,a)[side])<=1 and step*dx>0)):
				if abs(step-dx)<=1:
					s.update(frame=frame,edges=new,x=x,busy=False)
					self._trackedSelectedBlob=(s['x'],s['y'],0)
					self._diagnosticBlobFrame=frame
					if side!=2 and a and b:
						return speech.speakMessage("音頭%s%d 像素，音尾%s%d 像素"%("提前" if a<0 else "延後",abs(a),"提前" if b<0 else "延後",abs(b)))
					return speech.speakMessage(("音頭","音尾","整顆音符")[side]+("提前" if dx<0 else "延後")+str(abs(step))+" 像素")
			if side in (0,1) and (step*dx<=0 or abs((b,a)[side])>1):
				# Read twice, never repeat a drag. Keep an unchanged end armed
				# only if selection, full frame and active tool are still identical.
				if not retry:
					return core.callLater(145,self._timeVerify,s,dx,True)
				if a==b==0 and abs(dx)==1 and frame==s["frame"] and self._timeEdges(frame,s["x"],s["y"])==s["edges"]:
					s["busy"]=False
					return speech.speakMessage("未偵測到移動，仍鎖定"+("音頭","音尾")[side])
			if a==b==0:return self._timeUnlock("未偵測到移動，已解除時間鎖定")
			if side==2:
				def report(area,delta):
					return area+(("提前" if delta<0 else "延後")+str(abs(delta))+" 像素" if delta else "未見移動")
				return self._timeUnlock(report("音頭",a)+"，"+report("音尾",b)+"，已解除鎖定")
		if hasattr(self,"_saveLocateFailure"):
			self._saveLocateFailure("time_edges",s["frame"],frame,side=side,step=dx,edges=s["edges"],observed=new)
		self._timeUnlock("已拖動，未確認兩端位置，已解除鎖定")


	def _melSource(self,source):
		self._timeLock=None
		self._timeWitness=None
		self._toolReturn=None
		self._melToken = object()
		self._melPausedNav=False
		self._melPauseQueue=[]
		self._melMode = source
		self._melPlaySelection=False
		self._melSample = None
		if source == "host":
			self._melRetryView=None
			self._locateViewNeedsBlobAnchor = False
			self._vst3SplitPosition = None
			self._selectedRangeTransportGeneration = getattr(self,"_selectedRangeTransportGeneration",0)+1
			self._locateTransportGeneration = getattr(self,"_locateTransportGeneration",0)+1
			self._melPage=0

	def _melEvidence(self,reason,x=None,point=None,kind=None):
		if not _diagEnabled():
			self._followBefore=None
			self._followMiss=False
			if reason=="manual":
				speech.speakMessage("診斷已關閉。請到 NVDA 設定的 SIBIACT Melodyne 開啟診斷紀錄。" if _melZH else "Diagnostics off. Enable diagnostics under SIBIACT Melodyne in NVDA settings.")
			return
		if '_FollowRecord' not in globals():return
		manual=reason=="manual"
		try:
			now=time.monotonic()
			hwnd=self.windowHandle
			if reason=="begin":
				self._followBefore=None
				self._followBefore=(now,hwnd,kind,_FollowRecord.snapshot(self))
				if self._followBefore[3]:
					meta=self._followBefore[3][0]
					expected={"Main":0,"Pitch":1,"Pitch modulation":1,"Pitch drift":1,"Formant":2,"Amplitude":3,"Sibilant balance":3,"Fade":3,"Time":4,"Time handle":4,"Attack speed":4,"Note separation":5,"Separation type":5}
					if meta["slot"] is not None and meta["tool"] in expected and expected[meta["tool"]]!=meta["slot"]:
						self._melEvidence("tool-mismatch")
					def expire():
						if (getattr(self,"_followBefore",None) or (None,))[0]==now:self._followBefore=None
					core.callLater(5100,expire)
				return
			if reason=="success":
				if not getattr(self,"_followMiss",False):return
				reason="recovered"
			elif not manual:
				self._followMiss=True
				if now-getattr(self,"_followLast", -100)<.7:return
			shot=_FollowRecord.snapshot(self)
			if not shot:
				if manual:speech.speakMessage("請確認 Melodyne 編輯器位於前景且未遮擋")
				return
			if reason=="recovered":self._followMiss=False
			elif not manual:self._followLast=now
			before=getattr(self,"_followBefore",None)
			if before and (before[1]!=hwnd or now-before[0]>5):before=None
			if manual:
				grid=self._melFollowGrid()
				x=_melCursor(grid)
				if point is None and grid and x is not None:point=_melSelectedHere(grid,x)
			info=dict(reason=reason,kind=kind or (before[2] if before else None),cursorGridX=x,clientPoint=point,
				time=time.strftime("%Y-%m-%d %H:%M:%S"),lastKnownBlob=getattr(self,"_trackedSelectedBlob",None))
			if not isinstance(info["lastKnownBlob"],(list,tuple)) or not all(isinstance(v,(int,float)) for v in info["lastKnownBlob"]):info["lastKnownBlob"]=None
			frames={"before":before[3] if before else None,"event":shot}
			encoder=self._diagnosticFrameBMP
			def finish():
				if not _diagEnabled():return
				try:
					if hwnd==self.windowHandle and self._melEditor():frames["after"]=_FollowRecord.snapshot(self)
				except Exception:log.exception("Melodyne follow after")
				_FollowRecord.save(info,frames,encoder,manual)
			core.callLater(260,finish)
		except Exception:
			log.exception("Melodyne follow evidence capture")
			if manual:speech.speakMessage("無法擷取定位診斷")

	def script_markFollowFailure(self,gesture):
		self._melEvidence("manual")

	def _melEditor(self):
		return (api.getFocusObject().windowHandle == self.windowHandle
			and isinstance(self.sibi.getFocused(), MelodyneMain))

	def _melFollowLayout(self):
		layout=self._cutLayout()
		if layout or not getattr(self,'isVST3',False):return layout
		loc=self.location
		# A short 100% viewport can still follow a visible note. Do not
		# relax _cutLayout for destructive edits or assume scaled tool geometry.
		if 620<=loc.width<=8192 and 370<=loc.height<410:
			strip=self._melBitmap(0,30,loc.width,86)
			short=_melLayout(strip)
			if short and short[2] in (0,1) and self.location==loc:return short
			return None
		if not (700<=loc.width<=8192 and 450<=loc.height<=4320):return None
		# 125% Studio only. Do not expose this geometry to drag/split tools.
		w=loc.width
		f=self._melBitmap(0,35,w,110)
		if not f or self.location!=loc or len(f[4])!=440*w:return None
		def row(y):return f[4][4*w*(y-35):4*w*(y-34):4]
		a,b,c=row(40),row(43),row(54)
		bars=[x for x in range(120,w-173) if 105<=a[x]<=177 and
			all(105<=a[k]<=177 and 105<=b[k]<=180 and 105<=c[k]<=180 for k in (x,x+29,x+58,x+115,x+144,x+173))
			and min(a[x+86:x+88])<=178]
		if len(bars)!=1:return None
		left=bars[0]
		v=[row(43)[left+21+int(k*28.75)] for k in range(6)]
		if any(p<175 or 234<=p<237 for p in v) or sum(p>=237 for p in v)!=1 or max(v[2:])>=237:return None
		p,q=row(124),row(140)
		edges=[x for x in range(35,w-180) if 120<=p[x]<=190 and 120<=q[x]<=195 and
			q[x-3]>=200 and min(p[x+1],q[x+1],p[x+4])>=235]
		if len(edges)!=1 or not any(110<=p[x]<=180 and 110<=q[x]<=180 and p[x-2]>230 for x in range(w-29,w-20)):return None
		for y,lo,hi in ((77,55,140),(85,160,225),(117,100,190),(124,225,255)):
			samples=row(y)[edges[0]+10:w-32:17]
			if sum(lo<=v<=hi for v in samples)*4<len(samples)*3:return None
		return left,edges[0],v.index(max(v)),125

	@staticmethod
	def _melShape(layout,loc):
		if len(layout)==4:
			x=max(40,layout[1]-11)
			return x,145,loc.width-30-x,loc.height-185
		x=max(32,layout[1]-9)
		return x,115,loc.width-24-x,loc.height-147

	def _melFollowGrid(self):
		layout=self._melFollowLayout()
		if not layout:return None
		if len(layout)==3 and self.location.height>=410:return self._captureBlobGrid()
		loc=self.location
		frame=self._melBitmap(*self._melShape(layout,loc))
		if self.location==loc:return frame

	def _melReady(self,passive=False,expected=None,rangeKey=False,follow=False):
		if not self._melEditor() or getattr(self,"_blobAuditionActive",False) or getattr(self,"_blobDragActive",False):
			return False
		if any(ctypes.windll.user32.GetAsyncKeyState(k)&0x8000 for k in ((1,2,4,16,18) if rangeKey else (1,2,4,16,17,18))):
			return False
		layout=self._melFollowLayout()
		if expected is not None:
			loc=self.location
			if not layout or expected[:4]!=self._melShape(layout,loc):return False
		if not layout or getattr(self,"_cutJob",None) or getattr(self,"_scrubToken",None):return False
		slot=layout[2]
		if slot in (0,1):return True
		if slot in (2,3) and self._extraToolIcon(layout):return True
		if slot==5 and passive:return True
		if slot not in (3,4,5):return False
		# Follow only. Never grant audition, drag or split privileges here.
		box=self._melBitmap(layout[0]+3+23*slot,35,17,14)
		if not box or len(box[4])!=952:return False
		def dark(x,y):
			i=(17*y+x)*4
			return max(box[4][i:i+3])<115
		if slot==4 and all(dark(x,6) for x in range(3,15)) and dark(8,4) and not dark(6,4):
			return True
		# Native F6 can change the toolbar without updating the script index.
		# Verify the separator glyph only for follow. Never update editing state.
		if follow and slot==5 and len(layout)==3:
			if (all(dark(8,y) for y in range(12)) and all(dark(x,6) for x in range(2,15))
				and all(dark(x,y) for x in (4,12) for y in (4,8))
				and not any(dark(x,y) for x in (3,6,10,13) for y in (2,10))):
				return True
		# Secondary tools share the lit slot. Require a matching tool command
		# and a visible glyph, never trust a stale name in a different slot.
		tools=getattr(getattr(self,"sibi",None),"tools",None)
		index=getattr(tools,"command_active",None)
		if not isinstance(index,int) or not 0<=index<len(tools.ctrl):return False
		names={3:("Sibilant balance","Fade"),4:("Time handle","Attack speed"),
			5:("Note separation","Separation type")}
		return (getattr(tools.ctrl[index],"name",None) in names[slot]
			and 8<=sum(dark(x,y) for y in range(14) for x in range(17))<=145)


	def _melRead(self):
		try:
			if self._melReady(passive=True):
				frame=self._melFollowGrid()
				x=_melCursor(frame)
				if x is not None:
					return time.monotonic(),x,frame
		except Exception:
			log.exception("Melodyne sync: sample failed")
		return None

	def _melWatch(self,kind,direction=0,origin=None):
		# One owner per command. Page and transport both invalidate older callbacks.
		loc=self.location
		self._melEvidence("begin",kind=kind)
		state=dict(kind=kind,dir=direction,toolbar=self._melFollowLayout(),jumpOrigin=origin,loc=(self.windowHandle,loc),
			start=time.monotonic(),steps=0,attempt=0,seen=set())
		core.callLater(95 if kind=="page" else 135,self._melObserve,self._melToken,state)

	def _melObserve(self,token,state):
		if (token is not self._melToken or not self._melEditor()
			or state["loc"]!=(self.windowHandle,self.location) or self._melPauseQueue
			or getattr(self,"_cutJob",None) or getattr(self,"_blobAuditionActive",False)
			or getattr(self,"_blobDragActive",False) or getattr(self,"_scrubToken",None)):return
		try:
			now=time.monotonic()
			if "scan" in state:
				if now-state["start"]>1.85:return
				if not state["scan"]:
					return core.callLater(15,self._melObserve,token,state)
				state["prior"]+=(state.pop("scan")[0],)
			state["attempt"]+=1
			if state["attempt"]>14 or now-state["start"]>1.85:return
			def retry(delay=90):
				core.callLater(delay,self._melObserve,token,state)
			if any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (33,34,91,92)):
				return retry()
			x,frame,status=self._melPauseSample()
			if not frame or status not in ("ok","absent"):
				state.pop("prior",None)
				if state["attempt"]<5:return retry()
				if status=="cursor-missing-or-ambiguous":self._melEvidence(status)
				return
			shape=frame[:4]
			if state.setdefault("shape",shape)!=shape:return
			last=state.get("prior")
			if status=="absent":
				if not state["dir"]:
					recovery=getattr(self,"_melRetryView",None)
					if (not recovery or shape[2]>=800 or recovery[:2]!=(state["loc"],shape)
						or not 0<=now-recovery[2]<=8):return self._melEvidence("cursor-absent")
					state["dir"]=recovery[3]
					state["recovery"]=True
					self._melRetryView=None
				stamp=hash(frame[4])
				state["prior"]=(None,stamp)
				narrow=shape[2]<800
				if last!=(None,stamp):return retry(65 if narrow else 90)
				limit=2 if state.get("recovery") else (6 if narrow else 4)
				if stamp in state["seen"] or state["steps"]>=limit:return self._melEvidence("scroll-exhausted")
				state["seen"].add(stamp)
				if not self._melReady(follow=True,expected=frame):return
				if not self._melReveal(state["dir"],state):return self._melEvidence("scroll-unavailable")
				state["steps"]+=1
				state.pop("prior",None)
				return retry(80 if narrow else 140)
			self._melRetryView=None
			origin=state["jumpOrigin"]
			if origin and not state["steps"] and state["kind"]=="page":
				# Same viewport and old cursor after a key is not a new target.
				if shape!=origin[1]:return
				if abs(x-origin[0])<4 and hash(frame[4])==origin[2]:return retry()
			if last is None or last[0] is None:
				state.pop("pixels",None)
				selected=_melSelectedHere(frame,x)
				if selected:state["prior"]=(x,now,selected)
				else:
					state["prior"]=(x,now)
					state["pixels"]=frame[4]
					state["scan"]=[]
					self._melStartScan(frame,x,state["scan"])
				return retry(65 if shape[2]<800 else 90)
			target,stamp,point=last
			delta=x-target
			if delta:
				# On transport confirm two forward increments, then use the
				# initial landing position once. Never track every playback tick.
				if state["kind"] not in ("page","transport") or not (1<=delta<=16 and .05<=now-stamp<=.24):return
				if state["kind"]=="transport":
					if not point:return self._melEvidence("moving-no-note",target)
					if "pixels" not in state:return
					first=state.setdefault("transportX",target)
					if abs(point[0]-shape[0]-first)>48:return
				if origin and not state["steps"] and (target-origin[0])*state["dir"]<20:return
				state["prior"]=(x,now,point)
				if "moving" not in state:
					state["moving"]=(target,delta)
					return retry()
				target,step=state["moving"]
				if abs(step-delta)>5:return
				if state["kind"]=="transport":
					target=state["transportX"]
					# Compare the original note area without the two cursor strips.
					# Scrolls, edits and selection changes invalidate the point.
					w=shape[2]
					old=state["pixels"]
					new=frame[4]
					if len(old)!=len(new) or not 2<=x-target<=32:return
					for lo,hi in ((max(0,target-64),target-1),(target+2,x-1),(x+2,min(w,x+64))):
						if hi<=lo:continue
						for k in range(4*lo,len(new),4*w):
							if old[k:k+4*(hi-lo)]!=new[k:k+4*(hi-lo)]:return
					if abs(point[0]-shape[0]-x)<=1:return
			elif "moving" in state:return
			if not point or abs(point[0]-shape[0]-target)>96:return self._melEvidence("no-nearby-note",target,point)
			selected=_melSelectedHere(frame,target)
			if selected and abs(selected[1]-point[1])<=3 and abs(selected[0]-point[0])<=3:
				self._melPendingPage=None
				self._melPage=0
				self._melPausedNav=False
				self._melEvidence("success",target,selected)
				log.info("Melodyne follow: already selected at cursor %r",selected)
				return
			# Shape was verified above. Never reuse a changed frame.
			check=point if state.get("pixels")==frame[4] or (delta and state["kind"]=="transport") else self._melNearby(frame,target)
			if check!=point and (not delta or not check or max(abs(a-b) for a,b in zip(point,check))>2):return
			if origin and not state["steps"] and state["kind"]=="page" and abs(target-origin[0])>=20:
				if abs(point[0]-shape[0]-origin[0])<=abs(point[0]-shape[0]-target):return
			wait=ctypes.windll.user32.GetDoubleClickTime()+35-int((now-getattr(self,"_melLastClick",-10))*1000)
			if wait>0:
				if not delta:
					state.pop("prior",None)
					return retry(wait)
				return
			if (token is not self._melToken or state["toolbar"]!=self._melFollowLayout() or not self._melReady(follow=True,expected=frame)
				or state["loc"]!=(self.windowHandle,self.location)
				or WindowFromPoint(self.windowHandle,*point)!=self.windowHandle or not self._cutAt(*point)):return
			MXY(self.windowHandle,*point).leftClick()
			self._melLastClick=time.monotonic()
			self._melPendingPage=None
			self._melPage=0
			self._melPausedNav=False
			for name in ("tool_edit","tool_edit2"):
				control=getattr(self.sibi,name,None)
				if control is not None:control.box.invalidate()
			log.info("Melodyne follow request kind=%s cursor=%d point=%r scroll=%d",state["kind"],target+shape[0],point,state["steps"])
			core.callLater(145,self._melConfirmFollow,token,state["loc"],point)
		except Exception:
			log.exception("Melodyne follow skipped")

	def _melConfirmFollow(self,token,loc,point):
		if (token is not self._melToken or not self._melEditor() or loc!=(self.windowHandle,self.location)
			or getattr(self,"_blobAuditionActive",False) or not self._melReady(follow=True)):return
		frame=self._melFollowGrid()
		confirmed=self._cutBody(frame,*point)
		self._melEvidence("success" if confirmed else "click-unconfirmed",_melCursor(frame),point)
		log.info("Melodyne follow selected fill=%s point=%r",confirmed,point)
		if not confirmed and token is self._melToken:self._melPausedNav=True

	def _melWheel(self,frame,direction,search):
		# Horizontal wheel over the grid, never the ruler or the scale pane.
		loc=self.location
		if not search or direction not in (-1,1) or not frame:return False
		l,t,w,h,p=frame
		if w<160 or h<223 or _melCursor(frame,-1)!=-1:return False
		if not self._melReady(follow=True,expected=frame) or getattr(self,"_cutJob",None) or getattr(self,"_scrubToken",None):return False
		x,y=l+w//2,t+66
		if not self._cutScrubPoint(x,y,True):return False
		if self.location!=loc or not self._melReady(follow=True,expected=frame) or not self._cutAt(x,y,True):return False
		# Short first burst; only accelerate once a new stable grid was seen.
		ticks=min(6,max(1,w//150)+2*(search.get("steps",0) if search.get("wheelDir",direction)==direction else 0))
		search["wheelDir"]=direction
		for i in range(ticks):
			if self.location!=loc or not self._cutAt(x,y,True):return False
			winUser.mouse_event(0x1000,0,0,(120*direction)&0xffffffff,0)
		search["last"]=search.get("last",0)+direction
		log.info("Melodyne horizontal scroll direction=%d grid=%r ticks=%d",direction,frame[:4],ticks)
		return True

	def _melRangePoint(self,rangeKey=False):
		loc=self.location
		layout=self._melFollowLayout()
		if not layout or not self._melReady(rangeKey=rangeKey) or getattr(self,"_cutJob",None):return None
		left=layout[1]
		x=max(loc.width*7//10,(left+loc.width-24)//2)
		scaled=len(layout)==4
		ruler=112 if scaled else 90
		pt=self.sibi.MXY(Pt(x,128 if scaled else getattr(self,"cycleRulerY",106)))
		if pt.y!=ruler or not left+8<pt.x<loc.width-32:return None
		for y,lo,hi in (((85,165,220),(112,130,230),(124,215,255)) if scaled else ((68,165,220),(90,130,230),(99,215,255))):
			v=MXY(self.windowHandle,pt.x,y).PixelColor()
			rgb=[(v>>k)&255 for k in (0,8,16)]
			if v in (-1,0xffffffff) or min(rgb)<lo or max(rgb)>hi or max(rgb)-min(rgb)>15:return None
		if self.location==loc and self._cutAt(pt.x,pt.y):return pt
		return None


	def _melFinish(self,token,gesture,first):
		if token is not self._melToken:return
		self._melMode="plain"
		if not self._melEditor():return
		reason="unavailable"
		try:
			second=self._melRead()
			if first and second and first[2][:4]==second[2][:4] and first[1]==second[1] and second[0]-first[0]>=.065:
				x=second[1]
				pt=self._melNearby(second[2],x)
				reason="uncertain"
				if pt and (second[2][:4]==(32,115,1637,772) or abs(pt[0]-second[2][0]-x)<=96) and self._melNearby(first[2],x)==pt and self._melReady(expected=second[2]):
					px,py=pt
					if WindowFromPoint(self.windowHandle,px,py)==self.windowHandle:
						MXY(self.windowHandle,px,py).leftClick()
						self._melLastClick=time.monotonic()
						reason="selection requested x=%d y=%d cursor=%d"%(px,py,x+second[2][0])
						for controlName in ("tool_edit","tool_edit2"):
							control=getattr(self.sibi,controlName,None)
							if control is not None:control.box.invalidate()
			elif first and second:
				reason="moving cursor"
		except Exception:
			log.exception("Melodyne sync: selection skipped")
		log.info("Melodyne sync: %s",reason)
		if token is self._melToken and self._melEditor():
			gesture.send()

	def _melSpace(self,gesture):
		if not self._melEditor():
			gesture.send()
			return True
		if self._melMode=="waiting":
			# Two quick toggles before the first dispatch cancel each other.
			self._melSource("plain")
			return True
		armed=self._melMode=="host"
		first=self._melSample
		self._melSource("plain")
		if self._releaseBlobAudition() or not armed:
			gesture.send()
			return True
		if first and time.monotonic()-first[0]>=.07:
			self._melFinish(self._melToken,gesture,first)
		else:
			# A very fast press can precede the queued REAPER command repaint.
			self._melMode="waiting"
			core.callLater(45,self._melBegin,self._melToken,gesture)
		return True

	def _melBegin(self,token,gesture):
		if token is not self._melToken:return
		if not self._melEditor():
			self._melMode="plain"
			return
		first=self._melRead()
		if not first and self._melReveal():
			core.callLater(95,self._melBegin,token,gesture)
			return
		core.callLater(85,self._melFinish,token,gesture,first)


	def _melHomeView(self):
		# W seeks REAPER even when the plugin viewport stays at the old bar.
		# Single click on the overview only; never drag or change zoom.
		try:
			loc=self.location
			bottom=loc.height-11
			if not self._melReady():return
			# A pre-command frame can still show the old playhead.
			# The thumb is dark when already at the beginning.
			def gray(y):
				v=MXY(self.windowHandle,124,y).PixelColor()
				rgb=[(v>>n)&255 for n in (0,8,16)]
				return min(rgb) if max(rgb)-min(rgb)<7 else -1
			if not (180<=gray(bottom-6)<=204 and 180<=gray(bottom+6)<=204
				and 130<=gray(bottom)<=204 and 70<=gray(bottom-9)<=173):return
			if self.location!=loc or WindowFromPoint(self.windowHandle,124,bottom)!=self.windowHandle:return
			MXY(self.windowHandle,124,bottom).leftClick()
			log.info("Melodyne sync: W overview moved to start")
		except Exception:
			log.exception("Melodyne sync: overview unavailable")

	def _melReveal(self,direction=None,search=None):
		# One bounded, overlapping viewport step per host navigation.
		if direction is None:direction=getattr(self,"_melPage",0)
		if not direction:return False
		self._melPage=0
		try:
			loc=self.location
			bottom=loc.height-11
			if not self._melReady(follow=True) or getattr(self,"_cutJob",None) or getattr(self,"_scrubToken",None):return False
			frame=self._melFollowGrid()
			if not frame or _melCursor(frame,-1)!=-1:return False
			if search and search.get("shape",frame[:4])!=frame[:4]:return False
			if search and "seen" in search and hash(frame[4]) not in search["seen"]:return False
			if frame[2]<800 or frame[1]==145:
				if search is None or search.get("prevGrid")==hash(frame[4]):return False
				search["prevGrid"]=hash(frame[4])
				return self._melWheel(frame,direction,search)
			def gray(x,y):
				v=MXY(self.windowHandle,x,y).PixelColor()
				rgb=[(v>>n)&255 for n in (0,8,16)]
				return min(rgb) if max(rgb)-min(rgb)<8 else -1
			# Separate the continuous dark thumb from the overview waveform.
			hits=[x for x in range(68,loc.width-37,8) if 55<=gray(x,bottom)<=123 and 55<=gray(x,bottom-2)<=123]
			if not hits or hits[-1]-hits[0]<100 or any(b-a>16 for a,b in zip(hits,hits[1:])):return False
			if hits[-1]-hits[0]>440:
				# Long continuous thumb on a short take: only an active follow
				# request with an already rechecked frame may use the wheel.
				if not search or "seen" not in search or search.get("prevGrid")==hash(frame[4]):return False
				if any(b-a!=8 for a,b in zip(hits,hits[1:])):return False
				search["prevGrid"]=hash(frame[4])
				return self._melWheel(frame,direction,search)
			if search is not None:
				center=(hits[0]+hits[-1])//2
				width=hits[-1]-hits[0]
				if 'last' in search:
					delta=(center-search['last'])*search['direction']
					if not 8<=delta<=width+16 or abs(width-search['width'])>16:
						log.info("Melodyne search halted: overview did not advance as expected")
						return False
				else:
					search['origin']=center
				search['width']=width
				search['current']=center
			pad=(hits[-1]-hits[0])//5+9
			x=hits[-1]+pad if direction>0 else hits[0]-pad
			if not 68<=x<=loc.width-41:
				if search is not None:search['edge']=True
				return False
			if not (180<=gray(x,bottom-6)<=204 and 180<=gray(x,bottom+6)<=204
				and 130<=gray(x,bottom)<=204 and 70<=gray(x,bottom-9)<=173):return False
			if self.location!=loc or not self._melReady(follow=True,expected=frame) or not self._cutAt(x,bottom) or WindowFromPoint(self.windowHandle,x,bottom)!=self.windowHandle:return False
			MXY(self.windowHandle,x,bottom).leftClick()
			if search is not None:
				search.update(last=center,direction=direction)
			log.info("Melodyne sync: overview step direction=%d x=%d",direction,x)
			return True
		except Exception:
			log.exception("Melodyne sync: overview step skipped")
			return False


	def script_melPause(self,gesture):
		# Send Play/stop (move edit cursor on stop) once to the matching REAPER owner, never to the plugin.
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			log.info("Melodyne F8 blocked script_melPause")
			return True
		if getattr(self,"isVST3",False) and self._melEditor():
			try:
				u32=ctypes.WinDLL("user32",use_last_error=True)
				u32.GetAncestor.argtypes=(ctypes.c_void_p,ctypes.c_uint)
				u32.GetAncestor.restype=ctypes.c_void_p
				u32.PostMessageW.argtypes=(ctypes.c_void_p,ctypes.c_uint,ctypes.c_size_t,ctypes.c_ssize_t)
				u32.PostMessageW.restype=ctypes.c_int
				owner=u32.GetAncestor(self.windowHandle,3)
				if not (owner and winUser.getClassName(owner)=="REAPERwnd"
					and winUser.getWindowThreadProcessID(owner)[0]==winUser.getWindowThreadProcessID(self.windowHandle)[0]
					and u32.PostMessageW(owner,0x111,40328,0)):
					log.info("Melodyne pause: host unavailable, key suppressed")
					return True
			except Exception:
				log.exception("Melodyne pause: dispatch failed, key suppressed")
				return True
			self._melSource("plain")
			self._melPausedNav=True
			self._melPauseTime=time.monotonic()
			page=getattr(self,"_melPendingPage",None)
			if page and self._melPauseTime-page[1]<2:
				self._melWatch("page",page[0],page[2])
			else:self._melWatch("transport")
			self._locateViewNeedsBlobAnchor=False
			self._selectedRangeTransportGeneration=getattr(self,"_selectedRangeTransportGeneration",0)+1
			self._locateTransportGeneration=getattr(self,"_locateTransportGeneration",0)+1
			self._blobSelectionGeneration=getattr(self,"_blobSelectionGeneration",0)+1
			self._trackedSelectedBlob=None
			self._diagnosticBlobFrame=None
			log.info("Melodyne pause: REAPER Play/stop (move edit cursor on stop) queued directly")
			return True
		gesture.send()
		return True

	def _melPauseArrow(self,gesture):
		self._melPauseQueue.append(gesture)
		if len(self._melPauseQueue)==1:
			self._melEvidence("begin",kind="arrow")
			self._melArrowLayout=self._melFollowLayout()
			delay=max(0,100-int((time.monotonic()-self._melPauseTime)*1000))
			if hasattr(self,"_melLastClick"):
				elapsed=int((time.monotonic()-self._melLastClick)*1000)
				delay=max(delay,int(ctypes.windll.user32.GetDoubleClickTime())+25-elapsed)
			core.callLater(delay,self._melPauseRead,self._melToken)
		return True

	def _melPauseSample(self):
		try:
			if not self._melReady(passive=True):return None,None,"editor-guard"
			frame=self._melFollowGrid()
			if not frame:return None,None,"capture"
			x=_melCursor(frame,absent=-1)
			if x==-1:return None,frame,"absent"
			return x,frame,"cursor-missing-or-ambiguous" if x is None else "ok"
		except Exception:
			log.exception("Melodyne pause: capture failed")
			return None,None,"exception"

	def _melPauseRead(self,token,retried=False):
		if token is not self._melToken or not self._melEditor():return
		core.callLater(90,self._melPauseCheck,token,self._melPauseSample(),retried)

	def _melPauseEvidence(self,reason,first,second,pt):
		if not _diagEnabled():return
		import os,tempfile
		info="reason=%s gridX=%s,%s clientPoint=%s"%(reason,first[0],second[0],pt)
		log.info("Melodyne pause: %s; native navigation",info)
		try:
			folder=os.path.join(_diagRoot(),"sibiac-melodyne-pause")
			os.makedirs(folder,exist_ok=True)
			# Dedicated slots survive ordinary arrow navigation and NVDA restarts.
			slot=min(range(8),key=lambda n:os.path.getmtime(os.path.join(folder,str(n)+".txt")) if os.path.isfile(os.path.join(folder,str(n)+".txt")) else 0)
			base=os.path.join(folder,str(slot))
			with open(base+".txt","w",encoding="utf-8") as out:
				out.write(time.strftime("%Y-%m-%d %H:%M:%S ")+info)
				for label,sample in (("first",first),("second",second)):
					if sample[1] is None:
						if os.path.isfile(base+"-"+label+".bmp"):os.remove(base+"-"+label+".bmp")
						continue
					with open(base+"-"+label+".bmp","wb") as image:
						image.write(self._diagnosticFrameBMP(sample[1]))
					out.write(" "+label+".bmp")
		except Exception:
			log.exception("Melodyne pause: cannot save evidence")

	def _melLocalStop(self,frame,x):
		"""Recover a small filled note only near a stable stop cursor."""
		ox,oy,w,h,p=frame
		if w<90 or h<60:return None
		# Estimate grid pitch from repeated neutral lines above the notes.
		lines=[c for c in range(16,w-5) if 145<=p[(8*w+c)*4]<=205 and
			p[(8*w+c)*4:(8*w+c)*4+3]==p[(13*w+c)*4:(13*w+c)*4+3]
			and p[(8*w+c-1)*4]>215 and p[(8*w+c+1)*4]>215]
		gaps=sorted(b-a for a,b in zip(lines,lines[1:]) if 20<=b-a<=400)
		step=gaps[len(gaps)//2] if gaps else 0
		radius=max(8,min(40,step//4)) if sum(abs(g-step)<=2 for g in gaps)>=3 else 10
		lo,hi=max(22,x-radius-3),min(w-10,x+radius+4)
		if hi-lo<5:return None
		rims={}
		for y in range(12,h-10):
			i=(y*w+lo)*4
			for m in re.finditer(b'[\x00-\x9f]',p[i:i+4*(hi-lo):4]):
				c=lo+m.start()
				j=i+4*m.start()
				b,g,r=p[j:j+3]
				if b>g+15 and r>135 and r>b+15:rims.setdefault(y,[]).append(c)
		hits=[]
		for y,cols in rims.items():
			for bottom in range(y+5,y+12):
				if bottom not in rims:continue
				for c in cols:
					if abs(c-x)>radius or sum(abs(k-c)<=3 for k in cols)<3:continue
					if sum(abs(k-c)<=3 for k in rims[bottom])<2:continue
					mid=(y+bottom)//2
					j=(mid*w+c)*4
					if p[j+2]-p[j]<35:continue
					if sum(p[k+2]>115 and p[k+2]-p[k]>30 for row in range(mid-2,mid+3)
						for k in range((row*w+c-2)*4,(row*w+c+3)*4,4))>=20:
						hits.append((abs(c-x),c,mid))
		if not hits:return None
		d,c,y=min(hits)
		if any(dist<=d+4 and (abs(v-y)>3 or abs(u-c)>6) for dist,u,v in hits):return None
		return ox+c,oy+y

	def _melStopTarget(self,frame,x):
		pt=self._melNearby(frame,x)
		if pt and abs(pt[0]-frame[0]-x)<=96:return pt
		if frame[1]==115 and frame[3]<340:return None
		return self._melLocalStop(frame,x) or pt

	def _melStartScan(self,frame,x,result):
		# Worker has pixels only, never a reference to the editor.
		from threading import Thread
		nearby=type(self)._melNearby
		def scan():
			try:result.append(nearby(frame,x))
			except Exception:result.append(None)
		Thread(target=scan,daemon=True,name="MelodyneFollow").start()

	@staticmethod
	def _melNearby(frame,x):
		cache={}
		# One bar at the calibrated zoom. Keep the original choice if close.
		pt=_melNearest(frame,x,cache=cache)
		compact=frame[1]==115 and frame[3]<340
		if pt and abs(pt[0]-x-frame[0])<=(24 if compact else 48):return pt
		if compact:pt=None
		gray=_melGrayNote(frame,x)
		if gray and (not compact or abs(gray[0]-x-frame[0])<=24) and (not pt or abs(gray[0]-x-frame[0])+6<abs(pt[0]-x-frame[0])):return gray
		options=[pt] if pt else []
		for offset in (() if compact else (-40,40)):
			if 15<=x+offset<frame[2]-8:
				other=_melNearest(frame,x+offset,cache=cache)
				if other:options.append(other)
		if options:
			best=min(options,key=lambda p:abs(p[0]-x-frame[0]))
			# A distant match cannot pass the follow guard. Try the existing
			# local fill detector before giving up, even on a busy grid.
			if abs(best[0]-x-frame[0])<=96:return best
		# Narrow lanes: require a contiguous warm fill, not a red pitch trace.
		ox,oy,w,h,data=frame
		if not 16<x<w-15 or len(data)!=4*w*h:return None
		candidates=[]
		for col in range(x-15,x+16):
			if abs(col-x)<2:continue
			start=None
			for y in range(6,h-4):
				i=4*(y*w+col)
				b,g,r=data[i:i+3]
				if r>185 and r-b>48 and g-b>=14 and g>100 and r>=g:
					if start is None:start=y
				else:
					if start is not None and 3<=y-start<=10:
						candidates.append((col,(start+y-1)//2))
					start=None
		matches=[]
		for col,y in candidates:
			cols={c for c,v in candidates if abs(v-y)<=3 and abs(c-col)<=5}
			if len(cols)>=4 and col-1 in cols and col+1 in cols:
				matches.append((col,y))
		if not matches or max(y for c,y in matches)-min(y for c,y in matches)>9:return None
		col,y=min(matches,key=lambda p:abs(p[0]-x))
		return ox+col,oy+y

	def _melSearchStep(self,token,retried,frame=None):
		# Follow the last recent bar jump, then cross the origin to
		# search the other side. Backtrack on a miss, never click a note blindly.
		now=time.monotonic()
		if not retried:
			hint,stamp=getattr(self,'_melSearchHint',(0,0))
			d=hint if hint in (-1,1) and 0<=now-stamp<=8 else 1
			self._melSearch=dict(token=token,plan=[d,d,-d,-d,-d,-d,d,d],start=now)
			if frame and frame[2]<800:
				self._melSearch.update(plan=[d,d] if hint and 0<=now-stamp<=8 else [d,-d],
					shape=frame[:4],loc=(self.windowHandle,self.location),steps=0)
		state=self._melSearch
		if "shape" in state and (not frame or frame[:4]!=state["shape"]
			or state["loc"]!=(self.windowHandle,self.location) or now-state["start"]>.55):return False
		if token is not state['token'] or now-state['start']>2.1:return False
		plan=state['plan']
		while plan:
			d=plan.pop(0)
			state['edge']=False
			if self._melReveal(d,state):
				if "shape" in state:state["steps"]+=1
				log.info("Melodyne search step direction=%d center=%d remaining=%d",d,state['last'],len(plan))
				return True
			if not state['edge']:return False
			# At a physical edge skip unreachable pages and their return legs.
			while plan and plan[0]==d:plan.pop(0)
			if not plan:return False
			offset=state['current']-state['origin']
			if abs(offset)<16:
				if len(plan)<=2:return False
				plan[:]=[-d,-d,d,d]
			elif offset*d>0:
				if len(plan)>2:plan.pop(0)
				else:plan[:]=[-d]
			else:return False
			# A second edge in the same read cannot be a normal overview.
			return self._melReveal(plan.pop(0),state)
		return False

	def _melPauseCheck(self,token,first,retried=False):
		if token is not self._melToken or not self._melEditor():return
		second=self._melPauseSample()
		pt=None
		try:
			x=second[0]
			# Never scroll on a moving, ambiguous or unstable sample.
			if (first[2]==second[2]=="absent"
				and first[1]==second[1] and self._melSearchStep(token,retried,second[1])):
				core.callLater(70 if second[1][2]<800 else 115,self._melPauseRead,token,True)
				return
			pending=getattr(self,"_melPendingPage",None)
			origin=pending[2] if pending else None
			if first[0] is None:reason="first-"+first[2]
			elif x is None:reason="second-"+second[2]
			elif first[1][:4]!=second[1][:4] or x!=first[0]:reason="moving"
			elif origin and abs(x-origin[0])<4 and hash(second[1][4])==origin[2]:reason="unchanged-page"
			else:
				here=_melSelectedHere(second[1],x)
				if here and here==_melSelectedHere(first[1],x):
					self._melEvidence("success",x,here)
					self._melPendingPage=None
					return self._melPauseDispatch(token)
				pt=self._melStopTarget(second[1],x)
				if not pt:reason="no-unique-note"
				elif abs(pt[0]-(x+second[1][0]))>96:reason="too-far"
				elif first[1][4]!=second[1][4] and self._melStopTarget(first[1],x)!=pt:reason="note-changed"
				elif (getattr(self,"_melArrowLayout",None)!=self._melFollowLayout() or not self._melReady(follow=True,expected=second[1])):reason="editor-guard"
				elif WindowFromPoint(self.windowHandle,*pt)!=self.windowHandle or not self._cutAt(*pt):reason="covered"
				else:
					MXY(self.windowHandle,*pt).leftClick()
					self._melLastClick=time.monotonic()
					self._melPendingPage=None
					log.info("Melodyne pause: anchor request x=%d y=%d cursor=%d",pt[0],pt[1],x+second[1][0])
					core.callLater(85,self._melCheckAnchorEvidence,token,second[1][:4],x,pt)
					core.callLater(100,self._melPauseDispatch,token)
					return
		except Exception:
			reason="exception"
			log.exception("Melodyne pause: anchor skipped")
		self._melEvidence(reason,second[0],pt)
		self._melPauseEvidence(reason,first,second,pt)
		frame=second[1]
		if (frame and frame[2]<800 and first[1] and first[1][:4]==frame[:4]
			and token is self._melToken and self._melEditor()):
			self._melPendingPage=None
			self._melRetryView=None
			if first[2]==second[2]=="absent" and first[1]==frame:
				hint,stamp=getattr(self,"_melSearchHint",(0,0))
				now=time.monotonic()
				d=hint if hint in (-1,1) and 0<=now-stamp<=8 else -1
				self._melRetryView=((self.windowHandle,self.location),frame[:4],now,d)
			recovery=self._melRetryView
			self._melPauseDispatch(token,unresolved=True)
			self._melRetryView=recovery
			return
		self._melPauseDispatch(token)

	def _melCheckAnchorEvidence(self,token,shape,x,pt):
		if token is not self._melToken or not getattr(self,"_followBefore",None):return
		try:
			if not self._melEditor():return
			frame=self._melFollowGrid()
			if frame and frame[:4]==shape:
				self._melEvidence("success" if self._cutBody(frame,*pt) else "anchor-unconfirmed",x,pt)
		except Exception:log.exception("Melodyne anchor evidence")

	def _melPauseDispatch(self,token,unresolved=False):
		if token is not self._melToken or not self._melEditor():return
		queue=self._melPauseQueue
		self._melSource("note")
		for gesture in queue:
			if not self._melEditor():break
			self._trackBlobSelection(gesture)
		# A failed automatic anchor must not redirect Space to the old note.
		# A subsequent independent arrow is an explicit selection again.
		if unresolved:
			self._melPlaySelection=False
			log.info("Melodyne narrow anchor unresolved; preserve host transport")

	def script_editorSpace(self,gesture):
		"""Use the selected range once after note navigation, keeping the host stop action."""
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			log.info("Melodyne F8 blocked script_editorSpace")
			return True
		if getattr(self,"isVST3",False) and self._melEditor():
			self._releaseBlobAudition()
			if (getattr(self,'_melPlaySelection',False) and self._melMode=='note'
				and self._melReady()):
				token=self._melToken
				self._melPlaySelection=False
				if not self.script_createSelectedNoteRange(gesture,announce=False):
					return self.script_melPause(gesture)
				core.callLater(35,self._melPlayFromNote,token,gesture)
				return True
			return self.script_melPause(gesture)
		return self.script_selectedRangeTransport(gesture)

	def _melPlayFromNote(self,token,gesture):
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			log.info("Melodyne F8 blocked _melPlayFromNote")
			return True
		if token is self._melToken and self._melEditor() and not getattr(self,'_blobAuditionActive',False):
			log.info('Melodyne playback: selected Blob range then REAPER 40328')
			self.script_melPause(gesture)

	def script_returnRemovedKey(self, gesture):
		# Only explicit NVDA removals of our defaults reach this handler.
		# Target the host message queue, never synthesize global keyboard input.
		if not self._melEditor() or not self.isVST3:return
		try:
			u=ctypes.WinDLL('user32',use_last_error=True)
			ptr=ctypes.c_void_p
			u.GetAncestor.argtypes=(ptr,ctypes.c_uint)
			u.GetAncestor.restype=ptr
			u.GetForegroundWindow.restype=ptr
			u.PostMessageW.argtypes=(ptr,ctypes.c_uint,ctypes.c_size_t,ctypes.c_ssize_t)
			u.PostMessageW.restype=ctypes.c_int
			hwnd=self.windowHandle
			owner=u.GetAncestor(hwnd,3)
			if (not owner or winUser.getClassName(owner)!='REAPERwnd'
				or winUser.getWindowThreadProcessID(owner)[0]!=winUser.getWindowThreadProcessID(hwnd)[0]):
				gesture.send()
				return
			vk=gesture.vkCode
			scan=getattr(gesture,'scanCode',0) or u.MapVirtualKeyW(vk,0)
			mods=set(gesture.modifierNames)
			held={name for name,key in (('control',17),('shift',16),('alt',18),('windows',91),('windows',92)) if u.GetAsyncKeyState(key)&0x8000}
			if held!=mods:
				log.info('Melodyne removed key skipped: modifiers changed')
				return
			alt='alt' in mods and 'control' not in mods
			flags=1|((scan&255)<<16)|(int(bool(getattr(gesture,'isExtended',False)))<<24)|(int(alt)<<29)
			msg=0x104 if alt else 0x100
			if not self._melEditor() or u.GetForegroundWindow()!=u.GetAncestor(hwnd,2):return
			self._releaseBlobAudition()
			self._timeLock=None
			if not self._melEditor() or u.GetForegroundWindow()!=u.GetAncestor(hwnd,2):return
			if not u.PostMessageW(owner,msg,vk,flags):raise RuntimeError('keydown')
			if not u.PostMessageW(owner,msg+1,vk,flags|0xc0000000):raise RuntimeError('keyup')
			log.info('Melodyne removed key queued for REAPER vk=%d',vk)
		except Exception:
			log.exception('Melodyne removed key forwarding failed')

	def script_reaperNavigation(self, gesture):
		"""Dispatch only three navigation actions to this editor's REAPER owner.

		Do not change focus, inject keys into text fields, or move/select blobs.
		The command IDs mirror the user's current REAPER Main bindings.
		"""
		if (not getattr(self, "isVST3", False)
			or not isinstance(self.sibi.getFocused(), MelodyneMain)
			or api.getFocusObject().windowHandle != self.windowHandle):
			gesture.send()
			return
		key = getattr(gesture, "mainKeyName", "").lower()
		command = {"w": 40042, "pageup": 41043, "pagedown": 41042}.get(key)
		if command is None:
			gesture.send()
			return
		self._releaseBlobAudition()
		self._trackedSelectedBlob = None
		self._diagnosticBlobFrame = None
		self._blobSelectionGeneration = getattr(self, "_blobSelectionGeneration", 0) + 1
		try:
			# Explicit pointer-sized signatures also work with 64-bit NVDA.
			u32 = ctypes.WinDLL("user32", use_last_error=True)
			u32.GetAncestor.argtypes = (ctypes.c_void_p, ctypes.c_uint)
			u32.GetAncestor.restype = ctypes.c_void_p
			u32.PostMessageW.argtypes = (ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t)
			u32.PostMessageW.restype = ctypes.c_int
			owner = u32.GetAncestor(self.windowHandle, 3)  # GA_ROOTOWNER
			if (not owner or winUser.getClassName(owner) != "REAPERwnd"
				or winUser.getWindowThreadProcessID(owner)[0] != winUser.getWindowThreadProcessID(self.windowHandle)[0]):
				raise RuntimeError("Matching REAPER main window not found")
			beforeJump=self._melRead() if key!="w" else None
			if not u32.PostMessageW(owner, 0x111, command, 0):  # WM_COMMAND
				raise RuntimeError("REAPER navigation dispatch failed")
			self._melSource("host")
			self._melPage={"pagedown":1,"pageup":-1}.get(key,0)
			self._melSearchHint=(self._melPage,time.monotonic())
			origin=(beforeJump[1],beforeJump[2][:4],hash(beforeJump[2][4])) if beforeJump else None
			self._melPendingPage=(self._melPage,time.monotonic(),origin) if self._melPage else None
			self._melPausedNav=True
			self._melPauseTime=time.monotonic()
			self._melWatch("page",self._melPage,origin)
			if key=="w":self._melHomeView()
			log.info("Melodyne VST3 REAPER navigation queued: key=%s command=%d owner=%s" % (key, command, owner))
		except Exception:
			log.exception("Melodyne VST3 REAPER navigation failed")
			speech.speakMessage("REAPER navigation unavailable. No key forwarded")

	def script_pageUp(self, gesture):
		if getattr(self, "isVST3", False) and isinstance(self.sibi.getFocused(), MelodyneMain):
			return self.script_reaperNavigation(gesture)
		return super(Melodyne, self).script_pageUp(gesture)

	def script_pageDown(self, gesture):
		if getattr(self, "isVST3", False) and isinstance(self.sibi.getFocused(), MelodyneMain):
			return self.script_reaperNavigation(gesture)
		return super(Melodyne, self).script_pageDown(gesture)
	
	def isEssencial(self):
		pt = Pt(153, 58)
		x = self.sibi.xScale(pt)
		y = self.sibi.yScale(pt)
		i = FindNearestColor(self.sibi.hwnd, x, y, ( 0xbfbfbf, 0xdcdcdc, 0xfdfdfd))
		# log.error("Detected Melodyne type: '%d'" %(i))		
		return i == 0
		
	def hasSibilantBalance(self):
		pt = Pt(161, 76)
		x = self.sibi.xScale(pt)
		y = self.sibi.yScale(pt)
		i = FindNearestColor(self.sibi.hwnd, x, y, ( 0x000000, 0xbcbcbc, 0xf3f3f3))
		return i == 0
		
	def defineSIBI(self):
		sibiClass = getattr(self, "sibiClass", SIBI)
		self.sibi = sibiClass(self.windowHandle, self.location.width, self.location.height, None)
		if getattr(self, "isVST3", False):
			self.sibi.add(MelodyneVST3MenuBar(self.sibi))
		else:
			self.sibi.add( Clickable("Top menu", self.sibi, Pt(4,-10), Pt(4,-10), None) )
		tools = MelodyneToolTabControl("Editing tools", self.sibi, None)
		tools.type = ""
		# REAPER hosts Melodyne in a shorter GNWindowDoc child whose toolbar no
		# longer matches the legacy standalone pixel probes below.  For the VST3
		# overlay, start from Melodyne's documented default/native Main Tool state.
		# Native tool scripts update command_active when a tool shortcut is used,
		# so keyboard state remains authoritative without probing the wrong pixels.
		if getattr(self, "isVST3", False):
			# ctrl[0] is FixedTabControl's synthetic selector; Main is ctrl[1].
			tools.command_active = 1
		self.sibi.tools = tools
		# The legacy edition probe uses standalone pixels and misidentifies the
		# REAPER-hosted Melodyne editor as Essential, leaving only Main in the
		# virtual tool list.  This VST3 bridge targets the visible Editor edition.
		essential = False if getattr(self, "isVST3", False) else self.isEssencial()

		tools.add( MelodyneSimpleTab("Main", self.sibi, Pt(84, 59)) )
		if not essential :
			sibilant = self.hasSibilantBalance()
			tools.add( MelodynePitchTimeTab("Pitch", self.sibi, Pt(100, 60), Pt(105, 66), Pt(107, 62)) )
			tools.add( MelodynePitchModulationTab("Pitch modulation", self.sibi, Pt(100, 60), Pt(107, 68), Pt(107, 62)) )
			tools.add( MelodynePitchDriftAttackTab("Pitch drift", self.sibi, Pt(100, 60), Pt(111, 62), Pt(112, 69)) )
			tools.add( MelodyneSimpleTab("Formant", self.sibi, Pt(129, 59)) )
			if sibilant:
				tools.add( MelodyneAmplitudeTab("Amplitude", self.sibi, Pt(153, 60), Pt(153, 67)) )
			else:
				tools.add( MelodyneSimpleTab("Amplitude", self.sibi, Pt(153, 60)) )
			tools.add( MelodynePitchTimeTab("Time", self.sibi, Pt(175, 60), Pt(171, 67), Pt(182, 67)) )
			tools.add( MelodynePitchDriftAttackTab("Attack speed", self.sibi, Pt(175, 60), Pt(177, 62), Pt(177, 72)) )		
			if sibilant:
				tools.add( MelodyneSibilantBalanceTab("Sibilant balance", self.sibi, Pt(153, 60), Pt(151, 67)) )
		if getattr(self, "isVST3", False):
			tools.add(MelodyneVST3SeparationTab("Note separation", self.sibi, 1))
			tools.add(MelodyneVST3SeparationTab("Separation type", self.sibi, 2))
			tools.add(MelodyneVST3SeparationTab("Time handle", self.sibi, 2, "f5"))
		self.sibi.add( tools )
		
		self.sibi.add( MelodyneMain("Editor", self.sibi, None) )
		if getattr(self, "isVST3", False):
			self.sibi.add(MelodyneVST3KeyInfo(self.sibi))

		if getattr(self, "isVST3", False):
			# Current REAPER GNWindowDoc: note name and cent offset inspector.
			# Coordinates measured in the hosted client. MelodyneVST3SIBI applies
			# the REAPER chrome correction of -16 to the design Y values.
			# Keep OCR inside the recessed fields; including their bevel makes OCR
			# return border glyphs such as "|_ _|'" instead of the value.
			edit1_lt, edit1_rb = Pt(462, 53), Pt(518, 66)
			edit2_lt, edit2_rb = Pt(542, 53), Pt(598, 66)
		else:
			edit1_lt, edit1_rb = Pt(220, 61), Pt(287, 74)
			edit2_lt, edit2_rb = Pt(300, 61), Pt(367, 74)
		edit1Class = MelodyneVST3ToolEdit if getattr(self, "isVST3", False) else MelodyneToolEdit
		edit2Class = MelodyneVST3ToolEdit2 if getattr(self, "isVST3", False) else MelodyneToolEdit2
		self.sibi.tool_edit = edit1Class("Edit1", self.sibi, edit1_lt, edit1_rb)
		if getattr(self, "isVST3", False):
			self.sibi.tool_edit.box = MelodyneVST3ResponsivePitchBox(self.sibi.hwnd,
				self.sibi.xScale(edit1_lt), self.sibi.yScale(edit1_lt),
				self.sibi.xScale(edit1_rb), self.sibi.yScale(edit1_rb), "note")
		self.sibi.add( self.sibi.tool_edit )
		self.sibi.tool_edit2 = edit2Class("Edit2", self.sibi, edit2_lt, edit2_rb)
		if getattr(self, "isVST3", False):
			self.sibi.tool_edit2.box = MelodyneVST3ResponsivePitchBox(self.sibi.hwnd,
				self.sibi.xScale(edit2_lt), self.sibi.yScale(edit2_lt),
				self.sibi.xScale(edit2_rb), self.sibi.yScale(edit2_rb), "deviation")
		self.sibi.add( self.sibi.tool_edit2 )
		
		# Standalone-only dialogs can false-positive on the embedded VST3 editor.
		if getattr(self, "isVST3", False):
			# Observed 422-pixel panel centered in the plugin client. Design Y
			# includes the hosted adapter correction; do not use desktop coordinates.
			sx = (self.location.width - 422) // 2
			scaleDialog = MelodyneVST3ScaleDialog(self.sibi, sx)
			scaleDialog.editorOwner=self
			self.sibi.addDialog(scaleDialog)
			scaleDialog.add(MelodyneVST3ScaleCategories(self.sibi, sx))
			scaleDialog.add(Clickable("Cancel", self.sibi, Pt(sx+280, 426),
				Pt(sx+280, 426), ("silent_action", "CANCEL")))
			# 502-pixel embedded panel centered in the hosted client. All design
			# Y values include the VST3 adapter's 16-pixel correction.
			qx = (self.location.width - 502) // 2
			quantize = MelodyneVST3QuantizeDialog(self.sibi, qx)
			self.sibi.addDialog(quantize)
			quantize.add(MelodyneRadioBtns("Groove reference", self.sibi,
				tuple(Pt(qx + x, 50) for x in (38, 92, 146, 200, 254, 308, 362, 416, 470)),
				("1/4", "1/4 T", "1/8", "1/8 T", "1/16", "1/16 T", "1/32", "1/32 T", "Auto"),
				(0xcecece, 0xf9f9f9)))
			quantize.add(Fader("Intensity", self.sibi,
				Pt(qx + 432, 93), Pt(qx + 465, 109), Pt(qx + 255, 101), ("dynamic_text",)))
			quantize.add(CheckBtn("Include notes edited manually", self.sibi,
				Pt(qx + 17, 132), Pt(qx + 17, 132), Pt(qx + 17, 132),
				0xbdbdbd, 0xcacaca, 0x0e0e0e, None))
			quantize.add(Clickable("Cancel", self.sibi,
				Pt(qx + 363, 132), Pt(qx + 363, 132), ("silent_action", "CANCEL")))
			quantize.add(Clickable("OK", self.sibi,
				Pt(qx + 454, 132), Pt(qx + 454, 132), ("silent_action", "OK")))
			# In REAPER the Correct Pitch macro is not a separate GNWindow. It is a
			# 433x110 panel painted directly over the top of Melodyne's editor.
			# Melodyne centers this panel in the hosted client.  The old overlay used
			# xoff=189, which happened to be correct for an ~812-pixel client, but
			# becomes wrong when Show Keys (or another layout change) makes the host
			# wider.  Derive the origin from the current client width so both layouts
			# remain compatible. MelodyneVST3SIBI subtracts 16 from non-negative
			# design Y coordinates, hence the +16 below.
			xoff, yoff = max(0, (self.location.width - 433) // 2), 16
			# Keep the original proven detector point, but express it relative to the
			# moving panel origin.  In the old 812-pixel layout this resolves to X=620.
			# There the normal editor is dark gray (0x5c5c5c), while the open macro
			# panel is exactly 0xbfbfbf.
			owner=self
			class PitchDialog(Dialog):
				def isFocusable(panel):
					if not super().isFocusable():return False
					layout=owner._melFollowLayout()
					return not layout or len(layout)!=4
			dlg = PitchDialog("Correct Pitch", self.sibi,
				Pt(xoff + 431, 61 + yoff), 0x5c5c5c, 0xbfbfbf, set())
			self.sibi.addDialog(dlg)
			dlg.add(Fader("Pitch center", self.sibi,
				Pt(xoff + 380, yoff + 11), Pt(xoff + 420, yoff + 28),
				Pt(xoff + 249, yoff + 18), ("dynamic_text",)))
			dlg.add(Fader("Pitch drift", self.sibi,
				Pt(xoff + 377, yoff + 36), Pt(xoff + 423, yoff + 51),
				Pt(xoff + 254, yoff + 45), ("dynamic_text",)))
			dlg.add(CheckBtn("", self.sibi,
				Pt(xoff + 21, yoff + 69), Pt(xoff + 173, yoff + 82),
				Pt(xoff + 15, yoff + 77), None,
				0xcacaca, 0x0e0e0e, ("dynamic_text",)))
			dlg.add(CheckBtn("Include notes fine-tuned manually", self.sibi,
				Pt(xoff + 15, yoff + 95), Pt(xoff + 15, yoff + 95),
				Pt(xoff + 15, yoff + 95), 0xbdbdbd,
				0xcacaca, 0x0e0e0e, None))
			dlg.add(Clickable("Ok", self.sibi,
				Pt(xoff + 360, yoff + 89), Pt(xoff + 360, yoff + 89),
				("silent_action", "OK")))
			dlg.add(Clickable("Cancel", self.sibi,
				Pt(xoff + 268, yoff + 93), Pt(xoff + 268, yoff + 93),
				("silent_action", "CANCEL")))
			return

		xcenter = self.location.width//2
		dlg = Dialog("Information dialog", self.sibi, Pt(xcenter + 74, 44), 0x5c5c5c, 0x000000, set())
		dlg.ctrl[0].type = ""
		self.sibi.addDialog(dlg)
		dlg.add( Label("", self.sibi, Pt(xcenter - 536 + 274, 128), Pt(xcenter - 536 + 716, 142), ("dynamic_text",)) )
		dlg.add( MelodyneOpenBtn("", self.sibi, Pt(xcenter - 536 + 529, 219), Pt(xcenter - 536 + 616, 233), None, None, ("dynamic_text",)) )
		dlg.add( MelodyneOpenBtn("", self.sibi, Pt(xcenter - 536 + 701, 219), Pt(xcenter - 536 + 746, 233), None, None, ("dynamic_text",)) )

		dlg = Dialog("Startup dialog", self.sibi, Pt(xcenter, 3), 0x5c5c5c, 0xedecec, set())
		dlg.ctrl[0].type = ""
		self.sibi.addDialog(dlg)
		dlg.add( MelodyneOpenBtn("First step videos link", self.sibi, Pt(xcenter, 236), None, None, None, None) )
		dlg.add( CheckBtn("Show this window when Melodyne opens", self.sibi, Pt(0, 0), None, Pt(xcenter - 325, 538), None, 0xcdcdcd, 0x181818, None) )
		dlg.add( MelodyneOpenBtn("Close", self.sibi, Pt(xcenter + 291, 536), None, None, None, None) )

	def _speakTool(self):
		if self.sibi.info_queued > 1:
			self.sibi.info_queued -= 1
			return
		self.sibi.info_queued = 0
		i = self.sibi.tools._getCurrentTab()
		if i:
			tool = self.sibi.tools.ctrl[i]
			speech.cancelSpeech()
			speech.speakMessage(tool.name)

	def script_speakTool(self, gesture):
		if getattr(self, "isVST3", False):
			prior=getattr(self,"_toolReturn",None)
			self._toolReturn=None
			target={"f2":1,"f3":2,"f4":3,"f5":4}.get(getattr(gesture,"mainKeyName","").lower())
			if (target and getattr(self,"_blobAuditionActive",False)
				and getattr(self,"_vst3HoldTool",0) in (2,5,6)
				and not getattr(self,"_scrubToken",None)
				and (not getattr(self,"_scrubFree",False) or getattr(self,"_precision",False))):
				self._toolReturn=(target,self._vst3HoldLocation,self._melHeldLayout,
					self._blobAuditionOrigin[0] if getattr(self,"_precision",False) else self._vst3HeldX,self._vst3HeldY if self._vst3HoldTool==2 else self._blobAuditionOrigin[1],
					self._rulerBounds,self._resumeFrame,self._blobAuditionOrigin[1],self._vst3HoldTool)
			elif target and not getattr(self,"_blobAuditionActive",False):
				point=getattr(self,"_trackedSelectedBlob",None)
				frame=getattr(self,"_diagnosticBlobFrame",None)
				if point and frame:
					layout=self._cutLayout()
					if layout and layout[2] in (0,1,2,3,4) and self._captureBlobGrid()==frame:
						x,y=point[:2]
						loc=self.location
						self._toolReturn=(target,(loc.left,loc.top,loc.width,loc.height),layout[:2],
							x,y,self._cutLimits(frame,x,y),frame,y,(1,2,5,6,7)[layout[2]])
				elif prior:
					self._toolReturn=(target,)+prior[1:]
			self._releaseBlobAudition()
			self._separationToolGeneration = getattr(self, "_separationToolGeneration", 0) + 1
			nameByKey = {"f2": "Pitch", "f3": "Formant", "f4": "Amplitude", "f5": "Time"}
			self._timeToolGeneration = getattr(self, "_timeToolGeneration", 0) + 1
			if getattr(gesture,"mainKeyName","").lower()!="f5":self._timeToolPressCount=0
			self._pitchToolPressGeneration = getattr(self, "_pitchToolPressGeneration", 0) + 1
			key = getattr(gesture, "mainKeyName", "").lower()
			name = nameByKey.get(key)
			if name:
				gesture.send()
				if key == "f5":
					now = time.monotonic()
					count = min(3, getattr(self, "_timeToolPressCount", 1) + 1) if now - getattr(self, "_timeToolPressAt", 0) <= 0.45 else 1
					self._timeToolPressCount = count
					self._timeToolPressAt = now
					self._timeToolGeneration = getattr(self, "_timeToolGeneration", 0) + 1
					core.callLater(480, self._finishVST3TimeTool, self._timeToolGeneration, count)
					return True
				if key == "f2":
					now = time.time()
					if now - getattr(self, "_pitchToolPressAt", 0) <= 0.45:
						self._pitchToolPressCount = min(3, getattr(self, "_pitchToolPressCount", 1) + 1)
					else:
						self._pitchToolPressCount = 1
					self._pitchToolPressAt = now
					self._pitchToolPressGeneration = getattr(self, "_pitchToolPressGeneration", 0) + 1
					core.callLater(480, self._finishVST3PitchToolCycle,
						self._pitchToolPressGeneration, self._pitchToolPressCount)
					return True
				index = next((i for i, ctrl in enumerate(self.sibi.tools.ctrl)
					if getattr(ctrl, "name", None) == name), None)
				if index is not None:
					self.sibi.tools.command_active = index
					self.sibi.tools.last_active = index
				speech.cancelSpeech()
				speech.speakMessage(name)
				log.info("Melodyne VST3 overlay: direct native tool %s via %s index=%s" %
					(name, key, str(index)))
				return True
		self.sibi.info_queued += 1
		core.callLater(600, self._speakTool)
		gesture.send()

	def _finishVST3PitchToolCycle(self, generation, count):
		if generation != getattr(self, "_pitchToolPressGeneration", 0):
			return
		name = {1: "Pitch", 2: "Pitch modulation", 3: "Pitch drift"}.get(count, "Pitch")
		index = next((i for i, ctrl in enumerate(self.sibi.tools.ctrl)
			if getattr(ctrl, "name", None) == name), None)
		if index is not None:
			self.sibi.tools.command_active = index
			self.sibi.tools.last_active = index
		speech.cancelSpeech()
		# Announce the subtool's value after the native tool has settled. The
		# same read-only field remains available through Tab or Editor Enter.
		if count in (2, 3) and index is not None:
			value = self.sibi.tool_edit.getTextInfo()[2]
			speech.speakMessage(name + " " + value)
		else:
			speech.speakMessage(name)
		log.info("Melodyne VST3 overlay: F2 cycle count=%d tool=%s index=%s" %
			(count, name, str(index)))

	def script_separationTool(self, gesture):
		"""F6 selects a tool; it never clicks a blob or inserts a separation."""
		self._timeToolGeneration = getattr(self, "_timeToolGeneration", 0) + 1
		self._releaseBlobAudition()
		self._trackedSelectedBlob = None
		self._diagnosticBlobFrame = None
		self._pitchToolPressGeneration = getattr(self, "_pitchToolPressGeneration", 0) + 1
		now = time.monotonic()
		count = 2 if now - getattr(self, "_separationToolPressAt", 0) <= 0.45 else 1
		self._separationToolPressAt = now
		self._separationToolGeneration = getattr(self, "_separationToolGeneration", 0) + 1
		gesture.send()
		core.callLater(480, self._finishVST3SeparationTool, self._separationToolGeneration, count)

	def _finishVST3SeparationTool(self, generation, count):
		if generation != getattr(self, "_separationToolGeneration", 0):
			return
		name = "Note separation" if count == 1 else "Separation type"
		index = next((i for i, ctrl in enumerate(self.sibi.tools.ctrl) if ctrl.name == name), None)
		if index is None:
			return
		self.sibi.tools.command_active = index
		self.sibi.tools.last_active = index
		speech.cancelSpeech()
		speech.speakMessage(name)
		log.info("Melodyne VST3 F6: tool=%s index=%d; no split performed" % (name, index))

	def _finishVST3TimeTool(self, generation, count):
		"""Mirror native F5 selection without clicking or editing a note."""
		if generation != getattr(self, "_timeToolGeneration", 0):
			return
		name = {1: "Time", 2: "Time handle", 3: "Attack speed"}[count]
		index = next((i for i, ctrl in enumerate(self.sibi.tools.ctrl) if ctrl.name == name), None)
		if index is None:
			return
		self.sibi.tools.command_active = index
		self.sibi.tools.last_active = index
		speech.cancelSpeech()
		if count==3:
			value=self._timeAttackValue(self._cutLayout())
			name+=" %g%%"%value if value is not None else " 數值未辨識"
		speech.speakMessage(name)

	def script_activateMainTool(self, gesture):
		if getattr(self, "isVST3", False):
			self._timeToolGeneration = getattr(self, "_timeToolGeneration", 0) + 1
			self._releaseBlobAudition()
			self._separationToolGeneration = getattr(self, "_separationToolGeneration", 0) + 1
		# Celemony's documented F1 command selects the Main Tool.  Forward the
		# real key first, then remember the resulting state as a fallback for the
		# legacy toolbar color detector.
		gesture.send()
		self.sibi.tools.command_active = 1
		self.sibi.tools.last_active = 1
		speech.cancelSpeech()
		speech.speakMessage("Main Tool active")
		return True

	def script_loopSelectedNotes(self, gesture):
		"""Toggle playback looping over the currently selected blobs."""
		# The left part of the editor is occupied by pitch/tuning panels, so use
		# a point well inside the time grid.  VST3 has a shorter top chrome.
		x = self.location.width * 7 // 10
		y = getattr(self, "cycleRulerY", 92)
		pt = self.sibi.MXY(Pt(x, y))
		log.info("Melodyne loop diagnostic: hwnd=%d location=(%d,%d,%d,%d) clientPoint=(%d,%d) vst3=%s" % (
			self.windowHandle, self.location.left, self.location.top,
			self.location.width, self.location.height, pt.x, pt.y,
			str(getattr(self, "isVST3", False))))
		def pressSpace():
			# Forward the original gesture through NVDA instead of injecting a new
			# Space key, which would re-enter this script recursively.
			gesture.send()

		def toggleCycle():
			pt.moveTo()
			MouseSlowLeftClick()
			time.sleep(0.05)
			MouseSlowLeftClick()

		if getattr(self, "_selectedLoopPlaying", False):
			pressSpace()
			time.sleep(0.1)
			toggleCycle()
			self._selectedLoopPlaying = False
			speech.cancelSpeech()
			speech.speakMessage("Selected note loop stopped")
			return True

		shift = winUser.VK_SHIFT
		alt = winUser.VK_MENU
		shiftScan = winUser.user32.MapVirtualKeyW(shift, 0)
		altScan = winUser.user32.MapVirtualKeyW(alt, 0)
		try:
			winUser.keybd_event(shift, shiftScan, 0, 0)
			winUser.keybd_event(alt, altScan, 0, 0)
			# libsibiac's direct window click does not carry modifier flags to
			# Melodyne. Move the real pointer and emit physical button events so
			# Shift+Alt is visible to the editor during the double-click.
			pt.moveTo()
			MouseSlowLeftClick()
			time.sleep(0.05)
			MouseSlowLeftClick()
		finally:
			winUser.keybd_event(alt, altScan, winUser.KEYEVENTF_KEYUP, 0)
			winUser.keybd_event(shift, shiftScan, winUser.KEYEVENTF_KEYUP, 0)
		# Activate cycle/repeat, then start the host or standalone transport.
		time.sleep(0.1)
		toggleCycle()
		time.sleep(0.1)
		pressSpace()
		self._selectedLoopPlaying = True
		speech.cancelSpeech()
		speech.speakMessage("Looping selected notes")
		return True

	def _dragControlDown(self):
		return bool(ctypes.windll.user32.GetAsyncKeyState(winUser.VK_CONTROL) & 0x8000)

	def _keyboardBlobDragTick(self, generation):
		if generation != getattr(self, "_blobDragGeneration", 0):
			return
		if not self._dragControlDown():
			if getattr(self, "_blobDragActive", False):
				winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
				self._blobDragActive = False
				log.info("Melodyne blob drag: mouse up x=%d y=%d steps=%d" % (
					getattr(self, "_blobDragX", -1), getattr(self, "_blobDragY", -1),
					getattr(self, "_blobDragSteps", 0)))
			return

		now = time.time()
		dx = getattr(self, "_blobDragDX", 0) if now - getattr(self, "_blobDragLastX", 0) < 0.25 else 0
		dy = getattr(self, "_blobDragDY", 0) if now - getattr(self, "_blobDragLastY", 0) < 0.25 else 0
		if dx or dy:
			self._blobDragX = max(self.location.width * 47 // 100,
				min(self.location.width - 24, self._blobDragX + dx))
			originY = getattr(self, "_blobDragOriginY", self._blobDragY)
			self._blobDragY = max(originY - 6,
				min(originY + 6, self._blobDragY + dy))
			self._blobDragSteps += 1
			MXY(self.windowHandle, self._blobDragX, self._blobDragY).moveTo()
			if self._blobDragSteps % 10 == 0:
				log.info("Melodyne blob drag: move step=%d x=%d y=%d dx=%d dy=%d" % (
					self._blobDragSteps, self._blobDragX, self._blobDragY, dx, dy))
		# Releasing a direction stops motion; Control alone keeps the blob held.
		interval = self._blobDragIntervals[getattr(self, "_blobDragSpeedIndex", 0)]
		core.callLater(interval, self._keyboardBlobDragTick, generation)

	def _keyboardBlobDrag(self, dx, dy):
		"""Hold the selected blob and drag it slowly until Control is released."""
		if not getattr(self, "_blobPrepared", False):
			speech.speakMessage("Press F8 to prepare the selected blob first")
			return True
		now = time.time()
		if dx:
			self._blobDragDX = dx
			self._blobDragLastX = now
		if dy:
			self._blobDragDY = dy
			self._blobDragLastY = now
		if getattr(self, "_blobDragActive", False):
			return True
		found = getattr(self, "_trackedSelectedBlob", None)
		if found is None:
			MXY(self.windowHandle, 20, 20).moveTo()
			time.sleep(0.1)
			found = self._findSelectedBlob()
			if found is not None:
				self._trackedSelectedBlob = found
				log.info("Melodyne blob tracking: static visual fallback x=%d y=%d score=%d" % found)
		if found is None:
			now = time.time()
			if now - getattr(self, "_blobMissingSpokenAt", 0) > 1.2:
				speech.speakMessage("Select a blob with left or right first")
				self._blobMissingSpokenAt = now
			return True
		x, y, score = found
		self._blobDragX = x
		self._blobDragY = y
		self._blobDragOriginY = y
		self._blobDragSteps = 0
		# _findSelectedBlob returns raw client pixels captured from this HWND;
		# do not apply the VST3 SIBI design-coordinate shift a second time.
		pt = MXY(self.windowHandle, x, y)
		pt.moveTo()
		# Control is our latch key, but Ctrl+click has selection semantics in
		# Melodyne and will not begin a normal Main Tool drag. Hide Ctrl only for
		# the initial mouse-down, then restore its logical down state; the user's
		# eventual physical Ctrl release still terminates the latch.
		control = winUser.VK_CONTROL
		controlScan = winUser.user32.MapVirtualKeyW(control, 0)
		winUser.keybd_event(control, controlScan, winUser.KEYEVENTF_KEYUP, 0)
		time.sleep(0.02)
		winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
		winUser.keybd_event(control, controlScan, 0, 0)
		self._blobDragActive = True
		# Melodyne decides whether this is a pitch or timing edit from the first
		# motion immediately after mouse-down.  Make that first vertical pixel now
		# instead of waiting for the deliberately slow repeat timer.
		if dy:
			time.sleep(0.04)
			self._blobDragY = max(self._blobDragOriginY - 6,
				min(self._blobDragOriginY + 6, self._blobDragY + dy))
			self._blobDragSteps = 1
			MXY(self.windowHandle, self._blobDragX, self._blobDragY).moveTo()
			log.info("Melodyne blob drag: immediate pitch move x=%d y=%d dy=%d" % (
				self._blobDragX, self._blobDragY, dy))
		speech.speakMessage("Blob held")
		self._blobDragGeneration = getattr(self, "_blobDragGeneration", 0) + 1
		log.info("Melodyne blob drag: mouse down x=%d y=%d score=%d vst3=%s" % (
			x, y, score, str(getattr(self, "isVST3", False))))
		interval = self._blobDragIntervals[getattr(self, "_blobDragSpeedIndex", 0)]
		core.callLater(interval, self._keyboardBlobDragTick, self._blobDragGeneration)
		return True

	_blobDragIntervals = (700, 500, 350, 240, 160, 120)

	def _cutRateChange(self,delta):
		index=max(0,min(5,getattr(self,'_rulerRate',3)+delta))
		self._rulerRate=index
		speech.speakMessage("Drag speed %d of 6"%(index+1))
		log.info("Melodyne ruler speed=%d intervalMs=%d",index+1,round(self._cutInterval()*1000))
		return True

	def _cutInterval(self):
		return (.140,.100,.075,.055,.040,.030)[getattr(self,'_rulerRate',3)]

	def _changeBlobDragSpeed(self, delta):
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			return self._cutRateChange(delta)
		index = getattr(self, "_blobDragSpeedIndex", 0)
		index = max(0, min(len(self._blobDragIntervals) - 1, index + delta))
		self._blobDragSpeedIndex = index
		speech.speakMessage("Drag speed %d of %d" % (index + 1, len(self._blobDragIntervals)))
		return True

	def script_blobDragFaster(self, gesture):
		return self._changeBlobDragSpeed(1)

	def script_blobDragSlower(self, gesture):
		return self._changeBlobDragSpeed(-1)

	def script_blobDragLeft(self, gesture):
		return self._keyboardBlobDrag(-1, 0)

	def script_blobDragRight(self, gesture):
		return self._keyboardBlobDrag(1, 0)

	def _oneShotPitchDrag(self, direction):
		"""Diagnostic: perform one ordinary mouse pitch drag with Ctrl hidden."""
		now = time.time()
		# A held arrow generates many NVDA gestures. Never turn one key press into
		# several pitch edits while this diagnostic is active.
		if now - getattr(self, "_oneShotPitchAt", 0) < 1.5:
			return True
		self._oneShotPitchAt = now
		if not getattr(self, "_blobPrepared", False):
			speech.speakMessage("Press F8 to prepare the selected blob first")
			return True
		found = getattr(self, "_trackedSelectedBlob", None)
		if found is None:
			speech.speakMessage("Select a blob with left or right first")
			return True
		x, y, score = found
		control = winUser.VK_CONTROL
		controlScan = winUser.user32.MapVirtualKeyW(control, 0)
		MXY(self.windowHandle, x, y).moveTo()
		winUser.keybd_event(control, controlScan, winUser.KEYEVENTF_KEYUP, 0)
		try:
			time.sleep(0.04)
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
			time.sleep(0.08)
			# The normal Main Tool obeys Pitch Grid.  Use a deliberately large
			# diagnostic move so the test cannot fail merely because 16 pixels did
			# not cross the next pitch lane at the current vertical zoom.
			MXY(self.windowHandle, x, y + direction * 60).moveTo()
			time.sleep(0.25)
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
		finally:
			# Restore the latch key state; the user's physical release supplies the
			# matching key-up event.
			winUser.keybd_event(control, controlScan, 0, 0)
		log.info("Melodyne one-shot pitch drag: x=%d y=%d targetY=%d score=%d" % (
			x, y, y + direction * 60, score))
		speech.speakMessage("Pitch drag test complete")
		return True

	def script_blobDragUp(self, gesture):
		return self._oneShotPitchDrag(-1)

	def script_blobDragDown(self, gesture):
		return self._oneShotPitchDrag(1)

	def script_blobDragDisabled(self, gesture):
		# Class-level gesture lookup may override instance bindings. Hosted
		# Ctrl+arrows must still reach Melodyne through this legacy entry point.
		if getattr(self, "isVST3", False):
			return self.script_nativeHorizontalGesture(gesture)
		now = time.time()
		if now - getattr(self, "_blobDragDisabledSpokenAt", 0) > 1.2:
			speech.speakMessage("Blob drag temporarily disabled")
			self._blobDragDisabledSpokenAt = now
		return True

	def script_nativePitchGesture(self, gesture):
		"""Return Melodyne pitch keyboard commands to the application unchanged."""
		if getattr(self, "isVST3", False):
			self._releaseBlobAudition()
		gesture.send()
		return True

	def script_nativeTransportGesture(self, gesture):
		"""Let ordinary Space control the REAPER transport without changing selection."""
		if getattr(self, "isVST3", False):
			self._releaseBlobAudition()
		gesture.send()
		return True

	def _sendPlainTransport(self, generationName, generation, attempt=0):
		"""Send plain Space only after all physical modifiers have been released."""
		if generation != getattr(self, generationName, 0):
			return
		held = any(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000
			for vk in (winUser.VK_SHIFT, winUser.VK_CONTROL, winUser.VK_MENU))
		if held:
			if attempt < 40:
				core.callLater(25, self._sendPlainTransport,
					generationName, generation, attempt + 1)
			else:
				speech.speakMessage("Release modifiers and press Space to play")
			return
		keyboardHandler.KeyboardInputGesture.fromName("space").send()
		log.info("Melodyne transport: plain Space sent for %s" % generationName)

	def script_selectedRangeTransport(self, gesture):
		"""Space: create the selected-note range, then start normal transport."""
		if getattr(self,"isVST3",False) and getattr(self,"_melMode",None) in ("host","plain","waiting"):
			return self._melSpace(gesture)
		self.script_createSelectedNoteRange(gesture)
		self._selectedRangeTransportGeneration = getattr(
			self, "_selectedRangeTransportGeneration", 0) + 1
		core.callLater(25, self._sendPlainTransport,
			"_selectedRangeTransportGeneration",
			self._selectedRangeTransportGeneration, 0)
		return True

	def _finishLocateTransport(self, generation, attempt=0):
		"""Forward native Shift+Space after the physical Alt key is released."""
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			log.info("Melodyne F8 blocked _finishLocateTransport")
			return True
		if generation != getattr(self, "_locateTransportGeneration", 0):
			return
		held = any(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000
			for vk in (winUser.VK_SHIFT, winUser.VK_CONTROL, winUser.VK_MENU))
		if held:
			if attempt < 40:
				core.callLater(25, self._finishLocateTransport, generation, attempt + 1)
			else:
				speech.speakMessage("Release Alt and try again")
			return
		keyboardHandler.KeyboardInputGesture.fromName("shift+space").send()
		# Auto Scroll moves the viewport but Melodyne keeps its old keyboard-note
		# selection anchor. The first later Left/Right press must re-anchor inside
		# the newly visible view or Melodyne jumps back to the old note.
		self._locateViewNeedsBlobAnchor = True
		log.info("Melodyne locate transport: native Shift+Space sent")

	def script_locateTransport(self, gesture):
		"""Alt+Space: invoke Melodyne's native Shift+Space transport behavior."""
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			log.info("Melodyne F8 blocked script_locateTransport")
			return True
		if getattr(self, "isVST3", False):
			self._releaseBlobAudition()
			self._melSource("note")
		self._locateTransportGeneration = getattr(self, "_locateTransportGeneration", 0) + 1
		core.callLater(25, self._finishLocateTransport,
			self._locateTransportGeneration, 0)
		return True

	def script_reportPitchInspectorGeometry(self, gesture):
		"""Read-only coordinate/OCR diagnostic for the hosted pitch inspector."""
		class ScreenPoint(ctypes.Structure):
			_fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
		parts = []
		for label, control in (("note", self.sibi.tool_edit), ("deviation", self.sibi.tool_edit2)):
			box = control.box.getBox()
			lt = ScreenPoint(box.left, box.top)
			rb = ScreenPoint(box.right, box.bottom)
			ctypes.windll.user32.ClientToScreen(self.windowHandle, ctypes.byref(lt))
			ctypes.windll.user32.ClientToScreen(self.windowHandle, ctypes.byref(rb))
			try:
				displayText = box.getTextOut()
			except Exception:
				displayText = ""
			try:
				readText = box.getText()
			except Exception:
				readText = ""
			parts.append("%s client=(%d,%d,%d,%d) screen=(%d,%d,%d,%d) display=%r read=%r" %
				(label, box.left, box.top, box.right, box.bottom,
				lt.x, lt.y, rb.x, rb.y, displayText, readText))
		log.info("Melodyne pitch geometry: hwnd=%d location=(%d,%d,%d,%d) tracked=%r %s" %
			(self.windowHandle, self.location.left, self.location.top,
			self.location.width, self.location.height,
			getattr(self, "_trackedSelectedBlob", None), " | ".join(parts)))
		speech.cancelSpeech()
		speech.speakMessage("Pitch geometry recorded")
		return True

	def getScript(self, gesture):
		# Only the VST3 virtual editor consumes the globally visible catalogue.
		# Keep the original dispatch path when the catalogue isn't installed.
		if getattr(self,"isVST3",False) and hasattr(gesture,"normalizedIdentifiers"):
			import sys
			keys=sys.modules.get("globalPlugins.sibiact_melodyne_keys")
			if keys and hasattr(keys,"resolve") and isinstance(self.sibi.getFocused(),MelodyneMain) and self._melEditor():
				self._melGestureToken=None
				name=keys.resolve(gesture)
				sep=name if name is not False else next((keys.defaults[k] for k in gesture.normalizedIdentifiers if k in keys.defaults),None)
				if sep in ("separatorLeft","separatorRight"):
					if not getattr(self,"_precision",False):return None
					name=sep
				if isinstance(getattr(self,"_cutJob",None),dict) and sep not in ("escapeBlobAudition","markFollowFailure"):
					if sep:return lambda g:None
				if name is None and any(k in keys.defaults for k in gesture.normalizedIdentifiers):
					return self.script_returnRemovedKey
				if name=="markFollowFailure":return self.script_markFollowFailure
				targets=("timeHead","timeTail","timeWhole")
				if getattr(self,"_timeLock",None):
					action=name
					if action is False:
						action=next((keys.defaults[k] for k in gesture.normalizedIdentifiers if k in keys.defaults),None)
					if self._timeLock.get("attack"):
						if action in ("heldPitchUp","heldFinePitchUp","heldAuditionRight"):
							return lambda g:self._timeAttackMove(-1)
						if action in ("heldPitchDown","heldFinePitchDown","heldAuditionLeft"):
							return lambda g:self._timeAttackMove(1)
						if action in targets:return lambda g:speech.speakMessage("Attack Speed，請用 Alt 加左右鍵")
					if action in targets:return getattr(self,"script_"+action)
					if action in ("heldAuditionLeft","heldAuditionRight"):
						return lambda g:self._timeMove(-1 if action=="heldAuditionLeft" else 1)
					if action in ("heldDragFaster","heldDragSlower","blobDragFaster","blobDragSlower"):
						def speed(g):
							if not self._timeLock.get("attack"):
								self._blobDragSpeedIndex=max(0,min(5,getattr(self,"_blobDragSpeedIndex",0)+(1 if action.endswith("Faster") else -1)))
								speech.speakMessage("時間步幅 %d 像素"%(1,2,4,5,6,8)[self._blobDragSpeedIndex])
								return
							self._timeSpeed=max(0,min(5,getattr(self,"_timeSpeed",2)+(1 if action.endswith("Faster") else -1)))
							speech.speakMessage("時間步幅 %d 像素"%(2,3,4,5,6,8)[self._timeSpeed])
						return speed
					if action=="escapeBlobAudition":
						return lambda g:self._timeUnlock("時間鎖定解除")
					# NVDA may probe the bare modifier before resolving the chord.
					# Unknown lookups are not a request to exit Time.
					if action and action!="toggleBlobAudition":
						self._timeLock=None
						log.info("Melodyne Time unlock on command=%s",action)
				elif name in targets:return None
				if name is None:return None
				if name:
					if name in keys.holdOnly and not (getattr(self,"_blobAuditionActive",False)
						or (name=="escapeBlobAudition" and getattr(self,"_cutJob",None))):
						return None
					def mapped(g):
						return keys.dispatch(self,name,g)
					mapped.__name__="script_"+name
					mapped.__doc__=keys.commands[name][1]
					mapped.category=keys.commands[name][0]
					return mapped
		if (getattr(self,'isVST3',False) and (getattr(gesture,'mainKeyName','') or '').lower()=='s'
			and not getattr(gesture,'modifierNames',())
			and (getattr(self,'_blobAuditionActive',False) or getattr(self,'_cutJob',None) or getattr(self,'_cutDown',False))):
			return self.script_cutHeld
		return super(Melodyne,self).getScript(gesture)

	def _cutKeyUp(self):
		if ctypes.windll.user32.GetAsyncKeyState(getattr(self,"_cutVk",83))&32768:
			core.callLater(40,self._cutKeyUp)
		else:
			self._cutDown=False

	def script_separatorLeft(self,gesture):
		self._sepStart(-1)

	def script_separatorRight(self,gesture):
		self._sepStart(1)

	def _sepValid(self,j):
		if (getattr(self,"_cutJob",None) is not j or self._cutCancel or not self._melEditor()
			or not getattr(self,"_precision",False) or not self._blobAuditionActive or not self._scrubFree
			or getattr(self,"_scrubToken",None) or not self._cutHasLayout()
			or self._vst3HoldGeneration!=j["gen"] or getattr(self,"_blobSelectionGeneration",0)!=j["sel"]):return False
		return not any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,18,91,92))

	def _sepMatch(self,j,a,b):
		x,y=j["origin"],j["y"]
		if not a or not b or a[:4]!=b[:4]:return "frame"
		if not self._cutBody(b,x,y):return "body"
		if self._sepSame(a,b):return None
		# Tool changes can repaint the grid. Require the selected core and both ends.
		if not self._cutBody(a,x,y) or not self._cutResumeAnchor(b,x,y,a):return "anchor"
		old=self._cutLimits(a,x,y)
		new=self._cutLimits(b,x,y)
		if old!=new or not old[0]<x<old[1] or any(abs(p-q)>4 for p,q in zip(new,j["bounds"])):return "edges"
		return None

	def _sepFailure(self,j,stage,a=None,b=None):
		try:
			if "_diagEnabled" in globals() and not _diagEnabled():return
			log.info("Melodyne separator failed stage=%s side=%s commit=%s",stage,j["side"],j["commit"])
			self._saveLocateFailure("separator_"+stage,a,b,side=j["side"],commit=j["commit"],
				origin=(j["origin"],j["y"]),bounds=j["bounds"],target=j["target"],line=j.get("line"))
		except Exception:log.exception("Melodyne separator diagnostic")

	def _sepStart(self,side,commit=False):
		if not getattr(self,"_precision",False) or getattr(self,"_cutJob",None):return
		if getattr(self,"_scrubToken",None):
			speech.speakMessage("請先放開 Alt")
			return
		x=self._vst3HeldX
		if commit and x==self._sepChoice["line"]:
			speech.speakMessage("分隔線未移動")
			return
		ox,y=self._blobAuditionOrigin
		j=dict(gen=self._vst3HoldGeneration,sel=getattr(self,"_blobSelectionGeneration",0),
			side=side,commit=commit,target=x,origin=ox,y=y,bounds=getattr(self,"_sepOriginal",None) or self._rulerBounds)
		self._cutJob=j
		self._cutCancel=False
		try:
			if not self._sepValid(j) or not self._cutTool(721):
				self._sepFailure(j,"start_state")
				return self._sepEnd(j,"已取消")
			if not self._cutScrubPoint(x,76):
				self._sepFailure(j,"start_pointer")
				return self._sepEnd(j,"位置改變，未移動")
			f=self._captureBlobGrid()
			ref=getattr(self,"_resumeFrame",None)
			reason=self._sepMatch(j,ref,f)
			if reason:
				self._sepFailure(j,"start_"+reason,ref,f)
				return self._sepEnd(j,"選音已變，未移動")
			j["before"]=f
			keyboardHandler.KeyboardInputGesture.fromName("f6").send()
			core.callLater(245,self._sepProbe,j)
		except Exception:
			log.exception("Melodyne separator start")
			self._sepEnd(j,"選音已變，未移動")

	@staticmethod
	def _sepLines(a,b,x,y):
		if not a or not b or a[:4]!=b[:4]:return {}
		l,t,w,h,p=a
		q=b[4]
		lines={}
		for col in range(max(l+1,x-45),min(l+w-1,x+46)):
			start=None
			runs=[]
			for row in range(max(t,y-32),min(t+h,y+33)):
				i=((row-t)*w+col-l)*4
				c=q[i:i+3]
				ok=40<=max(c)<=190 and max(c)-min(c)<=12 and sum(p[i:i+3])-sum(c)>=60
				if ok and start is None:start=row
				if start is not None and (not ok or row==min(t+h,y+33)-1):
					end=row if ok else row-1
					if end-start>=5:runs.append((start,end))
					start=None
			if runs:
				run=min(runs,key=lambda r:abs(sum(r)//2-y))
				if abs(sum(run)//2-y)<=24:lines[col]=sum(run)//2
		return lines

	def _sepProbe(self,j):
		if getattr(self,"_cutJob",None) is not j:return
		error="分隔線未確認，未移動"
		b=None
		stage="state"
		try:
			if not self._sepValid(j) or not self._cutTool(812) or not self._cutScrubPoint(j["target"],76):return
			a=j["before"]
			b=self._captureBlobGrid()
			y=j["y"]
			ox=j["origin"]
			side=j["side"]
			lo,hi=j["bounds"]
			edge=lo if side<0 else hi
			stage="line"
			lines=self._sepLines(a,b,edge,y)
			choices=[k for k in lines if abs(k-edge)<=6 and (k-ox)*side>0]
			if len(choices)!=1 or not self._cutBody(b,ox,y):return
			line=choices[0]
			stage="neighbor"
			if any(min(ox,line)<k<max(ox,line) for k in lines):return
			stage="edges"
			if any(abs(col-edge)>4 for col,edge in zip(self._cutLimits(b,ox,y),(lo,hi))):return
			left=max(a[0]+14,line-32,max((k+5 for k in lines if k<line),default=line-32))
			right=min(a[0]+a[2]-5,line+32,min((k-5 for k in lines if k>line),default=line+32))
			if side<0:right=min(right,hi-4)
			else:left=max(left,lo+4)
			stage="limits"
			if not left<=line<=right:return
			j.update(line=line,limits=(left,right),grab=lines[line],split=b)
			if not j["commit"]:
				error=None
				return
			dest=j["target"]
			stage="target"
			if line!=self._sepChoice["line"] or not left<=dest<=right or dest==line:return
			py=lines[line]
			stage="pointer"
			if not self._cutScrubPoint(line,py,True) or not self._cutAt(dest,py):return
			error="移動結果未確認，請檢查"
			j["started"]=True
			core.callLater(100,self._sepDrag,j)
		except Exception:log.exception("Melodyne separator probe")
		finally:
			if not j.get("started"):
				if error:self._sepFailure(j,"probe_"+stage,j.get("before"),b)
				self._sepReturn(j,error)

	def _sepDrag(self,j):
		if getattr(self,"_cutJob",None) is not j:return
		try:
			x,y,dest=j["line"],j["grab"],j["target"]
			if (not self._sepValid(j) or not self._cutTool(812) or not self._cutScrubPoint(x,y)
				or not self._cutHasLayout()):
				self._sepFailure(j,"drag_state")
				return self._sepReturn(j,"位置改變，未移動")
			current=self._captureBlobGrid()
			if current!=j["split"]:
				self._sepFailure(j,"drag_frame",j["split"],current)
				return self._sepReturn(j,"位置改變，未移動")
			step=1 if dest>x else -1
			u=ctypes.windll.user32
			j["sent"]=True
			try:
				u.mouse_event(2,0,0,0,0)
				time.sleep(.045)
				for k in range(x,dest,step):
					if (not self._melEditor() or not self._cutHasLayout() or not self._cutScrubPoint(k,y)
						or any(u.GetAsyncKeyState(v)&32768 for v in (2,4,16,17,18,27,91,92))
						or not self._cutScrubPoint(k+step,y,True)):break
					time.sleep(.007)
			finally:u.mouse_event(4,0,0,0,0)
			core.callLater(260,self._sepVerify,j)
		except Exception:
			log.exception("Melodyne separator drag")
			self._sepReturn(j,"移動結果未確認，請檢查")

	def _sepVerify(self,j):
		if getattr(self,"_cutJob",None) is not j:return
		msg="移動結果未確認，請檢查"
		try:
			if self._sepValid(j) and self._cutTool(812):
				f=self._captureBlobGrid()
				lines=self._sepLines(j["before"],f,j["line"],j["y"])
				old=self._sepLines(j["before"],j["split"],j["line"],j["y"])
				# A separator drawn over the scrub playhead is lighter, not darker.
				dest=j["target"]
				if dest not in lines and f and f[:4]==j["split"][:4]:
					prior=j["split"]
					l,t,w,h,data=prior
					outside=[r for r in range(0,h,10) if abs(t+r-j["y"])>56]
					if (_melCursor(prior)==dest-l and outside and
						sum(max(f[4][k:k+3])<=45 for row in outside for k in (4*(row*w+dest-l),))*4>=len(outside)*3):
						run=0
						for row in range(max(t,j["y"]-29),min(t+h,j["y"]+30)):
							k=((row-t)*w+dest-l)*4
							col=f[4][k:k+3]
							run=run+1 if max(data[k:k+3])<=45 and min(col)>=135 and max(col)<=170 and max(col)-min(col)<=8 else 0
							if run>=10:
								lines[dest]=row
								break
				gone=set(old)-set(lines)
				added=set(lines)-set(old)
				log.info("Melodyne separator source=%s target=%s removed=%s added=%s",j["line"],j["target"],gone,added)
				if gone=={j["line"]} and len(added)==1 and abs(next(iter(added))-j["target"])<=1:
					j["actual"]=next(iter(added))
					msg="分隔線已移動"
		except Exception:log.exception("Melodyne separator verify")
		self._sepReturn(j,msg)

	def _sepReturn(self,j,msg):
		if getattr(self,"_cutJob",None) is not j:return
		try:
			if self._melEditor() and self._cutTool(812) and not any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,18,91,92)):
				keyboardHandler.KeyboardInputGesture.fromName("f2").send()
				core.callLater(240,self._sepResume,j,msg)
				return
		except Exception:log.exception("Melodyne separator return")
		self._sepEnd(j,msg or "工具已變，未移動")

	def _sepResume(self,j,msg):
		if getattr(self,"_cutJob",None) is not j:return
		try:
			if not self._sepValid(j) or not self._cutTool(721):return self._sepEnd(j,msg or "已取消")
			f=self._captureBlobGrid()
			ox,y=j["origin"],j["y"]
			if not msg:
				reason=self._sepMatch(j,j["before"],f)
				if reason:
					self._sepFailure(j,"resume_"+reason,j["before"],f)
					return self._sepEnd(j,"選音已變，未移動")
				if not self._cutScrubPoint(j["line"],76,True):
					self._sepFailure(j,"resume_pointer",j["before"],f)
					return self._sepEnd(j,"位置改變，未移動")
				self._sepOriginal=j["bounds"]
				self._sepChoice=dict(line=j["line"],side=j["side"])
				self._vst3HeldX=j["line"]
				self._rulerBounds=j["limits"]
				self._cutJob=None
				speech.speakMessage("左分隔線" if j["side"]<0 else "右分隔線")
				return
			if j.get("actual") and f and f[:4]==j["before"][:4]:
				x=j["actual"]
				lo,hi=j["bounds"]
				lo,hi=(x,hi) if j["side"]<0 else (lo,x)
				px=ox if lo+3<=ox<=hi-3 else (lo+hi)//2
				if self._cutBody(f,px,y):
					self._sepAnchor(j,f,px,y)
				elif hi-lo>=8 and self._sepWarm(f,px,y) and self._sepWarm(j["before"],px,y) and self._cutAt(px,y):
					# A dragged separator can leave the opposite note selected.
					# Only reselect inside the overlap of the original and new note.
					if (j["bounds"][0]+2<=px<=j["bounds"][1]-2 and self._cutTool(721)
						and self._cutScrubPoint(x,j["grab"]) and self._captureBlobGrid()==f):
						MXY(self.windowHandle,px,y).leftClick()
						core.callLater(150,self._sepRecheck,j,px,y,msg)
						return
				if not j.get("anchor"):msg+="，請重新選音"
			self._sepEnd(j,msg or "選音已變，未移動")
		except Exception:
			log.exception("Melodyne separator resume")
			self._sepEnd(j,msg or "已取消")

	def _sepEnd(self,j,msg):
		self._cutJob=None
		self._releaseBlobAudition()
		if j.get("anchor") and not self._cutCancel:
			self._diagnosticBlobFrame,self._trackedSelectedBlob=j["anchor"]
		if not self._cutCancel:speech.speakMessage(msg)

	@staticmethod
	def _sepWarm(f,x,y):
		l,t,w,h,p=f
		if not l+3<=x<l+w-3 or not t+3<=y<t+h-3:return False
		return sum(p[i+2]>110 and p[i+2]-p[i]>40 for a in range(x-2,x+3) for b in range(y-2,y+3)
			for i in (4*((b-t)*w+a-l),))>=18

	def _sepAnchor(self,j,f,x,y):
		if not f or f[:4]!=j["before"][:4] or not self._cutBody(f,x,y):return
		lo,hi=self._cutLimits(f,x,y)
		if abs((lo if j["side"]<0 else hi)-j["actual"])<=6:
			j["anchor"]=(f,(x,y,0))

	def _sepRecheck(self,j,x,y,msg):
		if getattr(self,"_cutJob",None) is not j:return
		try:
			if self._sepValid(j) and self._cutTool(721):self._sepAnchor(j,self._captureBlobGrid(),x,y)
		finally:
			self._sepEnd(j,msg if j.get("anchor") else msg+"，請重新選音")

	@staticmethod
	def _sepSame(a,b):
		if not a or not b or a[:4]!=b[:4]:return False
		if a==b:return True
		xa,xb=_melCursor(a),_melCursor(b)
		if xa is None or xb is None or xa==xb:return False
		l,t,w,h,p=a
		q=b[4]
		cols=sorted({x+d for x in (xa,xb) for d in (-1,0,1) if 0<=x+d<w})
		spans=[]
		start=0
		for x in cols:
			if x>start:spans.append((4*start,4*x))
			start=x+1
		if start<w:spans.append((4*start,4*w))
		for row in range(0,len(p),4*w):
			for lo,hi in spans:
				if p[row+lo:row+hi]!=q[row+lo:row+hi]:return False
		return True

	def script_cutHeld(self,gesture):
		if getattr(self,"_blobAuditionActive",False) and getattr(self,"_vst3HoldTool",0) in (5,6):
			speech.speakMessage("切割請使用音高工具")
			return
		if getattr(self,'_cutDown',False) or getattr(self,'_cutJob',None):return
		if getattr(self,'_scrubFree',False) and not getattr(self,'_precision',False):
			speech.speakMessage("掃聽位置未確認，未切割")
			return
		if not getattr(self,'_blobAuditionActive',False):return
		self._cutCycleCancel()
		self._cutVk=getattr(gesture,"vkCode",None) or 83
		self._cutDown=True
		core.callLater(60,self._cutKeyUp)
		if getattr(self,'_scrubToken',None):
			speech.speakMessage("請先放開 Alt" if getattr(self,"_precision",False) else "請先放開方向鍵")
			return
		if getattr(self,"_sepChoice",None) and getattr(self,"_precision",False):
			return self._sepStart(self._sepChoice["side"],True)
		try:
			x,y=self._vst3HeldX,self._vst3HeldY
			ox,oy=self._blobAuditionOrigin
			valid=((not getattr(self,'_precision',False) or self._cutParkTarget())
				and self._vst3HoldContextValid() and self._vst3HoldTool==2 and y==oy
				and self._cutHasLayout())
			job=(x,y,ox,self._vst3HoldGeneration,getattr(self,'_blobSelectionGeneration',0),self._vst3HoldLocation,getattr(self,'_rulerBounds',None))
		finally:
			self._releaseBlobAudition()
		if not valid:
			speech.speakMessage("未切割，請用音高工具重新鎖定，僅水平試聽")
			return
		self._cutCancel=False
		self._cutJob=job
		core.callLater(130,self._cutStage,job,0,None)

	def _cutAt(self,x,y,requireCursor=False):
		from ctypes import wintypes
		u=ctypes.windll.user32
		pt=wintypes.POINT(x,y)
		if not u.ClientToScreen(self.windowHandle,ctypes.byref(pt)):
			return self._cutReject("client-origin")
		if u.GetAncestor(self.windowHandle,2)!=u.GetForegroundWindow():
			return self._cutReject("foreground")
		if u.WindowFromPoint(pt)!=self.windowHandle:
			return self._cutReject("obstructed",x,y)
		if requireCursor:
			cur=wintypes.POINT()
			if not u.GetCursorPos(ctypes.byref(cur)):
				return self._cutReject("read-pointer")
			delta=(cur.x-pt.x,cur.y-pt.y)
			if delta!=(0,0):
				# The SIBIAC move landed one pixel above and left in both live trials.
				# Correct only this rounding pattern, never redirect a physical drag.
				if (delta not in ((-1,-1),(-1,0),(0,-1)) or
					u.WindowFromPoint(cur)!=self.windowHandle or
					any(u.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,18,91,92))):
					return self._cutReject("pointer",*delta)
				if (not u.SetCursorPos(pt.x,pt.y) or not u.GetCursorPos(ctypes.byref(cur))
					or (cur.x,cur.y)!=(pt.x,pt.y) or u.WindowFromPoint(cur)!=self.windowHandle
					or u.GetAncestor(self.windowHandle,2)!=u.GetForegroundWindow()):
					return self._cutReject("pointer-correction",*delta)
				log.info("Melodyne pointer corrected delta=%r client=%s,%s",delta,x,y)
		return True

	def _cutReject(self,reason,*details):
		log.info("Melodyne cut guard: %s %r",reason,details)
		return False

	def _cutGuard(self,j):
		l=self.location
		if not self._melEditor():return self._cutReject("editor-focus")
		if (l.left,l.top,l.width,l.height)!=j[5]:return self._cutReject("geometry")
		if j[3]!=self._vst3HoldGeneration or j[4]!=getattr(self,'_blobSelectionGeneration',0):
			return self._cutReject("selection-changed")
		if self._blobAuditionActive or getattr(self,'_blobDragActive',False):
			return self._cutReject("mouse-hold")
		keys=[k for k in (1,2,4,16,17,18,91,92) if ctypes.windll.user32.GetAsyncKeyState(k)&32768]
		if keys:return self._cutReject("held-keys",keys)
		return self._cutAt(j[0],j[1],True)

	def _cutScrubPoint(self,x,y,move=False):
		from ctypes import wintypes
		u=ctypes.windll.user32
		if not self._cutAt(x,y):return False
		p=wintypes.POINT(x,y)
		c=wintypes.POINT()
		if not u.ClientToScreen(self.windowHandle,ctypes.byref(p)):return False
		if move and not u.SetCursorPos(p.x,p.y):return False
		return bool(u.GetCursorPos(ctypes.byref(c)) and (p.x,p.y)==(c.x,c.y)
			and self._cutAt(x,y))

	def _cutAxisStep(self,dx,dy):
		# Never correct a displaced cursor by dragging it back across the note.
		x,y=self._vst3HeldX,self._vst3HeldY
		if (abs(dx)+abs(dy)!=1 or getattr(self,'_scrubFree',False)
			or getattr(self,'_scrubToken',None) is not None
			or not self._cutScrubPoint(x,y)):
			raise ValueError("held start point changed")
		if not self._cutScrubPoint(x+dx,y+dy,True):
			raise ValueError("held endpoint unverified")

	def _cutResumeAnchor(self,f,x,y,ref=None):
		# Reuse only the F8-verified point, including thin selected notes.
		if ref is None:ref=getattr(self,'_resumeFrame',None)
		if not f or not ref or f[:4]!=ref[:4]:return False
		l,t,w,h,p=f
		u,v=x-l,y-t
		if not (8<=u<w-8 and 8<=v<h-8):return False
		old=ref[4]
		red=same=expected=current=0
		for row in range(v-8,v+9):
			for col in range(u-8,u+9):
				i=(row*w+col)*4
				if max(abs(p[i+k]-old[i+k]) for k in range(3))<=22:same+=1
				if abs(row-v)<=3 and abs(col-u)<=3:
					def filled(buf):
						return buf[i+2]>100 and buf[i+2]-buf[i+1]>75 and buf[i+1]<110
					expected+=int(filled(old))
					current+=int(filled(p))
					red+=int(filled(p) and filled(old))
		# Same location, still filled, with room for the cursor and a redraw.
		ok=(same>=218 and red>=12 and red*3>=2*max(expected,current))
		log.info("Melodyne anchor match=%s same=%d red=%d prior=%d current=%d",ok,same,red,expected,current)
		return ok

	def _cutScrubRuler(self,x):
		if not self._cutTool(721) or not self._cutAt(x,76):return False
		def neutral(y,lo,hi):
			c=MXY(self.windowHandle,x,y).PixelColor()
			rgb=[(c>>i)&255 for i in (0,8,16)]
			return lo<=min(rgb)<=max(rgb)<=hi and max(rgb)-min(rgb)<12
		return (any(neutral(k,55,145) for k in range(60,66))
			and neutral(68,165,220) and neutral(99,218,255))


	def _cutLimits(self,frame,x,y):
		# Only use the contiguous selected body along the actual drag lane.
		if not self._cutBody(frame,x,y):return (x,x)
		lo=hi=x
		while lo>frame[0]+4 and self._cutBody(frame,lo-1,y):lo-=1
		while hi<frame[0]+frame[2]-4 and self._cutBody(frame,hi+1,y):hi+=1
		return lo,hi

	def _cutReleased(self,x,y):
		# A queued mouse-up must reach the host before moving vertically.
		from ctypes import wintypes as w
		class UI(ctypes.Structure):
			_fields_=[('size',w.DWORD),('flags',w.DWORD),('active',w.HWND),('focus',w.HWND),
				('capture',w.HWND),('menu',w.HWND),('move',w.HWND),('caret',w.HWND),('rect',w.RECT)]
		u=ctypes.WinDLL("user32")
		tid=u.GetWindowThreadProcessId(w.HWND(self.windowHandle),None)
		if not tid:return False
		info=UI()
		info.size=ctypes.sizeof(info)
		for i in range(6):
			time.sleep(.007)
			if not u.GetGUIThreadInfo(tid,ctypes.byref(info)):return False
			if info.menu or info.move:return False
			if not info.capture and not u.GetAsyncKeyState(1)&32768:
				return self._vst3HoldContextValid() and self._cutScrubPoint(x,y)
		return False

	def _cutCycleCancel(self):
		self._nativeTick=None
		self._nativeNext=0

	def _cutCycleMove(self,direction,token=None):
		# Keep the original Pitch mouse-down. A timer can move only while a
		# physical arrow is held; remote repeat events also drive this path.
		if token is not None and token is not getattr(self,'_nativeTick',None):return True
		try:
			if not getattr(self,'_blobAuditionActive',False) or not getattr(self,'_nativeCycle',False):return True
			if not self._cutHasLayout() or self._vst3HoldTool!=2:
				log.info('Melodyne altCycle blocked size=%r tool=%r',self._vst3HoldLocation[2:],self._vst3HoldTool)
				return True
			u=ctypes.windll.user32
			keys=lambda k:bool(u.GetAsyncKeyState(k)&32768)
			# A dispatched NVDA Alt+arrow is one explicit horizontal command.
			# Only autonomous repeats require a clean physical keyboard snapshot.
			blocked=tuple(k for k in (2,4,16,17,38,40,91,92) if keys(k))
			conflict=bool(blocked) or (keys(37) and keys(39))
			if keys(2) or keys(4) or (token is not None and conflict):
				log.info('Melodyne altCycle paused keys=%r timer=%s',blocked,token is not None)
				self._cutCycleCancel()
				return True
			if token is not None:
				self._nativeTick=None
				if not keys(18) or not keys((getattr(self,"_melScrubKey",None) or (39 if direction>0 else 37,))[0]):return True
			elif getattr(self,'_nativeTick',None) and direction!=self._nativeDir:
				self._cutCycleCancel()
			if not self._vst3HoldContextValid() or not self._cutTool(721) or not keys(1):
				raise ValueError('Pitch hold no longer active')
			x,y=self._vst3HeldX,self._vst3HeldY
			lo,hi=self._rulerBounds
			if not lo<=x+direction<=hi:
				log.info('Melodyne altCycle edge x=%d range=%r',x,(lo,hi))
				self._cutCycleCancel()
				return True
			now=time.monotonic()
			if now>=self._nativeNext or direction!=getattr(self,'_nativeDir',None):
				self._cutAxisStep(direction,0)
				self._vst3HeldX=x+direction
				self._nativeDir=direction
				self._nativeNext=now+self._cutInterval()
			log.info('Melodyne altCycle x=%d to=%d y=%d timer=%s keys=%r',x,x+direction,y,token is not None,blocked)
			if conflict:self._nativeTick=None
			if not conflict and not self._nativeTick and keys(18) and keys((getattr(self,"_melScrubKey",None) or (39 if direction>0 else 37,))[0]):
				self._nativeTick=object()
				core.callLater(max(5,round((self._nativeNext-time.monotonic())*1000)),self._cutCycleMove,direction,self._nativeTick)
		except Exception:
			self._failedF8Until=time.monotonic()+5
			self._releaseBlobAudition()
			log.exception('Melodyne native cycle stopped')
		return True

	def _cutScrubMove(self,direction):
		if (not self._cutHasLayout()
			or self._vst3HeldY!=self._blobAuditionOrigin[1]):
			speech.speakMessage("請先重新選音並鎖定")
			return True
		if getattr(self,'_scrubToken',None):
			with self._rulerLock:
				self._rulerEventAt=time.monotonic()
				self._rulerRepeats+=1
				self._rulerDirection=direction
				self._rulerPending=True
				self._rulerWake.set()
			return True
		x,y=self._vst3HeldX,self._vst3HeldY
		nx=x+direction
		lo,hi=getattr(self,'_rulerBounds',(x,x))
		if not lo<=nx<=hi:return True
		self._resumePending=None
		u=ctypes.windll.user32
		if any(u.GetAsyncKeyState(k)&32768 for k in (2,4,16,17,91,92)):return True
		try:
			if not getattr(self,'_scrubToken',None):
				# Keep Pitch audition during the keyboard's initial delay.
				# Match the original horizontal-only held movement for a tap.
				now=time.monotonic()
				last,sign=getattr(self,'_rulerPrime',(-2,0))
				parked=getattr(self,'_scrubFree',False)
				if parked and not self._cutScrubPoint(x,76):
					self._releaseBlobAudition()
					return True
				if not parked and (sign!=direction or now-last>.700):
					if not self._cutTool(721) or not self._cutAt(nx,y):return True
					self._cutAxisStep(direction,0)
					self._vst3HeldX=nx
					self._rulerPrime=(now,direction)
					log.info("Melodyne horizontal verified x=%d to=%d y=%d",x,nx,y)
					return True
				self._rulerPrime=(-2,0)
				if now<getattr(self,'_rulerSafeDown',0):
					log.info("Melodyne F8 skipped rapid ruler re-entry")
					return True
				if not self._cutScrubRuler(x):
					log.info("Melodyne scrub: ruler unverified x=%s",x)
					return True
				if not parked:
					if not self._cutScrubPoint(x,y):raise ValueError('Blob position changed')
					winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP,0,0,0,0)
				self._scrubFree=True
				if not parked and not self._cutReleased(x,y):raise ValueError('pitch release unconfirmed')
				if not self._cutScrubPoint(x,76,True):raise ValueError("ruler")
				self._scrubToken=object()
				self._scrubFree=False
				winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN,0,0,0,0)
				self._rulerSteps=0
				self._rulerEventAt=time.monotonic()
				self._rulerSafeDown=self._rulerEventAt+(max(500,int(u.GetDoubleClickTime()))+35)/1000
				self._rulerNext=self._rulerEventAt
				self._rulerPending=True
				self._rulerRepeats=0
				self._rulerIdle=False
				self._rulerPriorDir=0
				self._rulerUsedNVDA=False
				self._rulerSawPhysical=False
				self._rulerLastMotion=None
				self._rulerMaxGap=0
				self._rulerRuns=[]
				self._rulerInMotion=False
				self._rulerDirection=direction
				import threading
				self._rulerLock=threading.Lock()
				self._rulerWake=threading.Event()
				self._rulerFailure=None
				self._rulerHeartbeat=self._rulerEventAt
				self._cutStartClock(self._scrubToken)
				core.callLater(25,self._cutScrubPoll,self._scrubToken)
				log.info("Melodyne timed ruler down x=%d",x)
		except Exception:
			self._releaseBlobAudition()
			log.exception("Melodyne scrub aborted")
		return True

	def _cutStopClock(self):
		lock=getattr(self,'_rulerLock',None)
		if lock is not None:
			with lock:
				self._scrubToken=None
				self._rulerWake.set()
		else:self._scrubToken=None

	def _cutStartClock(self,token):
		import threading
		from ctypes import wintypes
		hwnd=self.windowHandle
		u=ctypes.WinDLL('user32',use_last_error=True)
		P=wintypes.POINT
		H=wintypes.HWND
		u.GetAncestor.argtypes=(H,wintypes.UINT)
		u.GetAncestor.restype=H
		u.GetForegroundWindow.restype=H
		u.WindowFromPoint.argtypes=(P,)
		u.WindowFromPoint.restype=H
		u.ClientToScreen.argtypes=(H,ctypes.POINTER(P))
		origin=P(0,0)
		if not u.ClientToScreen(hwnd,ctypes.byref(origin)):raise ValueError('origin')
		root=u.GetAncestor(hwnd,2)
		def move(old,new):
			point=P(0,0)
			cursor=P()
			dest=P(origin.x+new,origin.y+76)
			if not (root and u.GetForegroundWindow()==root and u.ClientToScreen(hwnd,ctypes.byref(point))
				and (point.x,point.y)==(origin.x,origin.y) and u.GetCursorPos(ctypes.byref(cursor))
				and (cursor.x,cursor.y)==(origin.x+old,origin.y+76)
				and u.WindowFromPoint(cursor)==hwnd and u.WindowFromPoint(dest)==hwnd):return False
			return bool(u.SetCursorPos(dest.x,dest.y))
		threading.Thread(target=self._cutClockLoop,args=(token,self._rulerLock,self._rulerWake,u,move),
			name='MelodyneRuler',daemon=True).start()

	def _cutClockLoop(self,token,lock,wake,u,move):
		# No NVDA API, keyboard injection, clicks or speech on this thread.
		while True:
			with lock:
				if self._scrubToken is not token:return
				wake.clear()
				try:
					lag=time.monotonic()-self._rulerHeartbeat
					# Precision moves check foreground, HWND, origin and cursor on every pixel.
					live=(getattr(self,"_precision",False) and lag<=1.0 and
						u.GetAsyncKeyState(1)&32768 and u.GetAsyncKeyState(18)&32768)
					if lag>.300 and not live:
						# Freeze immediately. Only a fresh foreground/pointer check can resume.
						if not getattr(self,'_precision',False) or lag>2.5:raise ValueError('stale editor')
						self._rulerPending=False
						self._rulerFrozenToken=token
						delay=.025
					else:
						delay=self._cutClockStep(u,move)
				except Exception as exc:
					self._rulerFailure=str(exc)
					return
			wake.wait(delay)

	def _cutPhysical(self,u):
		key,direction,alt=getattr(self,"_melScrubKey",(0,0,True))
		if not key:return None
		trapped=getattr(keyboardHandler,"trappedKeys",None)
		seen=isinstance(trapped,(set,frozenset)) and ((key,False) in trapped or (key,True) in trapped)
		if seen:self._rulerUsedNVDA=True
		down=bool(u.GetAsyncKeyState(key)&32768) or seen
		held=(bool(u.GetAsyncKeyState(18)&32768)) if alt else down
		return down and direction<0,down and direction>0,held

	def _cutClockStep(self,u,move):
		if any(u.GetAsyncKeyState(k)&32768 for k in (2,4,16,91,92)):raise ValueError('modifier')
		if u.GetAsyncKeyState(17)&32768:
			self._rulerPending=False
			return .015
		left,right=[bool(u.GetAsyncKeyState(k)&32768) for k in (37,39)]
		if getattr(self,'_precision',False):
			# NVDA consumes the arrows before GetAsyncKeyState sees them.
			# Read only arrow membership. Never mutate the handler's set.
			keys=getattr(keyboardHandler,'trappedKeys',None)
			if isinstance(keys,(set,frozenset)):
				l=(37,True) in keys or (37,False) in keys
				r=(39,True) in keys or (39,False) in keys
				if l or r:
					left,right=l,r
					self._rulerUsedNVDA=True
		now=time.monotonic()
		custom=self._cutPhysical(u) if getattr(self,"_melScrubKey",None) else None
		if custom:left,right,heldKey=custom
		physical=(heldKey if custom else bool(u.GetAsyncKeyState(18)&32768)) and (left or right)
		if getattr(self,'_precision',False):
			if physical and getattr(self,'_rulerPriorDir',0)!=(1 if right else -1):
				self._rulerNext=now
			self._rulerPriorDir=(1 if right else -1) if physical and left!=right else 0
		self._rulerSawPhysical |= physical
		if not physical and (now-self._rulerEventAt>.120 or
			(getattr(self,'_precision',False) and self._rulerSawPhysical)):
			self._rulerPending=False
		if (left and right) or not (physical or self._rulerPending):
			self._rulerInMotion=False
			return .015
		if now<self._rulerNext:return min(.015,self._rulerNext-now)
		d=(1 if right else -1) if physical else self._rulerDirection
		self._rulerPending=False
		x=self._vst3HeldX
		lo,hi=self._rulerBounds
		if not lo<=x+d<=hi:
			self._rulerInMotion=False
			return .015
		if not move(x,x+d):raise ValueError('pointer or window changed')
		runs=getattr(self,"_rulerRuns",None)
		if runs is not None:
			if not runs or runs[-1][0]!=d or not self._rulerInMotion:
				if len(runs)>=32:runs.pop(0)
				runs.append([d,x,x+d,0])
			else:
				runs[-1][2]=x+d
				runs[-1][3]=max(runs[-1][3],round(1000*(now-self._rulerLastMotion)))
			self._rulerInMotion=True
		self._vst3HeldX=x+d
		self._rulerSteps+=1
		if self._rulerLastMotion is not None:
			self._rulerMaxGap=max(self._rulerMaxGap,now-self._rulerLastMotion)
		self._rulerLastMotion=now
		interval=self._cutInterval()
		self._rulerNext=max(now+interval*.75,self._rulerNext+interval)
		return min(.015,self._rulerNext-now)

	def _cutScrubPoll(self,token):
		if getattr(self,'_scrubToken',None) is not token:return
		try:
			u=ctypes.windll.user32
			if not self._vst3HoldContextValid():raise ValueError('editor changed')
			with self._rulerLock:
				if self._rulerFailure:raise ValueError(self._rulerFailure)
				x,y=self._vst3HeldX,self._vst3HeldY
				if not self._cutScrubPoint(x,76):raise ValueError('pointer moved')
				now=time.monotonic()
				if getattr(self,'_rulerFrozenToken',None) is token and u.GetAsyncKeyState(18)&32768:
					self._rulerFrozenToken=None
					if now-self._rulerHeartbeat>2.5 or not u.GetAsyncKeyState(1)&32768:
						raise ValueError("lost capture")
					self._rulerNext=now
					self._rulerPending=False
					log.info("Melodyne ruler revalidated delayMs=%d",round((now-self._rulerHeartbeat)*1000))
				self._rulerHeartbeat=now
				left,right=[bool(u.GetAsyncKeyState(k)&32768) for k in (37,39)]
				custom=self._cutPhysical(u) if getattr(self,"_melScrubKey",None) else None
				if custom:left,right,heldKey=custom
				physical=(heldKey if custom else bool(u.GetAsyncKeyState(18)&32768)) and (left or right)
				d=(1 if right else -1) if physical and left!=right else self._rulerDirection
				lo,hi=self._rulerBounds
				if getattr(self,'_precision',False):
					# Keep capture through direction changes and at either edge.
					# The double-click guard only delays the next mouse-down.
					held=heldKey if custom else bool(u.GetAsyncKeyState(18)&32768)
					if held and not getattr(self,'_rulerPriorDir',0) and not self._rulerPending and not getattr(self,'_rulerIdle',False):
						log.info('Melodyne ruler idle x=%d alt=True mouseDown=%s',x,bool(u.GetAsyncKeyState(1)&32768))
						self._rulerIdle=True
					elif self._rulerPriorDir:self._rulerIdle=False
				else:
					held=(now<self._rulerSafeDown or bool(u.GetAsyncKeyState(17)&32768)
						or (lo<=x+d<=hi and (physical or now-self._rulerEventAt<.120)))
				if not held:
					self._scrubToken=None
					self._rulerWake.set()
			if held:
				core.callLater(25,self._cutScrubPoll,token)
				return
			log.info("Melodyne continuous ruler steps=%d x=%d repeats=%d physical=%s maxGapMs=%d nvdaArrows=%s",
				self._rulerSteps,x,self._rulerRepeats,self._rulerSawPhysical,round(1000*self._rulerMaxGap),getattr(self,'_rulerUsedNVDA',False))
			self._scrubToken=None
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP,0,0,0,0)
			self._scrubFree=True
			log.info("Melodyne ruler y=76 runs(dir,start,end,maxActiveMs)=%r",getattr(self,'_rulerRuns',[]))
			if not self._cutReleased(x,76):raise ValueError('ruler release unconfirmed')
			if getattr(self,'_precision',False):return
			self._cutResumeAfterDrag(x,y,token,False)
		except Exception:
			self._releaseBlobAudition()
			log.exception("Melodyne ruler release failed")

	def _cutResumeAfterDrag(self,x,y,token,retry):
		if retry and getattr(self,'_resumePending',None) is not token:return
		self._resumePending=None
		try:
			if not self._blobAuditionActive or not self._scrubFree or not self._vst3HoldContextValid():return
			if not self._cutScrubPoint(x,76):raise ValueError("pointer moved")
			if retry and any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,91,92)):return
			f=self._captureBlobGrid()
			target=x
			if not self._cutBody(f,x,y):
				ox,oy=self._blobAuditionOrigin
				if y==oy and self._cutResumeAnchor(f,x,y):
					log.info("Melodyne resume confirmed at scan position x=%d",x)
				elif not f or not self._vst3HoldContextValid() or not self._cutScrubPoint(x,76):
					raise ValueError("lost ruler context")
				else:
					if not retry:
						self._resumePending=token
						core.callLater(95,self._cutResumeAfterDrag,x,y,token,True)
						return
					log.info("Melodyne ruler parked x=%d origin=%d",x,ox)
					return
			if not self._cutTool(721) or not self._cutScrubPoint(x,y,True) or not self._vst3HoldContextValid():
				raise ValueError("resume")
			self._vst3HeldX=target
			self._scrubFree=False
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN,0,0,0,0)
			log.info("Melodyne ruler up, Blob held %d,%d scanX=%d",x,y,target)
		except Exception:
			self._releaseBlobAudition()
			log.exception("Melodyne scrub ended without resume")
			speech.speakMessage("無法確認音符，已解除鎖定")

	def _cutLayout(self):
		loc=self.location
		if not getattr(self,"isVST3",False) or not (560<=loc.width<=8192 and 410<=loc.height<=4320):return None
		key=(self.windowHandle,loc.width,loc.height)
		cache=getattr(self,"_melBarCache",None)
		strip=self._melBitmap(0,30,loc.width,86)
		layout=_melLayout(strip,cache[1] if cache and cache[0]==key else None)
		if not layout or self.location!=loc:
			self._melBarCache=None
			return None
		self._melBarCache=(key,layout[0])
		return layout

	def _cutHasLayout(self):
		held=getattr(self,"_vst3HoldLocation",None)
		loc=self.location
		return bool(held and getattr(self,"_melHeldLayout",None) and held==(loc.left,loc.top,loc.width,loc.height))

	def _cutTool(self,x):
		layout=self._cutLayout()
		return bool(layout and layout[:2]==getattr(self,"_melHeldLayout",layout[:2])
			and (layout[2],x) in ((1,721),(5,812)))

	def _saveCutFailure(self,j,stage,before,frame,result,msg):
		"""Independent failure history. Compress immutable snapshots off the NVDA thread."""
		if not _diagEnabled():return
		try:
			import threading
			encode=self._diagnosticFrameBMP
			meta=dict(stage=stage,x=j[0],y=j[1],origin=j[2],bounds=j[6] if len(j)>6 else None,
				result=result,message=msg)
			images=[]
			for name,f in (("before",before),("after",frame)):
				if f:
					meta[name]=f[:4]
					images.append((name,f))
			def write():
				try:
					import os,tempfile,json,zipfile,time,re
					folder=os.path.join(_diagRoot(),"sibiac-melodyne-cut-failures")
					os.makedirs(folder,exist_ok=True)
					with tempfile.NamedTemporaryFile(dir=folder,suffix=".part",delete=False) as stream:
						tmp=stream.name
					try:
						with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as out:
							out.writestr("cut.json",json.dumps(meta,ensure_ascii=False))
							for name,f in images:out.writestr(name+".bmp",encode(f))
						path=os.path.join(folder,"cut-%d.zip"%stamp)
						os.rename(tmp,path)
					finally:
						if os.path.exists(tmp):os.remove(tmp)
					log.info("Melodyne cut failure saved %s",path)
					files=sorted(n for n in os.listdir(folder) if re.fullmatch(r"cut-[0-9]{19}\.zip",n))
					for n in files[:-64]:
						try:os.remove(os.path.join(folder,n))
						except FileNotFoundError:pass
				except Exception:log.exception("Melodyne cut history write failed")
			stamp=time.time_ns()
			threading.Thread(target=write,daemon=True).start()
		except Exception:log.exception("Melodyne cut history unavailable")


	@staticmethod
	def _cutLocalPair(a,b,x,y,origin,bounds):
		# Only after the normal grid/point checks. Consecutive notes can add
		# extra fragments above or below the gap at the requested pitch.
		if not a or not b or not bounds or a[:4]!=b[:4]:return None
		l,t,w,h,p=a
		q=b[4]
		lo,hi=bounds
		if not (2<=hi-lo<=24 and lo<=x<=hi and lo<origin<hi and l+18<lo and hi<l+w-18
			and t+40<=y<t+h-40 and len(p)==len(q)==w*h*4):return None
		def warm(buf,k,v):
			i=4*((v-t)*w+k-l)
			return buf[i+2]>60 and buf[i+2]-buf[i]>25 and buf[i+2]>=buf[i+1]
		if not all(warm(buf,k,y) for buf in (p,q) for k in (x-1,x,x+1,origin)):return None
		marks=[]
		for k in range(lo-9,hi+10):
			runs=[]
			start=None
			for v in range(y-36,y+38):
				i=4*((v-t)*w+k-l)
				c=q[i:i+3]
				if v<=y+36 and 40<=max(c)<=190 and max(c)-min(c)<=16 and sum(p[i:i+3])-sum(c)>=30:
					if start is None:start=v
				elif start is not None:
					if v-start>=4:runs.append((start,v-1))
					start=None
			if not runs:continue
			if any(a-1<=y<=b+1 for a,b in runs) and lo<k<hi:return None
			top=max((end for start,end in runs if end<y and end-start>=4),default=None)
			bottom=min((start for start,end in runs if start>y and end-start>=4),default=None)
			if top is None or bottom is None:
				if lo<k<hi:return None
				continue
			gap=bottom-top-1
			if not 2<=gap<=27 or sum(any(warm(q,j,v) for j in (k-1,k,k+1))
				for v in range(top+1,bottom))*5<3*gap:
				if lo<k<hi:return None
				continue
			marks.append(k)
		left=max((k for k in marks if k<x),default=None)
		right=min((k for k in marks if k>x),default=None)
		if left is None or right is None or x in marks:return None
		if not (left<origin<right and x-left>=5 and right-x>=6 and abs(left-lo)<=6 and abs(right-hi)<=6):return None
		return dict(status='candidate',source='local pair',left=x-left,right=right-x)

	def _cutStage(self,j,stage,before):
		if getattr(self,'_cutJob',None) is not j:return
		log.info('Melodyne cut stage=%s x=%s y=%s cancelled=%s',stage,j[0],j[1],self._cutCancel)
		frame=result=None
		msg="位置未確認，未切割" if stage<2 else "切割結果未確認，請檢查"
		try:
			if self._cutGuard(j) and not getattr(self,'_cutCancel',False):
				x,y,ox=j[:3]
				frame=self._captureBlobGrid()
				log.info("Melodyne cut checks stage=%s body=%s pitch=%s split=%s",stage,bool(frame and self._cutBody(frame,x,y)),self._cutTool(721),self._cutTool(812))
				traced=bool(getattr(self,"_nativeTrace",None) and self._cutTraceSpan(frame if stage==0 else before,x,y))
				if stage==0 and frame and (self._cutBody(frame,x,y) or traced) and self._cutTool(721) and not self._cutTool(812):
					keyboardHandler.KeyboardInputGesture.fromName('f6').send()
					core.callLater(240,self._cutStage,j,1,frame)
					return
				if stage and self._cutTool(812) and not self._cutTool(721):
					if stage==1:
						result=self._cutEvidence(before,frame,x,y,j[6] if len(j)>6 else None)
						if result.get('reason')=='incomplete separators':
							# F6 may draw both separators far outside the horizontal
							# slice of a curved note. Verify the tracked interior directly.
							def stableInterior():
								if len(j)<7 or not j[6] or before[:4]!=frame[:4]:return False
								lo,hi=j[6]
								l,t,w,h,p=before
								q=frame[4]
								if not (lo+6<x<hi-6 and lo<ox<hi and l+6<=min(x,ox)
									and max(x,ox)<l+w-6 and t+30<=y<t+h-30):return False
								start,end=min(x-6,ox),max(x+6,ox)
								if any(start<=k<=end for k in result.get('lines',())):return False
								# A new gray separator over a black playhead can lighten pixels.
								for k in range(start,end+1):
									run=0
									for v in range(y-30,y+31):
										i=((v-t)*w+k-l)*4
										c=q[i:i+3]
										run=run+1 if max(c)-min(c)<=18 and 40<=max(c)<=195 and abs(sum(p[i:i+3])-sum(c))>=60 else 0
										if run>=4:return "near" if abs(k-x)<=6 else False
								for f in (before,frame):
									if not all(self._cutBody(f,k,y) for k in (x-3,x,x+3,ox)):return False
									left,right=self._cutLimits(f,ox,y)
									if not left+6<x<right-6 or abs(left-lo)>2 or abs(right-hi)>2:return False
								for v in range(y-2,y+3):
									for k in range(x-3,x+4):
										i=((v-t)*w+k-l)*4
										if p[i:i+3]!=q[i:i+3] or p[i+2]-p[i+1]<=75 or p[i+1]>=110:return False
								return True
							interior=stableInterior()
							if interior=="near":
								result=dict(status='near',source='local stroke')
							elif interior:
								result=dict(status='candidate',source='tracked interior',left=x-j[6][0],right=j[6][1]-x)
							else:
								result=self._cutBoundedEvidence(before,frame,j,result)
						if (result.get('status')=='unknown' and len(j)>6 and j[6] and
							result.get('reason')=='incomplete separators'):
							local=self._cutLocalPair(before,frame,x,y,ox,j[6])
							if local:result=local
						log.info("Melodyne cut evidence %r",result)
						if result['status']=='near':msg="太靠近分隔線，未切割"
						if (result['status']=='candidate' and x-result['left']<ox<x+result['right']
							and (self._cutBody(frame,x,y) or (traced and result.get("source")=="local pair")) and self._captureBlobGrid()==frame
							and self._cutGuard(j) and self._cutTool(812)):
							msg="切割結果未確認，請檢查"
							MXY(self.windowHandle,x,y).leftDblClick()
							core.callLater(250,self._cutStage,j,2,frame)
							return
					elif self._cutNewLine(before,frame,x,y) or (
						frame and before and frame[:4]==before[:4] and
						max(self._cutStroke(before,frame,k,y) for k in range(x-1,x+2))>=7 and
						self._cutBody(before,x-4,y) and self._cutBody(before,x+4,y) and
						self._cutBody(frame,x-4,y)!=self._cutBody(frame,x+4,y)):
						msg="已偵測到新分隔線"
					elif stage==2:
						# Re-read only; never issue a second double-click.
						core.callLater(200,self._cutStage,j,3,before)
						return
					elif stage==3 and frame and before and frame[:4]==before[:4]:
						log.info("Melodyne unconfirmed split x=%d strokes=%r",x,
							[self._cutStroke(before,frame,k,y) for k in range(x-3,x+4)])
					if self._cutGuard(j) and self._cutTool(812):
						keyboardHandler.KeyboardInputGesture.fromName('f2').send()
		except Exception:
			log.exception("Melodyne held split stopped")
		self._cutJob=None
		if frame and not self._cutCancel and msg!="已偵測到新分隔線":
			self._saveCutFailure(j,stage,before,frame,result,msg)
		speech.speakMessage(msg)

	@staticmethod
	def _cutBody(frame,x,y):
		if not frame:return False
		l,t,w,h,p=frame
		if not (l+3<=x<l+w-3 and t+3<=y<t+h-3):return False
		return sum(p[i+2]>100 and p[i+2]-p[i+1]>75 and p[i+1]<110
			for v in range(y-t-3,y-t+4) for u in range(x-l-3,x-l+4)
			for i in [(v*w+u)*4])>=32

	@staticmethod
	def _cutStroke(a,b,x,y):
		l,t,w,h,p=a
		col=x-l
		if not (0<=col<w and 30<=y-t<h-30):return 0
		best=run=0
		for k in range(-30,31):
			i=((y-t+k)*w+col)*4
			c=b[4][i:i+3]
			if max(c)-min(c)<=18 and 40<=max(c)<=195 and sum(p[i:i+3])-sum(c)>=60:
				run+=1
				best=max(best,run)
			else:run=0
		return best

	def _cutBoundedEvidence(self,a,b,j,result):
		x,y,ox=j[:3]
		bounds=j[6] if len(j)>6 else None
		if not bounds:return result
		lo,hi=bounds
		# Measure actual F6 strokes, not the inset selected fill. Native double
		# clicks merged at left+4 and right-5 on the five tested editor sizes.
		if (8<=hi-lo<=256 and lo<x<hi and lo<ox<hi
			and a and b and a[:4]==b[:4] and a[0]+6<=lo and hi<a[0]+a[2]-6
			and a[1]+40<=y<a[1]+a[3]-40):
			marks={k:self._cutStroke(a,b,k,y) for k in range(lo-6,hi+7)}
			L=[k for k in range(lo-6,lo+2) if marks[k]>=10]
			R=[k for k in range(hi-1,hi+7) if marks[k]>=10]
			if len(L)==len(R)==1:
				left,right=L[0],R[0]
				if x-left<5 or right-x<6:return dict(status='near',edges=(left,right))
				if (not any(marks[k]>=4 or k in result.get('lines',()) for k in range(left+1,right))
					and all(self._cutBody(f,x,y) and self._cutBody(f,ox,y)
						and max(abs(i-k) for i,k in zip(self._cutLimits(f,ox,y),bounds))<=2
						for f in (a,b))):
					return dict(status='candidate',source='paired F6 clearance',left=x-left,right=right-x,edges=(left,right))
		if (result.get('short') or (8<=hi-lo<=23 and not lo+6<x<hi-6)):
			if not (lo<=ox<=hi and lo<=x<=hi and 8<=hi-lo<=23):return result
			if not lo+3<=x<=hi-3:return dict(status='near',bounds=bounds)
			for f in (a,b):
				left,right=self._cutLimits(f,ox,y)
				if abs(left-lo)>1 or abs(right-hi)>1 or not left+3<=x<=right-3:
					return dict(result,reject='short body changed')
			strokes={k:self._cutStroke(a,b,k,y) for k in range(lo-4,hi+5)}
			if any(strokes[k]>=4 or k in result['lines'] for k in range(lo+1,hi)):
				return dict(result,reject='short internal separator')
			L=[k for k in range(lo-4,lo+1) if strokes[k]>=10]
			R=[k for k in range(hi,hi+5) if strokes[k]>=10]
			# A partially hidden stroke can have two distinct aligned runs.
			# Require a strong opposite edge and the unchanged selected lane.
			source='short F6 edges'
			if bool(L)!=bool(R):
				def broken(k):
					if not 6<=strokes[k]<10:return False
					l,t,w,h,p=a
					def run(direction):
						n=best=0
						for dy in range(3,25):
							i=((y-t+direction*dy)*w+k-l)*4
							c=b[4][i:i+3]
							if max(c)-min(c)<=18 and 40<=max(c)<=195 and sum(p[i:i+3])-sum(c)>=60:
								n+=1
								best=max(best,n)
							else:n=0
						return best
					return min(run(-1),run(1))>=6
				cols=range(lo-4,lo+1) if not L else range(hi,hi+5)
				weak=[k for k in cols if strokes[k]>=4]
				if len(weak)==1 and broken(weak[0]) and all(self._cutBody(f,k,y)
					for f in (a,b) for k in range(x-2,x+3)):
					if not L:L=weak
					else:R=weak
					source='short paired partial F6'
			if not L or not R or L[-1]-L[0]>1 or R[-1]-R[0]>1:
				return dict(result,reject='short edges ambiguous',strokes=strokes)
			left,right=L[-1],R[0]
			if any(left<k<right and (strokes[k]>=4 or k in result['lines']) for k in range(left+1,right)):
				return dict(result,reject='extra line')
			# Only relax clearance inside a verified narrow pair of F6 strokes.
			if x-left<5 or right-x<6:return dict(status='near',edges=(left,right))
			return dict(status='candidate',source=source,left=x-left,right=right-x,edges=(left,right))
		if not (lo<=ox<=hi and lo+6<x<hi-6):
			return {'status':'near' if lo<=x<=hi else 'unknown','bounds':bounds}
		for f in (a,b):
			left,right=self._cutLimits(f,ox,y)
			if abs(left-lo)>2 or abs(right-hi)>2 or not left+6<x<right-6:
				return dict(result,reject='body changed',observed=(left,right))
		if any(lo+2<=col<=hi-2 for col in result['lines']):
			return dict(result,reject='internal separator')
		strokes={col:self._cutStroke(a,b,col,y) for col in range(lo-6,hi+7)}
		if any(strokes[col]>=4 for col in range(lo+2,hi-1)):
			return dict(result,reject='internal stroke')
		L=max(strokes[c] for c in range(lo-6,lo+2))
		R=max(strokes[c] for c in range(hi-1,hi+7))
		if result.get('core'):
			for start,end in ((lo-6,lo+2),(hi-1,hi+7)):
				strong=[k for k in range(start,end) if strokes[k]>=6]
				if not strong or strong[-1]-strong[0]>1:
					return dict(result,reject='uncertain local edges')
		# A sustained note can taper to a single-pixel tail. Only supplement
		# a missing right edge, never enlarge the permitted cut interval.
		if (R==0 and L>=10 and not result.get('core') and not result.get('lines')
			and 24<=hi-lo<=240 and len([v for v in strokes.values() if v>=4])==1
			and a[:4]==b[:4] and hi+33<a[0]+a[2]):
			l,t,w,h,old=a
			new=b[4]
			def rgb(buf,k,dy):
				i=((y-t+dy)*w+k-l)*4
				return buf[i:i+3]
			def red(c):
				return c[2]>120 and c[2]-c[1]>90 and c[2]-c[0]>60
			def neutral(c):
				return 40<=max(c)<=195 and max(c)-min(c)<=18
			def joined(k):
				return (self._cutStroke(a,b,k,y)>=10 and
					all(neutral(rgb(new,k,d)) for d in range(-5,6))
					and all(sum(1 for d in side if sum(rgb(old,k,d))-sum(rgb(new,k,d))>=60 and neutral(rgb(new,k,d)))>=5
						for side in (range(-24,-2),range(3,25))))
			leftLine=next(k for k,v in strokes.items() if v>=10)
			# Infer the unique tail lane independently of the user's cut height.
			lanes=[offset for offset in range(-2,3)
				if all(red(rgb(old,col,offset)) for col in range(hi,hi+7))]
			if leftLine<=lo and joined(leftLine) and len(lanes)==1:
				lane=lanes[0]
				if not all(red(rgb(old,hi,d)) for d in range(min(0,lane),max(0,lane)+1)):
					return dict(result,reject='detached tail')
				for k in range(hi+1,hi+33):
					if not red(rgb(old,k,lane)):break
					if k>=hi+7 and joined(k):
						if not red(rgb(old,k+1,lane)) and not any(self._cutStroke(a,b,z,y)>=4 for z in range(k+1,hi+33)):
							return dict(status='candidate',source='verified thin tail',left=x-lo+1,
								right=hi-x+1,edges=(leftLine,k))
						break
					if any(rgb(old,k,d)!=rgb(new,k,d) for d in range(-30,31)):break
					if k>=hi+3 and any(red(rgb(old,k,d)) or neutral(rgb(old,k,d))
						for d in range(lane-6,lane+7) if abs(d-lane)>=2):break


		if min(L,R)<3 or max(L,R)<6:
			return dict(result,reject='edge strokes',strength=(L,R))
		return dict(status='candidate',source='F8 bounds',left=x-lo+1,right=hi-x+1,strength=(L,R))

	@staticmethod
	def _cutNewLine(a,b,x,y):
		if not a or not b or a[:4]!=b[:4]:return False
		l,t,w,h,p=a
		for col in range(x-l-1,x-l+2):
			rows=[]
			for k in range(-30,31):
				i=((y-t+k)*w+col)*4
				c=b[4][i:i+3]
				if max(c)-min(c)<17 and 40<max(c)<195 and sum(p[i:i+3])-sum(c)>75:rows.append(k)
			if sum(k<0 for k in rows)>=5 and sum(k>0 for k in rows)>=5:return True
		return False

	@staticmethod
	def _cutEvidence(before, after, x, y, bounds=None):
		"""Conservative F6 redraw evidence, never permission to perform a split.

	Look for newly drawn neutral vertical strokes near the saved point. Existing
	grid lines cancel out. Missing/ambiguous evidence is reported as unknown.
	"""
		if not before or not after or before[:4] != after[:4] or len(after) != 5:
			return {"status": "unknown"}
		left, top, width, height, old = before
		new = after[4]
		if len(old) != width * height * 4 or len(new) != len(old):
			return {"status": "unknown"}
		cx, cy = x - left, y - top
		if not (48 <= cx < width - 48 and 40 <= cy < height - 40):
			return {"status": "unknown"}
		def warm(buf, i):
			b, g, r = buf[i:i+3]
			# Include both red outlines and yellow/orange fill. F6 changes shading.
			return r > 60 and r - b > 25 and r >= g
		# Compare neutral grid samples independently of note shading. Require
		# background variation, not merely two featureless blank rectangles.
		gridCount = gridSame = 0
		gridMin, gridMax = 255, 0
		# Narrow crops contain proportionally more changed separator pixels.
		# Require 97% stable neutral luminance, bounded per-channel noise,
		# and at least 94% exact-tolerance matches even in that case.
		gridNeutral=0
		for ry in range(8, height-8, 8):
			for rx in range(8, width-8, 8):
				i = (ry * width + rx) * 4
				a, b = old[i:i+3], new[i:i+3]
				if min(a) >= 195 and max(a)-min(a) <= 12 and min(b) >= 195 and max(b)-min(b) <= 12:
					gridCount += 1
					peak=max(abs(a[k]-b[k]) for k in range(3))
					gridSame += int(peak <= 3)
					gridNeutral += int(peak<=8 and abs(sum(a)-sum(b))<=9)
					gridMin = min(gridMin, a[0]); gridMax = max(gridMax, a[0])
		if gridCount < 32 or gridMax-gridMin < 8 or (gridSame < gridCount * 0.97 and
			(width>=1637 or gridSame<gridCount*.94 or gridNeutral<gridCount*.97)):
			return {"status": "unknown", "reason": "grid not stable"}
		if not warm(old, (cy * width + cx) * 4) or not warm(new, (cy * width + cx) * 4):
			# A stopped playhead may occlude one or two pixels at the cut.
			for frame in (before,after):
				cursor=_melCursor(frame)
				if cursor is None or abs(cursor-cx)>1 or not all(warm(frame[4],(cy*width+cx+dx)*4) for dx in (-2,2)):
					return {"status":"unknown","reason":"point outside visible blob"}
		# Compare vertical silhouette endpoints, not exact red-pixel overlap.
		paired = outlineSame = occupied = 0
		stable=set()
		for rx in range(cx-48, cx+49):
			a = [ry for ry in range(cy-40,cy+41) if warm(old,(ry*width+rx)*4)]
			b = [ry for ry in range(cy-40,cy+41) if warm(new,(ry*width+rx)*4)]
			occupied += int(len(a) >= 3 or len(b) >= 3)
			if len(a) >= 3 and len(b) >= 3:
				paired += 1
				if abs(a[0]-b[0]) <= 2 and abs(a[-1]-b[-1]) <= 2:
					outlineSame+=1
					stable.add(left+rx)
		localOnly=paired < 12 or paired < occupied * 0.9 or outlineSame < paired * 0.8
		if localOnly:
			# Separator shading can alter both ends and neighboring notes.
			# Require a stable core AND the independent bounded stroke checks below.
			lo,hi=bounds or (0,0)
			coreWidth=hi-lo-1
			if (7<=coreWidth<=22 and lo<=x<=hi and
				all(col in stable for col in range(lo+2,hi-1))):
				# Thin selected fill ends inside the actual F6 separator pair.
				localOnly='short'
			elif (paired>=occupied*.90 and outlineSame>=paired*.70
				and 23<=coreWidth<=48 and x-48<=lo<=x-7 and x+7<=hi<=x+48
				and all(k in stable for k in range(x-5,x+6))
				and sum(k in stable for k in range(lo+2,hi-1)) >= (hi-lo-3)*.82):
				# Changes away from the cut still require independent, strong edges.
				localOnly='core'
			elif not (12<=coreWidth<=95 and x-48<=lo<x<hi<=x+48
				and sum(col in stable for col in range(lo+1,hi))>=coreWidth*.94
				and all(col in stable for col in (x-1,x,x+1))):
				return {"status":"unknown","reason":"outline not stable","paired":paired,"matching":outlineSame,"occupied":occupied}
		columns = []
		for rx in range(cx-48, cx+49):
			rows = []
			newStrokePixels = 0
			for ry in range(cy-40, cy+41):
				i = (ry * width + rx) * 4
				ob, og, ore = old[i:i+3]; nb, ng, nr = new[i:i+3]
				if max(nb,ng,nr)-min(nb,ng,nr) <= 16 and 40 <= nr <= 190:
					rows.append(ry)
					newStrokePixels += int((ob+og+ore)-(nb+ng+nr) >= 30)
			# A separation is occluded by the note itself. Require two aligned
			# segments with a warm blob across the hidden portion of the stroke.
			upper=[v for v in rows if v<cy]
			lower=[v for v in rows if v>cy]
			if newStrokePixels<10 or min(len(upper),len(lower))<5:continue
			if any(max(z)-min(z)+1>len(z)+3 for z in (upper,lower)):continue
			gap=min(lower)-max(upper)-1
			if not 2<=gap<=26:continue
			if sum(any(warm(new,(v*width+rx+j)*4) for j in (-1,0,1))
				for v in range(max(upper)+1,min(lower)))<gap*.6:continue
			columns.append(rx)
		if localOnly=='core':
			return dict(status='unknown',reason='incomplete separators',core=True,lines=[left+n for n in columns])
		if localOnly=='short':
			return dict(status='unknown',reason='incomplete separators',short=True,lines=[left+n for n in columns])
		if localOnly or not columns:
			return {"status":"unknown","reason":"incomplete separators","lines":[left+n for n in columns]}
		nearest = min(abs(rx-cx) for rx in columns)
		if any(-4<=rx-cx<=5 for rx in columns):
			return {"status": "near", "distance": nearest}
		ls = [rx for rx in columns if rx < cx]; rs = [rx for rx in columns if rx > cx]
		if not ls or not rs:
			return {"status":"unknown","reason":"incomplete separators","lines":[left+n for n in columns]}
		return {"status": "candidate", "left": cx-max(ls), "right": min(rs)-cx}
	def _releaseBlobAudition(self):
		"""Release the synthetic mouse hold used for Melodyne blob monitoring."""
		self._pitchHomePending=None
		if not getattr(self, "_blobAuditionActive", False):
			return False
		# Release only: no split-point capture, image writes, or delayed OCR.
		origin = getattr(self, "_blobAuditionOrigin", None)
		if origin is not None and not getattr(self, "isVST3", False):
			MXY(self.windowHandle, origin[0], origin[1]).moveTo()
			time.sleep(0.08)
		if getattr(self,'isVST3',False) and (getattr(self,'_scrubFree',False) or getattr(self,'_scrubToken',None)):
			self._failedF8Until=time.monotonic()+5
		self._cutCycleCancel()
		self._sepChoice=self._sepOriginal=None
		self._nativeCycle=self._precision=False
		self._cutStopClock()
		self._resumePending=None
		self._resumeFrame=None
		self._rulerBounds=(0,0)
		self._rulerPrime=(-2,0)
		if not getattr(self,'_scrubFree',False):
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP,0,0,0,0)
		self._scrubFree=False
		self._blobAuditionActive = False
		self._blobAuditionOrigin = None
		if getattr(self, "isVST3", False):
			self._trackedSelectedBlob = None
			self._diagnosticBlobFrame = None
		log.info("Melodyne blob audition: mouse up")
		return True

	def _finishVST3SplitPositionRecord(self, record):
		"""Record release frames for inspection only; never click or split."""
		generation, selection, x, y, before = record
		if (generation != getattr(self, "_vst3HoldGeneration", 0)
			or selection != getattr(self, "_blobSelectionGeneration", 0)
			or getattr(self, "_blobAuditionActive", False)
			or not self._vst3HoldContextValid()):
			return
		try:
			after = self._captureBlobGrid()
			if not before or not after or before[:4] != after[:4]:
				speech.speakMessage("Position not recorded: view changed")
				return
			# This is a commanded audition point, NOT a verified cut point.
			self._vst3SplitPosition = {"x": x, "y": y, "location": self._vst3HoldLocation,
				"generation": generation, "selection": selection, "verified": False}
			self._vst3SplitFrame = after
			self._diagnosticSelectionKey = "F8 release position check"
			self._saveDiagnosticBlobFrames(generation, before, after, None)
			log.info("Melodyne VST3 split-position record: x=%d y=%d region=%r verified=False; no split" % (x, y, after[:4]))
			speech.speakMessage("Audition position recorded for checking. No split performed")
		except Exception:
			self._vst3SplitPosition = None
			log.exception("Melodyne split-position record failed")
			speech.speakMessage("Position recording failed. Mouse is released")

	@staticmethod
	def _splitBoundaryEvidence(before, after, x, y):
		"""Conservative F6 redraw evidence, never permission to perform a split.

	Look for newly drawn neutral vertical strokes near the saved point. Existing
	grid lines cancel out. Missing/ambiguous evidence is reported as unknown.
	"""
		if not before or not after or before[:4] != after[:4] or len(after) != 5:
			return {"status": "unknown"}
		left, top, width, height, old = before
		new = after[4]
		if len(old) != width * height * 4 or len(new) != len(old):
			return {"status": "unknown"}
		cx, cy = x - left, y - top
		if not (48 <= cx < width - 48 and 40 <= cy < height - 40):
			return {"status": "unknown"}
		def warm(buf, i):
			b, g, r = buf[i:i+3]
			# Include both red outlines and yellow/orange fill. F6 changes shading.
			return r > 60 and r - b > 25 and r >= g
		# Compare neutral grid samples independently of note shading. Require
		# background variation, not merely two featureless blank rectangles.
		gridCount = gridSame = 0
		gridMin, gridMax = 255, 0
		for ry in range(8, height-8, 8):
			for rx in range(8, width-8, 8):
				i = (ry * width + rx) * 4
				a, b = old[i:i+3], new[i:i+3]
				if min(a) >= 195 and max(a)-min(a) <= 12 and min(b) >= 195 and max(b)-min(b) <= 12:
					gridCount += 1
					gridSame += int(max(abs(a[k]-b[k]) for k in range(3)) <= 3)
					gridMin = min(gridMin, a[0]); gridMax = max(gridMax, a[0])
		if gridCount < 32 or gridMax-gridMin < 8 or gridSame < gridCount * 0.97:
			return {"status": "unknown", "reason": "grid not stable"}
		if not warm(old, (cy * width + cx) * 4) or not warm(new, (cy * width + cx) * 4):
			return {"status": "unknown", "reason": "point outside visible blob"}
		# Compare vertical silhouette endpoints, not exact red-pixel overlap.
		paired = outlineSame = occupied = 0
		for rx in range(cx-48, cx+49):
			a = [ry for ry in range(cy-40,cy+41) if warm(old,(ry*width+rx)*4)]
			b = [ry for ry in range(cy-40,cy+41) if warm(new,(ry*width+rx)*4)]
			occupied += int(len(a) >= 3 or len(b) >= 3)
			if len(a) >= 3 and len(b) >= 3:
				paired += 1
				outlineSame += int(abs(a[0]-b[0]) <= 2 and abs(a[-1]-b[-1]) <= 2)
		if paired < 12 or paired < occupied * 0.9 or outlineSame < paired * 0.8:
			return {"status": "unknown", "reason": "outline not stable", "paired": paired, "matching": outlineSame}
		columns = []
		for rx in range(cx-48, cx+49):
			rows = []
			newStrokePixels = 0
			for ry in range(cy-40, cy+41):
				i = (ry * width + rx) * 4
				ob, og, ore = old[i:i+3]; nb, ng, nr = new[i:i+3]
				if max(nb,ng,nr)-min(nb,ng,nr) <= 16 and 40 <= nr <= 190:
					rows.append(ry)
					newStrokePixels += int((ob+og+ore)-(nb+ng+nr) >= 30)
			# Require a near-contiguous vertical stroke crossing the note's Y.
			if newStrokePixels >= 8 and min(rows) <= cy <= max(rows) and max(rows)-min(rows) <= len(rows)+8:
				columns.append(rx)
		if not columns:
			return {"status": "unknown"}
		nearest = min(abs(rx-cx) for rx in columns)
		if nearest <= 6:
			return {"status": "near", "distance": nearest}
		ls = [rx for rx in columns if rx < cx]; rs = [rx for rx in columns if rx > cx]
		if not ls or not rs:
			return {"status": "unknown"}
		return {"status": "candidate", "left": cx-max(ls), "right": min(rs)-cx}

	def _checkVST3SplitBoundary(self):
		position = getattr(self, "_vst3SplitPosition", None)
		if not position:
			return
		position["verified"] = False
		try:
			loc = self.location
			if ((loc.left,loc.top,loc.width,loc.height) != position["location"]
				or getattr(self, "_blobSelectionGeneration", 0) != position["selection"]
				or api.getFocusObject().windowHandle != self.windowHandle):
				self._vst3SplitPosition = None
				speech.speakMessage("Cut position expired. Record it again with F8")
				return
			before = getattr(self, "_vst3SplitFrame", None)
			after = self._captureBlobGrid()
			result = self._splitBoundaryEvidence(before, after, position["x"], position["y"])
			position["boundaryEvidence"] = result
			if before and after:
				self._diagnosticSelectionKey = "F6 boundary check"
				self._saveDiagnosticBlobFrames(position["generation"], before, after, None)
			log.info("Melodyne VST3 boundary check: point=(%d,%d) result=%r; verified=False, no split" % (position["x"],position["y"],result))
			if result["status"] == "near":
				speech.speakMessage("Too close to a possible note boundary. Choose another audition position. No split performed")
			elif result["status"] == "candidate":
				speech.speakMessage("Possible boundaries: left %d pixels, right %d pixels. Awaiting verification. No split performed" % (result["left"], result["right"]))
			else:
				speech.speakMessage("Note boundaries not verified: %s. No split performed" % result.get("reason", "both boundaries not detected"))
		except Exception:
			log.exception("Melodyne VST3 boundary check failed")
			speech.speakMessage("Boundary check failed. No split performed")

	def _pollVST3F8KeyRelease(self):
		if ctypes.windll.user32.GetAsyncKeyState(getattr(self,"_holdVk",0x77)) & 0x8000:
			core.callLater(40, self._pollVST3F8KeyRelease)
			return
		self._vst3F8KeyHeld = False

	def _cutPitchGlyph(self,layout):
		if not layout or layout[2]!=1:return None
		box=self._melBitmap(layout[0]+24,34,22,15)
		if not box or len(box[4])!=1320:return None
		def dark(x,y):
			i=4*(22*y+x)
			return max(box[4][i:i+3])<115
		if (all(dark(x,y) for x,y in ((14,1),(14,4),(5,6),(8,6),(7,9),(7,12),(15,9),(7,14)))
			and not dark(10,1) and not dark(10,14)):return 4
		if all(dark(10,y) for y in (1,3,5,10,12,14)):
			if (all(dark(x,y) for x,y in ((5,6),(4,7),(8,9),(13,7),(16,8)))
				and not dark(7,7) and not dark(13,8)):return 3
			if all(dark(x,y) for x,y in ((8,6),(12,6),(7,7),(13,8),(11,9))) and not dark(5,6):return 2
		return None

	def _extraToolIcon(self,layout):
		# Read the actual glyph. The Amplitude slot also hosts Fade and Sibilant.
		if not layout or layout[2] not in (2,3):return False
		amp=layout[2]==3
		box=self._melBitmap(layout[0]+(72 if amp else 49),35,17,14)
		if not box or len(box[4])!=17*14*4:return False
		def dark(x,y):return max(box[4][4*(17*y+x):4*(17*y+x)+3])<115
		if amp:
			return (all(dark(x,y) for x in (4,8,12) for y in (1,11))
				and dark(8,6) and not dark(4,6) and not dark(12,6))
		return (all(dark(x,9) for x in (3,6,9,12)) and dark(4,3)
			and dark(6,6) and not dark(8,3) and not dark(12,3))

	def _vst3HoldContextValid(self):
		try:
			loc = self.location
			return (api.getFocusObject().windowHandle == self.windowHandle
				and isinstance(self.sibi.getFocused(), MelodyneMain)
				and self.sibi.tools._getCurrentTab() == self._vst3HoldTool
				and (self._vst3HoldTool not in (5,6) or
					((layout:=self._cutLayout())==self._melHeldLayout+(self._vst3HoldTool-3,)
					and self._extraToolIcon(layout)))
				and (loc.left, loc.top, loc.width, loc.height) == self._vst3HoldLocation)
		except Exception:
			return False

	def _watchVST3Hold(self, generation):
		if isinstance(getattr(self,"_cutJob",None),dict) and getattr(self,"_precision",False):
			core.callLater(100,self._watchVST3Hold,generation)
			return
		if generation != getattr(self, "_vst3HoldGeneration", 0) or not getattr(self, "_blobAuditionActive", False):
			return
		if not self._vst3HoldContextValid():
			self._releaseBlobAudition()
			speech.speakMessage("Blob released: editor context changed")
			return
		core.callLater(100, self._watchVST3Hold, generation)

	def event_loseFocus(self):
		self._nativeTrace=None
		self._timeLock=None
		self._timeWitness=None
		self._toolReturn=None
		if getattr(self, "_cutJob", None): self._cutCancel=True
		if getattr(self, "isVST3", False):
			self._releaseBlobAudition()
			if getattr(self,"_melMode",None) in ("host","plain","waiting"):self._melSource("plain")
		parent = getattr(super(Melodyne, self), "event_loseFocus", None)
		if parent is not None:
			parent()

	def _stepVST3HeldPitch(self, direction, interval=0.12):
		if not getattr(self, "isVST3", False) or not getattr(self, "_blobAuditionActive", False):
			return False
		if not self._vst3HoldContextValid():
			self._releaseBlobAudition()
			return True
		if getattr(self,'_precision',False) or getattr(self,'_scrubToken',None):return True
		if getattr(self,'_scrubFree',False):
			speech.speakMessage("未確認音符，未調整音高")
			return True
		now = time.monotonic()
		if getattr(self,"_vst3HoldTool",None) in (5,6):
			interval=0.020
		if now - getattr(self, "_vst3PitchStepAt", 0) < self._vst3DragInterval(interval):
			return True
		self._cutCycleCancel()
		self._vst3PitchStepAt = now
		self._rulerPrime=(-2,0)
		ox, oy = self._blobAuditionOrigin
		# Volume needs more travel. Verify every intermediate pixel, without
		# scheduling any motion after the key event.
		travel=3 if getattr(self,"_vst3HoldTool",None)==6 else 1
		try:
			for step in range(travel):
				y=self._vst3HeldY+direction
				if y<=115 or y>=self.location.height-32:
					self._releaseBlobAudition()
					speech.speakMessage("Blob released: editor edge reached")
					return True
				self._cutAxisStep(0,direction)
				self._vst3HeldY=y
			label={5:"formant",6:"amplitude"}.get(getattr(self,"_vst3HoldTool",0),"pitch")
			log.info("Melodyne VST3 held %s step: x=%d y=%d offset=%d" % (label,self._vst3HeldX, y, y - oy))
		except Exception:
			self._releaseBlobAudition()
			log.exception("Melodyne VST3 held pitch step failed; released")
		return True

	def script_heldPitchUp(self, gesture):
		if not self._stepVST3HeldPitch(-1):
			super(Melodyne, self).script_up(gesture)

	def script_heldPitchDown(self, gesture):
		if not self._stepVST3HeldPitch(1):
			super(Melodyne, self).script_down(gesture)

	def script_heldFinePitchUp(self, gesture):
		if not self._stepVST3HeldPitch(-1, 0.09):
			gesture.send()

	def script_heldFinePitchDown(self, gesture):
		if not self._stepVST3HeldPitch(1, 0.09):
			gesture.send()

	def _vst3DragInterval(self, base):
		return max(0.02, min(0.5, base * (0.75 ** getattr(self, "_vst3DragSpeedLevel", 0))))

	def _changeVST3HeldSpeed(self, gesture, direction):
		if not isinstance(self.sibi.getFocused(), MelodyneMain):
			gesture.send()
			return
		now = time.monotonic()
		if now - getattr(self, "_vst3SpeedKeyAt", 0) < 0.25:
			return
		self._vst3SpeedKeyAt = now
		if getattr(self,'isVST3',False) and getattr(self,'_blobAuditionActive',False):
			return self._cutRateChange(direction)
		level = max(-4, min(4, getattr(self, "_vst3DragSpeedLevel", 0) + direction))
		self._vst3DragSpeedLevel = level
		speech.speakMessage("Drag speed %d percent" % round(100 * (4.0 / 3.0) ** level))

	def script_heldDragFaster(self, gesture):
		self._changeVST3HeldSpeed(gesture, 1)

	def script_heldDragSlower(self, gesture):
		self._changeVST3HeldSpeed(gesture, -1)

	def _stepVST3HeldAudition(self, direction):
		if getattr(self,"_timeLock",None):
			self._timeMove(direction)
			return True
		if getattr(self,"_timeAttempted",False) and not getattr(self,"_blobAuditionActive",False):
			layout=self._cutLayout()
			if not layout or layout[2]==4:
				log.info("Melodyne Time blocked unlocked horizontal gesture")
				speech.speakMessage("時間未鎖定，請先選音再按 F8")
				return True
			self._timeAttempted=False
		if not getattr(self, "_blobAuditionActive", False):
			if getattr(self,"isVST3",False) and time.monotonic()<getattr(self,"_failedF8Until",0):
				self._failedF8Until=time.monotonic()+5
				return True
			return False
		if not self._vst3HoldContextValid():
			self._releaseBlobAudition()
			return True
		# Only the dedicated Pitch tool is safe for the first horizontal move.
		# Main can interpret that same gesture as a timing edit instead.
		if self._vst3HoldTool != 2:
			speech.speakMessage("Release F8 and select Pitch tool for audition position")
			return True
		if getattr(self,'_nativeCycle',False):return self._cutCycleMove(direction)
		return self._cutScrubMove(direction)
	def script_heldAuditionLeft(self, gesture):
		self._melScrubKey=None if getattr(gesture,"vkCode",None) in (None,37) and "alt" in getattr(gesture,"modifierNames",("alt",)) else (getattr(gesture,"vkCode",None) or 37,-1,"alt" in getattr(gesture,"modifierNames",("alt",)))
		if not self._stepVST3HeldAudition(-1):
			gesture.send()

	def script_heldAuditionRight(self, gesture):
		self._melScrubKey=None if getattr(gesture,"vkCode",None) in (None,39) and "alt" in getattr(gesture,"modifierNames",("alt",)) else (getattr(gesture,"vkCode",None) or 39,1,"alt" in getattr(gesture,"modifierNames",("alt",)))
		if not self._stepVST3HeldAudition(1):
			gesture.send()

	def script_nativeHorizontalGesture(self, gesture):
		# Restore Ctrl+Left/Right to Melodyne without a simultaneous mouse drag.
		self._releaseBlobAudition()
		self._trackedSelectedBlob = None
		self._diagnosticBlobFrame = None
		gesture.send()

	def script_precisionMode(self,gesture):
		if not getattr(self,'isVST3',False):return self.script_prepareSelectedBlob(gesture)
		return self.script_toggleBlobAudition(gesture,True)

	def _cutParkTarget(self):
		x,y=self._vst3HeldX,self._vst3HeldY
		if not self._scrubFree or not self._vst3HoldContextValid():return False
		if any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (1,2,4,16,17,18,91,92)):return False
		if not self._cutScrubPoint(x,76) or not self._cutTool(721):return False
		f=self._captureBlobGrid()
		ox,oy=self._blobAuditionOrigin
		compact=(self._cutTraceSpan(f,ox,oy) or self._cutSmallSpan(f,ox,oy) or self._cutNativeCore(f,ox,oy)) if f and f==getattr(self,'_resumeFrame',None) else None
		return ((bool(compact and compact[0]<=x<=compact[1]) or
			(self._cutResumeAnchor(f,ox,oy) and self._cutBody(f,x,y)))
			and self._cutScrubPoint(x,y,True) and self._vst3HoldContextValid())

	def _cutPitchHome(self,layout,icon,precision,resume):
		# Single native F2 after the multi-press window. Never drag until the
		# primary glyph is visible and the original selection is revalidated.
		loc=self.location
		where=(loc.left,loc.top,loc.width,loc.height)
		gen=getattr(self,"_blobSelectionGeneration",0)
		hwnd=self.windowHandle
		point=getattr(self,"_trackedSelectedBlob",None)
		frame=getattr(self,"_diagnosticBlobFrame",None)
		if not resume and point and frame and self._captureBlobGrid()==frame:
			x,y=point[:2]
			resume=(1,where,layout[:2],x,y,self._cutLimits(frame,x,y),frame,y,icon)
		if not resume or resume[:3]!=(1,where,layout[:2]):
			speech.speakMessage("請重新選音，未確認音符主體")
			return True
		token=object()
		self._pitchHomePending=token
		self._pitchToolPressGeneration=getattr(self,"_pitchToolPressGeneration",0)+1
		def poll(sent=False,tries=0):
			if getattr(self,"_pitchHomePending",None) is not token:return
			self._pitchHomePending=None
			try:
				loc=self.location
				if (self.windowHandle!=hwnd or api.getFocusObject().windowHandle!=hwnd
					or not isinstance(self.sibi.getFocused(),MelodyneMain)
					or where!=(loc.left,loc.top,loc.width,loc.height)
					or gen!=getattr(self,"_blobSelectionGeneration",0)
					or getattr(self,"_blobAuditionActive",False) or getattr(self,"_cutJob",None)
					or getattr(self,"_timeLock",None) or self._cutLayout()!=layout):return
				down=lambda k:ctypes.windll.user32.GetAsyncKeyState(k)&32768
				if any(down(k) for k in (1,2,4,17,18,27,91,92)):return
				current=self._cutPitchGlyph(layout)
				if sent and current==2 and not down(16):
					self.sibi.tools.command_active=self.sibi.tools.last_active=2
					self._pitchToolPressCount=self._pitchToolPressAt=0
					self._toolReturn=resume
					return self.script_toggleBlobAudition(None,precision,True)
				if not sent and current==icon and not down(16) and time.time()-getattr(self,"_pitchToolPressAt",0)>.5:
					keyboardHandler.KeyboardInputGesture.fromName("f2").send()
					sent=True
					tries=0
				elif tries>=25 or current not in (icon,None,2):
					speech.speakMessage("請先選 F2 音高工具")
					return
				self._pitchHomePending=token
				core.callLater(40,poll,sent,tries+1)
			except Exception:
				self._pitchHomePending=None
				log.exception("Melodyne Pitch return")
				speech.speakMessage("請先選 F2 音高工具")
		poll()
		return True

	def script_toggleBlobAudition(self, gesture, precision=False, _returned=False):
		"""F8: hold/release the blob most recently selected with an arrow key."""
		if getattr(self, "isVST3", False) and not _returned:
			# Debounce the physical key, not the time between separate presses.
			if getattr(self, "_vst3F8KeyHeld", False):
				return True
			if getattr(self,"_pitchHomePending",None):
				self._pitchHomePending=None
				return True
			self._holdVk=getattr(gesture,"vkCode",None) or 0x77
			self._vst3F8KeyHeld = True
			core.callLater(40, self._pollVST3F8KeyRelease)
		if getattr(self,'_cutJob',None):return True
		if getattr(self,"_timeLock",None):
			self._timeUnlock("時間鎖定解除")
			return True
		if not precision and getattr(self,'_precision',False):
			if getattr(self,'_scrubToken',None):
				speech.speakMessage("請先放開 Alt" if getattr(self,"_precision",False) else "請先放開方向鍵")
				return True
			if any(ctypes.windll.user32.GetAsyncKeyState(k)&32768 for k in (16,17,18,91,92)):
				speech.speakMessage('請放開修飾鍵，再按 F8')
				return True
			try:
				if not self._cutParkTarget():raise ValueError("anchor")
				self._sepChoice=self._sepOriginal=None
				self._precision=self._scrubFree=False
				self._nativeCycle=True
				winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN,0,0,0,0)
				speech.speakMessage("修音模式")
			except Exception:
				self._releaseBlobAudition()
				speech.speakMessage("位置未確認，已退出")
			return True
		if (getattr(self,"isVST3",False) and getattr(self,"_blobAuditionActive",False)
			and getattr(self,"_vst3HoldTool",0) in (2,5,6) and not getattr(self,"_scrubToken",None)
			and (not getattr(self,"_scrubFree",False) or getattr(self,"_precision",False)) and getattr(self,"_resumeFrame",None)):
			tool=self._vst3HoldTool
			self._toolReturn=({2:1,5:2,6:3}[tool],self._vst3HoldLocation,self._melHeldLayout,
				self._blobAuditionOrigin[0] if getattr(self,"_precision",False) else self._vst3HeldX,self._vst3HeldY if tool==2 else self._blobAuditionOrigin[1],
				self._rulerBounds,self._resumeFrame,self._blobAuditionOrigin[1],tool)
		if self._releaseBlobAudition():
			speech.cancelSpeech()
			speech.speakMessage("Blob released" if getattr(self,"_toolReturn",None) or not precision else "已退出，請重新選音")
			return True
		if getattr(self, "isVST3", False):
			# Toggle latch. Direction keys alone may move it; F8 itself never drags.
			self._failedF8Until=time.monotonic()+5
			self._vst3SplitPosition = None
			layout=self._cutLayout()
			if layout and layout[2]==4 and not precision:
				self._timeStart(layout)
				return True
			resume=getattr(self,"_toolReturn",None)
			self._toolReturn=None
			tab={0:1,1:2,2:5,3:6}.get(layout[2]) if layout else None
			active=self.sibi.tools._getCurrentTab() if tab else None
			if tab==2:
				icon=self._cutPitchGlyph(layout)
				if _returned and icon!=2:return True
				if icon in (3,4):
					return self._cutPitchHome(layout,icon,precision,resume)
			if (not tab or (precision and tab!=2) or active!=tab
				or (tab in (5,6) and not self._extraToolIcon(layout))):
				speech.speakMessage("請先選 F2 音高工具" if precision else "請確認主工具、音高、共振峰或音量工具")
				return True
			if any(ctypes.windll.user32.GetAsyncKeyState(key) & 0x8000
				for key in ((1,2,4,17,18,91,92) if precision else (0x01, 0x10, 0x11, 0x12))):
				speech.speakMessage("Release mouse and modifier keys first")
				return True
			found = getattr(self, "_trackedSelectedBlob", None)
			frame = getattr(self, "_diagnosticBlobFrame", None)
			if resume and (not found or self._captureBlobGrid()!=frame):
				found=None
				target,where,bar,px,py,bounds,original,oy,previous=resume
				loc=self.location
				if (layout==bar+(target,) and where==(loc.left,loc.top,loc.width,loc.height)):
					frame=self._captureBlobGrid()
					pt=_melSelectedHere(frame,px-frame[0]) if frame else None
					if pt and abs(pt[1]-py)<=4 and bounds[1]-bounds[0]>=8 and self._cutBody(frame,*pt):
						edges=self._cutLimits(frame,*pt)
						same=max(abs(a-b) for a,b in zip(bounds,edges))<=3
						# The formant bar can extend beyond the body along its middle row.
						if not same and original and (previous==5 or tab==5):
							same=True
							for offset in (-3,3):
								before=self._cutLimits(original,px,oy+offset)
								after=self._cutLimits(frame,px,pt[1]+offset)
								if min(before[1]-before[0],after[1]-after[0])<8 or max(abs(a-b) for a,b in zip(before,after))>3:
									same=False
						if same:
							found=(*pt,0)
					if not found and bounds and (bounds[1]-bounds[0]<=15 or self._cutTraceSpan(original,px,oy)):
						found=self._cutReanchor(frame,original,px,py,oy)
			editor=isinstance(self.sibi.getFocused(), MelodyneMain)
			current=self._captureBlobGrid() if editor else None
			# Reuse arrow tracking for ordinary F8 only. Permit sparse background
			# redraws, never changes to coloured pixels or the target neighbourhood.
			if (editor and found and not precision and not resume and frame and current
				and current!=frame and current[:4]==frame[:4] and found[2]>=12):
				px,py=found[:2]
				l,t,w,h,old=frame
				new=current[4]
				def backgroundOnly():
					if len(old)!=len(new) or len(old)!=4*w*h or not self._cutBody(current,px,py):
						return False
					changes=blocks=0
					for i in range(0,len(old),512):
						if old[i:i+512]==new[i:i+512]:continue
						blocks+=1
						if blocks>256:return False
						for k in range(i,min(i+512,len(old)),4):
							a,b=old[k:k+4],new[k:k+4]
							if a==b:continue
							changes+=1
							row,col=divmod(k//4,w)
							if (changes>2048 or (abs(l+col-px)<=32 and abs(t+row-py)<=20)
								or any(min(c[:3])<160 or max(c[:3])-min(c[:3])>12 for c in (a,b))):
								return False
					return True
				if backgroundOnly() and self._captureBlobGrid()==current:
					frame=current
			if not editor or not found or frame is None or current != frame:
				if editor:
					reason=("return_mismatch" if resume and not found else "no_candidate" if not found else "frame_changed")
					self._saveLocateFailure(reason,resume[6] if resume else frame,current,
						tool=tab,precision=precision,point=found[:2] if found else resume[3:5] if resume else None)
				self._trackedSelectedBlob = None
				self._diagnosticBlobFrame = None
				speech.speakMessage("Diagnostic: no current verified candidate. In Editor, press Left or Right once.")
				return True
			x, y, score = found
			proven=(score>=12 and frame is getattr(self,"_diagnosticBlobFrame",None)
				and getattr(self,"_thinProof",None)==(getattr(self,"_blobSelectionGeneration",0),found))
			traced=self._cutTraceSpan(frame,x,y)
			coreSpan=traced or self._cutSmallSpan(frame,x,y) or self._cutNativeCore(frame,x,y)
			if traced:proven=True
			if coreSpan and (resume or getattr(self,'_nativeArrowPoint',None)==(getattr(self,'_blobSelectionGeneration',None),found)):
				proven=True
			if tab in (5,6) and not proven and (not self._cutBody(frame,x,y) or not all(self._cutBody(frame,x+i,y) for i in (-3,3))):
				lo,hi=self._cutLimits(frame,x,y)
				center=(lo+hi)//2
				# A volume edit can leave six valid centres, with no symmetric +/-3 point.
				even=False
				if hi-lo==5 and lo<x<hi and score>=12 and self._cutBody(frame,x,y):
					l,t,w,h,p=frame
					even=all(self._cutLimits(frame,center,y+j)==(lo,hi) for j in (-2,-1,1,2))
					if even:
						for j in range(-2,3):
							for i in range(lo,hi+1):
								k=4*((y+j-t)*w+i-l)
								b,g,r=p[k:k+3]
								if not (r>100 and r-g>75 and g<110):even=False
				if not even and (hi-lo<6 or abs(center-x)>3 or not self._cutBody(frame,x,y)
					or not all(self._cutBody(frame,center+i,y) for i in (-3,0,3))):
					self._saveLocateFailure("body_unverified",None,frame,tool=tab,point=(x,y),edges=(lo,hi))
					speech.speakMessage("請重新選音，未確認音符主體")
					return True
				x=center
			self._vst3HoldGeneration = getattr(self, "_vst3HoldGeneration", 0) + 1
			generation = self._vst3HoldGeneration
			try:
				loc = self.location
				self._vst3HoldLocation = (loc.left, loc.top, loc.width, loc.height)
				if self._cutLayout()!=layout:
					speech.speakMessage('Editor layout changed')
					return True
				self._melHeldLayout=layout[:2]
				self._vst3HoldTool = tab
				self._vst3HeldY = y
				self._vst3HeldX = x
				self._resumeFrame=frame
				self._rulerBounds=traced or self._cutLimits(frame,x,y)
				if self._rulerBounds[1]-self._rulerBounds[0]<6:
					span=coreSpan
					if span and span[0]<=self._rulerBounds[0]<=self._rulerBounds[1]<=span[1]:
						self._rulerBounds=span
				self._nativeCycle=self._vst3HoldTool==2
				self._nativeNext=0
				self._nativeTick=None
				log.info("Melodyne F8 bounds=%r origin=%d",self._rulerBounds,x)
				self._vst3PitchStepAt = 0
				self._vst3AuditionStepAt = 0
				if precision:
					if (self._vst3HoldTool!=2 or not self._cutHasLayout()
						or not self._vst3HoldContextValid() or not self._cutScrubRuler(x)
						or not self._cutScrubPoint(x,76,True)):
						speech.speakMessage("請確認音高工具與時間尺")
						return True
					self._nativeCycle=False
					self._blobAuditionOrigin=(x,y)
					self._sepChoice=self._sepOriginal=None
					self._blobAuditionActive=self._precision=self._scrubFree=True
					self._failedF8Until=0
					core.callLater(100,self._watchVST3Hold,generation)
					log.info("Melodyne precision parked x=%d y=%d",x,y)
					speech.speakMessage("精準切割模式")
					return True
				if not self._cutScrubPoint(x,y,True) or not self._vst3HoldContextValid():
					raise ValueError('F8 initial point unverified')
				self._blobAuditionOrigin = (x, y)
				self._blobAuditionActive = True
				winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
				core.callLater(100, self._watchVST3Hold, generation)
				speech.speakMessage({5:"共振峰試聽",6:"音量試聽"}.get(tab,"Blob held. F8 or Escape to release"))
				self._failedF8Until=0
				log.info("Melodyne altCycle F8 toggle hold: x=%d y=%d pixels=%d" % (x,y,score))
			except Exception:
				self._releaseBlobAudition()
				log.exception("Melodyne VST3 toggle audition failed")
				speech.speakMessage("Audition failed; mouse released")
			return True
		if getattr(self, "_blobDragActive", False):
			speech.speakMessage("Release Control first")
			return True
		found = getattr(self, "_trackedSelectedBlob", None)
		# _finishBlobSelectionTracking already requires at least three coherent
		# changed pixels before it publishes a coordinate.  Do not apply a second,
		# contradictory score threshold here: valid small blobs commonly score 3-5.
		if found is None:
			speech.speakMessage("Press Left or Right once to locate the selected blob")
			return True
		x, y, score = found
		MXY(self.windowHandle, x, y).moveTo()
		time.sleep(0.04)
		winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
		# Keep the arrow-selected coordinate in the same, unchanged view.  A tiny
		# vertical movement enters pitch-drag monitoring without jumping to a
		# distant pitch lane; release returns to the exact origin before mouse-up.
		time.sleep(0.1)
		MXY(self.windowHandle, x, y - 2).moveTo()
		self._blobAuditionOrigin = (x, y)
		self._blobAuditionActive = True
		log.info("Melodyne blob audition: mouse down x=%d y=%d score=%d" % (x, y, score))
		speech.speakMessage("Blob held, press F8 to release")
		return True

	def script_escapeBlobAudition(self, gesture):
		if getattr(self,"_pitchHomePending",None):
			self._pitchHomePending=None
			return True
		if getattr(self, "_cutJob", None): self._cutCancel=True
		if self._releaseBlobAudition():
			speech.cancelSpeech()
			speech.speakMessage("Blob released")
			return True
		# This explicit Escape binding bypasses SIBINVDA.script_escape. Reset
		# the VST3 menu's virtual state here before passing the original key on.
		# Keep the standalone path and blob-release priority unchanged.
		if getattr(self, "isVST3", False):
			focused = self.sibi.getFocused()
			if isinstance(focused, MelodyneVST3MenuBar):
				return focused.onEscape()
			if isinstance(focused, MelodyneVST3KeyInfo):
				focused.onEscape()
		gesture.send()
		return True

	def script_createSelectedNoteRange(self, gesture, announce=True):
		"""Create a time range from selected blobs without changing transport or Repeat."""
		if getattr(self, "isVST3", False):
			self._releaseBlobAudition()
			pt=self._melRangePoint(rangeKey=announce)
			if pt is None:
				log.info("Melodyne range skipped: ruler unavailable")
				return False
		else:
			pt=self.sibi.MXY(Pt(self.location.width*7//10,getattr(self,"cycleRulerY",92)))
		shift = winUser.VK_SHIFT
		alt = winUser.VK_MENU
		shiftScan = winUser.user32.MapVirtualKeyW(shift, 0)
		altScan = winUser.user32.MapVirtualKeyW(alt, 0)
		try:
			winUser.keybd_event(shift, shiftScan, 0, 0)
			winUser.keybd_event(alt, altScan, 0, 0)
			pt.moveTo()
			MouseSlowLeftClick()
			time.sleep(0.05)
			MouseSlowLeftClick()
		finally:
			winUser.keybd_event(alt, altScan, winUser.KEYEVENTF_KEYUP, 0)
			winUser.keybd_event(shift, shiftScan, winUser.KEYEVENTF_KEYUP, 0)
		log.info("Melodyne selected-note range: clientPoint=(%d,%d) vst3=%s" % (
			pt.x, pt.y, str(getattr(self, "isVST3", False))))
		if announce:
			speech.cancelSpeech()
			speech.speakMessage("Selected note range ready")
		return True

	def script_prepareSelectedBlob(self, gesture):
		if getattr(self, "isVST3", False):
			if not isinstance(self.sibi.getFocused(), MelodyneMain):
				speech.speakMessage("In Editor, press Shift F8 to fit the pitch range")
				return True
			self._releaseBlobAudition()
			self._trackedSelectedBlob = None
			self._diagnosticBlobFrame = None
			self._blobSelectionGeneration = getattr(self, "_blobSelectionGeneration", 0) + 1
			self._fitViewGeneration = getattr(self, "_fitViewGeneration", 0) + 1
			# Wait for physical Shift/F8 release. Never click with modifiers held.
			core.callLater(50, self._fitVST3PitchView, self._fitViewGeneration, 0)
			return True
		if getattr(self, "isVST3", False) and self._releaseBlobAudition():
			speech.speakMessage("Blob released. Select a note before preparing the view")
			return True
		if getattr(self, "_blobDragActive", False):
			speech.speakMessage("Release Control first")
			return True
		found = getattr(self, "_trackedSelectedBlob", None)
		if found is None:
			MXY(self.windowHandle, 20, 20).moveTo()
			time.sleep(0.1)
			found = self._findSelectedBlob()
			if found is not None:
				self._trackedSelectedBlob = found
				log.info("Melodyne blob prepare: static fallback x=%d y=%d score=%d" % found)
		if found is None:
			speech.speakMessage("Select a blob with left or right first")
			return True
		x, y, score = found
		point = MXY(self.windowHandle, x, y)
		control = winUser.VK_CONTROL
		shift = winUser.VK_SHIFT
		controlScan = winUser.user32.MapVirtualKeyW(control, 0)
		shiftScan = winUser.user32.MapVirtualKeyW(shift, 0)
		try:
			winUser.keybd_event(control, controlScan, 0, 0)
			winUser.keybd_event(shift, shiftScan, 0, 0)
			point.moveTo()
			MouseSlowLeftClick()
			time.sleep(0.05)
			MouseSlowLeftClick()
		finally:
			winUser.keybd_event(shift, shiftScan, winUser.KEYEVENTF_KEYUP, 0)
			winUser.keybd_event(control, controlScan, winUser.KEYEVENTF_KEYUP, 0)
		time.sleep(0.3)
		MXY(self.windowHandle, 20, 20).moveTo()
		time.sleep(0.12)
		centered = self._findSelectedBlob()
		if centered is None:
			self._blobPrepared = False
			speech.speakMessage("Prepared blob center not found")
			log.info("Melodyne blob prepare: zoomed center not found; source x=%d y=%d score=%d" % (x, y, score))
			return True
		self._trackedSelectedBlob = centered
		self._blobPrepared = True
		log.info("Melodyne blob prepare: source x=%d y=%d score=%d centered=(%d,%d,%d)" % (
			x, y, score, centered[0], centered[1], centered[2]))
		if not getattr(self, "_suppressBlobPreparedSpeech", False):
			speech.speakMessage("Blob view prepared")
		return True

	def _fitVST3PitchView(self, generation, attempt):
		"""Fit only vertical pitch range; preserve horizontal time and all notes."""
		if generation != getattr(self, "_fitViewGeneration", 0):
			return
		if (not getattr(self, "isVST3", False)
			or api.getFocusObject().windowHandle != self.windowHandle
			or not isinstance(self.sibi.getFocused(), MelodyneMain)):
			return
		# Record which physical state blocked the request, without changing it.
		blockedKeys = [name for k, name in ((0x10, "Shift"), (0x11, "Control"),
			(0x12, "Alt"), (0x77, "F8"), (0x01, "Left mouse"))
			if ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000]
		if blockedKeys:
			if attempt == 0 or attempt == 40:
				log.info("Melodyne VST3 fit view: waiting attempt=%d blockedKeys=%r" % (attempt, blockedKeys))
			if attempt < 40:
				core.callLater(50, self._fitVST3PitchView, generation, attempt + 1)
			else:
				speech.speakMessage("View unchanged. Still detected as held: %s. Release, then try Shift F8 again" % ", ".join(blockedKeys))
			return
		width, height = self.location.width, self.location.height
		if width < 400 or height < 300:
			return
		# Locate a long, neutral dark thumb within the right-hand scrollbar.
		# Reject missing/ambiguous geometry instead of clicking a fixed Y value.
		runs = []
		start = None
		for y in range(125, height - 50):
			votes = 0
			for x in (width - 14, width - 13, width - 12):
				color = sibiac.PixelColor(self.windowHandle, c_int(x), c_int(y))
				rgb = (color & 255, (color >> 8) & 255, (color >> 16) & 255)
				votes += int(65 <= min(rgb) and max(rgb) <= 150 and max(rgb) - min(rgb) <= 8)
			if votes >= 2:
				if start is None:
					start = y
			elif start is not None:
				if y - start >= 20:
					runs.append((start, y - 1))
				start = None
		# A run touching the scan boundary is not a verified complete thumb.
		runs = [r for r in runs if r[0] > 125]
		if len(runs) != 1:
			log.info("Melodyne VST3 fit view: scrollbar not verified; runs=%r" % (runs,))
			speech.speakMessage("Pitch scrollbar not detected. View unchanged")
			return
		x, y = width - 13, sum(runs[0]) // 2
		self._trackedSelectedBlob = None
		self._diagnosticBlobFrame = None
		self._blobSelectionGeneration = getattr(self, "_blobSelectionGeneration", 0) + 1
		MXY(self.windowHandle, x, y).leftDblClick()
		log.info("Melodyne VST3 fit view: vertical scroller double-click x=%d y=%d; bounds=%r" % (x, y, runs[0]))
		speech.speakMessage("Pitch view fit requested. Press Left or Right to locate a note again")

	def _findSelectedBlob(self):
		"""Return the visual centre of the densely filled, selected Melodyne blob."""
		width = self.location.width
		height = self.location.height
		# Melodyne's note grid begins after the left tuning/pitch panels.  Scan at
		# two-pixel resolution; selected notes have a dense dark-red fill, whereas
		# unselected notes only have a thin red outline.
		left = width * 47 // 100
		if getattr(self,"isVST3",False):
			layout=self._cutLayout()
			if not layout:return None
			left=layout[1]+1
		right = width - 24
		top = 150
		bottom = height - 32
		captureWidth = right - left + 1
		captureHeight = bottom - top + 1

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

		# PixelColor is convenient for a handful of control points but thousands
		# of calls are slow. Capture the editor region once and scan its memory.
		user32 = ctypes.windll.user32
		gdi32 = ctypes.windll.gdi32
		windowDC = user32.GetDC(self.windowHandle)
		memoryDC = gdi32.CreateCompatibleDC(windowDC)
		bitmap = gdi32.CreateCompatibleBitmap(windowDC, captureWidth, captureHeight)
		oldBitmap = gdi32.SelectObject(memoryDC, bitmap)
		pixels = (ctypes.c_ubyte * (captureWidth * captureHeight * 4))()
		try:
			if not gdi32.BitBlt(memoryDC, 0, 0, captureWidth, captureHeight,
					windowDC, left, top, 0x00CC0020):
				return None
			info = BITMAPINFO()
			info.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
			info.bmiHeader.biWidth = captureWidth
			info.bmiHeader.biHeight = -captureHeight
			info.bmiHeader.biPlanes = 1
			info.bmiHeader.biBitCount = 32
			info.bmiHeader.biCompression = 0
			if not gdi32.GetDIBits(memoryDC, bitmap, 0, captureHeight,
					ctypes.byref(pixels), ctypes.byref(info), 0):
				return None
		finally:
			gdi32.SelectObject(memoryDC, oldBitmap)
			gdi32.DeleteObject(bitmap)
			gdi32.DeleteDC(memoryDC)
			user32.ReleaseDC(self.windowHandle, windowDC)

		columns = []
		pointsByColumn = {}
		# SIBI's logical editor boundary is slightly left of Melodyne's actual
		# note canvas in the VST3 window.  Stay well inside the note canvas so a
		# dense pitch-scale line can never be returned as a blob.
		for x in range(left + 64, right, 2):
			points = []
			for y in range(top, bottom, 2):
				offset = (((y - top) * captureWidth) + (x - left)) * 4
				b = pixels[offset]
				g = pixels[offset + 1]
				r = pixels[offset + 2]
				if r >= 65 and g < 105 and r > g * 1.6 and r > b * 1.12:
					points.append(y)
			pointsByColumn[x] = points
			columns.append(x)
		best = None
		# A selected blob produces several adjacent dense columns.  A rolling
		# window prevents a single waveform/outline pixel from winning.
		for i, x in enumerate(columns):
			windowColumns = columns[i:i + 6]
			score = sum(len(pointsByColumn[c]) for c in windowColumns)
			if best is None or score > best[0]:
				best = (score, windowColumns)
		if best is None or best[0] < 18:
			return None
		xs = []
		ys = []
		for x in best[1]:
			for y in pointsByColumn[x]:
				xs.append(x)
				ys.append(y)
		if not ys:
			return None
		return (sum(xs) // len(xs), sum(ys) // len(ys), best[0])

	def _captureBlobGrid(self):
		left = self.location.width * 47 // 100
		top = 150
		if getattr(self, "isVST3", False):
			layout=self._cutLayout()
			if not layout:return None
			left,top=max(32,layout[1]-9),115
		width=self.location.width-24-left
		height=self.location.height-32-top
		frame=self._melBitmap(left,top,width,height)
		if self.location.width!=width+24+left or self.location.height!=height+32+top:return None
		return frame

	def _melBitmap(self,left,top,width,height):
		if width <= 0 or height <= 0:
			return None
		class BIH(ctypes.Structure):
			_fields_ = [("size", ctypes.c_uint32), ("width", ctypes.c_int32),
				("height", ctypes.c_int32), ("planes", ctypes.c_uint16),
				("bits", ctypes.c_uint16), ("compression", ctypes.c_uint32),
				("imageSize", ctypes.c_uint32), ("xppm", ctypes.c_int32),
				("yppm", ctypes.c_int32), ("used", ctypes.c_uint32),
				("important", ctypes.c_uint32)]
		class BI(ctypes.Structure):
			_fields_ = [("header", BIH), ("colors", ctypes.c_uint32 * 3)]
		u32 = ctypes.windll.user32
		g32 = ctypes.windll.gdi32
		wdc = u32.GetDC(self.windowHandle)
		mdc = g32.CreateCompatibleDC(wdc)
		bmp = g32.CreateCompatibleBitmap(wdc, width, height)
		old = g32.SelectObject(mdc, bmp)
		buf = (ctypes.c_ubyte * (width * height * 4))()
		try:
			if not g32.BitBlt(mdc, 0, 0, width, height, wdc, left, top, 0x00CC0020):
				return None
			info = BI()
			info.header.size = ctypes.sizeof(BIH)
			info.header.width = width
			info.header.height = -height
			info.header.planes = 1
			info.header.bits = 32
			if g32.GetDIBits(mdc, bmp, 0, height, ctypes.byref(buf), ctypes.byref(info), 0)!=height:
				return None
			return (left, top, width, height, bytes(buf))
		finally:
			g32.SelectObject(mdc, old)
			g32.DeleteObject(bmp)
			g32.DeleteDC(mdc)
			u32.ReleaseDC(self.windowHandle, wdc)

	def _finishBlobSelectionTracking(self, generation):
		if generation != getattr(self, "_blobSelectionGeneration", 0):
			return
		before = getattr(self, "_blobSelectionBefore", None)
		self._blobSelectionBefore = None
		after = self._captureBlobGrid()
		if before is None or after is None or before[:4] != after[:4]:
			self._trackedSelectedBlob = None
			return
		left, top, width, height, oldPixels = before
		newPixels = after[4]
		class CursorPoint(ctypes.Structure):
			_fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
		cursor = CursorPoint()
		ctypes.windll.user32.GetCursorPos(ctypes.byref(cursor))
		ctypes.windll.user32.ScreenToClient(self.windowHandle, ctypes.byref(cursor))
		points = []
		for ry in range(0, height, 2):
			for rx in range(0, width, 2):
				# Melodyne paints an animated blue halo around the mouse. It was the
				# exact source of the false blob coordinates, so mask it generously.
				if abs((left + rx) - cursor.x) < 120 and abs((top + ry) - cursor.y) < 120:
					continue
				i = (ry * width + rx) * 4
				ob, og, or_ = oldPixels[i], oldPixels[i + 1], oldPixels[i + 2]
				nb, ng, nr = newPixels[i], newPixels[i + 1], newPixels[i + 2]
				# Newly selected blob pixels become substantially darker and retain
				# Melodyne's red/purple hue. Old deselected pixels become lighter.
				if (ob + og + or_) - (nb + ng + nr) > 55 and nr > 45 and nr > ng * 1.25:
					points.append((left + rx, top + ry))
		if len(points) < 3:
			log.info("Melodyne blob tracking: retaining last reliable point; change points=%d" % len(points))
			return
		# Use the densest horizontal band so unrelated repainting cannot pull the
		# centre toward another note.
		bestX = max((x for x, y in points), key=lambda x: sum(1 for px, py in points if abs(px - x) <= 10))
		cluster = [(x, y) for x, y in points if abs(x - bestX) <= 12]
		x = sum(p[0] for p in cluster) // len(cluster)
		y = sum(p[1] for p in cluster) // len(cluster)
		self._trackedSelectedBlob = (x, y, len(cluster))
		# Inspector text changes with the selected blob. TextOutBox deliberately
		# caches display-model/OCR output, so invalidate it on every new selection.
		for controlName in ("tool_edit", "tool_edit2"):
			control = getattr(self.sibi, controlName, None)
			if control is not None and getattr(control, "box", None) is not None:
				control.box.invalidate()
		log.info("Melodyne blob tracking: selected x=%d y=%d points=%d" % (x, y, len(cluster)))

	@staticmethod
	def _diagnosticBlobComponent(points):
		"""Reject ambiguous changes; find a 2-D component, not an X-only band."""
		remaining = set(points)
		if len(remaining) > 5000:
			return None
		groups = []
		while remaining:
			seed = remaining.pop(); group = [seed]; todo = [seed]
			while todo:
				x, y = todo.pop()
				for dx in (-2, 0, 2):
					for dy in (-2, 0, 2):
						p = (x + dx, y + dy)
						if p in remaining:
							remaining.remove(p); todo.append(p); group.append(p)
			if len(group) >= 3:
				groups.append(group)
		groups.sort(key=len, reverse=True)
		if not groups or (len(groups) > 1 and len(groups[1]) * 2 >= len(groups[0])):
			return None
		group = groups[0]
		cx = sum(x for x,y in group) / len(group)
		cy = sum(y for x,y in group) / len(group)
		# Return an actual changed pixel rather than a centroid in empty space.
		x,y = min(group, key=lambda p:(p[0]-cx)**2 + (p[1]-cy)**2)
		return x,y,len(group)

	def _recoverSelectedBody(self,points,frame):
		# Use full-resolution, four-connected changed fill only. No joining
		# across an empty column, diagonal contact or adjacent selected notes.
		if not 32<=len(points)<=1600:return None
		remaining=set(points)
		main=[]
		while remaining:
			stack=[remaining.pop()]; group=[]
			while stack:
				x,y=stack.pop(); group.append((x,y))
				for q in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
					if q in remaining:remaining.remove(q);stack.append(q)
			if len(group)>len(main):main=group
		if len(main)<max(32,.85*len(points)):return None
		xs,ys=zip(*main)
		if max(xs)-min(xs)>180 or max(ys)-min(ys)>60:return None
		cx=sum(xs)/len(xs);cy=sum(ys)/len(ys)
		fill=set(main)
		for x,y in sorted(main,key=lambda q:((q[0]-cx)**2+(q[1]-cy)**2,q))[:80]:
			if sum((i,j) in fill for i in range(x-3,x+4) for j in range(y-3,y+4))<28:continue
			if not self._cutBody(frame,x,y):continue
			lo,hi=self._cutLimits(frame,x,y)
			if lo+2<=x<=hi-2:return x,y,len(main)
		return None

	@staticmethod
	def _diagnosticFrameBMP(frame):
		"""Encode the existing client-area BGRA capture without extra UI input."""
		import struct
		left, top, width, height, pixels = frame
		if width <= 0 or height <= 0 or len(pixels) != width * height * 4:
			raise ValueError("Invalid diagnostic frame")
		# A negative DIB height preserves the capture's top-to-bottom row order.
		return (struct.pack("<2sIHHI", b"BM", 54 + len(pixels), 0, 0, 54)
			+ struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0,
				len(pixels), 0, 0, 0, 0) + pixels)

	def _saveLocateFailure(self, reason, before, after, **details):
		"""Only editor-grid frames, never the desktop. No UI calls in worker."""
		if not _diagEnabled():return
		if not getattr(self,"isVST3",False):return
		try:
			import queue, threading, time
			cls=type(self)
			# NVDA dispatches producers on its main thread. Bound pending memory.
			if "_locateHistoryQueue" not in cls.__dict__:
				cls._locateHistoryQueue=queue.Queue(maxsize=3)
				cls._locateHistoryLock=threading.Lock()
			q,lock=cls._locateHistoryQueue,cls._locateHistoryLock
			meta=dict(reason=reason,stamp=time.time_ns(),generation=getattr(self,"_blobSelectionGeneration",0),**details)
			images=[]
			for name,f in (("before",before),("after",after)):
				if not f:continue
				meta[name]=f[:4]
				if f[0]>=32 and f[1]>=115 and len(f[4])==4*f[2]*f[3] and len(f[4])<=24000000:
					images.append((name,f))
			encode=self._diagnosticFrameBMP
			def write(item):
				import tempfile,os,re,zipfile,json
				m,frames=item
				folder=os.path.join(_diagRoot(),"sibiac-melodyne-location-failures")
				os.makedirs(folder,exist_ok=True)
				with tempfile.NamedTemporaryFile(dir=folder,suffix=".part",delete=False) as stream:
					tmp=stream.name
				try:
					with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as z:
						z.writestr("location.json",json.dumps(m))
						for name,f in frames:z.writestr(name+".bmp",encode(f))
					kind="selection" if m["reason"] in ("large_change","ambiguous","capture_or_geometry") else "hold"
					dest=os.path.join(folder,kind+"-%d.zip"%m["stamp"])
					os.replace(tmp,dest)
					log.info("Melodyne location history %s %s",m["reason"],dest)
					names=sorted(n for n in os.listdir(folder) if re.fullmatch(kind+r"-[0-9]{19}\.zip",n))
					for n in names[:-6]:os.remove(os.path.join(folder,n))
				finally:
					if os.path.exists(tmp):os.remove(tmp)
			def drain():
				while True:
					with lock:
						try:item=q.get_nowait()
						except queue.Empty:
							cls._locateHistoryRunning=False
							return
					try:write(item)
					except Exception:log.exception("Melodyne location history write failed")
					finally:q.task_done()
			with lock:
				if q.full():
					log.info("Melodyne location history busy, skipped %s",reason)
					return
				q.put_nowait((meta,images))
				if not getattr(cls,"_locateHistoryRunning",False):
					cls._locateHistoryRunning=True
					try:threading.Thread(target=drain,daemon=True).start()
					except Exception:
						cls._locateHistoryRunning=False
						raise
		except Exception:log.exception("Melodyne location history unavailable")


	def _saveDiagnosticBlobFrames(self, generation, before, after, bounds):
		"""Keep a bounded four-slot local record, never a desktop screenshot."""
		if not _diagEnabled():return
		if not getattr(self, "isVST3", False):
			return
		import os
		import tempfile
		import json
		try:
			folder = os.path.join(_diagRoot(), "sibiac-melodyne-cycle-diagnostic")
			os.makedirs(folder, exist_ok=True)
			sequence = getattr(self, "_diagnosticImageSequence", 0) + 1
			self._diagnosticImageSequence = sequence
			prefix = os.path.join(folder, "pair-%d" % ((sequence - 1) % 4))
			for name, frame in (("before", before), ("after", after)):
				with open(prefix + "-" + name + ".bmp", "wb") as stream:
					stream.write(self._diagnosticFrameBMP(frame))
			with open(prefix + ".json", "w", encoding="utf-8") as stream:
				json.dump({"time": time.time(), "generation": generation,
					"region": after[:4], "changedBoundsLocal": bounds,
					"gesture": getattr(self, "_diagnosticSelectionKey", "unknown")}, stream)
			log.info("Melodyne VST3 diagnostic images: %s; no mouse input" % prefix)
		except Exception:
			# A failed image write must not interrupt native note navigation.
			log.exception("Melodyne VST3 diagnostic image save failed")

	def _thinSelectionProof(self,before,after,found):
		x,y,n=found
		l,t,w,h,p=after
		if not (n>=12 and l+4<=x<l+w-4 and t+4<=y<t+h-4 and self._cutBody(after,x,y)):return False
		old=before[4]
		# A curved boundary can leave the centre row too short. Require a
		# connected patch across the anchor and independently changed rows.
		# Never bridge a background column or an unchanged separator.
		lo,hi=self._cutLimits(after,x,y)
		if n<=48 and hi-lo<6:
			rows=[]
			for dy in range(-2,3):
				fill=change=0
				for dx in range(-3,4):
					i=4*((y-t+dy)*w+x-l+dx)
					b,g,r=p[i:i+3]
					if r>100 and r-g>75 and g<110:
						fill|=1<<(dx+3)
						if sum(old[i:i+3])-r-g-b>55:change|=1<<(dx+3)
				rows.append((fill,change))
			if (rows[2][0]==127 and rows[2][1]&8
				and all(fill&28==28 for fill,change in rows[1:4])
				and any(rows[k][1]==rows[k+1][1]==127 for k in range(4))
				and sum(bin(change).count("1") for fill,change in rows)>=22):
				return True

		outer={-2,2}
		for dy in range(-2,3):
			for dx in range(-2,3):
				i=4*((y-t+dy)*w+x-l+dx)
				b,g,r=p[i:i+3]
				ob,og,orr=old[i:i+3]
				delta=ob+og+orr-b-g-r
				if dx==0:
					if not (orr>r and ob-b>75 and delta>120 and r>g+35 and b<60):return False
				elif not (r>120 and r-g>75 and r-b>75 and delta>120):
					if abs(dx)==1:return False
					outer.discard(dx)
		return bool(outer)


	def _finishDiagnosticBlobSelection(self, generation, before):
		if generation != getattr(self, "_blobSelectionGeneration", 0):
			return
		self._trackedSelectedBlob = None
		self._diagnosticBlobFrame = None
		after = self._captureBlobGrid()
		if not before or not after or before[:4] != after[:4]:
			self._saveLocateFailure("capture_or_geometry",before,after)
			log.info("Melodyne VST3 diagnostic: capture unavailable or geometry changed; before=%r after=%r" % (before[:4] if before else None, after[:4] if after else None))
			return
		left,top,width,height,old = before
		new = after[4]; points = []
		# Count ALL RGB changes at full resolution separately from the selected
		# note heuristic. Tiny notes can fall between the two-pixel samples.
		# No raw images or unrelated window contents are written to the log.
		full=[]
		changed = darker = lighter = qualifying = 0
		bounds = [width, height, -1, -1]
		maxDelta = 0
		# Compare unchanged rows in native bytes code before entering Python's
		# pixel loop. Full-window Python scans delayed NVDA's main thread.
		changedRows = []
		stride = width * 4
		for ry in range(height):
			start = ry * stride
			if old[start:start+stride] == new[start:start+stride]:
				continue
			changedRows.append(ry)
			for rx in range(width):
				i = (ry * width + rx) * 4
				if old[i:i+3] == new[i:i+3]:
					continue
				ob, og, orr = old[i:i+3]; nb, ng, nr = new[i:i+3]
				delta = max(abs(ob-nb), abs(og-ng), abs(orr-nr))
				maxDelta = max(maxDelta, delta)
				if delta > 12:
					changed += 1
					bounds = [min(bounds[0],rx), min(bounds[1],ry), max(bounds[2],rx), max(bounds[3],ry)]
					brightness = ob + og + orr - nb - ng - nr
					darker += int(brightness > 55)
					lighter += int(brightness < -55)
					if brightness > 55 and nr > 45 and nr > ng * 1.25:
						qualifying+=1
						if qualifying<=1600:full.append((left+rx,top+ry))
		log.info("Melodyne VST3 diagnostic RGB: changed=%d darker=%d lighter=%d qualifyingFull=%d maxDelta=%d localBounds=%r" % (changed,darker,lighter,qualifying,maxDelta,bounds if changed else None))
		self._saveDiagnosticBlobFrames(generation, before, after, bounds if changed else None)
		for ry in changedRows:
			if ry % 2:
				continue
			for rx in range(0,width,2):
				i=(ry*width+rx)*4
				ob,og,orr=old[i:i+3]; nb,ng,nr=new[i:i+3]
				if ob+og+orr-nb-ng-nr > 55 and nr > 45 and nr > ng*1.25:
					points.append((left+rx,top+ry))
		# Large redraws/scrolls are not evidence of a single selection change.
		found = self._diagnosticBlobComponent(points) if changed <= 5000 else None
		if not found and changed<=5000 and qualifying<=1600 and lighter>=12:
			found=self._recoverSelectedBody(full,after)
			log.info("Melodyne full selection pixels=%d recovered=%r",qualifying,found)
		self._timeWitness=None
		if (getattr(self,"_timeToolPressCount",0) in (1,3) and 32<=qualifying<=1600 and changed<=5000 and lighter>=12
			and (not found or found[2]<32) and hasattr(self,"_timeDense")):
			dense=self._timeDense(full,after)
			if dense:
				self._timeWitness=(generation,after,dense)
				log.info("Melodyne Time dense anchor=%s",dense)
		self._nativeTrace=None
		if qualifying<=180 and (not found or found[2]<=12):
			native=self._cutTraceSelection(before,after,full,lighter,changed)
			if native:
				if not found:found=native
				elif (not self._nativeTrace[2][0]<=found[0]<=self._nativeTrace[2][1]
					or abs(found[1]-native[1])>3 or self._cutBody(after,*found[:2])
					or self._cutSmallSpan(after,*found[:2]) or self._cutNativeCore(after,*found[:2])):
					self._nativeTrace=None
				if self._nativeTrace:log.info("Melodyne native arrow full-resolution point=%r span=%r",found,self._nativeTrace[2])
		# A native formant selection can paint a second short flat strip at the
		# same time position. Do not merge two blobs or click the strip.
		key=getattr(self,"_diagnosticSelectionKey",None)
		if (not found and key in ("leftArrow","rightArrow") and 12<=lighter and changed<=5000
			and 32<=qualifying<=1600 and getattr(getattr(self.sibi,"tools",None),"command_active",None) in (2,5)):
			xs,ys=zip(*full)
			span=max(xs)-min(xs)+1
			patchHeight=max(ys)-min(ys)+1
			if self.sibi.tools.command_active==5 and 12<=span<=48 and 18<=patchHeight<=54:
				rows=sorted(set(ys))
				gaps=[(a,b) for a,b in zip(rows,rows[1:]) if b-a>=4]
				if len(gaps)==1:
					end,start=gaps[0]
					body=[q for q in full if q[1]<=end]
					strip=[q for q in full if q[1]>=start]
					if len(body)<len(strip):body,strip=strip,body
					from collections import Counter
					counts=Counter(y for x,y in strip)
					dense=[q for q in strip if counts[q[1]]>=4]
					if dense and len(strip)-len(dense)<=5:strip=dense
					bx,by=zip(*body)
					sx,sy=zip(*strip)
					if (12<=max(by)-min(by)<=24 and 4<=max(sy)-min(sy)<=6
						and len(strip)>=(max(sy)-min(sy)+1)*span*.70
						and abs(min(sx)-min(bx))<=4 and abs(max(sx)-max(bx))<=4):
						found=self._recoverSelectedBody(body,after)
			elif self.sibi.tools.command_active==2 and 12<=span<=40 and patchHeight==3 and min(ys)>top+8 and max(ys)<top+height-8 and 1200<changed<=5000:
				# Thin selection after leaving a much wider note. Require a
				# contiguous centre and a separate fading selection on the source side.
				mid=min(ys)+1
				if all((x,mid) in full for x in range(min(xs),max(xs)+1)):
					faded=0
					for col in (range(min(xs)-1,max(left-1,min(xs)-301),-1) if key=="rightArrow"
							else range(max(xs)+1,min(left+width,max(xs)+301))):
						i=4*((mid-top)*width+col-left)
						if old[i+2]>95 and old[i+2]-old[i+1]>65 and sum(new[i:i+3])-sum(old[i:i+3])>55:
							faded+=1
							if faded>=12:
								found=self._cutTraceSelection(before,after,full,lighter,changed,True)
								break
			if found:log.info("Melodyne native selection recovery point=%r",found)
		self._trackedSelectedBlob = found
		self._nativeArrowPoint=(generation,found) if found and changed<=5000 and lighter>=12 else None
		if found:
			self._diagnosticBlobFrame = after
			self._thinProof=None
			if changed<=5000 and lighter>=12 and self._thinSelectionProof(before,after,found):
				self._thinProof=(generation,found)
		elif changed:
			self._saveLocateFailure("large_change" if changed>5000 else "ambiguous",before,after,
				changed=changed,darker=darker,lighter=lighter,qualifying=qualifying,bounds=bounds,
				tool=getattr(getattr(self.sibi,"tools",None),"command_active",None),
				direction=getattr(self,"_diagnosticSelectionKey","") if getattr(self,"_diagnosticSelectionKey","") in ("leftArrow","rightArrow") else None)
		log.info("Melodyne VST3 diagnostic: region=%r changes=%d candidate=%r; no mouse input" % (after[:4],len(points),found))
		for name in ("tool_edit", "tool_edit2"):
			control = getattr(self.sibi,name,None)
			if control is not None and getattr(control,"box",None) is not None:
				control.box.invalidate()

	def _trackBlobSelection(self, gesture):
		if getattr(self, "isVST3", False):
			self._vst3SplitPosition = None
			if getattr(self, "_blobAuditionActive", False) or getattr(self, "_blobDragActive", False):
				speech.speakMessage("Release the mouse hold before selecting another note.")
				return True
			self._trackedSelectedBlob = None
			self._diagnosticBlobFrame = None
			self._toolReturn=None
			self._nativeTrace=None
			self._blobSelectionGeneration = getattr(self,"_blobSelectionGeneration",0)+1
			generation = self._blobSelectionGeneration
			if getattr(self,"_melPausedNav",False):return self._melPauseArrow(gesture)
			self._melSource("note")
			self._melRetryView=None
			self._melPlaySelection=not getattr(self,"_melPendingPage",None)
			self._melPendingPage=None
			self._diagnosticSelectionKey = getattr(gesture, "mainKeyName", "unknown")
			if getattr(self, "_locateViewNeedsBlobAnchor", False):
				self._locateViewNeedsBlobAnchor = False
				visible = self._findSelectedBlob()
				if visible is not None:
					x, y, score = visible
					MXY(self.windowHandle, x, y).leftClick()
					self._trackedSelectedBlob = visible
					log.info("Melodyne blob navigation: re-anchored visible blob=(%d,%d) score=%d" %
						(x, y, score))
					core.callLater(100, gesture.send)
					return True
				log.info("Melodyne blob navigation: no visible re-anchor candidate; native arrow sent")
			before = self._captureBlobGrid()
			gesture.send()
			core.callLater(250,self._finishDiagnosticBlobSelection,generation,before)
			return True
		if getattr(self, "_blobSelectionBefore", None) is None:
			# Keep Melodyne's animated cursor halo completely outside the Note
			# Editor before comparing selection frames.
			MXY(self.windowHandle, 20, 20).moveTo()
			time.sleep(0.09)
			if not getattr(self, "_blobViewFitted", False):
				# Melodyne does not necessarily scroll a keyboard-selected note into
				# view. Officially, double-clicking both scrollers fits all blobs.
				width = self.location.width
				height = self.location.height
				MXY(self.windowHandle, width * 72 // 100, height - 11).leftDblClick()
				time.sleep(0.12)
				MXY(self.windowHandle, width - 12, (150 + height - 32) // 2).leftDblClick()
				time.sleep(0.18)
				MXY(self.windowHandle, 20, 20).moveTo()
				time.sleep(0.09)
				self._blobViewFitted = True
				self._trackedSelectedBlob = None
			self._blobSelectionBefore = self._captureBlobGrid()
		gesture.send()
		self._blobSelectionGeneration = getattr(self, "_blobSelectionGeneration", 0) + 1
		core.callLater(140, self._finishBlobSelectionTracking, self._blobSelectionGeneration)
		return True

	def script_selectBlobLeft(self, gesture):
		# Left/Right are global NVDA gestures on this overlay, but blob selection
		# belongs only to the virtual Editor control.  Let SIBIAC dispatch arrows
		# normally while Top menu, Editing tools, or an edit field has focus.
		focused = self.sibi.getFocused()
		if focused is self.sibi.tools.ctrl[0] and getattr(self, "isVST3", False):
			return self._cycleVST3PrimaryTool(-1)
		if not isinstance(focused, MelodyneMain):
			super(Melodyne, self).script_left(gesture)
			return True
		return self._trackBlobSelection(gesture)

	def script_selectBlobRight(self, gesture):
		focused = self.sibi.getFocused()
		if focused is self.sibi.tools.ctrl[0] and getattr(self, "isVST3", False):
			return self._cycleVST3PrimaryTool(1)
		if not isinstance(focused, MelodyneMain):
			super(Melodyne, self).script_right(gesture)
			return True
		return self._trackBlobSelection(gesture)

	def _cycleVST3PrimaryTool(self, direction):
		"""Switch VST3 primary tools with Melodyne's native F1-F6 commands."""
		self._releaseBlobAudition()
		self._separationToolGeneration = getattr(self, "_separationToolGeneration", 0) + 1
		keyByName = {
			"Main": "f1", "Pitch": "f2", "Formant": "f3",
			"Amplitude": "f4", "Time": "f5", "Note separation": "f6",
		}
		available = [(i, ctrl.name, keyByName[ctrl.name])
			for i, ctrl in enumerate(self.sibi.tools.ctrl)
			if getattr(ctrl, "name", None) in keyByName]
		if not available:
			return True
		current = getattr(self.sibi.tools, "command_active", available[0][0])
		position = next((n for n, item in enumerate(available) if item[0] == current), 0)
		position = (position + direction) % len(available)
		index, name, key = available[position]
		keyboardHandler.KeyboardInputGesture.fromName(key).send()
		self.sibi.tools.command_active = index
		self.sibi.tools.last_active = index
		speech.cancelSpeech()
		speech.speakMessage(name)
		log.info("Melodyne VST3 overlay: native tool %s via %s index=%d" % (name, key, index))
		return True

	def script_reportSelectedBlob(self, gesture):
		found = self._findSelectedBlob()
		if found is None:
			speech.speakMessage("Selected blob not found")
			log.info("Melodyne blob diagnostic: not found")
			return True
		x, y, score = found
		speech.speakMessage("Selected blob found")
		log.info("Melodyne blob diagnostic: x=%d y=%d score=%d location=(%d,%d,%d,%d)" % (
			x, y, score, self.location.left, self.location.top,
			self.location.width, self.location.height))
		return True
	
	__gestures = {
		"kb:f1": "activateMainTool",
		"kb:f2": "speakTool",
		"kb:f3": "speakTool",
		"kb:f4": "speakTool",
		"kb:f5": "speakTool",
		"kb:control+space": "melPause",
		"kb:space": "editorSpace",
		"kb:alt+space": "locateTransport",
		"kb:control+shift+p": "reportPitchInspectorGeometry",
		"kb:f8": "toggleBlobAudition",
		"kb:control+f8": "createSelectedNoteRange",
		"kb:shift+f8": "precisionMode",
		"kb:escape": "escapeBlobAudition",
		"kb:leftArrow": "selectBlobLeft",
		"kb:rightArrow": "selectBlobRight",
		"kb:control+leftArrow": "blobDragDisabled",
		"kb:control+rightArrow": "blobDragDisabled",
		"kb:control+upArrow": "nativePitchGesture",
		"kb:control+downArrow": "nativePitchGesture",
		"kb:control+alt+upArrow": "nativePitchGesture",
		"kb:control+alt+downArrow": "nativePitchGesture",
		"kb:numpadAdd": "blobDragFaster",
		"kb:numpadSubtract": "blobDragSlower",
		"kb:numpadPlus": "blobDragFaster",
		"kb:numpadMinus": "blobDragSlower",
		"kb:numLock+numpadPlus": "blobDragFaster",
		"kb:numLock+numpadMinus": "blobDragSlower",
		"kb:control+b": "reportSelectedBlob",
	}
		
class MelodyneCombo(Label):
	"""
	It displays GNWindowMenu, but it does not move system focus there. The position is dynamic
	Arrows work there
	"""
	def __init__(self, name, sibi, box_left_top, box_right_bottom,
				 disabled_color, enabled_color, list_active_color, list_inactive_color, opt = None, getShift = None ):
		super(MelodyneCombo,self).__init__(name, sibi, box_left_top, box_right_bottom, opt, getShift)
		# self.type = "Combo"
		self.opt.add('dynamic_text')
		self.disabled_colors = Color2Tuple(disabled_color)
		self.enabled_colors = Color2Tuple(enabled_color)
		self.list_active_colors = Color2Tuple(list_active_color)
		self.list_inactive_colors = Color2Tuple(list_inactive_color)
		self.list_colors = self.list_active_colors + self.list_inactive_colors
		self.list_pt = XY(self.box.left, self.box.top + (self.box.bottom - self.box.top)//2)
		self.list_hwnd = None
		self.getShift = getShift
		self.list_item = TextBox(self.sibi.hwnd, 0, 0) # hash holder, real one will be self.list_hwnd with dynamic coordinates
		if getShift is None:
			self.getShift = lambda : (0, 0)
		

	def _isEnabled(self):
		dx,dy = self.getShift()
		if self.disabled_colors is None:
			return (dx, dy)
		i = FindNearestColor(self.sibi.hwnd, self.box.left + dx, self.box.top + dy, self.disabled_colors + self.enabled_colors + self.list_colors)
		if i < len(self.disabled_colors):
			return None
		return (dx, dy)
	
	def _isOpen(self, shift):
		dx,dy = shift
		self.list_hwnd = WindowFromPoint(self.sibi.hwnd, self.list_pt.x + dx, self.list_pt.y + dy)
		#self.list_up, self.list_down = FindInYRange(self.sibi.hwnd, self.list_right_pt.x + dx, self.list_right_pt.y + dy,
		#											self.not_list_colors, self.list_colors)
		if not self.list_hwnd or self.list_hwnd == self.sibi.hwnd:
			self.list_hwnd = None
		return self.list_hwnd is not None

	def _getListItemText(self):
		r = RECT()
		user32.GetClientRect(self.list_hwnd, byref(r))
		sel_y = FindInYDown(self.list_hwnd, r.right - 2, 1, self.list_inactive_colors, self.list_active_colors)
		if sel_y < 1: # assume the first is selected
			sel_y = 1
		else:
			sel_y += 1
		sel_h = FindInYDown(self.list_hwnd, r.right - 2, sel_y, self.list_active_colors, self.list_inactive_colors) # note reverset bg/fg
		if sel_h < 5:
			return ""
		# Fill the box
		self.list_item.hwnd = self.list_hwnd
		self.list_item.left = 15 # currently selected item is marked at the beginning
		self.list_item.top = sel_y
		self.list_item.right = r.right - 2
		self.list_item.bottom = sel_y + sel_h - 1
		return self.list_item.getText()

	def isFocusable(self):
		shift = self._isEnabled()
		return shift is not None
		
	def getTextInfo(self):
		shift = self._isEnabled()
		if shift is None:
			return (self.type, self.name, "disabled")
		if not self._isOpen(shift):
			return super(MelodyneCombo,self).getTextInfo()
		return (self.type, "list item", self._getListItemText())
		
	def onUp(self):
		return self.onDown()
	
	def onDown(self):
		shift = self._isEnabled()
		if shift is None:
			self.sibi.speakAfter(self.reactionTime())
			return True
		if not self._isOpen(shift):
			self.box.leftClick()
			self.sibi.speakFocusAfter(self.reactionTime())
			return True
		self.sibi.speakAfter(self.reactionTime())
		return False

	def focusLost(self):
		shift = self._isEnabled()
		if shift is None:
			return
		if self._isOpen(shift):
			self.box.leftClick()

	def onEnter(self):
		shift = self._isEnabled()
		if shift is None:
			return True
		if self._isOpen(shift):
			self.sibi.speakFocusAfter(self.reactionTime())
			return False
		self.sibi.speakAfter(self.reactionTime())
		return True
		
	def onEscape(self):
		shift = self._isEnabled()
		if shift is None:
			return True
		if self._isOpen(shift):
			self.sibi.speakFocusAfter(self.reactionTime())
			return False
		return True

class MelodynePopupMenu(Label):
	"""
	It display GNWindowMenu, but it does not move system focus there. The position is dynamic
	Similar to MelodyneCombo, except there is no selection and it is always enabled
	"""
	def __init__(self, name, sibi, box_left_top, box_right_bottom, list_active_color, list_inactive_color, opt = None, getShift = None ):
		super(MelodynePopupMenu,self).__init__(name, sibi, box_left_top, box_right_bottom, opt, getShift)
		# self.type = "Menu"
		self.list_active_colors = Color2Tuple(list_active_color)
		self.list_inactive_colors = Color2Tuple(list_inactive_color)
		self.list_colors = self.list_active_colors + self.list_inactive_colors
		self.list_pt = XY((self.box.left + self.box.right)//2, self.box.bottom + 10)
		self.list_hwnd = None
		self.getShift = getShift
		self.list_item = TextBox(self.sibi.hwnd, 0, 0) # hash holder, real one will be self.list_hwnd with dynamic coordinates
		if getShift is None:
			self.getShift = lambda : (0, 0)
			
	def _isEnabled(self):
		dx,dy = self.getShift()
		return (dx, dy)
	
	def _isOpen(self, shift):
		dx,dy = shift
		self.list_hwnd = WindowFromPoint(self.sibi.hwnd, self.list_pt.x + dx, self.list_pt.y + dy)
		#self.list_up, self.list_down = FindInYRange(self.sibi.hwnd, self.list_right_pt.x + dx, self.list_right_pt.y + dy,
		#											self.not_list_colors, self.list_colors)
		if not self.list_hwnd or self.list_hwnd == self.sibi.hwnd:
			self.list_hwnd = None
		return self.list_hwnd is not None

	def _getListItemText(self):
		r = RECT()
		user32.GetClientRect(self.list_hwnd, byref(r))
		sel_y = FindInYDown(self.list_hwnd, r.right - 2, 1, self.list_inactive_colors, self.list_active_colors)
		if sel_y < 1: # assume the first is selected
			sel_y = 1
		else:
			sel_y += 1
		sel_h = FindInYDown(self.list_hwnd, r.right - 2, sel_y, self.list_active_colors, self.list_inactive_colors) # note reverset bg/fg
		if sel_h < 5:
			return ""
		# Fill the box
		self.list_item.hwnd = self.list_hwnd
		self.list_item.left = 1
		self.list_item.top = sel_y
		self.list_item.right = r.right - 2
		self.list_item.bottom = sel_y + sel_h - 1
		return self.list_item.getText()

	def isFocusable(self):
		shift = self._isEnabled()
		return shift is not None
		
	def getTextInfo(self):
		shift = self._isEnabled()
		if shift is None:
			return (self.type, self.name, "disabled")
		if not self._isOpen(shift):
			return super(MelodynePopupMenu,self).getTextInfo()
		text = self._getListItemText()
		if text == '':
			text = "not selected"
		return (self.type, "list item", text)
		
	def onUp(self):
		return self.onDown()
	
	def onDown(self):
		shift = self._isEnabled()
		if shift is None:
			self.sibi.speakAfter(self.reactionTime())
			return True
		if not self._isOpen(shift):
			self.box.leftClick()
			self.sibi.speakFocusAfter(self.reactionTime())
			return True
		self.sibi.speakAfter(self.reactionTime())
		return False

	def focusLost(self):
		shift = self._isEnabled()
		if shift is None:
			return
		if self._isOpen(shift):
			self.box.leftClick()

	def onEnter(self):
		shift = self._isEnabled()
		if shift is None:
			return True
		if self._isOpen(shift):
			self.sibi.speakFocusAfter(self.reactionTime())
			return False
		self.box.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True
		
	def onEscape(self):
		shift = self._isEnabled()
		if shift is None:
			return True
		if self._isOpen(shift):
			self.sibi.speakFocusAfter(self.reactionTime())
			return False
		return True
		
class MelodyneCorrectPitch(SIBINVDA):
	
	def _get_value(self):
		return "" # it includes all text labels...

	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, self.location.width, self.location.height, None)
		self.sibi.add( Fader("Pitch center", self.sibi, Pt(380, 11), Pt(420, 28), Pt(249, 18), ("dynamic_text", )) )		
		self.sibi.add( Fader("Pitch drift", self.sibi, Pt(377, 36), Pt(423, 51), Pt(254, 45), ("dynamic_text", )) )
		self.sibi.add( CheckBtn("", self.sibi, Pt(21, 69), Pt(173, 82), Pt(15, 77), None, 0xcacaca, 0x0e0e0e, ("dynamic_text",)) )
		self.sibi.add( CheckBtn("Include notes fine-tuned manually", self.sibi, Pt(15, 95), Pt(15, 95), Pt(15, 95), 0xbdbdbd, 0xcacaca, 0x0e0e0e, None) )
		self.sibi.add( Clickable("Ok", self.sibi, Pt(360, 89), Pt(360, 89), ("silent_action",)) )
		self.sibi.cancel = Clickable("Cancel", self.sibi, Pt(268, 93), Pt(268, 93), ("silent_action",))
		self.sibi.add( self.sibi.cancel )

	def script_Close(self, gesture):
		self.sibi.cancel.onEnter()
		return True
	
	__gestures = {
		"kb:escape": "Close",
	}

class MelodyneRadioBtns(Control):
	def __init__(self, name, sibi, btns_pt, btns_labels, colors, help = ''):
		super(MelodyneRadioBtns,self).__init__(name, sibi, None)
		self._btns = []
		for i,pt in enumerate(btns_pt):
			if i >= len(btns_labels):
				break
			self._btns.append( (sibi.MXY(pt), btns_labels[i]) )
		self._btn_colors = Color2Tuple(colors)
		self.help = help
		
	def _getChecked(self):
		for i,btn in enumerate(self._btns):
			if btn[0].FindNearestColor(self._btn_colors) == 1:
				return i, btn[1]
		return None, "Unknown"
		
	def getTextInfo(self):
		i, label = self._getChecked()
		return (self.type, self.name, label)

	def onUp(self):
		i, label = self._getChecked()
		if i is not None:
			if i > 0:
				i -= 1
			else:
				i = len(self._btns) - 1
			self._btns[i][0].leftClick()
		self.speakAfter()
		return True

	def onDown(self):
		i, label = self._getChecked()
		if i is not None:
			if i < len(self._btns) - 1:
				i += 1
			else:
				i = 0
			self._btns[i][0].leftClick()
		self.speakAfter()
		return True

	def onHelp(self, prefix = "", suffix = ""):
		self.speak(prefix + self.help + " Use up and down arrows to change the setting." + suffix)
		return True

class MelodyneQuantizeTime(SIBINVDA):
	
	def _get_value(self):
		return "" # it includes all text labels...

	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, self.location.width, self.location.height, None)
		self.sibi.add( MelodyneRadioBtns("Groove reference", self.sibi,
										 (Pt(19,40), Pt(65,40), Pt(113,40), Pt(160,40), Pt(210,40), Pt(255,40), Pt(307,40), Pt(352,40), Pt(401,40)),
										 ("1/4", "1/4 T", "1/8", "1/8 T", "1/16", "1/16 T", "1/32", "1/32 T", "Auto"),
										 (0xcecece, 0xf9f9f9) ) )
		self.sibi.add( Fader("Intensity", self.sibi, Pt(412, 75), Pt(452, 97), Pt(255, 85), ("dynamic_text", )) )		
		self.sibi.add( CheckBtn("Include notes edited manually", self.sibi, Pt(18, 117), Pt(18, 117), Pt(18, 117), 0xbdbdbd, 0xcacaca, 0x0e0e0e, None) )
		self.sibi.add( Clickable("Ok", self.sibi, Pt(454, 117), Pt(454, 117), ("silent_action",)) )
		self.sibi.cancel = Clickable("Cancel", self.sibi, Pt(363, 116), Pt(363, 116), ("silent_action",))
		self.sibi.add( self.sibi.cancel )

	def script_Close(self, gesture):
		self.sibi.cancel.onEnter()
		return True
	
	__gestures = {
		"kb:escape": "Close",
	}

class MelodyneNoteLeveling(SIBINVDA):
	
	def _get_value(self):
		return "" # it includes all text labels...

	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, self.location.width, self.location.height, None)
		self.sibi.add( Fader("Make quiet notes louder", self.sibi, Pt(82, 51), Pt(130, 68), Pt(125, 40), ("dynamic_text", )) )
		self.sibi.add( Fader("Make loud notes quieter", self.sibi, Pt(291, 51), Pt(352, 68), Pt(340, 40), ("dynamic_text", )) )
		self.sibi.add( Clickable("Ok", self.sibi, Pt(425, 86), Pt(425, 86), ("silent_action",)) )
		self.sibi.cancel = Clickable("Cancel", self.sibi, Pt(334, 86), Pt(334, 86), ("silent_action",))
		self.sibi.add( self.sibi.cancel )

	def script_Close(self, gesture):
		self.sibi.cancel.onEnter()
		return True
	
	__gestures = {
		"kb:escape": "Close",
	}

class MelodyneRadioBtn(CheckBtn):
	def __init__(self, name, sibi, left_top, right_bottom, check_pt, disabled_color, off_color, on_color, opt, getShift = None):
		super(MelodyneRadioBtn,self).__init__( name, sibi, left_top, right_bottom, check_pt, disabled_color, off_color, on_color, opt, getShift )
		self.off_text = "Not selected"
		self.on_text = "Selected"
		
	def isFocusable(self):
		return self.getStateText() != "Disabled"
		
class MelodyneExport(SIBINVDA):
	
	def _get_value(self):
		return "" # it includes all text labels...

	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, self.location.width, self.location.height, None)
		self.sibi.add( MelodyneCombo("Format", self.sibi, Pt(102, 12), Pt(246, 25), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		self.sibi.add( MelodyneCombo("Sample rate", self.sibi, Pt(312, 12), Pt(395, 25), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		self.sibi.add( MelodyneCombo("Bit depth", self.sibi, Pt(422, 12), Pt(502, 25), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )

		self.sibi.add( MelodyneCombo("Range", self.sibi, Pt(102, 35), Pt(278, 49), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		self.sibi.add( MelodyneRadioBtn("", self.sibi, Pt(115, 59), Pt(282, 74), Pt(107, 66), 0xbfbfbf, 0xc1c1c1, 0xffffff, ("dynamic_text",)) )
		self.sibi.add( MelodyneRadioBtn("", self.sibi, Pt(114, 81), Pt(275, 94), Pt(107, 88), 0xbfbfbf, 0xc1c1c1, 0xffffff, ("dynamic_text",)) )
		self.sibi.add( MelodyneRadioBtn("Include tails", self.sibi, Pt(0,0), None, Pt(428, 67), 0xbfbfbf, 0xcacaca, 0x0e0e0e, None) )
		
		self.sibi.add( Clickable("Export", self.sibi, Pt(472, 98), None, ("silent_action",)) )
		self.sibi.cancel = Clickable("Cancel", self.sibi, Pt(357, 96), None, ("silent_action",))	
		self.sibi.add( self.sibi.cancel )

	def script_Close(self, gesture):
		self.sibi.cancel.onEnter()
		return True
	
	__gestures = {
		"kb:escape": "Close",
	}

class MelodyneTextWithBtn(Label):
	def __init__(self, name, sibi, left_top, right_bottom, btn_pt, opt = None, getShift = None):
		super(MelodyneTextWithBtn,self).__init__(name, sibi, left_top, right_bottom, ("dynamic_text",), getShift)
		self.btn = Box(self.sibi.hwnd, sibi.xScale(btn_pt), sibi.yScale(btn_pt), None, None, getShift)
	
	def onEnter(self):
		self.btn.getBox().leftClick()
		return True

class VListOfBoxes(Control):
	"""
	Virtically scrollable list of boxes. Items are separated by bg color (there should be no lines without fg color inside items)
	Scroll bar is used to scroll list when possible.
	"""
	def __init__(self, name, sibi, list_lt, list_rb, list_bg, list_fg, scroll_lt, scroll_rb, scroll_bg, scroll_fg, opt = None, getShift = None):
		super(VListOfBoxes,self).__init__(name, sibi, opt)
		self.type = "Listbox"
		self.list = sibi.Box(list_lt, list_rb, getShift)
		self.list_bg = Color2Tuple(list_bg)
		self.list_fg = Color2Tuple(list_fg)
		lt = sibi.ptScale(scroll_lt)
		rb = sibi.ptScale(scroll_rb)
		self.scroll = ScrollV(sibi.hwnd, lt.x, lt.y, rb.x, rb.y, scroll_bg, scroll_fg, getShift)
				
		self.valid = False # Set to True as long as we think the list can not change
		self.boxes = []    # Current list of items (boxes)
		self.idx = None    # Current index in items
	
	def _getItemID(self, idx):
		""" should return something which identify the item on the screen. <idx> is checked to be within <items> range """
		return None
	
	def _getRows(self):
		""" return the list of row boxes """
		rows = []
		box = self.list.getBox()
		y = box.top
		while y < box.bottom:
			height, top = FindRow(box.hwnd, (box.left, y, box.right, box.bottom), self.list_bg, self.list_fg)
			if height < 5:
				# log.info("Too thin row: %d %d", top, height)
				break
			y = top + height # so, bg line after
			rows.append(Box(box.hwnd, box.left, top - 1, box.right, y))
			# log.info("Row: %d %d", top, height)
		# log.info("No more rows till %d", box.bottom)
		return rows

	def _checkIdx(self):
		""" check that <idx> is correct """
		count = len(self.boxes)
		if count == 0:
			self.idx = None
		elif self.idx is None or self.idx < 0:
			self.idx = 0
		elif self.idx >= count:
			self.idx = count - 1
	
	def _update(self, force = False):
		if not self.valid or force:
			self.valid = True
			self.boxes = self._getRows()
			self._checkIdx()
		return self.idx is not None
		
	def _getBox(self, idx = None):
		if not self._update():
			return (None, None)
		if idx is None:
			idx = self.idx
		return (self.idx, self.boxes[idx])

	def _tryMoveUp(self):
		if not self._update():
			return (False, False)
		if self.idx > 0:
			self.idx -= 1
			return (True, False)
		old_id = self._getItemID(0)
		if not self.scroll.scrollUp():
			return (False, True)
		time.sleep(0.1)
		if not self._update(True):
			return (False, False)			
		count = len(self.boxes)
		idx = 1 # predicted position of current item
		if "scroll_by_two" in self.opt:
			idx = 2
		while idx >= count or (idx > 0 and self._getItemID(idx) != old_id):
			idx -= 1
		if idx > 0:
			idx = 0
		self.idx = idx
		return (True, False)

	def _tryMoveDown(self):
		if not self._update():
			return (False, False)
		count = len(self.boxes)
		if self.idx < count - 1:
			self.idx += 1
			return (True, False)
		old_id = self._getItemID(0)
		if not self.scroll.scrollDown():
			return (False, True)
		time.sleep(0.1)
		if not self._update(True):
			return (False, False)
		count = len(self.boxes)
		idx = count - 2 # predicted position of current item
		if "scroll_by_two" in self.opt:
			idx = count - 3
		while idx < 0 or (idx < count - 1 and self._getItemID(idx) != old_id):
			idx += 1
		if idx < count - 1:
			idx = count - 1
		self.idx = idx
		return (True, False)				
					
	def getTextInfo(self):
		idx, box = self._getBox()
		if idx is None:
			return (self.type, self.name, "Empty")
		text = "Item %d" % (idx + 1)
		return (self.type, self.name, text)
	
	def focusSet(self):
		self.valid = False
		super(VListOfBoxes,self).focusSet()
		
	def onUp(self):
		success, top = self._tryMoveUp()
		if not success and not top:
			self.speakInFocusAfter(0)
		elif not top:
			self.speakAfter(0)
		else:
			type, name, text = self.getTextInfo()
			self.speak(text + ", top")
		return True

	def onDown(self):
		success, bottom = self._tryMoveDown()
		if not success and not bottom:
			self.speakInFocusAfter(0)
		elif not bottom:
			self.speakAfter(0)
		else:
			type, name, text = self.getTextInfo()
			self.speak(text + ", bottom")
		return True
		
		
class MelodyneShortcuts(VListOfBoxes):
	def __init__(self, name, sibi, left_top, right_bottom):
		list_rb = Pt(359, right_bottom.y)
		super(MelodyneShortcuts,self).__init__(name, sibi, left_top, list_rb, (0xbfbfbf, 0xf9f9f9), 0x000000,
			Pt(371, 59), Pt(371, right_bottom.y - 6), 0xbfbfbf, 0x6c6c6c)
		self.type = "Treeview"
		
		self.item_open = sibi.TextBox(Pt(6,0), Pt(20,0))
		self.item_action = sibi.TextBox(Pt(21, 0), Pt(253, 0))
		self.item_shortcut = sibi.TextBox(Pt(254, 0), Pt(362, 0))

		self.__initial_idx()
		
	def __initial_idx(self):
		box = self.list.getBox()
		top, bottom = FindVRange(box.hwnd, box.left, box.top, box.bottom, 0xbfbfbf, 0xf9f9f9)
		if top < 0:
			return
		y = (top + bottom) // 2
		self._update()
		self._checkIdx()
		for idx, box in enumerate(self.boxes):
			if box.top < y and box.bottom > y:
				self.idx = idx
				break			
		
	def __updateItemPosition(self, box):
		self.item_open.top = box.top
		self.item_action.top = box.top
		self.item_shortcut.top = box.top
		self.item_open.bottom = box.bottom
		self.item_action.bottom = box.bottom
		self.item_shortcut.bottom = box.bottom

	def _isLearning(self, x, y):
		return FindNearestColor(self.sibi.hwnd, x, y, (0xbfbfbf, 0xf9f9f9)) == 1
			
	def _getItemID(self, idx):
		idx, box = self._getBox(idx)
		self.__updateItemPosition(box)
		return self.item_action.getText()
	
	def getTextInfo(self):
		idx, box = self._getBox()
		if idx is None:
			return (self.type, self.name, "Empty")
		self.__updateItemPosition(box)
		open = self.item_open.getText()
		action = self.item_action.getText()
		shortcut = self.item_shortcut.getText()
		
		if open == "v":
			return (self.type, self.name, "Open section " + action)
		if open != "":
			return (self.type, self.name, "Closed section " + action)
		if self._isLearning(box.left, box.top):
			action = "Learning " + action
		if shortcut != "":
			shortcut = ", current shortcut: " + shortcut
		return (self.type, self.name, action + shortcut)
	
	def onEnter(self):
		idx, box = self._getBox()
		if idx is None:
			return (self.type, self.name, "Empty")
		self.__updateItemPosition(box)
		open = self.item_open.getText()
		if open != "":
			self.item_open.leftClick()
		else:
			self.item_action.leftClick()
		self.speakAfter()
		return True

class MelodyneShortcuts_v5(VListOfBoxes):
	def __init__(self, name, sibi, left_top, right_bottom):
		list_rb = Pt(right_bottom.x - 230, right_bottom.y)
		# log.error("%d %d" % (list_rb.x, list_rb.y))
		super(MelodyneShortcuts_v5,self).__init__(name, sibi, left_top, list_rb, (0xbfbfbf, 0xf9f9f9), (0x000000, 0x686868),
			Pt(right_bottom.x, left_top.y + 11), Pt(right_bottom.x, right_bottom.y - 4), 0xbfbfbf, 0x6c6c6c)
		self.type = "Treeview"
		
		self.item_open = sibi.TextBox(Pt(6,0), Pt(20,0))
		self.item_action = sibi.TextBox(Pt(21, 0), Pt(right_bottom.x - 143, 0))
		self.item_shortcut = sibi.TextBox(Pt(right_bottom.x - 136, 0), Pt(right_bottom.x - 29, 0))
		self.item_delete = sibi.Box(Pt(right_bottom.x - 20, 0))
		
		self._initial_idx_done = False
		# self.__initial_idx() postponed till the first access (the page can be invisible at initialization)
		
	def __initial_idx(self):
		if self._initial_idx_done:
			return
		self._initial_idx_done = True
		box = self.list.getBox()
		top, bottom = FindVRange(box.hwnd, box.left, box.top, box.bottom, 0xbfbfbf, 0xf9f9f9)
		if top < 0:
			return
		y = (top + bottom) // 2
		self._update()
		self._checkIdx()
		for idx, box in enumerate(self.boxes):
			if box.top < y and box.bottom > y:
				self.idx = idx
				break			
		
	def __updateItemPosition(self, box):
		self.item_open.top = box.top
		self.item_action.top = box.top
		self.item_shortcut.top = box.top
		self.item_delete.top = box.top
		self.item_open.bottom = box.bottom
		self.item_action.bottom = box.bottom
		self.item_shortcut.bottom = box.bottom
		self.item_delete.bottom = box.bottom

	def _isLearning(self, x, y):
		return FindNearestColor(self.sibi.hwnd, x, y, (0xbfbfbf, 0xf9f9f9)) == 1
			
	def _getItemID(self, idx):
		idx, box = self._getBox(idx)
		self.__updateItemPosition(box)
		return self.item_action.getText()
	
	def getTextInfo(self):
		self.__initial_idx()
		idx, box = self._getBox()
		if idx is None:
			return (self.type, self.name, "Empty")
		self.__updateItemPosition(box)
		open = self.item_open.getText()
		action = self.item_action.getText()
		shortcut = self.item_shortcut.getText()
		
		if open == "v":
			return (self.type, self.name, "Open section " + action)
		if open != "":
			return (self.type, self.name, "Closed section " + action)
		if self._isLearning(box.left, box.top):
			action = "Learning " + action
		if shortcut != "":
			shortcut = ", current shortcut: " + shortcut
		return (self.type, self.name, action + shortcut)
	
	def onEnter(self):
		self.__initial_idx()
		idx, box = self._getBox()
		if idx is None:
			return (self.type, self.name, "Empty")
		self.__updateItemPosition(box)
		open = self.item_open.getText()
		if open != "":
			self.item_open.leftClick()
		else:
			self.item_action.leftClick()
		self.speakAfter()
		return True
	
	def onDelete(self):
		self.__initial_idx()
		idx, box = self._getBox()
		if idx is None:
			return False
		self.__updateItemPosition(box)
		self.item_delete.leftClick()
		return True
			

class MelodynePreferences(SIBINVDA):
	knownPages = { "Shortcuts": 0, "Recording": 1, "Audio": 2, "Chedc for Updates": 3, "Check for Updates": 3, "User Interface": 4,
				   "Benutzeroberche": 4, "Interface ulisaheur": 4, "Inherfaz de usuario" : 4, "143 -'1' D? -71 -X" : 4, # OCR is not perfect there...
				   "Atajos de hedado": 0, u"Grabacin": 1, "Buscar actualizaciones": 3 # spanish
			     }
	def _get_value(self):
		return "" # it includes all text labels...

	def _getShortcutsVersion(self):
		box = self.sibi.Box(Pt(self.location.width - 16, 60))
		i = FindNearestColor(box.hwnd, box.left, box.top, (0x0e0e0e, 0xbfbfbf))
		if i == 0 :
			return 1
		return 0;

	def _getUserInterfaceVersion(self):
		box = self.sibi.Box(Pt(155, 218))
		i = FindNearestColor(box.hwnd, box.left, box.top, (0x929292, 0xbfbfbf))
		if i == 0 :
			return 1
		return 0;

	def _getAudioVersion(self):
		box = self.sibi.Box(Pt(87, 197))
		i = FindNearestColor(box.hwnd, box.left, box.top, (0x000000, 0xbfbfbf))
		if i == 0 :
			return 1
		return 0;
		
	def _getPageIdx(self):
		type, name, page_text = self.page_combo.getTextInfo()
		if page_text in self.knownPages:
			return self.knownPages[page_text]
		log.error("Unknown preferences page: '%s'" %(page_text))
		return None
		
	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, self.location.width, self.location.height, None)
		self.page_combo = MelodyneCombo("Page", self.sibi, Pt(12, 13), Pt(263, 27), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5)
		self.sibi.add( self.page_combo )
		getPageIdx = lambda : self._getPageIdx()
		pages = Pages("Preferences pages", self.sibi, getPageIdx)
		
		getShortcutsIdx = lambda : self._getShortcutsVersion()
		shortcuts = Pages("Shortcuts versions", self.sibi, getShortcutsIdx);
		
		page = Container("Shortcuts", self.sibi, None)
		y = self.location.height - 19
		page.add( MelodyneShortcuts("Shortcuts", self.sibi, Pt(6, 48), Pt(371, self.location.height - 37)) )
		page.add( Clickable("Delete learning shortcut", self.sibi, Pt(130, y), None, ("silent_action",)) )
		page.add( Clickable("Reset", self.sibi, Pt(52, y), None, ("silent_action",)) )
		page.add( Clickable("Export", self.sibi, Pt(243, y), None, ("silent_action",)) )
		page.add( Clickable("Import", self.sibi, Pt(329, y), None, ("silent_action",)) )
		shortcuts.add(page)

		page = Container("Shortcuts", self.sibi, None)
		page.add( MelodyneEditFilter("Filter by name", self.sibi, Pt(13, 55), Pt(206, 65)) )
		page.add( MelodynePopupMenu("Menu", self.sibi, Pt(self.location.width - 21,57), Pt(self.location.width - 16, 62), 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneShortcuts_v5("Shortcuts", self.sibi, Pt(7, 80), Pt(self.location.width - 9, self.location.height - 23)) )
		shortcuts.add(page)

		pages.add(shortcuts)

		page = Container("Recording", self.sibi, None)
		page.add( MelodyneTextWithBtn("Audio cache", self.sibi, Pt(148, 49), Pt(349, 64), Pt(360, 59)) )
		page.add( MelodyneEditText("Audio cache size", self.sibi, Pt(152, 74), Pt(222, 86)) )
		page.add( MelodyneCombo("Audio file format", self.sibi, Pt(153, 96), Pt(284, 109), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		pages.add(page)

		getAudioIdx = lambda : self._getAudioVersion()
		audio = Pages("Audio", self.sibi, getAudioIdx);
        
		# v4
		page = Container("Audio", self.sibi, None)
		page.add( MelodyneCombo("Audio device", self.sibi, Pt(152, 50), Pt(332, 63), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Sample rate", self.sibi, Pt(152, 73), Pt(355, 86), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Buffer size", self.sibi, Pt(152, 96), Pt(353, 109), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneRadioBtn("Ignore buffer underruns", self.sibi, Pt(0,0), None, Pt(157, 126), 0xbfbfbf, 0xcacaca, 0x0e0e0e, None) )
		page.add( MelodyneCombo("Master output", self.sibi, Pt(152, 144), Pt(218, 157), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Default input", self.sibi, Pt(152, 167), Pt(217, 180), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		audio.add(page)

		# v5
		page = Container("Audio", self.sibi, None)
		page.add( MelodyneCombo("Audio device", self.sibi, Pt(152, 51), Pt(310, 65), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Sample rate", self.sibi, Pt(152, 74), Pt(355, 88), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Buffer size", self.sibi, Pt(152, 97), Pt(353, 111), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneRadioBtn("Ignore buffer underruns", self.sibi, Pt(0,0), None, Pt(157, 126), 0xbfbfbf, 0xcacaca, 0x0e0e0e, None) )
		page.add( MelodyneCombo("Master output", self.sibi, Pt(152, 167), Pt(218, 181), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Default input", self.sibi, Pt(152, 190), Pt(217, 204), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		audio.add(page)
		
		pages.add(audio)

		page = Container("Updates", self.sibi, None)
		page.add( MelodyneCombo("Check for updates", self.sibi, Pt(152, 51), Pt(259, 64), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( Clickable("Check Now", self.sibi, Pt(323, 57), None, ("silent_action",)) )
		page.add( Label("Status", self.sibi, Pt(146, 73), Pt(364, 89), ("dynamic_text",)) )
		page.add( Label("Last check", self.sibi, Pt(147, 95), Pt(255, 110), ("dynamic_text",)) )
		pages.add(page)

		getUserInterfaceIdx = lambda : self._getUserInterfaceVersion()
		user_interface = Pages("UserInterface", self.sibi, getUserInterfaceIdx);
        
		# v4
		page = Container("User interface", self.sibi, None)
		page.add( MelodyneCombo("Language", self.sibi, Pt(152, 50), Pt(333, 63), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Pitch labels", self.sibi, Pt(152, 72), Pt(325, 85), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Look", self.sibi, Pt(152, 94), Pt(327, 107), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneEditText("Default tuning", self.sibi, Pt(152, 116), Pt(220, 129)) )
		page.add( MelodyneCombo("Maximum undo levels", self.sibi, Pt(152, 138), Pt(208, 151), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneRadioBtn("Show tooltips", self.sibi, Pt(0,0), None, Pt(156, 168), None, 0xc1c1c1, 0x181818, None) )
		user_interface.add(page)

		# v5
		page = Container("User interface", self.sibi, None)
		page.add( MelodyneCombo("Language", self.sibi, Pt(153, 51), Pt(333, 65), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneCombo("Pitch labels", self.sibi, Pt(153, 73), Pt(325, 87), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )

		page.add( MelodyneCombo("Look", self.sibi, Pt(152, 139), Pt(327, 153), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneEditText("Default tuning", self.sibi, Pt(153, 163), Pt(222, 175)) )
		page.add( MelodyneCombo("Maximum undo levels", self.sibi, Pt(152, 183), Pt(208, 197), 0xc3c3c3, 0xdbdbdb, 0x9c9c9c, 0xf5f5f5) )
		page.add( MelodyneRadioBtn("Show tooltips", self.sibi, Pt(0,0), None, Pt(160, 210), None, 0xc1c1c1, 0x181818, None) )
		user_interface.add(page)

		pages.add(user_interface)
		
		self.sibi.add( pages)

gMelodyneDialogs = { "Correct Pitch": MelodyneCorrectPitch, "Export": MelodyneExport, "Preferences": MelodynePreferences, 
                     "Quantize Time": MelodyneQuantizeTime, "Note Leveling": MelodyneNoteLeveling,
					 u'Corregir afinaci\xf3n': MelodyneCorrectPitch, "Exportar": MelodyneExport } # Spanish
		
class AppModule(appModuleHandler.AppModule):

	def chooseNVDAObjectOverlayClasses(self, obj, clsList):
		if obj.role == controlTypes.ROLE_WINDOW:
			return
		if obj.windowClassName == "GNWindowDoc":
			if obj.role == controlTypes.ROLE_PANE:
				clsList.insert(0, Melodyne)
		elif obj.windowClassName == "GNWindow":
			if obj.windowText in gMelodyneDialogs:
				clsList.insert(0, gMelodyneDialogs[obj.windowText])
			
