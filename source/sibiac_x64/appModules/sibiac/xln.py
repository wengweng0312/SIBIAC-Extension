# Single Image Blob Interface Accessible Control
# 
# XLN Audio overlays: Addictive Drums 2 and Addictive Keys
#
# AZ (www.azslow.com), 2018
# Modified by Wengweng Chen, 2026-12-30.
# Updated Addictive Drums 2 workflows and OCR feedback.
from ctypes import *
from ctypes.wintypes import *
import time
from logHandler import log
import winUser
import math
import speech

from . import *

		
class AD2KitPeaceEdit(Label):

	def __init__(self, name, sibi, ref_pt):
		x = ref_pt.x
		y = ref_pt.y
		super(AD2KitPeaceEdit,self).__init__(name, sibi, Pt(x - 6, y + 78), Pt(x + 140, y + 91), ("dynamic_text","slow_reaction"))
		
		self.prev_btn = Box(sibi.hwnd, sibi.xScale(Pt(x,y)), sibi.yScale(Pt(x,y)))
		self.next_btn = Box(sibi.hwnd, sibi.xScale(Pt(x,y + 25)), sibi.yScale(Pt(x, y + 25)))
		self.play_btn = Box(sibi.hwnd, sibi.xScale(Pt(x + 64, y + 7)), sibi.yScale(Pt(x + 64, y + 7)))
							   
	def onDown(self):
		self.next_btn.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True			

	def onUp(self):
		self.prev_btn.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True
	
	def onEnter(self):
		self.play_btn.leftClick()
		return True

def _AD2OutputFor(name, sibi, ref_pt):
		btn = PopupMenuButton(name, sibi, ref_pt, ref_pt,
								Pt(ref_pt.x+1,ref_pt.y-63), Pt(ref_pt.x+1,ref_pt.y+34), 0x2c313a, (0x807b68, 0x5d5a52),
								Pt(ref_pt.x+4, ref_pt.y-106), Pt(ref_pt.x+236,ref_pt.y-87), Pt(ref_pt.x+4, ref_pt.y-86),
								0x2c313a, 0x4d5361, 0x6b4933, ("skip_spacers","slow_open","strip_prefix") )
		btn.type = "Set"
		btn.menu.type = ""
		btn.menu.name += " to"
		return btn

def _AD2KitpeaceSelect(name, sibi, ref_pt, color_off, color_on):
	kpnames = ("Cymbal 1", "Cymbal 2", "Cymbal 3", "Cymbal 4", "Cymbal 5", "Cymbal 6",
			   "Tom 1", "Tom 2", "Tom 3", "Tom 4", "Ride 1", "Ride 2",
			   "Kick", "Snare", "HiHat", "Flexi 1", "Flexi 2", "Flexi 3")
	dx = 50
	dy = 18
	tc = FixedTabControl(name, sibi, ("slow_reaction",))
	for i, kp in enumerate(kpnames):
		row, col = divmod(i, 6)
		tab = FixedTab(kp, sibi, Pt(ref_pt.x + dx*col, ref_pt.y + dy*row), 
								 Pt(ref_pt.x + 45 + dx*col, ref_pt.y + 12 + dy*row), 
								 Pt(ref_pt.x + dx*col, ref_pt.y + 6 + dy*row), 
								 color_off, color_on, ())
		tc.add( tab )
	return tc

def _AD2LearnBtn(name, sibi, ref_pt):
	btn = SwitchBtn(name, sibi, ref_pt, ref_pt, 0x000000, 0x49505c, 0x88481b, ())
	btn.type = "Learn"
	btn.on_text = "Learning"
	btn.off_text = ""
	return btn

def _AD2ChannelTab(name, sibi, x):
	return FixedTab(name, sibi, Pt(x, 493), Pt(x, 493), Pt(x, 493), (0xbcb5a4, 0x524e45), 0xc5d3e3, ())

class AD2Knob(PopupLabel):
	"""
	Turnable by mouse scroll knob, with popup label
	"""
	def __init__(self, name, sibi, center_pt, opt):
		super(AD2Knob,self).__init__(name, sibi, Pt(center_pt.x, center_pt.y + 30), Pt(center_pt.x, center_pt.y + 47),
								(0xd0d0c0, 0xf1f2dc), 0xe1e2cc, opt)
		self.kbox = Box(sibi.hwnd, sibi.xScale(center_pt), sibi.yScale(center_pt))

	def getTextInfo(self):
		""" try to fix recognition problems on transparent background... """
		type, name, text = super(AD2Knob,self).getTextInfo()
		if "%" in self.opt:
			if text[-2] == '9':
				text = text[:-2]+"%"
			if text[-1] != "%" and text[-3] == '9':
				text = text[:-3]+"%"
		return type, name, text
	
	def focusSet(self):
		""" We need to click to make it visible """
		self.kbox.moveTo()
		MouseSlowLeftClick()
		super(AD2Knob,self).focusSet()
		
	def onEnter(self):
		self.kbox.moveTo()
		MouseSlowLeftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True
	
	def onUp(self):
		self.kbox.moveTo()
		MouseScroll(120)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		self.kbox.moveTo()
		MouseScroll(-120)
		self.sibi.speakAfter(self.reactionTime())
		return True
		
class GroupButton(PushBtn):
	def __init__(self, name, sibi, ref_pt, tabctl, bg, fg):
		super(GroupButton,self).__init__(name, sibi, ref_pt, ref_pt, bg, fg, ("say_enabled",))
		self.tabctl = tabctl
		self.type = "Group"
		
	def onLeft(self):
		if not self.tabctl:
			return False
		self.tabctl.previousTab()
		return True

	def onRight(self):
		if not self.tabctl:
			return False
		self.tabctl.nextTab()
		return True

class AD2XBar(PopupLabel):
	"""
	Horizontal bar control. Display label when changinging, but clicking is problematic...
	"""
	def __init__(self, name, sibi, left_top, right_bottom, bar_inactive, bar_active, popup_ctop, popup_cbottom, popup_not_bg, popup_bg):
		super(AD2XBar,self).__init__(name, sibi, popup_ctop, popup_cbottom,  popup_bg, popup_not_bg, None)
		self.bar = sibi.Box(left_top, right_bottom)
		self.bar_inactive = Color2Tuple(bar_inactive)
		self.bar_active = Color2Tuple(bar_active)
		
	def _getBarRange(self, bar = None):
		if bar is None:
			bar = self.bar.getBox()
		return FindHRange(bar.hwnd, bar.left, bar.right, bar.top, self.bar_inactive, self.bar_active)
		
	def _getBarText(self):
		"""
		Should be overwritten to be more informative
		"""
		bar = self.bar.getBox()
		x0, x1 = self._getBarRange(bar)
		if x0 != bar.left:
			return "0 %%"
		return "%.0f %%" % (100. * (x1 - x0) / (self.bar.right - self.bar.left))

	def getTextInfo(self):
		type, name, text = super(AD2XBar,self).getTextInfo()
		if text == "Not visible":
			text = self._getBarText()
		else:
			if text != "96" and text.endswith("96"):
				text = text[:-2] + "%"
		return (type, name, text)

	def onUp(self):
		self.bar.moveTo()
		MouseScroll(120)
		return self.speakAfter()

	def onDown(self):
		self.bar.moveTo()
		MouseScroll(-120)
		return self.speakAfter()

class AD2SnareBuzz(AD2XBar):

	def __init__(self, sibi):
		super(AD2SnareBuzz,self).__init__("Snare Buzz", sibi, Pt(49, 331), Pt(119, 331), 0x272d37, (0x02060d, 0xd5dce6), Pt(84, 350), Pt(84, 371), 0xd9dac2, 0x030913)

	def _getBarText(self):
		bar = self.bar.getBox()
		x0, x1 = self._getBarRange(bar)
		if x0 != bar.left:
			return "no buzz"
		return "around %.0f db" % (42. * (x1 - x0) / (119 - 49) - 32 )

	def isFocusable(self):
		return False # work as control in group
		
	def getNameInGroup(self):
		type, name, text = super(AD2SnareBuzz,self).getTextInfo()
		return (name, text)
		

class AD2SnareMicPos(AD2XBar):

	def __init__(self, sibi):
		super(AD2SnareMicPos,self).__init__("Snare mic top/bottom", sibi, Pt(48, 448), Pt(121, 448), 0x2a313e, 0xa5afc5, Pt(85, 466), Pt(85, 487), 0x7f6db, (0xa69a84, 0x000000))

	def _getBarText(self):
		bar = self.bar.getBox()
		x0, x1 = self._getBarRange(bar)
		if x0 < 0:
			return "not detected"
		pos = (x0 + x1) // 2;
		return "%.0f %%" % (200. * (pos - 49) / (120 - 49) - 100 )

	def isFocusable(self):
		return False # work as control in group

	def getNameInGroup(self):
		type, name, text = super(AD2SnareMicPos,self).getTextInfo()
		return (name, text)

class AD2KickMicPos(AD2XBar):

	def __init__(self, sibi):
		super(AD2KickMicPos,self).__init__("Kick mic beater/front", sibi, Pt(48, 448), Pt(121, 448), 0x2a313e, 0xa5afc5, Pt(85, 466), Pt(85, 487), 0x7f6db, (0xa69a84, 0x000000))

	def _getBarText(self):
		bar = self.bar.getBox()
		x0, x1 = self._getBarRange(bar)
		if x0 < 0:
			return "not detected"
		pos = (x0 + x1) // 2;
		return "%.0f %%" % (200. * (pos - 49) / (120 - 49) - 100 )

class AD2RoomMicPos(AD2XBar):

	def __init__(self, sibi):
		super(AD2RoomMicPos,self).__init__("Room mic distance", sibi, Pt(49, 448), Pt(119, 448), 0x272d37, (0x02060d, 0xd5dce6), Pt(84, 466), Pt(84, 487), 0x7f6db, (0xa69a84, 0x000000))

	def _getBarText(self):
		bar = self.bar.getBox()
		x0, x1 = self._getBarRange(bar)
		if x0 != bar.left:
			return "0 ft"
		x = (1. * (x1 - x0) / (119 - 49))
		y = 56.18098*math.pow(x, 1.965667)
		return "around %.0f ft" % (y)

class AD2MicPageDetector(object):
	def __init__(self, sibi):
		self._vis_pt1 = sibi.MXY(Pt(43,323))
		self._vis_pt2 = sibi.MXY(Pt(42, 456))
		self._vis_pt3 = sibi.MXY(Pt(45, 356))
	
	def getPageIdx(self):
		if self._vis_pt2.FindNearestColor((0x01040a, 0x373c47)) != 1:
			return None # no controls
		if self._vis_pt1.FindNearestColor((0x01040a, 0x373c47)) == 1:
			return 0 # Snare
		if self._vis_pt3.FindNearestColor((0x02060e, 0xa0aabf)) == 1:
			return 1 # Room
		return 2 # Kick
		
	
class AD2Legacy(SIBINVDA):
	sname = "Addictive drums"
	
	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, 1170, 700, ("block_arrows",))
		sibi = self.sibi
		
		sibi.add( SpinLabel("Preset", sibi, Pt(42, 28), Pt(262, 45), Pt(400, 30), Pt(400, 50), ("click_on_enter", "slow_reaction")) )
		sibi.add( SwitchBtn("Play", sibi, Pt(772, 39), Pt(772,39), 0x000000, 0x5c5142, 0xd7e4fe, set()) )		
		sibi.add( OpenBtn("Save preset", sibi, Pt(345, 47), Pt(345, 47), 0x000000, 0xa2acc1, ("slow_reaction",)) ) 
		
		sibi.add( PopupMenuButton("Help", sibi, Pt(1129, 38), Pt(1129, 38),
								Pt(994, 70), Pt(994, 260), 0x2a2f39, (0x000000, 0x333129),
								Pt(993, 41), Pt(1162, 60), Pt(993, 61),
								0x2c313a, 0x4d5361, 0x6b4933, ("skip_spacers","slow_open","slow_reaction") ) )

		tv = FixedTabControl("Views", sibi, ("delayed_reaction",))
		sibi.add( tv );
		
		# AD2 2.5+ replaced the old three-tab header with
		# Explore / Kit / Edit / FX / Beats.  Keep all coordinates in the
		# original 1170x700 SIBI reference space; SIBI scales them to the
		# actual plug-in window.
		explore = FixedTab("Explore", sibi, Pt(756, 31), Pt(804, 46), Pt(780, 38),
							 (0x9f9888, 0xaca591), (0xc3b8a2, 0xd0c5ad), ())
		tv.add(explore)

		kit = FixedTab("Kit", sibi, Pt(846, 31), Pt(882, 46), Pt(864, 38),
						 (0x9f9888, 0xaca591), (0xc3b8a2, 0xd0c5ad), ())
		tv.add(kit)

		kit.add( _AD2OutputFor("Kick output", sibi, Pt(35,663)) )
		kit.add( _AD2OutputFor("Snare output", sibi, Pt(107,663)) )
		kit.add( _AD2OutputFor("Hi hat output", sibi, Pt(179,663)) )
		kit.add( _AD2OutputFor("Tom 1 output", sibi, Pt(251,663)) )
		kit.add( _AD2OutputFor("Tom 2 output", sibi, Pt(323,663)) )
		kit.add( _AD2OutputFor("Tom 3 output", sibi, Pt(395,663)) )
		kit.add( _AD2OutputFor("Tom 4 output", sibi, Pt(467,663)) )
		kit.add( _AD2OutputFor("Flexi 1 output", sibi, Pt(539,663)) )
		kit.add( _AD2OutputFor("Flexi 2 output", sibi, Pt(611,663)) )
		kit.add( _AD2OutputFor("Flexi 3 output", sibi, Pt(683,663)) )
		kit.add( _AD2OutputFor("Overhead output", sibi, Pt(778,663)) )
		kit.add( _AD2OutputFor("Room output", sibi, Pt(850,663)) )
		kit.add( _AD2OutputFor("Bus output", sibi, Pt(922,663)) )
		
		kit.add( AD2KitPeaceEdit("Kick", sibi, Pt(92, 371)) )
		kit.add( AD2KitPeaceEdit("Snare", sibi, Pt(262, 371)) )
		kit.add( AD2KitPeaceEdit("Hi Hat", sibi, Pt(432, 371)) )

		kit.add( AD2KitPeaceEdit("Tom 1", sibi, Pt(92, 243)) )
		kit.add( AD2KitPeaceEdit("Tom 2", sibi, Pt(262, 243)) )
		kit.add( AD2KitPeaceEdit("Tom 3", sibi, Pt(432, 243)) )
		kit.add( AD2KitPeaceEdit("Tom 4", sibi, Pt(602, 243)) )
		kit.add( AD2KitPeaceEdit("Ride 1", sibi, Pt(772, 243)) )
		kit.add( AD2KitPeaceEdit("Ride 2", sibi, Pt(942, 243)) )

		kit.add( AD2KitPeaceEdit("Flexi 1", sibi, Pt(602, 371)) )
		kit.add( AD2KitPeaceEdit("Flexi 2", sibi, Pt(772, 371)) )
		kit.add( AD2KitPeaceEdit("Flexi 3", sibi, Pt(942, 371)) )

		kit.add( AD2KitPeaceEdit("Cymbal 1", sibi, Pt(92, 115)) )
		kit.add( AD2KitPeaceEdit("Cymbal 2", sibi, Pt(262, 115)) )
		kit.add( AD2KitPeaceEdit("Cymbal 3", sibi, Pt(432, 115)) )
		kit.add( AD2KitPeaceEdit("Cymbal 4", sibi, Pt(602, 115)) )
		kit.add( AD2KitPeaceEdit("Cymbal 5", sibi, Pt(772, 115)) )
		kit.add( AD2KitPeaceEdit("Cymbal 6", sibi, Pt(942, 115)) )
		
		edit = FixedTab("Edit", sibi, Pt(918, 31), Pt(956, 46), Pt(937, 38),
						  (0x9f9888, 0xaca591), (0xc3b8a2, 0xd0c5ad), ())
		tv.add(edit)
		edit.add( _AD2KitpeaceSelect("Kit", sibi, Pt(66, 211), (0x393642, 0x474d5c), 0x533e34) )
		edit.add( AD2KitPeaceEdit("", sibi, Pt(146, 113)) )
		
		ctrls = Container("Kitpeace controls", sibi, ("switchable",))
		edit.add( ctrls )
		ctrls.add( PushBtn("Kitpeace controls", sibi, Pt(393, 105), Pt(393, 105), 0x414754, 0xd7e4fe, ("say_enabled",)) )
		resp = Container("Response", sibi, ("switchable",))
		ctrls.add( resp )
		resp.add( PushBtn("Response", sibi, Pt(421, 105), Pt(421, 105), 0x3e2617, 0xfe8025, ("say_enabled",)) )
		resp.add( AD2Knob("Response volume", sibi, Pt(438, 146), ("%",)) )
		resp.add( AD2Knob("Response filter", sibi, Pt(438, 226), ("%",)) )
		resp.add( PushBtn("Alternate samples", sibi, Pt(471, 127), Pt(471, 127), 0x533e34, (0x49505f, 0x373d4a), ("say_enabled", "move_away")) )
		resp.add( YRange("Sample", sibi, Pt(478, 142), Pt(501, 230), 0x1a1f28, 0xb7c2da, ()) )

		pitch = Container("Pitch", sibi, ("switchable",))
		ctrls.add( pitch )
		pitch.add( PushBtn("Pitch", sibi, Pt(531, 105), Pt(531, 105), 0x3e2617, 0xfe8025, ("say_enabled",)) )
		pitch.add( AD2Knob("Main pitch", sibi, Pt(546, 146), ()) )
		pitch.add( AD2Knob("Overheads and room pitch offset", sibi, Pt(546, 226), ()) )

		tpd = FixedTabControl("Pitch envelope/Tone designer", sibi, ("skip_control",))
		ctrls.add( tpd )

		penv = FixedTab("Pitch envelope", sibi, Pt(725, 106), Pt( 725, 106), Pt(747, 236), 0x000000, 0x343a47, ("switchable",))
		tpd.add( penv )
		penv.add( GroupButton("Pitch envelope", sibi, Pt(588, 105), tpd, 0x3e2617, 0xfe8025) )
		penv.add( ScrollLabel("Start", sibi, Pt(584, 222), Pt(627, 236), ()))
		penv.add( ScrollLabel("Hold", sibi, Pt(640, 222), Pt(685, 236), ()))
		penv.add( ScrollLabel("Release", sibi, Pt(696, 222), Pt(741, 236), ()))
		penv.add( YBar("Pitch envelope velocity", sibi, Pt(757, 122), Pt(757, 234), 0x1a1f28, 0xb7c2da, ()) )

		td = FixedTab("Tone X designer", sibi, Pt(725, 106), Pt( 725, 106), Pt(747, 236), 0x343a47, 0x000000, ("switchable",))
		tpd.add( td )
		td.add( GroupButton("Tone designer", sibi, Pt(588, 105), tpd, 0x3e2617, 0xfe8025) )
		td.add( ScrollLabel("Start", sibi, Pt(584, 222), Pt(635, 236), ()))
		td.add( ScrollLabel("Decay", sibi, Pt(646, 222), Pt(699, 236), ()))
		td.add( ScrollLabel("End", sibi, Pt(710, 222), Pt(761, 236), ()))
		
		venv = Container("Volume envelope", sibi, ("switchable",))
		ctrls.add( venv )
		venv.add( PushBtn("Volume envelope", sibi, Pt(783, 105), Pt(783, 105), 0x3e2617, 0xfe8025, ("say_enabled",)) )
		venv.add( YBar("Volume envelope velocity", sibi, Pt(783, 122), Pt(783, 234), 0x1a1f28, 0xb7c2da, ()) )
		venv.add( ScrollLabel("Attack", sibi, Pt(799, 222), Pt(844, 236), ()))
		venv.add( ScrollLabel("Decay", sibi, Pt(854, 222), Pt(900, 236), ()))
		venv.add( ScrollLabel("Sustain level", sibi, Pt(911, 222), Pt(956, 236), ()))
		venv.add( ScrollLabel("Sustain time", sibi, Pt(967, 222), Pt(1011, 236), ()))
		venv.add( ScrollLabel("Release", sibi, Pt(1023, 222), Pt(1068, 236), ()))
		
		cut = Container("Cut", sibi, ("switchable",))
		ctrls.add( cut )
		cut.add( PushBtn("Cut", sibi, Pt(1090, 105), Pt(1090, 105), 0x3e2617, 0xfe8025, ("say_enabled",)) )

		ch = FixedTabControl("Channels", sibi, ("slow_reaction",))
		edit.add( ch )
		for name, x in ( ("Kick", 37), ("Snare", 108), ("HiHat", 179), ("Tom 1", 251), ("Tom 2", 324), ("Tom 3", 394), ("Tom 4", 467),
						 ("Flexi 1", 538), ("Flexi 2", 610), ("Flexi 3", 682), ("Overheads", 780), ("Room", 850), ("Bus", 927), ("Master", 1085) ):
			ch.add( _AD2ChannelTab(name, sibi, x) )

		# Mic section
		mic_page_detector = AD2MicPageDetector(sibi)
		mic_page_idx = lambda : mic_page_detector.getPageIdx()
		mic_pages = Pages("Mic controls", sibi, mic_page_idx)
		edit.add( mic_pages )
		
		mic_snare = Group("Snare controls", sibi)
		mic_pages.add( mic_snare )
		mic_snare.add( AD2SnareBuzz(sibi) )
		mic_snare.add( AD2SnareMicPos(sibi) )
		
		mic_pages.add( AD2RoomMicPos(sibi) )
		mic_pages.add( AD2KickMicPos(sibi) )
		
			
		sends = Container("Sends", sibi, ("switchable",))
		edit.add( sends )
		sends.add( PushBtn("Sends", sibi, Pt(1085, 426), Pt(1085, 426), 0x696b6e, 0xe4fefe, ("say_enabled",)) )

		inserts = Container("Inserts", sibi, ("switchable",))
		edit.add( inserts )
		inserts.add( PushBtn("Inserts", sibi, Pt(1085, 395), Pt(1085, 395), 0x696b6e, 0xe4fefe, ("say_enabled",)) )
		
		iv = FixedTabControl("Inserts view", sibi, ("skip_control",))
		inserts.add( iv )

		fiv = FixedTab("First inserts view", sibi, Pt(0, 0), Pt( 0, 0), Pt(43, 381), 0x585248, 0x03070e, ())
		iv.add( fiv )
		noise = Container("Noise", sibi, ("switchable",))
		fiv.add( noise )
		noise.add( PushBtn("Noise", sibi, Pt(159, 304), Pt(159, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		cnd = Container("C&D", sibi, ("switchable",))
		fiv.add( cnd )
		cnd.add( PushBtn("Compression and distortion", sibi, Pt(229, 304), Pt(229, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		eq = Container("EQ", sibi, ("switchable",))
		fiv.add( eq )
		eq.add( PushBtn("EQ", sibi, Pt(505, 304), Pt(505, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		tns = Container("T&S", sibi, ("switchable",))
		fiv.add( tns )
		tns.add( PushBtn("Tape and shape", sibi, Pt(810, 304), Pt(810, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )

		siv = FixedTab("Bus and master inserts view", sibi, Pt(0, 0), Pt( 0, 0), Pt(43, 381), 0x03070e, 0x585248, ())
		iv.add( siv )
		cnd = Container("C&D", sibi, ("switchable",))
		siv.add( cnd )
		cnd.add( PushBtn("Compression and distortion", sibi, Pt(88, 304), Pt(88, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		eq = Container("EQ", sibi, ("switchable",))
		siv.add( eq )
		eq.add( PushBtn("EQ", sibi, Pt(363, 304), Pt(363, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		tns = Container("T&S", sibi, ("switchable",))
		siv.add( tns )
		tns.add( PushBtn("Tape and shape", sibi, Pt(670, 304), Pt(670, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		noise = Container("Noise", sibi, ("switchable",))
		siv.add( noise )
		noise.add( PushBtn("Noise", sibi, Pt(946, 304), Pt(946, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		cut = Container("Cut", sibi, ("switchable",))
		siv.add( cut )
		cut.add( PushBtn("Cut", sibi, Pt(1016, 304), Pt(1016, 304), 0x6a6b6f, 0xfee654, ("say_enabled",)) )
		
		fx = FixedTab("FX", sibi, Pt(992, 31), Pt(1020, 46), Pt(1006, 38),
						(0x9f9888, 0xaca591), (0xc3b8a2, 0xd0c5ad), ())
		tv.add(fx)

		fx1 = Container("FX1", sibi, ("switchable",))
		fx.add( fx1 )
		fx1.add( PushBtn("FX1", sibi, Pt(44, 102), Pt(44, 102), 0x696b6e, 0xe4fefe, ("say_enabled",)) )

		fx2 = Container("FX2", sibi, ("switchable",))
		fx.add( fx2 )
		fx2.add( PushBtn("FX2", sibi, Pt(44, 275), Pt(44, 275), 0x696b6e, 0xe4fefe, ("say_enabled",)) )

		beats = FixedTab("Beats", sibi, Pt(1050, 31), Pt(1106, 46), Pt(1078, 38),
						   (0x9f9888, 0xaca591), (0xc3b8a2, 0xd0c5ad), ())
		tv.add(beats)
		
		#####
		dlg = Dialog("Map window", sibi, Pt(182, 46), 0x000000, 0x5d6576, set())
		sibi.addDialog(dlg)
		
		btn = PopupMenuButton("Preset", sibi, Pt(182,109), Pt(362, 126),
							Pt(220, 126), Pt(220, 0), 0x2b303a, (0x000000, 0x363c49),
							Pt(224, 126), Pt(317, 145), Pt(224, 146),
							0x2b303a, 0x4c5361, 0x6b4933, ("dynamic_text", "skip_spacers", "slow_open", "slow_reaction") )
		btn.type = ""
		btn.defineSubmenu( Pt(340, 0), 3, 6, 4, 0, 20, 20)
		dlg.add( btn )

		dlg.add( PushBtn("Set as default", sibi, Pt(884,580), Pt(884,580), 0x303541, 0xbdcae5,("silent_action",)) ) 
		dlg.add( OpenBtn("OK", sibi, Pt(834, 621), Pt(834, 621), 0x000000, 0x687983, ("OK",)) )
		dlg.add( OpenBtn("Cancel", sibi, Pt(940, 625), Pt(940, 625), 0x000000, 0x687983, ("CANCEL",)) )

		dlg.add( Label("MIDI in", sibi, Pt(209, 174), Pt(360, 189), ("dynamic_text",)) )
		dlg.add( Label("MIDI out", sibi, Pt(209, 192), Pt(360, 207), ("dynamic_text",)) )

		dlg.add( SwitchBtn("HiHat CC reverse", sibi, Pt(410, 496), Pt(410, 496), 0x000000, 0x321b0f, 0xfe8025, ()) )
		dlg.add( _AD2LearnBtn("HiHat CC", sibi, Pt(380, 520)) )
		
		dlg.add( _AD2KitpeaceSelect("Kit", sibi, Pt(464, 206), (0x474d5a, 0x3e4552), 0x533e34) )

		learn = _AD2LearnBtn("", sibi, Pt(524, 278))
		list = OptionTable("Assignments", sibi, Pt(565, 264), Pt(710, 293), Pt(565, 296), Pt(565, 645), learn, ())
		list.setScroll(Pt(752, 265), Pt(752, 646), 0x000000, 0x3c424e)
		dlg.add(list)
		
		###
		dlg = Dialog("Save map", sibi, Pt(395, 274), 0x000000, 0xabb7d0, ())
		sibi.addDialog(dlg)
		dlg.add( Clickable("Name", sibi, Pt(426,262), Pt(783,282), ("dynamic_text", "silent_action")) ) 
		dlg.add( OpenBtn("OK", sibi, Pt(400, 369), Pt(400, 359), 0x131720, 0x687983, ("OK",)) )
		dlg.add( OpenBtn("Cancel", sibi, Pt(686, 361), Pt(686, 361), 0x000000, 0x687983, ("CANCEL",)) )

		###
		dlg = Dialog("Save preset", sibi, Pt(661, 166), 0x000000, 0x8a94aa, ())
		sibi.addDialog(dlg)
		dlg.add( Clickable("Name", sibi, Pt(414, 177), Pt(653, 195), ("dynamic_text", "silent_action")) ) 
		dlg.add( OpenBtn("OK", sibi, Pt(389, 364), Pt(389, 364), 0x131720, 0x687983, ("OK",)) )
		dlg.add( OpenBtn("Cancel", sibi, Pt(686, 361), Pt(686, 361), 0x000000, 0x687983, ("CANCEL",)) )
		
		######
		dlg = Dialog("Preset Browser", sibi, Pt(185, 72), 0x000000, 0x5d6677, set())
		sibi.addDialog(dlg)
		dlg.add( Clickable("Filter by name", sibi, Pt(863,109), Pt(976,125), ("dynamic_text", "silent_action")) ) 
		dlg.add( SpinLabel("Preset", sibi, Pt(733, 494), Pt(990, 513), Pt(431, 550), Pt(471, 550), ("slow_reaction",)) )
		dlg.add( Clickable("Set as startup", sibi, Pt(930,550), Pt(930,550), ("silent_action",)) ) 
		dlg.add( OpenBtn("OK", sibi, Pt(490, 600), Pt(490,600), 0x000000, 0x687983, ("OK",)) )
		dlg.add( OpenBtn("Cancel", sibi, Pt(600, 600), Pt(600,600), 0x000000, 0x687983, ("CANCEL",)) )

	__gestures = {
		"kb:shift+upArrow": "up",
		"kb:shift+downArrow": "down",
	}


class AD2PageTabs(FixedTabControl):
	"""Main AD2 2.5+ pages.

	The new light header does not expose a stable accessibility tree and its
	active colours vary with the selected XLN theme.  Keep the selected page in
	the overlay while keyboard navigation is in use.  This gives us a reliable
	bootstrap from which the page-specific controls can be mapped.
	"""

	def __init__(self, name, sibi):
		super(AD2PageTabs, self).__init__(name, sibi, ())
		self.last_active = 3 # The plug-in currently opens on Edit.

	def _getCurrentTab(self):
		if _wide(self.sibi):
			self.last_active=_widePage(self.sibi) or self.last_active
		return self.last_active

	def _activatePage(self, idx):
		if idx < 1:
			idx = len(self.ctrl) - 1
		elif idx >= len(self.ctrl):
			idx = 1
		self.last_active = idx
		self.ctrl[idx].activate()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def previousTab(self):
		return self._activatePage((self._getCurrentTab() if _wide(self.sibi) else self.last_active) - 1)

	def nextTab(self):
		return self._activatePage((self._getCurrentTab() if _wide(self.sibi) else self.last_active) + 1)


class AD25KitPieceTabs(AD2PageTabs):
	"""Edit-page piece selector synchronized from the visible piece heading."""

	def __init__(self, name, sibi):
		super(AD25KitPieceTabs, self).__init__(name, sibi)
		if _wide(sibi):
			self.heading=sibi.Box(_pt(sibi,382,163),_pt(sibi,511,186))
			return
		self.heading = sibi.Box(Pt(125, 72), Pt(265, 105))

	def _getCurrentTab(self):
		try:
			visible = self.heading.getText().upper().replace(" ", "")
			for idx in range(1, len(self.ctrl)):
				candidate = self.ctrl[idx].name.upper().replace(" ", "")
				if candidate and (candidate in visible or (_wide(self.sibi) and candidate.replace("CYMBAL","CYM") in visible)):
					self.last_active = idx
					break
		except Exception:
			pass
		return self.last_active


class AD25KitPieceModel(Control):
	"""Model selector for the piece selected in the Edit page."""

	def __init__(self, sibi):
		super(AD25KitPieceModel, self).__init__("Kit piece model", sibi,
			())
		self.type = "Choose"
		if _wide(sibi):
			self.caption=sibi.Box(_pt(sibi,320,275),_pt(sibi,560,297))
			self.previous=sibi.MXY(_pt(sibi,351,198))
			self.next=sibi.MXY(_pt(sibi,351,218))
			self.audition=sibi.MXY(_pt(sibi,443,229))
			return
		self.caption = sibi.Box(Pt(80, 166), Pt(315, 184))
		self.previous = sibi.MXY(Pt(130, 94))
		self.next = sibi.MXY(Pt(130, 111))
		self.audition = sibi.MXY(Pt(208, 124))

	def getTextInfo(self):
		text = self.caption.getText()
		if not text:
			text = "Current model"
		return (self.type, self.name, text +
			", Up and Down change model, Enter auditions")

	def onUp(self):
		self.previous.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		self.next.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onEnter(self):
		self.audition.leftClick()
		return True


class AD25Adjust(AD2Knob):
	"""A wheel-adjustable AD2 2.5 control with on-demand value OCR.

	Adjustment remains immediate. Numeric tooltips are read locally after
	the final key press; superseded results are discarded.
	"""

	def __init__(self, name, sibi, x, y, opt=()):
		super(AD25Adjust, self).__init__(name, sibi, Pt(x, y), opt)
		self.value_available = None

	@staticmethod
	def cleanValue(text):
		"""Reject background OCR while preserving short numeric AD2 values."""
		if not text:
			return ""
		text = " ".join(text.strip().split())
		if text in ("Not visible", "Empty"):
			return ""
		# Real parameter values are compact and contain a number (for example
		# -6.0 dB, 145 ms, 1.00 kHz or 52%).  Long menu/model fragments are the
		# source of the reported garbage and must never be spoken as a value.
		if len(text) > 24 or not any(ch.isdigit() for ch in text):
			return ""
		allowed = set("0123456789.,+- %/():abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
		if any(ch not in allowed for ch in text):
			return ""
		# Letters are permitted only when they form a familiar value unit.  This
		# rejects short OCR debris such as "1 f A" as well as long background
		# text while retaining values such as 1.00 kHz and -12.0 dB.
		letter_text = "".join(ch if ch.isalpha() else " " for ch in text)
		units = {word.lower() for word in letter_text.split()}
		known_units = {"db", "hz", "khz", "mhz", "ms", "s", "st", "bpm",
			"x", "oct", "sample", "samples"}
		if units and not units.issubset(known_units):
			return ""
		return text

	def getTextInfo(self):
		# The redesigned interface does not create a popup for every knob and
		# slider.  It is still a valid, keyboard-adjustable control, so never
		# describe the control itself as invisible.
		type, name, text = super(AD25Adjust, self).getTextInfo()
		text = self.cleanValue(text)
		if not text:
			self.value_available = False
			text = "Adjustable"
		else:
			self.value_available = True
		return (type, name, text)

	def onUp(self):
		self.kbox.moveTo()
		MouseScroll(120)
		self._readValueAfter()
		return True

	def onDown(self):
		self.kbox.moveTo()
		MouseScroll(-120)
		self._readValueAfter()
		return True

	def focusSet(self):
		self.sibi.ad_value_token = None
		if _wide(self.sibi):
			return Control.focusSet(self)
		return super(AD25Adjust, self).focusSet()

	def _readValueAfter(self):
		if _adRead(self):return
		from .value_popup import request_value
		request_value(self)

	def onEnter(self):
		self.kbox.moveTo()
		MouseSlowLeftClick()
		self._readValueAfter()
		return True


class AD25EQValue(ScrollLabel):
	"""Read one printed EQ value through isolated Tesseract 5."""
	def getTextInfo(self):
		return (self.type, self.name, getattr(self, "_numeric_value", "") or "Adjustable")

	def _readValue(self):
		self._numeric_value = ""
		from .value_popup import request_box_value
		request_box_value(self)
		return True

	def focusSet(self):
		self.sibi.ad_value_token = None
		super(AD25EQValue, self).focusSet()
		self._readValue()

	def _adjust(self, amount):
		# The box contains both the Freq/Gain/Q caption and its value.  Its
		# geometric centre lies on their boundary and is not wheel-active for the
		# right-hand bands in AD2 2.9.  Point inside the printed value cell.
		box = self.box.getBox()
		# Band 5 has a wider coloured separator at the left of its cell; 70%
		# still lands on that non-wheel-active edge. Bands 3/4 are verified at
		# 70%, so move only band 5 deeper into its value area.
		fraction = 88 if re.search(r'\bband 5\b', self.name, re.I) else 70
		x = box.left + (box.right - box.left) * fraction // 100
		y = (box.top + box.bottom) // 2
		MXY(box.hwnd, x, y).moveTo()
		log.info("AD2 EQ adjust control=%s point=(%d,%d) amount=%d" %
			(self.name, x, y, amount))
		MouseScroll(amount)
		return self._readValue()

	def onUp(self):return self._adjust(120)
	def onDown(self):return self._adjust(-120)
	def onLeft(self):return self._adjust(-30)
	def onRight(self):return self._adjust(30)


class AD25FXAdjust(AD25Adjust):
	"""FX control whose redesigned UI keeps the value close to the knob.

	The legacy PopupLabel looked 30--47 pixels below the knob.  On the new FX
	page that rectangle is outside the value text, so every control announced
	"Not visible".  Read the permanent caption/value strip first and give a
	useful adjustable fallback when a fader has no printed numeric value.
	"""

	def __init__(self, name, sibi, x, y, opt=()):
		super(AD25FXAdjust, self).__init__(name, sibi, x, y, opt)
		# Do not replace PopupLabel.box: it is a PopupBox and supplies
		# isVisible().  Keep a separate OCR box for the permanent FX text.
		self.value_box = sibi.Box(Pt(x - 38, y + 13), Pt(x + 38, y + 32))

	def getTextInfo(self):
		text = self.cleanValue(self.value_box.getText())
		if not text:
			# After a change the native popup can contain a more precise value.
			type, name, text = super(AD25FXAdjust, self).getTextInfo()
			if not text or text == "Not visible":
				text = "Adjustable"
			return (type, name, text)
		return (self.type, self.name, text)


class AD25Preset(SpinLabel):
	"""Preset selector for the redesigned header.

	Keep OCR away from tempo, arrows and Save to avoid garbage.  The clean name
	area is also the official entry point for the full Preset Browser.
	"""

	def __init__(self, sibi):
		if _wide(sibi):
			SpinLabel.__init__(self,"Preset",sibi,_pt(sibi,723,119),_pt(sibi,898,144),
				_pt(sibi,916,126),_pt(sibi,916,138),("slow_reaction",))
			return
		super(AD25Preset, self).__init__("Preset", sibi,
			Pt(480, 13), Pt(625, 39), Pt(667, 17), Pt(667, 31),
			("slow_reaction",))
	def onEnter(self):
		speech.speakMessage("Opening Preset Browser")
		# Preset Browser and MIDI Mapping are separate modal surfaces.  Clear
		# stale mapping state so its dialog overlay cannot capture this window.
		self.sibi.ad25_midi_mapping_open = False
		self.sibi.ad25_midi_tutorial_open = False
		self.sibi.ad25_preset_browser_open = True
		self.box.leftClick()
		time.sleep(0.35)
		pack_list = getattr(self.sibi, "ad25_pack_list", None)
		if pack_list is not None:
			pack_list.resetForOpen()
		return self.speakFocusAfter(300)


class AD25PresetBrowser(Dialog):
	"""The modal preset browser introduced by the redesigned AD2 UI."""

	def __init__(self, sibi):
		super(AD25PresetBrowser, self).__init__("Choose Preset", sibi,
			Pt(48, 43), 0, 0, ())
		# The light vertical divider between ADpak and preset lists is unique to
		# Choose Preset and remains stable while its lists scroll.  The former
		# marker sampled the OK area, which is also bright in MIDI Mapping.
		self.open_marker = sibi.MXY(Pt(267, 300))

	def isFocusable(self):
		# Only the explicit Enter action on AD25Preset opens this dialog.  The old
		# single-pixel recovery fallback sampled a bright point that also occurs on
		# the normal Edit page, permanently trapping focus in Choose Preset after
		# an overlay reload or a host-window recreation.
		opened = getattr(self.sibi, "ad25_preset_browser_open", False)
		if opened:
			self.sibi.ad25_midi_mapping_open = False
			self.sibi.ad25_midi_tutorial_open = False
		return opened


class AD25DialogCloseBtn(OpenBtn):
	"""Close a painted dialog and clear its cheap activation flag."""

	def __init__(self, name, sibi, left_top, right_bottom, state_name, opt):
		super(AD25DialogCloseBtn, self).__init__(name, sibi, left_top,
			right_bottom, None, None, opt)
		self.state_name = state_name

	def onEnter(self):
		setattr(self.sibi, self.state_name, False)
		return super(AD25DialogCloseBtn, self).onEnter()


class AD25StateClickable(Clickable):
	"""Open a painted popup while recording its state without OCR polling."""

	def __init__(self, name, sibi, left_top, right_bottom, state_name, opt):
		super(AD25StateClickable, self).__init__(name, sibi, left_top,
			right_bottom, opt)
		self.state_name = state_name

	def onEnter(self):
		setattr(self.sibi, self.state_name, True)
		return super(AD25StateClickable, self).onEnter()


class AD25ReportedClickable(Clickable):
	"""Painted action button with an explicit NVDA acknowledgement."""

	def __init__(self, name, sibi, left_top, right_bottom, message, opt=()):
		super(AD25ReportedClickable, self).__init__(name, sibi, left_top,
			right_bottom, opt)
		self.message = message

	def onEnter(self):
		self.box.leftClick()
		speech.speakMessage(self.message)
		return True


class AD25ChannelSelector(Clickable):
	"""Mixer label selector with physical-coordinate diagnostics."""

	def onEnter(self):
		box = self.box.getBox()
		log.info("AD2 channel click %s: (%d,%d)-(%d,%d), center=(%d,%d)" %
			(self.name, box.left, box.top, box.right, box.bottom,
			(box.left + box.right) // 2, (box.top + box.bottom) // 2))
		is_bus = self.name == "Bus channel"
		self.sibi.ad25_selected_channel = self.name[:-8]
		self.sibi.ad25_bus_channel_selected = is_bus
		result = super(AD25ChannelSelector, self).onEnter()
		return result


class AD25MixerChannelChooser(Control):
	"""One compact chooser for all Edit mixer channels."""

	items = (("Kick", 39), ("Snare", 115), ("Hihat", 192),
		("Tom 1", 269), ("Tom 2", 346), ("Tom 3", 423),
		("Tom 4", 500), ("Flexi 1", 577), ("Flexi 2", 654),
		("Flexi 3", 731), ("Overhead", 808), ("Room", 885),
		("Bus", 962), ("Master", 1110))

	def __init__(self, sibi):
		super(AD25MixerChannelChooser, self).__init__("Mixer channel", sibi, ())
		self.type = "Choose"
		self.index = 0
		if _wide(sibi):
			self.points=tuple(sibi.MXY(_pt(sibi,x,619)) for x in _stripX)
			return
		self.points = tuple(sibi.MXY(Pt(x, 486)) for name, x in self.items)

	def focusSet(self):
		if _wide(self.sibi):
			_syncChannel(self.sibi,self.items)
		selected = getattr(self.sibi, "ad25_selected_channel", "Kick")
		for i, (name, x) in enumerate(self.items):
			if name == selected:
				self.index = i
				break

	def getTextInfo(self):
		return (self.type, self.name,
			self.items[self.index][0] + ", Up and Down choose, Enter opens")

	def _move(self, direction):
		self.index = (self.index + direction) % len(self.items)
		self.sibi.speakAfter(0)
		return True

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onEnter(self):
		name = self.items[self.index][0]
		self.sibi.ad25_selected_channel = name
		self.sibi.ad25_bus_channel_selected = name == "Bus"
		self.points[self.index].leftClick()
		self.sibi.focusNext()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25BusSendAdjust(AD25Adjust):
	"""A source-channel send slider shown only while Bus is selected."""

	def isFocusable(self):
		return getattr(self.sibi, "ad25_bus_channel_selected", False)


class AD25SeparateOutput(Control):
	"""Keyboard access to the redesigned per-channel routing popup."""

	items = (
		("Master (default)", 525),
		("Separate Out (Pre Fader)", 563),
		("Separate Out (Pre Fader) plus Master", 582),
		("Separate Out (Post Fader)", 620),
		("Separate Out (Post Fader) plus Master", 639),
		("Route All Channels, submenu", 676),
	)

	def __init__(self, name, sibi, x):
		super(AD25SeparateOutput, self).__init__(name, sibi, ())
		self.type = "Routing menu"
		self.button = sibi.MXY(Pt(x - 20, 647))
		self.menu_left = max(15, min(x - 24, 885))
		self.index = 0
		self.opened = False
		self.current = "Current routing unknown"

	def _point(self):
		return self.sibi.MXY(Pt(self.menu_left + 130,
			self.items[self.index][1]))

	def getTextInfo(self):
		if self.opened:
			return (self.type, self.name, self.items[self.index][0])
		return (self.type, self.name, self.current + ", Press Enter to open")

	def _detectSelected(self):
		# The currently routed item uses the darkest row background.  Read it
		# before moving the mouse, otherwise hover and selection would both be
		# highlighted and the result would be ambiguous.
		candidates = []
		for index in range(5):
			point = self.sibi.MXY(Pt(self.menu_left + 130,
				self.items[index][1]))
			color = point.PixelColor()
			brightness = sum((color >> shift) & 0xff for shift in (0, 8, 16))
			candidates.append((brightness, index))
		return min(candidates)[1]

	def onEnter(self):
		if not self.opened:
			self.button.leftClick()
			self.opened = True
			time.sleep(0.08)
			self.index = self._detectSelected()
			self.current = self.items[self.index][0]
			self._point().moveTo()
			self.sibi.speakAfter(self.reactionTime())
			return True
		self.current = self.items[self.index][0]
		self._point().leftClick()
		self.opened = False
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		if self.opened and self.index < len(self.items) - 1:
			self.index += 1
			self._point().moveTo()
			self.sibi.speakAfter(0)
		return True

	def onUp(self):
		if self.opened and self.index > 0:
			self.index -= 1
			self._point().moveTo()
			self.sibi.speakAfter(0)
		return True

	def onEscape(self):
		if not self.opened:
			return False
		self.sibi.MXY(Pt(600, 300)).leftClick()
		self.opened = False
		self.sibi.speakAfter(0)
		return True


class AD25SwitchBtn(SwitchBtn):
	"""Switch button that accepts the redesigned UI's colour variants."""
	_diagnostic_names = frozenset(("Tom 1 mute", "Flexi 2 mute",
		"Flexi 2 solo", "Master mute"))
	_best_pixel_names = frozenset(("Flexi 2 mute", "Master mute"))
	_small_module_names = frozenset(("noise", "compressor", "distortion",
		"eq", "tape", "shape", "saturator", "cut"))

	def __init__(self, name, sibi, left_top, right_bottom, disabled_color,
			off_colors, on_colors, opt):
		off = off_colors[0] if isinstance(off_colors, tuple) else off_colors
		on = on_colors[0] if isinstance(on_colors, tuple) else on_colors
		super(AD25SwitchBtn, self).__init__(name, sibi, left_top, right_bottom,
			disabled_color, off, on, opt)
		self.off_colors = off_colors if isinstance(off_colors, tuple) else (off_colors,)
		self.on_colors = on_colors if isinstance(on_colors, tuple) else (on_colors,)

	@staticmethod
	def _distance(a, b):
		return sum((((a >> shift) & 0xff) - ((b >> shift) & 0xff)) ** 2
			for shift in (0, 8, 16))

	def getStateText(self):
		box = self.box.getBox()
		# Do not classify the redesigned M/S buttons from one pixel.  With JUCE
		# scaling that pixel can land on an anti-aliased letter edge, making some
		# channels read Off forever even though the switch did toggle.  Sample a
		# small neighbourhood and use the majority classification instead.
		best_on = None
		best_off = None
		on_samples = 0
		off_samples = 0
		for dx in (-3, 0, 3):
			for dy in (-3, 0, 3):
				color = PixelColor(box.hwnd, box.left + dx, box.top + dy)
				off_distance = min(self._distance(color, c)
					for c in self.off_colors)
				on_distance = min(self._distance(color, c)
					for c in self.on_colors)
				best_off = off_distance if best_off is None else min(best_off, off_distance)
				best_on = on_distance if best_on is None else min(best_on, on_distance)
				if on_distance < off_distance:
					on_samples += 1
				else:
					off_samples += 1
		# The bright active fill occupies fewer pixels than the dark outline, so
		# majority voting still misread some active buttons.  Compare the best
		# representative pixel for each palette instead.
		if (self.name in self._best_pixel_names or
				self.name.lower().split()[-1] in self._small_module_names):
			return self.on_text if best_on < best_off else self.off_text
		return self.on_text if on_samples > off_samples else self.off_text

	def onEnter(self):
		box = self.box.getBox()
		log.info("AD2 switch click %s: (%d,%d)" %
			(self.name, box.left, box.top))
		if self.name.lower().split()[-1] in self._small_module_names:
			# The redesigned module dots are only a few pixels wide.  JUCE
			# scaling can move their centre 1--3 pixels away from the nominal
			# point, so locate the closest palette pixel before clicking.
			candidates=[]
			for dx in range(-7,8):
				for dy in range(-7,8):
					color=PixelColor(box.hwnd,box.left+dx,box.top+dy)
					distance=min(self._distance(color,c)
						for c in self.off_colors+self.on_colors)
					candidates.append((distance,dx*dx+dy*dy,box.left+dx,box.top+dy))
			candidates.sort()
			_,_,x,y=candidates[0]
			log.info("AD2 switch resolved %s: (%d,%d)" % (self.name,x,y))
			Box(box.hwnd,x,y).leftClick()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.name not in self._diagnostic_names:
			return super(AD25SwitchBtn, self).onEnter()
		points = tuple((dx, dy) for dy in (-3, 0, 3) for dx in (-3, 0, 3))
		before = tuple("%06x" % PixelColor(box.hwnd,
			box.left + dx, box.top + dy) for dx, dy in points)
		if self.name == "Tom 1 mute":
			candidates = []
			for dx in range(-24, 25, 2):
				for dy in range(-12, 13, 2):
					color = PixelColor(box.hwnd, box.left + dx, box.top + dy)
					distance = min(self._distance(color, c)
						for c in self.off_colors + self.on_colors)
					candidates.append((distance, box.left + dx,
						box.top + dy, color))
			candidates.sort(key=lambda item: item[0])
			log.info("AD2 switch nearby %s candidates=%s" % (self.name,
				";".join("(%d,%d,%06x,d=%d)" % (x, y, color, distance)
					for distance, x, y, color in candidates[:8])))
		before_state = self.getStateText()
		result = super(AD25SwitchBtn, self).onEnter()
		# Temporary diagnostic delay: let JUCE repaint before sampling again.
		time.sleep(0.08)
		after = tuple("%06x" % PixelColor(box.hwnd,
			box.left + dx, box.top + dy) for dx, dy in points)
		after_state = self.getStateText()
		log.info("AD2 switch diagnostic %s beforeState=%s afterState=%s changed=%s before=%s after=%s" %
			(self.name, before_state, after_state, before != after,
			",".join(before), ",".join(after)))
		return result


class AD25PointSwitch(AD25SwitchBtn):
	"""Read state at one pixel, but activate an explicit UI point."""

	def __init__(self, name, sibi, state_point, action_point, disabled_color,
			off_colors, on_colors, opt):
		super(AD25PointSwitch, self).__init__(name, sibi, state_point, state_point,
			disabled_color, off_colors, on_colors, opt)
		self.action = sibi.MXY(action_point)

	def onEnter(self):
		self.action.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25OCRList(Control):
	"""Expose a visually drawn vertical list as one keyboard control."""

	def __init__(self, name, sibi, left, right, first_y, step, count,
			activate_on_move=False, skip_empty=False):
		super(AD25OCRList, self).__init__(name, sibi, ())
		self.type = "List"
		self.index = 0
		self.activate_on_move = activate_on_move
		self.skip_empty = skip_empty
		self.rows = []
		for row in range(count):
			y = first_y + row * step
			self.rows.append(sibi.Box(Pt(left, y - 11), Pt(right, y + 11)))

	def getTextInfo(self):
		text = self.rows[self.index].getText()
		if not text:
			text = "No result"
		return (self.type, self.name, text)

	def _move(self, direction):
		candidate = self.index + direction
		while 0 <= candidate < len(self.rows):
			if not self.skip_empty or self.rows[candidate].getText():
				self.index = candidate
				if self.activate_on_move:
					self.rows[self.index].leftClick()
				return
			candidate += direction

	def onUp(self):
		self._move(-1)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		self._move(1)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onHome(self):
		self.index = 0
		if self.activate_on_move:
			self.rows[self.index].leftClick()
		self.sibi.speakAfter(0)
		return True

	def onEnd(self):
		self.index = len(self.rows) - 1
		if self.activate_on_move:
			self.rows[self.index].leftClick()
		self.sibi.speakAfter(0)
		return True

	def onEnter(self):
		self.rows[self.index].leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25PresetPackList(AD25OCRList):
	"""Preset source list with a non-selectable heading after All Presets."""

	def __init__(self, sibi):
		Control.__init__(self, "ADpak or playlist", sibi, ())
		self.type = "List"
		self.index = 0
		self.activate_on_move = True
		self.skip_empty = False
		self.results = None
		# All Presets is followed by the ADPAK PLAYLISTS heading.  The heading
		# must not become a cursor position.
		self.rows = [sibi.Box(Pt(85, 64), Pt(260, 86))]
		for row in range(16):
			y = 145 + row * 33
			self.rows.append(sibi.Box(Pt(85, y - 11), Pt(260, y + 11)))
		self.scroll_point = sibi.MXY(Pt(180, 640))

	def resetForOpen(self):
		# AD2 preserves the previous native scroll offset.  Always return the
		# source viewport to the top when the browser opens so our visual row
		# indexes and the visible content start in sync.
		for unused in range(20):
			self.scroll_point.mouseScroll(120)
		time.sleep(0.15)
		self.index = 0
		self.rows[0].leftClick()
		self._resetResults()

	def _resetResults(self):
		if self.results is not None:
			self.results.setSource(self.index == 0)

	def _move(self, direction):
		super(AD25PresetPackList, self)._move(direction)
		self._resetResults()

	def _scrollViewport(self, direction, row_index):
		old_text = self.rows[row_index].getText()
		for unused in range(3):
			self.scroll_point.mouseScroll(120 if direction < 0 else -120)
			time.sleep(0.18)
			new_text = self.rows[row_index].getText()
			upper = new_text.upper() if new_text else ""
			if "VIEW MORE" in upper:
				self.scroll_point.mouseScroll(120)
				return False
			if "PLAYLIST" in upper:
				continue
			if new_text and new_text != old_text:
				self.index = row_index
				self.rows[self.index].leftClick()
				self._resetResults()
				self.sibi.speakAfter(0)
				return True
		return False

	def onDown(self):
		if self.index < len(self.rows) - 1:
			return super(AD25PresetPackList, self).onDown()
		if not self._scrollViewport(1, len(self.rows) - 1):
			speech.speakMessage("End of ADpak list")
		return True

	def onUp(self):
		# All Presets is fixed above the independently scrolling ADpak viewport.
		if self.index > 1:
			return super(AD25PresetPackList, self).onUp()
		if self.index == 1 and self._scrollViewport(-1, 1):
			return True
		if self.index == 1:
			self.index = 0
			self.rows[0].leftClick()
			self._resetResults()
			self.sibi.speakAfter(0)
		return True

	def onEnter(self):
		result = super(AD25PresetPackList, self).onEnter()
		self._resetResults()
		return result


class AD25PresetResultList(AD25OCRList):
	"""Preset rows whose vertical layout changes when an ADpak is selected."""

	def __init__(self, sibi):
		Control.__init__(self, "Preset results", sibi, ())
		self.type = "Choose"
		self.index = 0
		self.activate_on_move = True
		self.skip_empty = True
		self.source_all = True
		self.needs_reset = True
		self.scroll_point = sibi.MXY(Pt(650, 620))
		self._buildRows()

	def _buildRows(self):
		# All Presets has no source banner.  ADpaks and playlists insert a large
		# banner, moving the same 34-pixel rows down by 144 pixels.
		first_y, count = (160, 16) if self.source_all else (304, 11)
		self.rows = []
		for row in range(count):
			y = first_y + row * 34
			self.rows.append(self.sibi.Box(Pt(310, y - 9), Pt(500, y + 9)))
		self.index = 0

	def setSource(self, source_all):
		self.source_all = source_all
		self.needs_reset = True
		self._buildRows()

	def _cleanText(self, text):
		return text.strip(" |'\t\r\n") if text else ""

	def _validText(self, text):
		if not text or len(text) > 60:
			return False
		upper = text.upper()
		for unwanted in ("SORT:", "SOUND IDEAL", "ACOUSTIC", "PERCUSSION"):
			if unwanted in upper:
				return False
		return any(ch.isalpha() for ch in text)

	def getTextInfo(self):
		text = self._cleanText(self.rows[self.index].getText())
		if not self._validText(text):
			text = "Unreadable preset row"
		return (self.type, self.name, text)

	def focusSet(self):
		super(AD25PresetResultList, self).focusSet()
		if self.needs_reset:
			# The native results viewport preserves its previous scroll position.
			for unused in range(20):
				self.scroll_point.mouseScroll(120)
			time.sleep(0.18)
			self._buildRows()
			self.needs_reset = False
		# Merely tabbing into the result list must not activate a preset.
		# Selection remains automatic when Up/Down moves to another row.

	def _moveValid(self, direction):
		candidate = self.index + direction
		while 0 <= candidate < len(self.rows):
			text = self._cleanText(self.rows[candidate].getText())
			if self._validText(text):
				self.index = candidate
				self.rows[self.index].leftClick()
				self.sibi.speakAfter(0)
				return True
			candidate += direction
		return False

	def _scrollViewport(self, direction, row_index):
		old_text = self._cleanText(self.rows[row_index].getText())
		self.scroll_point.mouseScroll(120 if direction < 0 else -120)
		time.sleep(0.20)
		new_text = self._cleanText(self.rows[row_index].getText())
		if self._validText(new_text) and new_text != old_text:
			self.index = row_index
			self.rows[self.index].leftClick()
			self.sibi.speakAfter(0)
			return True
		return False

	def onDown(self):
		if self._moveValid(1):
			return True
		if not self._scrollViewport(1, len(self.rows) - 1):
			speech.speakMessage("End of preset results")
		return True

	def onUp(self):
		if self._moveValid(-1):
			return True
		if not self._scrollViewport(-1, 0):
			speech.speakMessage("Start of preset results")
		return True

	def onEnter(self):
		self.rows[self.index].leftClick()
		return True


class AD25BeatsStyleMenu(Dialog):
	"""Style drop-down on the Beats page."""

	def __init__(self, sibi):
		super(AD25BeatsStyleMenu, self).__init__("Style menu", sibi,
			Pt(278, 88), 0, 0, ())

	def isFocusable(self):
		return getattr(self.sibi, "ad25_beats_style_open", False)


class AD25BeatsStyleList(AD25OCRList):
	"""The All row is separated from the remaining style rows."""

	def __init__(self, sibi):
		Control.__init__(self, "Style", sibi, ())
		self.type = "Choose"
		self.index = 0
		self.activate_on_move = False
		self.skip_empty = False
		self.rows = [sibi.Box(Pt(286, 107), Pt(397, 123))]
		for row in range(17):
			y = 146 + row * 19
			self.rows.append(sibi.Box(Pt(286, y - 8), Pt(397, y + 8)))

	def onEnter(self):
		result = super(AD25BeatsStyleList, self).onEnter()
		self.sibi.ad25_beats_style_open = False
		return result


def _AD25BeatsDialogs(sibi):
	style = AD25BeatsStyleMenu(sibi)
	style.add(AD25BeatsStyleList(sibi))
	sibi.addDialog(style)


class AD25TopMenu(Dialog):
	"""The redesigned hamburger menu in the upper-right corner."""

	def __init__(self, sibi):
		super(AD25TopMenu, self).__init__("Top menu", sibi,
			Pt(1000, 20), 0, 0, ())
		self.probe = sibi.Box(Pt(995, 30), Pt(1167, 365))

	def isFocusable(self):
		try:
			text = self.probe.getText().upper()
			return "MIDI" in text and ("TUTORIAL" in text or "ABOUT" in text)
		except Exception:
			return False


class AD25TopMenuList(Control):
	"""Expose the painted top menu as one clean cursor-key list."""

	def __init__(self, sibi):
		super(AD25TopMenuList, self).__init__("Top menu", sibi, ())
		self.type = "Menu"
		self.index = 0
		self.items = (
			("UI Scaling and Settings", 43),
			("MIDI Mapping", 63),
			("Product Status", 83),
			("Refresh MIDI Library", 123),
			("Open External MIDI folder", 143),
			("Audio Recorder", 163),
			("Open User folder", 183),
			("Addictive Drums 2 User Guide", 223),
			("Addictive Drums 2 Keymap", 243),
			("Tutorials", 263),
			("Go to XLN Audio website", 303),
			("About Addictive Drums 2", 343),
		)
		self.points = [sibi.MXY(Pt(1080, y)) for name, y in self.items]

	def getTextInfo(self):
		return (self.type, self.name, self.items[self.index][0])

	def _move(self, direction):
		self.index = max(0, min(len(self.items) - 1,
			self.index + direction))
		self.sibi.speakAfter(0)

	def onUp(self):
		self._move(-1)
		return True

	def onDown(self):
		self._move(1)
		return True

	def onHome(self):
		self.index = 0
		self.sibi.speakAfter(0)
		return True

	def onEnd(self):
		self.index = len(self.items) - 1
		self.sibi.speakAfter(0)
		return True

	def onEnter(self):
		self.points[self.index].leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25TopMenuButton(Control):
	"""Open and navigate the hamburger menu without popup detection.

	JUCE keeps keyboard focus on the painted menu button, so the button itself
	must handle cursor keys while the menu is open.
	"""

	def __init__(self, sibi):
		super(AD25TopMenuButton, self).__init__("Top menu", sibi, ())
		self.type = "Menu"
		self.button = sibi.MXY(Pt(1142, 25))
		self.opened = False
		self.index = 0
		self.items = (
			("UI Scaling and Settings", 43),
			("MIDI Mapping", 63),
			("Product Status", 83),
			("Refresh MIDI Library", 123),
			("Open External MIDI folder", 143),
			("Audio Recorder", 163),
			("Open User folder", 183),
			("Addictive Drums 2 User Guide", 223),
			("Addictive Drums 2 Keymap", 243),
			("Tutorials", 263),
			("Go to XLN Audio website", 303),
			("About Addictive Drums 2", 343),
		)
		self.points = [sibi.MXY(Pt(1080, y)) for name, y in self.items]

	def getTextInfo(self):
		if self.opened:
			return (self.type, self.name, self.items[self.index][0])
		return (self.type, self.name, "Press Enter to open")

	def _move(self, direction):
		if not self.opened:
			return False
		self.index = max(0, min(len(self.items) - 1,
			self.index + direction))
		self.sibi.speakAfter(0)
		return True

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onHome(self):
		if not self.opened:
			return False
		self.index = 0
		self.sibi.speakAfter(0)
		return True

	def onEnd(self):
		if not self.opened:
			return False
		self.index = len(self.items) - 1
		self.sibi.speakAfter(0)
		return True

	def onEnter(self):
		if not self.opened:
			self.button.leftClick()
			self.opened = True
			self.index = 0
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.index == 1: # MIDI Mapping
			self.sibi.ad25_preset_browser_open = False
			self.sibi.ad25_midi_mapping_open = True
			self.sibi.ad25_midi_tutorial_open = True
			# MouseLeftClick from the SIBI helper can leave JUCE's popup menu
			# inside its dispatch loop and hang the REAPER VST3 host.  A real
			# cursor move followed by one ordinary down/up pair behaves like the
			# native click that opens this window successfully without SIBIAC.
			self.points[self.index].moveTo()
			time.sleep(0.05)
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
			time.sleep(0.05)
			winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
		else:
			self.points[self.index].leftClick()
		self.opened = False
		return True


def _AD25TopMenuDialog(sibi):
	menu = AD25TopMenu(sibi)
	menu.add(AD25TopMenuList(sibi))
	sibi.addDialog(menu)


class AD25MidiTutorial(Dialog):
	"""First-run tutorial displayed above the MIDI Mapping window."""

	def __init__(self, sibi):
		super(AD25MidiTutorial, self).__init__("MIDI Mapping tutorial", sibi,
			# A blank point inside the light tutorial card is dark when the
			# tutorial is absent.  Nearest-colour detection is immediate and avoids
			# blocking NVDA with OCR on every navigation key.
			Pt(435, 440), 0x2b2b29, 0xeee7d8, ())

	def isFocusable(self):
		if _wide(self.sibi):
			return _midiLayer(self.sibi)=="tutorial"
		if not getattr(self.sibi, "ad25_midi_mapping_open", False):
			return False
		if not getattr(self.sibi, "ad25_midi_tutorial_open", False):
			return False
		return super(AD25MidiTutorial, self).isFocusable()


class AD25MidiMapping(Dialog):
	"""Main MIDI Mapping window in the redesigned AD2 interface."""

	def __init__(self, sibi):
		super(AD25MidiMapping, self).__init__("MIDI Mapping", sibi,
			Pt(986, 625), 0, 0, ())
		self.open_marker = sibi.MXY(Pt(986, 625))

	def isFocusable(self):
		if _wide(self.sibi):
			layer=_midiLayer(self.sibi)
			self.sibi.ad25_midi_mapping_open=layer is not None
			self.sibi.ad25_midi_tutorial_open=layer=="tutorial"
			return layer=="mapping"
		# Choose Preset has its own modal overlay.  Its distinctive divider also
		# repairs stale flags after NVDA is reloaded with that dialog already open.
		preset_marker = self.sibi.MXY(Pt(267, 300)).PixelColor()
		preset_visible = min(preset_marker & 0xff,
			(preset_marker >> 8) & 0xff,
			(preset_marker >> 16) & 0xff) > 170
		if getattr(self.sibi, "ad25_preset_browser_open", False) or preset_visible:
			self.sibi.ad25_midi_mapping_open = False
			self.sibi.ad25_midi_tutorial_open = False
			return False
		# Opening this window through the overlay is authoritative.  Do not let a
		# theme/scaling-dependent pixel sample immediately cancel modal mode and
		# expose all controls from the page behind it.
		if getattr(self.sibi, "ad25_midi_mapping_open", False):
			return True
		# Pixel recovery is only a fallback after NVDA was reloaded while the
		# mapping window was already open.
		color = self.open_marker.PixelColor()
		bright = min(color & 0xff, (color >> 8) & 0xff,
			(color >> 16) & 0xff) > 150
		if bright:
			self.sibi.ad25_midi_mapping_open = True
		return bright


class AD25MidiPieceChooser(Control):
	"""One compact stop for the eighteen painted kit-piece selectors."""

	def __init__(self, sibi):
		super(AD25MidiPieceChooser, self).__init__("Kit piece", sibi, ())
		self.type = "List"
		self.names = ("Cymbal 1", "Cymbal 2", "Cymbal 3", "Cymbal 4",
			"Cymbal 5", "Cymbal 6", "Tom 1", "Tom 2", "Tom 3", "Tom 4",
			"Ride 1", "Ride 2", "Kick", "Snare", "HiHat", "Flexi 1",
			"Flexi 2", "Flexi 3")
		self.points = []
		for i in range(len(self.names)):
			row, col = divmod(i, 6)
			# The redesigned labels are centred about 24 reference pixels to the
			# right of the old hit points.  The old points could leave AD2 on the
			# preceding piece while the overlay advanced its internal name (for
			# example Flexi announced while HiHat articulations remained visible).
			self.points.append(sibi.MXY(Pt(446 + 56 * col, 224 + 17 * row)))
		self.index = 12

	def getTextInfo(self):
		return (self.type, self.name, self.names[self.index])

	def _move(self, direction):
		self.index = (self.index + direction) % len(self.names)
		self.points[self.index].leftClick()
		articulations = getattr(self.sibi, "ad25_midi_articulations", None)
		if articulations is not None:
			articulations.resetForPiece()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onLeft(self):
		return self._move(-1)

	def onRight(self):
		return self._move(1)

	def onEnter(self):
		self.points[self.index].leftClick()
		articulations = getattr(self.sibi, "ad25_midi_articulations", None)
		if articulations is not None:
			articulations.resetForPiece()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25MidiArticulationList(Control):
	"""Dynamic list of the MIDI Learn rows for the selected kit piece.

	AD2 changes both the number and names of these rows (for example Snare has
	RimShot, Open Hit, SideStick and CC-position variants).  Read the visible
	NAME column instead of hard-coding one generic Learn button.
	"""

	def __init__(self, sibi):
		super(AD25MidiArticulationList, self).__init__(
			"Articulation", sibi, ("slow_reaction",))
		self.type = "List"
		self.index = 0
		self.first_y = 319
		self.step = 31
		self.count = 11
		if _wide(sibi):self.first_y,self.step,self.count=455,33,10
		self.names = []
		self.learn = []
		for row in range(self.count):
			y = self.first_y + row * self.step
			# Keep OCR inside the NAME column so SPECIAL labels do not pollute it.
			if _wide(sibi):
				self.names.append(sibi.Box(_pt(sibi,825,y-10),_pt(sibi,970,y+10)))
				self.learn.append(sibi.MXY(_pt(sibi,785,y)))
				continue
			self.names.append(sibi.Box(Pt(557, y - 9), Pt(690, y + 9)))
			self.learn.append(sibi.MXY(Pt(525, y)))

	def resetForPiece(self):
		self.index = 0

	def _name(self, index):
		if index < 0 or index >= self.count:
			return ""
		return self.names[index].getText().strip()

	def getTextInfo(self):
		name = self._name(self.index)
		if not name:
			name = "No articulation at this row"
		return (self.type, self.name,
			name + ", Up and Down browse, Enter starts MIDI Learn")

	def _move(self, direction):
		candidate = self.index + direction
		while 0 <= candidate < self.count:
			if self._name(candidate):
				self.index = candidate
				self.sibi.speakAfter(0)
				return True
			candidate += direction
		self.speak("No more articulations")
		return True

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onEnter(self):
		name = self._name(self.index)
		if not name:
			self.speak("No articulation at this row")
			return True
		self.learn[self.index].leftClick()
		self.speak("Learn activated for %s, play a MIDI note" % name)
		return True


class AD25MidiPresetChooser(Control):
	"""Keyboard overlay for AD2's painted two-level mapping-preset menu."""

	def __init__(self, sibi):
		super(AD25MidiPresetChooser, self).__init__("Mapping preset", sibi, ())
		self.type = "Menu"
		self.button = sibi.MXY(Pt(520, 50))
		self.names = ("Empty", "AD2 Standard", "General MIDI", "2box",
			"Alesis", "Efnote", "GEWA", "Hampback", "MegaDRUM",
			"Millenium", "Nux", "Other plugins", "Roland", "Simmons",
			"Yamaha")
		# Verified fixed submenu labels.  Prefer these over OCR one vendor at a
		# time; the narrow JUCE popup font otherwise produces random characters.
		self.known_submenus = {
			3: ("DrumIt Five",),
			4: ("Crimson II", "DM Lite", "DM10", "DM6", "DM7", "DM8",
				"Nitro", "Nitro Mesh", "Prime", "Strike Pro"),
			6: ("Generic GEWA",),
			10: ("DM1X",),
			11: ("Logic Drum Kit Designer", "MT Pro Drum Kit 2",
				"Steven Slate Drums SSD5", "Toontrack EZD3",
				"Toontrack SD3", "XLN Audio XO"),
			12: ("Legacy", "Generic Roland", "TD-02", "TD-07", "TD-17",
				"TD-27", "TD-27 Digital Pads", "TD-50",
				"TD-50X Digital Pads"),
			13: ("SD600",),
			14: ("DTX 400", "DTX 402K", "DTX 432K", "DTX 452K",
				"DTX 500", "DTX 502", "DTX 522K", "DTX 532K",
				"DTX 562K", "DTX 720K", "DTX 760HWK", "DTX 760K",
				"DTX 900", "DTX 920HWK", "DTX 920K", "DTX6",
				"DTXPLORER", "DTXPRESS IV", "DTXPRESS IV basic"),
		}
		self.points = []
		for i in range(len(self.names)):
			y = 70 + 20 * i if i < 3 else 150 + 20 * (i - 3)
			self.points.append(sibi.MXY(Pt(555, y)))
		# Yamaha is the last visible row.  The generic continuation formula
		# lands below the rounded popup edge, leaving the preceding Simmons
		# submenu on screen.  Use the measured centre of the Yamaha row.
		self.points[14] = sibi.MXY(Pt(555, 358))
		self.sub_rows = [sibi.Box(Pt(625, y - 9), Pt(755, y + 9))
			for y in range(70, 451, 20)]
		self.sub_markers = [sibi.MXY(Pt(748, y))
			for y in range(70, 451, 20)]
		self.legacy_names = ("HandSonic 10", "HD-1", "HD-1 Basic", "HD-3",
			"TD-1", "TD-10", "TD-11", "TD-12", "TD-12 Basic", "TD-15",
			"TD-20", "TD-25", "TD-3", "TD-30", "TD-4", "TD-4 Basic",
			"TD-5", "TD-6", "TD-7", "TD-8", "TD-9")
		# The native popup shows nineteen rows at once.  Its bottom view is the
		# same list shifted by two rows, exposing TD-8 and TD-9.
		self.legacy_rows = [sibi.Box(Pt(790, 305 + 20 * row),
			Pt(905, 325 + 20 * row)) for row in range(19)]
		self.index = 1
		self.sub_index = 0
		self.known_index = 0
		self.legacy_index = 0
		self.legacy_scrolled = False
		self.level = 0
		self.opened = False

	def getTextInfo(self):
		if not self.opened:
			return (self.type, self.name,
				"Press Enter to open, current AD2 Standard")
		if self.level == 0:
			suffix = ", Right Arrow opens submenu" if self.index >= 3 else ""
			return (self.type, self.name, self.names[self.index] + suffix)
		if self.level == 2:
			text = self.legacy_names[self.legacy_index]
			return ("Submenu", "Roland Legacy", text)
		known = self.known_submenus.get(self.index)
		if known:
			text = known[self.known_index]
			if self.index == 12 and self.known_index == 0:
				text += ", Right Arrow opens submenu"
			return ("Submenu", self.names[self.index], text)
		text = self.sub_rows[self.sub_index].getText().strip()
		if not text:
			text = "Unreadable submenu item"
		return ("Submenu", self.names[self.index], text)

	def _findSubItem(self, direction=1):
		candidate = self.sub_index
		while 0 <= candidate < len(self.sub_rows):
			# A submenu row has a light JUCE popup background.  Checking it before
			# OCR prevents labels from the dark mapping page behind the popup from
			# becoming garbage menu items.
			color = self.sub_markers[candidate].PixelColor()
			light = min(color & 0xff, (color >> 8) & 0xff,
				(color >> 16) & 0xff) > 125
			text = self.sub_rows[candidate].getText().strip() if light else ""
			if text and any(ch.isalnum() for ch in text):
				self.sub_index = candidate
				return True
			candidate += direction
		return False

	def onEnter(self):
		if not self.opened:
			self.button.leftClick()
			self.opened = True
			self.level = 0
			self.points[self.index].moveTo()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.level == 0 and self.index >= 3:
			return self.onRight()
		if self.level == 0:
			self.points[self.index].leftClick()
		elif self.level == 1:
			self.sub_rows[self.sub_index].leftClick()
		else:
			self._legacyRow().leftClick()
		self.opened = False
		self.level = 0
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onUp(self):
		if not self.opened:
			return True
		if self.level == 2:
			if self.legacy_index > 0:
				self.legacy_index -= 1
				self._positionLegacyRow()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.level == 0:
			self.index = (self.index - 1) % len(self.names)
			self.points[self.index].moveTo()
		else:
			known = self.known_submenus.get(self.index)
			if known:
				if self.known_index > 0:
					self.known_index -= 1
					self._positionKnownRow()
			else:
				self.sub_index -= 1
				if not self._findSubItem(-1):
					self.sub_index += 1
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		if not self.opened:
			return True
		if self.level == 2:
			if self.legacy_index < len(self.legacy_names) - 1:
				self.legacy_index += 1
				self._positionLegacyRow()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.level == 0:
			self.index = (self.index + 1) % len(self.names)
			self.points[self.index].moveTo()
		else:
			known = self.known_submenus.get(self.index)
			if known:
				if self.known_index < len(known) - 1:
					self.known_index += 1
					self._positionKnownRow()
			else:
				self.sub_index += 1
				if not self._findSubItem(1):
					self.sub_index -= 1
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onRight(self):
		if (self.opened and self.level == 1 and self.index == 12 and
				self.known_index == 0):
			# Legacy is a third-level Roland menu.  Hover its real row so JUCE
			# paints that child menu; its entries are calibrated separately.
			self.sub_rows[self.sub_index].moveTo()
			time.sleep(0.35)
			self.level = 2
			self.legacy_index = 0
			self.legacy_scrolled = False
			self.legacy_rows[0].moveTo()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if not self.opened or self.level != 0 or self.index < 3:
			return True
		self.points[self.index].moveTo()
		time.sleep(0.30)
		self.level = 1
		self.known_index = 0
		self.sub_index = 0
		self._findSubItem(1)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onLeft(self):
		if self.opened and self.level == 2:
			self.level = 1
			self.sub_rows[self.sub_index].moveTo()
			self.sibi.speakAfter(self.reactionTime())
			return True
		if self.opened and self.level == 1:
			self.level = 0
			self.points[self.index].moveTo()
			self.sibi.speakAfter(self.reactionTime())
		return True

	def onEscape(self):
		if self.opened:
			self.button.leftClick()
			self.opened = False
			self.level = 0
			self.sibi.speakAfter(0)
			return True
		return False

	def _legacyRow(self):
		row = self.legacy_index - 2 if self.legacy_scrolled else self.legacy_index
		row = max(0, min(row, len(self.legacy_rows) - 1))
		return self.legacy_rows[row]

	def _positionKnownRow(self):
		"""Keep fixed-label navigation inside the real painted row array."""
		self.sub_index = max(0, min(self.known_index,
			len(self.sub_rows) - 1))
		self.sub_rows[self.sub_index].moveTo()

	def _positionLegacyRow(self):
		# Enter the two-row-shifted bottom view only when it is needed, and
		# restore the top view when navigating back to its first two entries.
		if self.legacy_index >= 19 and not self.legacy_scrolled:
			self.legacy_rows[-1].moveTo()
			MouseScroll(-240)
			time.sleep(0.18)
			self.legacy_scrolled = True
		elif self.legacy_index <= 1 and self.legacy_scrolled:
			self.legacy_rows[0].moveTo()
			MouseScroll(240)
			time.sleep(0.18)
			self.legacy_scrolled = False
		self._legacyRow().moveTo()


class AD25MidiSettingsTabs(Control):
	"""One keyboard control for the three painted MIDI-settings tabs."""

	def __init__(self, sibi):
		super(AD25MidiSettingsTabs, self).__init__(
			"MIDI settings page", sibi, ())
		self.type = "Page"
		self.names = ("CC HiHat", "Positional", "Cym Chokes")
		self.points = (sibi.MXY(Pt(124, 194)),
			sibi.MXY(Pt(233, 194)), sibi.MXY(Pt(344, 194)))
		if _wide(sibi):self.points=tuple(sibi.MXY(_pt(sibi,x,329)) for x in (338,453,573))
		# The overlay is first introduced while the user is on Cym Chokes.
		# Thereafter this value follows every keyboard page change.
		if not hasattr(sibi, "ad25_midi_settings_page"):
			sibi.ad25_midi_settings_page = 0 if _wide(sibi) else 2

	def getTextInfo(self):
		index = getattr(self.sibi, "ad25_midi_settings_page", 2)
		return (self.type, self.name, self.names[index])

	def _move(self, direction):
		index = (getattr(self.sibi, "ad25_midi_settings_page", 2) +
			direction) % len(self.names)
		self.sibi.ad25_midi_settings_page = index
		self.points[index].leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onLeft(self):
		return self._move(-1)

	def onRight(self):
		return self._move(1)

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onEnter(self):
		index = getattr(self.sibi, "ad25_midi_settings_page", 2)
		self.points[index].leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25MidiChokeSwitch(Control):
	"""Fast state-aware switch for one cymbal's painted choke toggle."""

	def __init__(self, name, sibi, x, y):
		super(AD25MidiChokeSwitch, self).__init__(name, sibi, ())
		self.type = "Switch"
		self.point = sibi.MXY(Pt(x, y))

	def _isOn(self):
		color = self.point.PixelColor()
		blue = color & 0xff
		green = (color >> 8) & 0xff
		red = (color >> 16) & 0xff
		return green > red + 20 and green > blue + 20

	def getTextInfo(self):
		return (self.type, self.name, "On" if self._isOn() else "Off")

	def onEnter(self):
		self.point.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


def _AD25MidiDialogs(sibi):
	if _wide(sibi):
		_wideMidiTutorial(sibi)
	else:
		tutorial = AD25MidiTutorial(sibi)
		tutorial.add(AD25DialogCloseBtn("Close tutorial", sibi,
			Pt(468, 474), Pt(468, 474), "ad25_midi_tutorial_open",
			("silent_action",)))
		tutorial.add(Label("Tutorial page", sibi, Pt(565, 455), Pt(610, 482),
			("dynamic_text",)))
		tutorial.add(OpenBtn("Next tutorial page", sibi, Pt(699, 474), Pt(699, 474),
			None, None, ("silent_action",)))
		sibi.addDialog(tutorial)
	
	mapping = AD25MidiMapping(sibi)
	mapping.add(AD25SectionSelector("MIDI Mapping section", sibi,
		"ad25_midi_section", ("Mapping presets", "Kit piece mapping",
			"Hi-hat and cymbal settings", "MIDI note list", "Dialog actions")))

	def addMidiSection(ctrl, section, settings_page=None):
		ctrl.isFocusable = lambda section=section, settings_page=settings_page: \
			getattr(sibi, "ad25_midi_section", 0) == section and \
			(settings_page is None or getattr(sibi,
				"ad25_midi_settings_page", 2) == settings_page)
		mapping.add(ctrl)

	addMidiSection(AD25MidiPresetChooser(sibi), 0)
	addMidiSection(Clickable("Save mapping preset", sibi,
		Pt(645, 45), Pt(690, 62), ("silent_action",)), 0)
	addMidiSection(Clickable("Set as default", sibi,
		Pt(710, 45), Pt(790, 62), ("silent_action",)), 0)
	addMidiSection(AD25LevelBar("Global velocity", sibi,
		*  ((_pt(sibi,602,209),_pt(sibi,602,299)) if _wide(sibi) else (Pt(340,92),Pt(340,166))), 0x2b2b29,
		(0x77756e, 0xaaa69c), ()), 1)
	addMidiSection(AD25MidiPieceChooser(sibi), 1)
	articulations = AD25MidiArticulationList(sibi)
	sibi.ad25_midi_articulations = articulations
	addMidiSection(articulations, 1)
	addMidiSection(_adjust(sibi,"Velocity modifier",717,455,AD2Modifier) if _wide(sibi) else AD25Adjust("Velocity modifier", sibi, 425, 290), 1)

	addMidiSection(AD25MidiSettingsTabs(sibi), 2)
	addMidiSection(_adjust(sibi,"Hi-hat CC number",481,624,AD25Adjust) if _wide(sibi) else AD25Adjust("Hi-hat CC number", sibi, 250, 480), 2, 0)
	addMidiSection(_adjust(sibi,"Secondary hi-hat CC number",481,650,AD25Adjust) if _wide(sibi) else AD25Adjust("Secondary hi-hat CC number", sibi, 250, 505), 2, 0)
	addMidiSection(Clickable("Reverse hi-hat CC", sibi,
		Pt(95, 530), Pt(115, 548), ("silent_action",)), 2, 0)
	addMidiSection(_adjust(sibi,"Foot close sensitivity",525,732,AD25Adjust) if _wide(sibi) else AD25Adjust("Foot close sensitivity", sibi, 250, 610), 2, 0)
	addMidiSection(_adjust(sibi,"Foot splash sensitivity",525,754,AD25Adjust) if _wide(sibi) else AD25Adjust("Foot splash sensitivity", sibi, 250, 630), 2, 0)

	for name, y in (("Cymbal 1 choke", 264), ("Cymbal 2 choke", 285),
		("Cymbal 3 choke", 306), ("Cymbal 4 choke", 338),
		("Cymbal 5 choke", 359), ("Cymbal 6 choke", 380),
		("Ride 1 choke", 412), ("Ride 2 choke", 433)):
		addMidiSection(AD25MidiChokeSwitch(name, sibi, 112, y), 2, 2)

	# The Positional page has the same five controls for Snare, Ride 1 and
	# Ride 2.  Keep them in visual group order so Tab follows the page from
	# top to bottom instead of interleaving the three instruments.
	for piece, number_y, range_y, velocity_y in (
		("Snare", 272, 301, 331),
		("Ride 1", 414, 442, 472),
		("Ride 2", 556, 584, 614)):
		addMidiSection(AD25Adjust(
			piece + " positional CC number", sibi, 164, number_y), 2, 1)
		addMidiSection(AD25ReportedClickable(
			"Learn " + piece + " positional CC", sibi,
			Pt(192, number_y - 10), Pt(238, number_y + 10),
			"Learn activated for " + piece + ", move the positional controller",
			("silent_action",)), 2, 1)
		addMidiSection(AD25Adjust(
			piece + " positional range", sibi, 205, range_y), 2, 1)
		addMidiSection(AD25MidiChokeSwitch(
			piece + " CC reverse", sibi, 280, range_y), 2, 1)
		addMidiSection(AD25Adjust(
			piece + " velocity compensation", sibi, 306, velocity_y), 2, 1)

	addMidiSection(AD25OCRList("Visible MIDI notes", sibi,
		805, 1005, 110, 18, 26, False, True), 3)

	if _wide(sibi):
		cancel=AD2MidiAction(sibi,"Cancel",1188,773,"mapping",("CANCEL",))
		ok=AD2MidiAction(sibi,"OK",1276,773,"mapping",("OK",))
		cancel.onEscape=ok.onEscape=cancel.onEnter
		addMidiSection(cancel,4)
		addMidiSection(ok,4)
	else:
		addMidiSection(AD25DialogCloseBtn("Cancel", sibi,
			Pt(865, 613), Pt(935, 640), "ad25_midi_mapping_open", ("CANCEL",)), 4)
		addMidiSection(AD25DialogCloseBtn("OK", sibi,
			Pt(955, 613), Pt(1020, 640), "ad25_midi_mapping_open", ("OK",)), 4)
	sibi.addDialog(mapping)


class AD25GlobalSearch(Clickable):
	"""Enter AD2's name search with an unrestricted, clean search scope."""

	def __init__(self, sibi, pack_list):
		super(AD25GlobalSearch, self).__init__("Global search presets", sibi,
			Pt(625, 68), Pt(770, 94),
			("dynamic_text", "silent_action", "focus_will_move"))
		self.pack_list = pack_list
		self.all_presets = sibi.MXY(Pt(150, 75))

	def _clearNativeText(self):
		ctrl = winUser.VK_CONTROL
		key_a = 0x41
		back = winUser.VK_BACK
		ctrl_scan = winUser.user32.MapVirtualKeyW(ctrl, 0)
		a_scan = winUser.user32.MapVirtualKeyW(key_a, 0)
		back_scan = winUser.user32.MapVirtualKeyW(back, 0)
		winUser.keybd_event(ctrl, ctrl_scan, 0, 0)
		winUser.keybd_event(key_a, a_scan, 0, 0)
		winUser.keybd_event(key_a, a_scan, winUser.KEYEVENTF_KEYUP, 0)
		winUser.keybd_event(ctrl, ctrl_scan, winUser.KEYEVENTF_KEYUP, 0)
		winUser.keybd_event(back, back_scan, 0, 0)
		winUser.keybd_event(back, back_scan, winUser.KEYEVENTF_KEYUP, 0)

	def onEnter(self):
		# The native search is scoped by the selected ADpak.  Return the source
		# list to its first (All Presets) row before starting a name search.
		self.all_presets.leftClick()
		self.pack_list.index = 0
		time.sleep(0.15)
		self.box.leftClick()
		time.sleep(0.1)
		self._clearNativeText()
		speech.speakMessage("Global search, previous text cleared")
		return True


def _AD25PresetBrowser(sibi):
	if _wide(sibi): return _wideBrowser(sibi)
	dlg = AD25PresetBrowser(sibi)
	sibi.addDialog(dlg)

	# Four main stops: ADpak list, Search, Cancel and OK.  Arrow keys move
	# through ADpaks without adding one Tab stop per visible row.
	packs = AD25PresetPackList(sibi)
	sibi.ad25_pack_list = packs
	dlg.add(packs)
	dlg.add(AD25GlobalSearch(sibi, packs))
	# The redesigned browser starts its result rows directly below the sort
	# header.  Selecting a row loads the preset immediately, so cursor movement
	# deliberately clicks each newly focused row.
	results = AD25PresetResultList(sibi)
	packs.results = results
	dlg.add(results)
	dlg.add(AD25DialogCloseBtn("Cancel", sibi, Pt(880, 623), Pt(965, 648),
		"ad25_preset_browser_open", ("CANCEL",)))
	dlg.add(AD25DialogCloseBtn("OK", sibi, Pt(995, 623), Pt(1080, 648),
		"ad25_preset_browser_open", ("OK",)))


def _AD25EditControls(tab, sibi):
	tab.add(AD25SectionSelector("Edit page section", sibi,
		"ad25_edit_section", ("Kit piece and sound controls",
			"Mixer channel and inserts", "Mixer levels",
			"Mixer switches and routing")))

	def addEditSection(ctrl, section, condition=None):
		ctrl.isFocusable = lambda section=section, condition=condition: \
			(getattr(sibi, "ad25_edit_section", 0) == section and
			(condition is None or condition()))
		tab.add(ctrl)

	# Kit piece selection and the controls in the dark upper panel.
	# Do not reuse the legacy colour detector: the 2.5+ selected colours and
	# text layout changed, which made a visibly selected Kick announce Tom 4.
	pieces = AD25KitPieceTabs("Kit piece", sibi)
	pieces.last_active = 13 # FixedTabControl is one-based; 13 is Kick.
	kpnames = ("Cymbal 1", "Cymbal 2", "Cymbal 3", "Cymbal 4", "Cymbal 5", "Cymbal 6",
		"Tom 1", "Tom 2", "Tom 3", "Tom 4", "Ride 1", "Ride 2",
		"Kick", "Snare", "HiHat", "Flexi 1", "Flexi 2", "Flexi 3")
	for i, name in enumerate(kpnames):
		row, col = divmod(i, 6)
		x = 58 + 50 * col
		y = 195 + 18 * row
		if _wide(sibi):
			p=_pt(sibi,293+60*col,310+19*row)
			pieces.add(FixedTab(name,sibi,p,p,p,0,0,()))
			continue
		pieces.add(FixedTab(name, sibi, Pt(x, y), Pt(x + 45, y + 12),
			Pt(x, y + 6), 0, 0, ()))
	addEditSection(pieces, 0)
	addEditSection(AD25KitPieceModel(sibi), 0)
	for name, x, y in (
		("Overhead level", 72, 107), ("Room level", 344, 107),
		("Response volume", 451, 111), ("Response filter", 451, 207),
		("Main pitch", 565, 111), ("Overhead and room pitch offset", 565, 207),
	):
		if _wide(sibi):
			xy={72:(296,224),344:(589,224),451:(704,224 if y==111 else 324),565:(827,224 if y==111 else 324)}
			addEditSection(_adjust(sibi,name,*xy[x]),0)
			continue
		addEditSection(AD25Adjust(name, sibi, x, y), 0)
	addEditSection(AD25SwitchBtn("No alternate samples", sibi, Pt(497, 84), Pt(497, 84),
		0x000000, (0x1a1b19, 0x353631), (0xc9c4b4, 0xeee8d5), ("say_enabled",)), 0)
	addEditSection(YRange("Sample layer selection", sibi, Pt(510, 94), Pt(510, 218),
		0x20211e, (0x4d9aba, 0x54afd3), ()), 0)
	for name, x in (("Pitch envelope start", 642), ("Pitch envelope hold", 696),
		("Pitch envelope release", 750)):
		addEditSection(ScrollLabel(name, sibi, Pt(x-19, 207), Pt(x+20, 220), ()), 0)
	addEditSection(YBar("Pitch envelope velocity", sibi, Pt(616, 94), Pt(616, 218),
		0x20211e, (0x4d9aba, 0x54afd3), ()), 0)
	for name, x in (("Volume envelope attack", 852), ("Volume envelope decay", 906),
		("Volume envelope sustain level", 960), ("Volume envelope sustain time", 1014),
		("Volume envelope release", 1068)):
		addEditSection(ScrollLabel(name, sibi, Pt(x-22, 207), Pt(x+23, 220), ()), 0)
	addEditSection(YBar("Volume envelope velocity", sibi, Pt(815, 94), Pt(815, 218),
		0x20211e, (0x4d9aba, 0x54afd3), ()), 0)
	addEditSection(YRange("Kit piece cut range", sibi, Pt(1141, 95), Pt(1141, 219),
		0x20211e, (0x4d9aba, 0x54afd3), ()), 0)

	# One chooser replaces fourteen separate channel Tab stops.  Enter selects
	# the native strip and advances directly into that channel's Insert FX.
	addEditSection(AD25MixerChannelChooser(sibi), 1)

	# Insert FX templates.  Layout changes substantially by channel, so never
	# expose a control from a different channel merely because its old pixel is
	# still readable.
	def addFor(ctrl, channel_names):
		if _wide(sibi):
			if isinstance(ctrl,AD25Adjust) and ctrl.name.lower().endswith("noise level"):
				addEditSection(_adjust(sibi,ctrl.name[:-5]+"filter",1174 if channel_names[0] in ("Master","Bus") else 395,483),1,
					lambda:getattr(sibi,"ad25_selected_channel","") in channel_names)
			if channel_names[0]=="Master" and ctrl.name.lower().startswith(("master compressor","master distortion")):
				addEditSection(_insert(sibi,ctrl,"Master"),1,lambda:getattr(sibi,"ad25_selected_channel","")=="Master" and not _masterBus(sibi))
				return
			ctrl=_insert(sibi,ctrl,channel_names[0])
		addEditSection(ctrl, 1, lambda: \
			getattr(sibi, "ad25_selected_channel", "") in channel_names)

	def addKick(ctrl):
		addFor(ctrl, ("Kick",))

	def addSnare(ctrl):
		addFor(ctrl, ("Snare",))

	def addHihat(ctrl):
		addFor(ctrl, ("Hihat",))

	def addTom(ctrl):
		addFor(ctrl, ("Tom 1", "Tom 2", "Tom 3", "Tom 4"))

	def addFlexi(ctrl):
		addFor(ctrl, ("Flexi 1", "Flexi 2", "Flexi 3"))

	def addOverhead(ctrl):
		addFor(ctrl, ("Overhead", "Room"))

	def addRoom(ctrl):
		addFor(ctrl, ("Room",))

	def addBus(ctrl):
		addFor(ctrl, ("Bus",))

	def addMaster(ctrl):
		addFor(ctrl, ("Master",))

	# Kick template rebuilt from the current 2.9 layout.  The previous block
	# belonged to a different insert arrangement: its Trigger Gate coordinates
	# landed on unrelated controls and it exposed only four of the five EQ bands.
	for name, x, y in (
		("Kick beater front", 58, 408),
		("Noise decay", 175, 334), ("Noise level", 175, 404),
		("Compressor threshold", 233, 345), ("Compressor ratio", 271, 304),
		("Compressor attack", 271, 359), ("Compressor release", 271, 405),
		("Distortion focus", 346, 398), ("Distortion amount", 392, 407),
		("Distortion mix", 438, 407), ("Tape drive", 891, 334),
		("Tape bottom", 891, 404), ("Shape attack", 974, 334),
		("Shape sustain", 974, 404), ("Saturator threshold", 1070, 404),
		("Output trim", 1136, 304),
	):
		addKick(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705, 766), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addKick,"Kick ",band,(791,862,934,1005,1077)[band-1],parameter,y)
				continue
			addKick(AD25EQValue("EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	# Module enable dots in the 2.9 insert strip.  These are deliberately kept
	# separate from the parameter controls so disabling a module does not remove
	# its settings from keyboard review.
	# Noise and EQ place their enable dots in the module title row.  The other
	# modules place them on the second row, so sharing one y coordinate makes
	# Enter click the label and samples the background instead of the switch.
	# Noise uses a blue enabled dot and a grey disabled dot.
	addKick(AD25SwitchBtn("Noise", sibi, Pt(148, 261), Pt(148, 261),
		0x000000, (0x868584, 0x6e6d6c), (0xb3d6f3,), ("say_enabled",)))
	for name, x, y in (("Compressor", 214, 282), ("Distortion", 333, 282)):
		addKick(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addKick(AD25SwitchBtn("EQ", sibi, Pt(472, 261), Pt(472, 261),
		0x000000, (0x868584, 0x6e6d6c),
		(0xbbe0fe, 0xb3d6f3, 0x8fc8df), ("say_enabled",)))
	# Tape, Shape and Saturator use a light centre for enabled and a dark filled
	# centre for disabled, unlike the blue switches elsewhere in the interface.
	for name, x in (("Tape", 854), ("Shape", 939), ("Saturator", 1045)):
		addKick(AD25SwitchBtn(name, sibi, Pt(x, 282), Pt(x, 282),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addKick(Clickable("Previous noise type", sibi,
		Pt(136, 278), Pt(145, 290), ("silent_action",)))
	addKick(Clickable("Next noise type", sibi,
		Pt(188, 278), Pt(197, 290), ("silent_action",)))

	# Snare template: unique buzz/mic section, Noise, shifted Insert FX and
	# five-band EQ.  Coordinates were sampled from the redesigned Snare view.
	for name, x, y in (
		("Snare buzz", 58, 277), ("Snare top bottom", 58, 408),
		("Noise decay", 175, 334), ("Noise level", 175, 404),
		("Compressor threshold", 233, 345), ("Compressor ratio", 271, 304),
		("Compressor attack", 271, 359), ("Compressor release", 271, 405),
		("Distortion focus", 346, 398), ("Distortion amount", 392, 407),
		("Distortion mix", 438, 407), ("Tape drive", 891, 334),
		("Tape bottom", 891, 404), ("Shape attack", 974, 334),
		("Shape sustain", 974, 404), ("Saturator threshold", 1070, 404),
		("Output trim", 1136, 304),
	):
		addSnare(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705, 766), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addSnare,"Snare ",band,(791,862,934,1005,1077)[band-1],parameter,y)
				continue
			addSnare(AD25EQValue("Snare EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))

	if _wide(sibi):
		for name,x,y in (("Noise",372,379),("Compressor",442,401),("Distortion",552,401),
				("EQ",712,379),("Tape",1135,401),("Shape",1208,401),("Saturator",1323,401)):
			addSnare(_switch(sibi,"Snare "+name,x,y))
	# Hi-Hat has no lower-left mic balance control.  Its Insert FX strip uses
	# the same coordinates as Snare/Kick from Noise onwards.
	for name, x, y in (
		("HiHat noise decay", 175, 334), ("HiHat noise level", 175, 404),
		("HiHat compressor threshold", 233, 345), ("HiHat compressor ratio", 271, 304),
		("HiHat compressor attack", 271, 359), ("HiHat compressor release", 271, 405),
		("HiHat distortion focus", 346, 398), ("HiHat distortion amount", 392, 407),
		("HiHat distortion mix", 438, 407), ("HiHat tape drive", 891, 334),
		("HiHat tape bottom", 891, 404), ("HiHat shape attack", 974, 334),
		("HiHat shape sustain", 974, 404), ("HiHat saturator threshold", 1070, 404),
		("HiHat output trim", 1136, 304),
	):
		addHihat(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705, 766), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addHihat,"Hihat ",band,(791,862,934,1005,1077)[band-1],parameter,y)
				continue
			addHihat(AD25EQValue("HiHat EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	addHihat(AD25SwitchBtn("HiHat noise", sibi, Pt(148, 261), Pt(148, 261),
		0x000000, (0x868584, 0x6e6d6c), (0xb3d6f3,), ("say_enabled",)))
	for name, x, y in (("HiHat compressor", 214, 282),
		("HiHat distortion", 333, 282)):
		addHihat(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addHihat(AD25SwitchBtn("HiHat EQ", sibi, Pt(472, 261), Pt(472, 261),
		0x000000, (0x868584, 0x6e6d6c),
		(0xbbe0fe, 0xb3d6f3, 0x8fc8df), ("say_enabled",)))
	for name, x in (("HiHat tape", 854), ("HiHat shape", 939),
		("HiHat saturator", 1045)):
		addHihat(AD25SwitchBtn(name, sibi, Pt(x, 282), Pt(x, 282),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addHihat(Clickable("HiHat previous noise type", sibi,
		Pt(136, 278), Pt(145, 290), ("silent_action",)))
	addHihat(Clickable("HiHat next noise type", sibi,
		Pt(188, 278), Pt(197, 290), ("silent_action",)))

	# Tom 1 through Tom 4 share one redesigned Insert FX layout.
	for name, x, y in (
		("Tom noise decay", 175, 334), ("Tom noise level", 175, 404),
		("Tom compressor threshold", 233, 345), ("Tom compressor ratio", 271, 304),
		("Tom compressor attack", 271, 359), ("Tom compressor release", 271, 405),
		("Tom distortion focus", 346, 398), ("Tom distortion amount", 392, 407),
		("Tom distortion mix", 438, 407), ("Tom tape drive", 891, 334),
		("Tom tape bottom", 891, 404), ("Tom shape attack", 974, 334),
		("Tom shape sustain", 974, 404), ("Tom saturator threshold", 1070, 404),
		("Tom output trim", 1136, 304),
	):
		addTom(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705, 766), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addTom,"Tom ",band,(791,862,934,1005,1077)[band-1],parameter,y)
				continue
			addTom(AD25EQValue("Tom EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	addTom(AD25SwitchBtn("Tom noise", sibi, Pt(148, 261), Pt(148, 261),
		0x000000, (0x868584, 0x6e6d6c), (0xb3d6f3,), ("say_enabled",)))
	for name, x, y in (("Tom compressor", 214, 282),
		("Tom distortion", 333, 282)):
		addTom(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addTom(AD25SwitchBtn("Tom EQ", sibi, Pt(472, 261), Pt(472, 261),
		0x000000, (0x868584, 0x6e6d6c),
		(0xbbe0fe, 0xb3d6f3, 0x8fc8df), ("say_enabled",)))
	for name, x in (("Tom tape", 854), ("Tom shape", 939), ("Tom saturator", 1045)):
		addTom(AD25SwitchBtn(name, sibi, Pt(x, 282), Pt(x, 282),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addTom(Clickable("Tom previous noise type", sibi,
		Pt(136, 278), Pt(145, 290), ("silent_action",)))
	addTom(Clickable("Tom next noise type", sibi,
		Pt(188, 278), Pt(197, 290), ("silent_action",)))

	# Flexi 1 through Flexi 3 share the standard Insert FX layout while keeping
	# the upper response, pitch and envelope controls visible.
	for name, x, y in (
		("Flexi noise decay", 175, 334), ("Flexi noise level", 175, 404),
		("Flexi compressor threshold", 233, 345), ("Flexi compressor ratio", 271, 304),
		("Flexi compressor attack", 271, 359), ("Flexi compressor release", 271, 405),
		("Flexi distortion focus", 346, 398), ("Flexi distortion amount", 392, 407),
		("Flexi distortion mix", 438, 407), ("Flexi tape drive", 891, 334),
		("Flexi tape bottom", 891, 404), ("Flexi shape attack", 974, 334),
		("Flexi shape sustain", 974, 404), ("Flexi saturator threshold", 1070, 404),
		("Flexi output trim", 1136, 304),
	):
		addFlexi(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705, 766), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addFlexi,"Flexi ",band,(791,862,934,1005,1077)[band-1],parameter,y)
				continue
			addFlexi(AD25EQValue("Flexi EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	addFlexi(AD25SwitchBtn("Flexi noise", sibi, Pt(148, 261), Pt(148, 261),
		0x000000, (0x868584, 0x6e6d6c), (0xb3d6f3,), ("say_enabled",)))
	for name, x, y in (("Flexi compressor", 214, 282),
		("Flexi distortion", 333, 282)):
		addFlexi(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addFlexi(AD25SwitchBtn("Flexi EQ", sibi, Pt(472, 261), Pt(472, 261),
		0x000000, (0x868584, 0x6e6d6c),
		(0xbbe0fe, 0xb3d6f3, 0x8fc8df), ("say_enabled",)))
	for name, x in (("Flexi tape", 854), ("Flexi shape", 939),
		("Flexi saturator", 1045)):
		addFlexi(AD25SwitchBtn(name, sibi, Pt(x, 282), Pt(x, 282),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addFlexi(Clickable("Flexi previous noise type", sibi,
		Pt(136, 278), Pt(145, 290), ("silent_action",)))
	addFlexi(Clickable("Flexi next noise type", sibi,
		Pt(188, 278), Pt(197, 290), ("silent_action",)))

	# Overhead has a narrower four-band EQ followed by Tape/Shape, Saturator
	# and a dedicated three-source Trigger Gate.
	for name, x, y in (
		("Ambience noise decay", 175, 334), ("Ambience noise level", 175, 404),
		("Ambience compressor threshold", 233, 345),
		("Ambience compressor ratio", 271, 304),
		("Ambience compressor attack", 271, 359),
		("Ambience compressor release", 271, 405),
		("Ambience distortion focus", 346, 398),
		("Ambience distortion amount", 392, 407),
		("Ambience distortion mix", 438, 407),
		("Ambience tape drive", 770, 334), ("Ambience tape bottom", 770, 404),
		("Ambience shape attack", 854, 334), ("Ambience shape sustain", 854, 404),
		("Ambience saturator threshold", 951, 404),
		("Ambience trigger gate hold", 1027, 345),
		("Ambience trigger gate release", 1027, 405),
		("Ambience trigger gate floor", 1074, 376),
		("Ambience output trim", 1136, 304),
	):
		addOverhead(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((522, 584, 644, 705), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addOverhead,"Ambience ",band,(776,836,896,956)[band-1],parameter,y)
				continue
			addOverhead(AD25EQValue("Ambience EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	addOverhead(AD25SwitchBtn("Ambience noise", sibi, Pt(148, 261), Pt(148, 261),
		0x000000, (0x868584, 0x6e6d6c), (0xb3d6f3,), ("say_enabled",)))
	for name, x, y in (("Ambience compressor", 214, 282),
		("Ambience distortion", 333, 282)):
		addOverhead(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addOverhead(AD25SwitchBtn("Ambience EQ", sibi, Pt(472, 261), Pt(472, 261),
		0x000000, (0x868584, 0x6e6d6c),
		(0xbbe0fe, 0xb3d6f3, 0x8fc8df), ("say_enabled",)))
	for name, x in (("Ambience tape", 740), ("Ambience shape", 826),
		("Ambience saturator", 930)):
		addOverhead(AD25SwitchBtn(name, sibi, Pt(x, 282), Pt(x, 282),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	for name, y in (("Ambience trigger gate kick", 282),
		("Ambience trigger gate snare", 298), ("Ambience trigger gate toms", 314)):
		addOverhead(AD25SwitchBtn(name, sibi, Pt(996, y), Pt(996, y),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addOverhead(Clickable("Ambience previous noise type", sibi,
		Pt(136, 278), Pt(145, 290), ("silent_action",)))
	addOverhead(Clickable("Ambience next noise type", sibi,
		Pt(188, 278), Pt(197, 290), ("silent_action",)))
	addRoom(AD25Adjust("Room distance", sibi, 58, 408))

	# Bus uses the compact bus/master insert arrangement: C&D at the far left,
	# a four-band EQ, Tape/Shape/Saturator, Noise, Cut and Trigger Gate.
	for name, x, y in (
		("Bus compressor threshold", 58, 345), ("Bus compressor ratio", 98, 304),
		("Bus compressor attack", 98, 359), ("Bus compressor release", 98, 405),
		("Bus distortion focus", 174, 398), ("Bus distortion amount", 218, 407),
		("Bus distortion mix", 264, 407),
		("Bus tape drive", 643, 334), ("Bus tape bottom", 643, 404),
		("Bus shape attack", 727, 334), ("Bus shape sustain", 727, 404),
		("Bus saturator threshold", 825, 404),
		("Bus noise decay", 891, 334), ("Bus noise level", 891, 404),
		("Bus cut range", 954, 376),
		("Bus trigger gate hold", 1028, 345),
		("Bus trigger gate release", 1028, 405),
		("Bus trigger gate floor", 1074, 376),
		("Bus output trim", 1136, 304),
	):
		addBus(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((346, 408, 469, 530), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addBus,"Bus ",band,(610,680,751,822)[band-1],parameter,y)
				continue
			addBus(AD25EQValue("Bus EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	# These two submodules only respond reliably when the hollow enable dot is
	# clicked directly.  Keep their sampled state separate from that action.
	addBus(AD25PointSwitch("Bus compressor", sibi, Pt(44, 282), Pt(44, 282),
		0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addBus(AD25PointSwitch("Bus distortion", sibi, Pt(162, 282), Pt(162, 282),
		0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	for name, x, y in (("Bus EQ", 301, 261),):
		addBus(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0xb8b5aa, 0xd5d2c7),
			(0x69a9c3, 0x8fc8df), ("say_enabled",)))
	for name, x, y in (("Bus tape", 613, 282), ("Bus shape", 698, 282),
		("Bus saturator", 804, 282), ("Bus noise", 869, 261),
		("Bus cut", 935, 261)):
		addBus(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	for name, y in (("Bus trigger gate kick", 282),
		("Bus trigger gate snare", 298), ("Bus trigger gate toms", 314)):
		addBus(AD25SwitchBtn(name, sibi, Pt(996, y), Pt(996, y),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addBus(Clickable("Bus previous noise type", sibi,
		Pt(857, 278), Pt(866, 290), ("silent_action",)))
	addBus(Clickable("Bus next noise type", sibi,
		Pt(916, 278), Pt(925, 290), ("silent_action",)))

	# Master uses the same compact insert geometry as Bus, but keeps an
	# independent template so its names and focus state cannot leak into Bus.
	for name, x, y in (
		("Master compressor threshold", 58, 345), ("Master compressor ratio", 98, 304),
		("Master compressor attack", 98, 359), ("Master compressor release", 98, 405),
		("Master distortion focus", 174, 398), ("Master distortion amount", 218, 407),
		("Master distortion mix", 264, 407),
		("Master tape drive", 643, 334), ("Master tape bottom", 643, 404),
		("Master shape attack", 727, 334), ("Master shape sustain", 727, 404),
		("Master saturator threshold", 825, 404),
		("Master noise decay", 891, 334), ("Master noise level", 891, 404),
		("Master cut range", 954, 376),
		("Master trigger gate hold", 1028, 345),
		("Master trigger gate release", 1028, 405),
		("Master trigger gate floor", 1074, 376),
		("Master output trim", 1136, 304),
	):
		addMaster(AD25Adjust(name, sibi, x, y))
	for band, x in enumerate((346, 408, 469, 530), 1):
		for parameter, y in (("frequency", 400), ("gain", 414), ("Q", 428)):
			if _wide(sibi):
				_eq(sibi,addMaster,"Master ",band,(610,680,751,822)[band-1],parameter,y)
				continue
			addMaster(AD25EQValue("Master EQ band %d %s" % (band, parameter), sibi,
				Pt(x - 29, y - 5), Pt(x + 29, y + 5), ()))
	addMaster(AD25PointSwitch("Master compressor", sibi, Pt(44, 282), Pt(44, 282),
		0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addMaster(AD25PointSwitch("Master distortion", sibi, Pt(162, 282), Pt(162, 282),
		0x000000, (0x707070, 0x8c8c8c), (0xfdf4dc,), ("say_enabled",)))
	addMaster(AD25SwitchBtn("Master EQ", sibi, Pt(301, 261), Pt(301, 261),
		0x000000, (0xb8b5aa, 0xd5d2c7),
		(0x69a9c3, 0x8fc8df), ("say_enabled",)))
	for name, x, y in (("Master tape", 613, 282), ("Master shape", 698, 282),
		("Master saturator", 804, 282), ("Master noise", 869, 261),
		("Master cut", 935, 261)):
		addMaster(AD25SwitchBtn(name, sibi, Pt(x, y), Pt(x, y),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	for name, y in (("Master trigger gate kick", 282),
		("Master trigger gate snare", 298), ("Master trigger gate toms", 314)):
		addMaster(AD25SwitchBtn(name, sibi, Pt(996, y), Pt(996, y),
			0x000000, (0x707070, 0x8c8c8c),
			(0xfdf4dc,), ("say_enabled",)))
	addMaster(Clickable("Master previous noise type", sibi,
		Pt(857, 278), Pt(866, 290), ("silent_action",)))
	addMaster(Clickable("Master next noise type", sibi,
		Pt(916, 278), Pt(925, 290), ("silent_action",)))

	if _wide(sibi):
		_wideMixer(sibi,addEditSection)
		return
	# Mixer channel selection, level, mute, solo and separate output.
	channels = (("Kick", 39), ("Snare", 115), ("Hihat", 192), ("Tom 1", 269),
		("Tom 2", 346), ("Tom 3", 423), ("Tom 4", 500), ("Flexi 1", 577),
		("Flexi 2", 654), ("Flexi 3", 731), ("Overhead", 808), ("Room", 885),
		("Bus", 962), ("Master", 1110))
	for name, x in channels:
		# Keep x centred on the strip.  The 700px SIBI baseline scales to the
		# roughly 735px JUCE client; y=486 lands on the label while y=513 lands
		# on the pan control below it.
		addEditSection(AD25LevelBar(name + " level", sibi,
			Pt(x+1, 545), Pt(x+1, 650),
			0xd7d3c8, (0x696760, 0x272824), ()), 2)
		# A few redesigned strips do not place their tiny M/S buttons at the same
		# horizontal offset as the other channels.  Keep these corrections local
		# to the switches so the working faders are not disturbed.
		switch_x = x
		if name in ("Flexi 1", "Flexi 2", "Flexi 3"):
			switch_x -= 7
		elif name == "Master":
			switch_x = 1129
		# Neighbourhood diagnostics found Tom 1 M at x=263 rather than the
		# previous x=253 action point.
		mute_x = x + 3 if name == "Tom 1" else switch_x
		addEditSection(AD25SwitchBtn(name + " mute", sibi,
			Pt(mute_x-22, 535), Pt(mute_x-22, 535), 0x000000,
			(0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e),
			("say_enabled",)), 3)
		# The redesigned Master strip exposes Mute only; unlike all preceding
		# mixer channels there is no Solo button below it.
		if name != "Master":
			addEditSection(AD25SwitchBtn(name + " solo", sibi,
				Pt(switch_x-22, 553), Pt(switch_x-22, 553), 0x000000,
				(0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e),
				("say_enabled",)), 3)

	# Selecting Bus reveals one horizontal send slider above each source
	# channel from Kick through Room (Bus and Master do not send to Bus).
	for name, x in channels[:-2]:
		addEditSection(AD25BusSendAdjust(name + " send to Bus", sibi, x, 457), 3)


def _AD25FXControls(tab, sibi):
	"""Controls sampled from the redesigned two-row Send FX page."""
	if _wide(sibi):
		return _wideFX(tab,sibi)
	for fx_name, yoff in (("FX 1", 0), ("FX 2", 192)):
		for name, x, y in (
			("Delay time", 82, 111), ("Delay feedback", 153, 111),
			("Delay swing", 82, 177), ("Delay ping pong", 153, 177),
			("Delay range", 223, 153), ("Delay level", 350, 218),
			("Reverb predelay", 548, 191), ("Reverb decay", 605, 191),
			("Reverb damp", 662, 191), ("Reverb swirl", 719, 191),
			("Trigger gate hold", 1015, 136),
			("Trigger gate release", 1015, 191),
			("Trigger gate floor", 1060, 153), ("Output level", 1128, 111),
		):
			tab.add(AD25FXAdjust(fx_name + " " + name, sibi, x, y + yoff))
		tab.add(Clickable(fx_name + " previous reverb type", sibi,
			Pt(541, 117 + yoff), Pt(548, 129 + yoff), ("silent_action",)))
		tab.add(Clickable(fx_name + " next reverb type", sibi,
			Pt(735, 117 + yoff), Pt(744, 129 + yoff), ("silent_action",)))
		for band, x in enumerate((846, 916), 1):
			for parameter, y in (("frequency", 199), ("gain", 214), ("Q", 229)):
				tab.add(AD25EQValue("%s EQ band %d %s" %
					(fx_name, band, parameter), sibi,
					Pt(x - 30, y + yoff - 7), Pt(x + 30, y + yoff + 7), ()))
		for name, x, y in (("Trigger gate kick", 977, 94),
			("Trigger gate snare", 977, 110), ("Trigger gate toms", 977, 126)):
			tab.add(AD25SwitchBtn(fx_name + " " + name, sibi,
				Pt(x, y + yoff), Pt(x, y + yoff), 0x000000,
				(0xb8b5aa, 0xd5d2c7), (0x69a9c3, 0x8fc8df), ("say_enabled",)))
		tab.add(Clickable(fx_name + " routing pre", sibi,
			Pt(1112, 181 + yoff), Pt(1139, 199 + yoff), ("silent_action",)))
		tab.add(Clickable(fx_name + " routing post", sibi,
			Pt(1141, 181 + yoff), Pt(1168, 199 + yoff), ("silent_action",)))

	channels = (("Kick", 39), ("Snare", 115), ("Hihat", 192),
		("Tom 1", 269), ("Tom 2", 346), ("Tom 3", 423), ("Tom 4", 500),
		("Flexi 1", 577), ("Flexi 2", 654), ("Flexi 3", 731),
		("Overhead", 808), ("Room", 885), ("Bus", 962), ("Master", 1110))
	for name, x in channels:
		tab.add(AD25FXAdjust(name + " send to FX 1", sibi, x, 459))
		tab.add(AD25FXAdjust(name + " send to FX 2", sibi, x, 473))
	# Channel level/mute/solo controls are intentionally exposed only by the
	# Edit mixer.  Repeating them here made screen-reader navigation needlessly
	# long; the FX sends and return levels remain available on this page.
	for name, x, y in (("FX 1 return level", 1040, 545),
		("FX 2 return level", 1040, 615)):
		tab.add(AD25FXAdjust(name, sibi, x, y))


def _AD25BeatsControls(tab, sibi):
	"""Main controls of the redesigned Beats browser and transformer."""
	if _wide(sibi):
		return _wideBeats(tab,sibi)
	# Browser filters.
	tab.add(AD25StateClickable("Style filter", sibi, Pt(228, 82), Pt(331, 101),
		"ad25_beats_style_open", ("silent_action",)))
	for name, left, right in (("Tempo filter", 365, 470),
		("Time signature filter", 500, 620)):
		# Click the All/drop-down row, not the non-interactive heading above it.
		tab.add(Clickable(name, sibi, Pt(left, 82), Pt(right, 101),
			("silent_action",)))
	for name, x in (("Include beats", 659), ("Include fills", 731)):
		tab.add(AD25SwitchBtn(name, sibi, Pt(x, 57), Pt(x, 57), 0x000000,
			(0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e), ("say_enabled",)))
	search = Clickable("Beat search", sibi, Pt(655, 72), Pt(807, 94),
		("dynamic_text", "silent_action", "focus_will_move"))
	tab.add(search)
	tab.add(AD25SwitchBtn("Grid search", sibi, Pt(230, 94), Pt(230, 94), 0x000000,
		(0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e), ("say_enabled",)))

	# Three linked lists.  Moving in the first two lists refreshes the list to
	# its right; moving through variants loads the selected beat immediately.
	packs = AD25OCRList("MIDI pack", sibi, 25, 220, 76, 34, 17, True, True)
	packs.type = "Choose"
	tab.add(packs)
	main = AD25OCRList("Main beat or song", sibi, 230, 535, 166, 25, 17,
		True, True)
	main.type = "Choose"
	tab.add(main)
	variants = AD25OCRList("Beat variant", sibi, 548, 720, 166, 27, 13,
		True, True)
	variants.type = "Choose"
	tab.add(variants)
	for row in range(13):
		y = 166 + row * 27
		tab.add(Clickable("Favorite variant %d" % (row + 1), sibi,
			Pt(734, y), Pt(748, y + 12), ("silent_action",)))

	# Beat Transformer graph and global controls.
	tab.add(Clickable("Shortlist", sibi, Pt(1080, 50), Pt(1163, 75),
		("silent_action",)))
	tab.add(AD25FXAdjust("Transformer range", sibi, 848, 207))
	for name, x in (("Accent grid 1 quarter", 925),
		("Accent grid 1 eighth", 982), ("Random timing", 1055),
		("Random velocity", 1110)):
		tab.add(AD25FXAdjust(name, sibi, x, 207))

	# Per-piece velocity, mute, solo and optional reassignment.
	for row, name in enumerate(("Other", "Ride", "Toms", "Hihat", "Snare", "Kick")):
		y = 307 + row * 25
		tab.add(AD25FXAdjust(name + " velocity", sibi, 904, y))
		tab.add(AD25SwitchBtn(name + " mute", sibi, Pt(970, y), Pt(970, y),
			0x000000, (0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e), ("say_enabled",)))
		tab.add(AD25SwitchBtn(name + " solo", sibi, Pt(993, y), Pt(993, y),
			0x000000, (0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e), ("say_enabled",)))
		if name in ("Ride", "Toms", "Hihat"):
			tab.add(Clickable(name + " reassign", sibi, Pt(1010, y - 10),
				Pt(1155, y + 10), ("silent_action", "slow_reaction")))

	# Playback and transform footer.
	tab.add(Clickable("Preview selected beat", sibi, Pt(252, 573), Pt(275, 597),
		("silent_action",)))
	tab.add(Clickable("Speed", sibi, Pt(835, 503), Pt(964, 555),
		("silent_action", "slow_reaction")))
	tab.add(Clickable("Length", sibi, Pt(966, 503), Pt(1060, 555),
		("silent_action", "slow_reaction")))
	tab.add(OpenBtn("Reset all beat transformations", sibi,
		Pt(1064, 503), Pt(1165, 555), None, None, ("silent_action",)))
	tab.add(AD25SwitchBtn("Record MIDI", sibi, Pt(1096, 574), Pt(1096, 574),
		0x000000, (0x77756e, 0xaaa69c), (0xd7a34b, 0xf1c56e), ("say_enabled",)))
	tab.add(OpenBtn("Mark first beat in host", sibi, Pt(1096, 614),
		Pt(1160, 642), None, None, ("silent_action",)))


class AD25ExplorePlaylists(Control):
	"""The icon-only playlist strip on the redesigned Explore page."""

	def __init__(self, sibi):
		super(AD25ExplorePlaylists, self).__init__("Explore playlist", sibi,
			("slow_reaction",))
		self.type = "List"
		self.index = 1 # Black Velvet is the second visible thumbnail at startup.
		if _wide(sibi):
			self.title=sibi.Box(_pt(sibi,266,232),_pt(sibi,445,275))
			self.rows=[sibi.MXY(_pt(sibi,x,239)) for x in (460,485)]
			return
		self.title = sibi.Box(Pt(128, 68), Pt(310, 112))
		self.rows = [sibi.MXY(Pt(82, 185 + row * 42)) for row in range(10)]

	def getTextInfo(self):
		text = self.title.getText()
		if not text:
			text = "Playlist %d" % (self.index + 1)
		return (self.type, self.name, text)

	def _move(self, direction):
		if _wide(self.sibi):
			self.rows[int(direction>0)].leftClick()
			return
		candidate = self.index + direction
		if candidate < 0 or candidate >= len(self.rows):
			return
		self.index = candidate
		self.rows[self.index].leftClick()

	def onUp(self):
		self._move(-1)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		self._move(1)
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onEnter(self):
		self.rows[self.index].leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True


class AD25KitSlot(Control):
	"""One of the 6 by 3 kit-piece cards on the redesigned Kit page."""

	def __init__(self, name, sibi, left, top):
		super(AD25KitSlot, self).__init__(name, sibi, ())
		self.type = "Kit piece"
		if _wide(sibi):
			x=319+round(left/195)*210
			y=228+round((top-47)/128)*138
			self.caption=sibi.Box(_pt(sibi,x-100,y+45),_pt(sibi,x+94,y+67))
			self.image=sibi.MXY(_pt(sibi,x,y))
			self.volume=sibi.MXY(_pt(sibi,x+92,y))
			return
		# Read only the model caption along the bottom of the card.
		self.caption = sibi.Box(Pt(left + 5, top + 103),
			Pt(left + 190, top + 126))
		self.image = sibi.MXY(Pt(left + 96, top + 67))
		self.header = sibi.MXY(Pt(left + 96, top + 13))
		self.selector = sibi.MXY(Pt(left + 14, top + 14))
		self.previous_model = sibi.MXY(Pt(left + 14, top + 41))
		self.next_model = sibi.MXY(Pt(left + 14, top + 57))
		self.volume = sibi.MXY(Pt(left + 180, top + 70))

	def getTextInfo(self):
		model = self.caption.getText()
		if not model:
			model = "Empty"
		return (self.type, self.name, model +
			", Adjustable, Up and Down change volume, Enter auditions")

	def onUp(self):
		# AD2 2.9 no longer changes these card sliders with the mouse wheel.
		# JUCE still supports relative vertical dragging from anywhere on the
		# slider, so use a short upward drag for one keyboard step.
		self.volume.leftDrag(0, -12, 0.08)
		if not _adRead(self): self.speak("Increased")
		return True

	def onDown(self):
		self.volume.leftDrag(0, 12, 0.08)
		if not _adRead(self): self.speak("Decreased")
		return True

	def onEnter(self):
		# The central image is the native one-shot audition target.
		self.image.leftClick()
		return True


class AD25LevelBar(YBar):
	"""Vertical mixer fader for AD2 2.9, which ignores wheel input."""

	def getTextInfo(self):
		# The old colour-range percentage is not valid for the redesigned fader.
		return ("Slider", self.name, "Adjustable")

	def onUp(self):
		MXY(self.rbox.hwnd, self.rbox.left, self.rbox.top).leftDrag(0, -10, 0.08)
		if not _adRead(self): self.speak("Increased")
		return True

	def onDown(self):
		MXY(self.rbox.hwnd, self.rbox.left, self.rbox.top).leftDrag(0, 10, 0.08)
		if not _adRead(self): self.speak("Decreased")
		return True


class AD25SectionSelector(Control):
	"""Overlay-only section chooser; it never clicks the plug-in UI."""

	def __init__(self, name, sibi, state_name, sections, default=0):
		super(AD25SectionSelector, self).__init__(name, sibi, ())
		self.type = "Sections"
		self.state_name = state_name
		self.sections = sections
		setattr(sibi, state_name, default)

	def getTextInfo(self):
		idx = getattr(self.sibi, self.state_name, 0)
		return (self.type, self.name,
			self.sections[idx] + ", use Left and Right to choose")

	def _move(self, direction):
		idx = getattr(self.sibi, self.state_name, 0)
		idx = (idx + direction) % len(self.sections)
		setattr(self.sibi, self.state_name, idx)
		self.sibi.speakAfter(0)
		return True

	def onLeft(self):
		return self._move(-1)

	def onRight(self):
		return self._move(1)


class AD2ExploreRows(AD25OCRList):
	"""Use confirmed play icons, not the beat caption below the presets."""
	def __init__(self,s):
		Control.__init__(self,"Explore presets",s,())
		self.type="Choose"
		self.index=0
		self.rows=[]
		self.positions=[]
		self.activate_on_move=True
		self.skip_empty=False

	def _valid(self,y):
		s=self.sibi
		return (_lum(s,282,y)>125 and _lum(s,271,y)>120 and _lum(s,292,y)>120
			and _lum(s,282,y)-_lum(s,288,y)>45)

	def focusSet(self):
		Control.focusSet(self)
		self.index=0
		self.rows=[]
		self.positions=[]
		s=self.sibi
		try:
			if _widePage(s)!=1 or _browserVisible(s):return
			positions=[y for y in range(304,665,36) if self._valid(y)]
			sel=[i for i,y in enumerate(positions) if min(_lum(s,x,y) for x in (276,288,295))>75]
			rows=[s.Box(_pt(s,302,y-11),_pt(s,478,y+11)) for y in positions]
			self.positions,self.rows=positions,rows
			if len(sel)==1:self.index=sel[0]
		except Exception:
			log.exception("AD2 Explore rows unavailable")

	def getTextInfo(self):
		if not self.rows:return self.type,self.name,"No visible preset rows"
		return super().getTextInfo()

	def _choose(self,i):
		if not self.rows:self.focusSet()
		if i<0 or i>=len(self.rows):return True
		s=self.sibi
		try:
			if _widePage(s)!=1 or _browserVisible(s) or not self._valid(self.positions[i]):return True
			self.index=i
			self.rows[i].leftClick()
			s.speakAfter(250)
		except Exception:
			log.exception("AD2 Explore selection unavailable")
		return True

	def onDown(self):return self._choose(self.index+1)
	def onUp(self):return self._choose(self.index-1)
	def onHome(self):return self._choose(0)
	def onEnd(self):return self._choose(len(self.rows)-1)
	def onEnter(self):return self._choose(self.index)


def _AD25ExploreControls(container, sibi):
	container.add(AD25ExplorePlaylists(sibi))
	# The visible preset names form one list.  Cursor movement loads the newly
	# focused preset, matching the native browser behaviour without extra Enter.
	presets = AD2ExploreRows(sibi) if _wide(sibi) and (sibi.win_width,sibi.win_height)==(1266,728) else AD25OCRList("Explore presets", sibi, *((54,252,176,30,12) if _wide(sibi) else (156,310,177,33,13)),
		True, True)
	presets.type = "Choose"
	container.add(presets)
	for name, y in (("Explore room level", 179),
		("Explore overhead level", 262), ("Explore hihat level", 346),
		("Explore snare level", 430), ("Explore kick level", 513)):
		if _wide(sibi):
			p=_pt(sibi,1373,{179:295,262:382,346:468,430:555,513:642}[y])
			container.add(AD25Adjust(name,sibi,p.x,p.y))
			continue
		container.add(AD25Adjust(name, sibi, 1077, y))


class AD25WelcomeButton(CloseBtn):
	def __init__(self, name, dialog, x, y):
		super(AD25WelcomeButton, self).__init__(name, dialog.sibi, Pt(x, y), Pt(x, y), ())
		self.dialog = dialog

	def onEnter(self):
		if not self.dialog.isFocusable():
			return True
		return super(AD25WelcomeButton, self).onEnter()

	def onEscape(self):
		return self.dialog.close_button.onEnter()


class AD25WelcomeDialog(Dialog):
	"""First-run tour prompt, above the normal AD2 page controls."""

	def __init__(self, sibi, exit_prompt=False):
		name = "Exit" if exit_prompt else "Welcome to Addictive Drums 2"
		super(AD25WelcomeDialog, self).__init__(name, sibi,
			Pt(443, 276), 0, 0xf2e8d5, ())
		self.probes = [sibi.MXY(Pt(x, y)) for x, y in
			((443, 276), (744, 294), (443, 383))]
		self.button_fill = sibi.MXY(Pt(594 if exit_prompt else 710, 360))
		if exit_prompt:
			self.add(Label("You can access the tutorials from the top right menu.", sibi,
				Pt(448, 312), Pt(733, 337), ()))
			self.close_button = AD25WelcomeButton("Close", self, 594, 369)
			self.close_button.opt = ("CANCEL",)
			self.add(self.close_button)
			return
		self.add(Label("Would you like to take the tour now?", sibi, Pt(448, 312), Pt(733, 337), ()))
		self.add(AD25WelcomeButton("No", self, 478, 367))
		self.add(AD25WelcomeButton("Yes", self, 710, 367))
		self.close_button = AD25WelcomeButton("Close", self, 736, 280)
		self.close_button.opt = ("CANCEL",)
		self.add(self.close_button)

	def isFocusable(self):
		try:
			return (all(probe.PixelColor() & 0xffffff == 0xf2e8d5 for probe in self.probes)
				and self.button_fill.PixelColor() & 0xffffff == 0x4d4a44)
		except Exception:
			if not getattr(self, "_probe_error_logged", False):
				log.exception("AD2 welcome dialog pixel check failed")
				self._probe_error_logged = True
			return False

class AD25DarkWelcomeText(Label):
	def onEscape(self):
		return self.dialog.close_button.onEnter()


class AD25DarkWelcome(Dialog):
	"""Centered prompt in the 1260 x 720 AD2 client. Offsets from card center."""
	def __init__(self, sibi):
		def point(dx, dy):
			return Pt((sibi.win_width / 2 + .5) / sibi.mag_factor + dx * 1170 / 1260,
				(sibi.win_height / 2 + .5) / sibi.mag_factor + dy * 1170 / 1260)
		super(AD25DarkWelcome, self).__init__("Welcome to Addictive Drums 2", sibi,
			point(-184, -90), 0, 0x262626, ())
		self.dark = [sibi.MXY(point(x,y)) for x,y in
			((-184,-90), (182,-68), (-184,88), (184,90), (20,70), (92,70))]
		self.light = [sibi.MXY(point(x,y)) for x,y in ((106,68), (165,72))]
		self.title = [sibi.MXY(point(x,y)) for x in range(-178, -145, 3)
			for y in (-68, -65, -62)]
		def button(name, dx, dy):
			p = point(dx, dy)
			return AD25WelcomeButton(name, self, p.x, p.y)
		description = AD25DarkWelcomeText("Want a quick tour of the essentials? It only takes a couple of minutes, and you can come back to it any time from the top right menu.",
			sibi, point(-176,-30), point(168,22), ())
		description.dialog = self
		self.add(description)
		self.add(button("Skip", 48, 70))
		self.add(button("Let's Go", 136, 70))
		self.close_button = button("Close", 193, -99)
		self.close_button.opt = ("CANCEL",)
		self.add(self.close_button)

	def isFocusable(self):
		def gray(p, low, high):
			color = p.PixelColor()
			return all(low <= (color >> shift & 255) <= high for shift in (0,8,16))
		try:
			return (all(gray(p,32,44) for p in self.dark)
				and all(gray(p,216,248) for p in self.light)
				and any(gray(p,170,248) for p in self.title))
		except Exception:
			if not getattr(self, "_probe_error_logged", False):
				log.exception("AD2 dark welcome pixel check failed")
				self._probe_error_logged = True
			return False



# AD2 reference captures use FX chain coordinates, with the card centred at 844,468.
def _wide(s):
	return getattr(s, 'ad2_layout', '') == 'wide'

def _pt(s,x,y):
	k = min(s.win_width/1266., s.win_height/728.) if s.win_width/s.win_height < 1.744 else s.win_width/1259.
	return Pt((s.win_width/2 + (x-844)*k + .5)/s.mag_factor,
		(s.win_height/2 + (y-468)*k + .5)/s.mag_factor)

def _rgb(s,x,y):
	c = s.MXY(_pt(s,x,y)).PixelColor()
	if c in (-1,0xffffffff):
		raise ValueError("Invalid AD2 pixel")
	return tuple((c >> i) & 255 for i in (0,8,16))

def _lum(s,x,y):
	return sum(_rgb(s,x,y))//3

def _layout(s):
	try:
		def near(p,options):
			c = s.MXY(Pt(*p)).PixelColor()
			return any(all(abs(((c>>i)&255)-((v>>i)&255))<=12 for i in (0,8,16)) for v in options)
		if (all(near((x,38),(0x202327,0x7fa7f5)) for x in (919,968,1026))
			and near((772,39),(0x5c5142,0xd7e4fe)) and near((345,47),(0xa2acc1,))):
			return 'classic'
		if 1.70 < s.win_width/s.win_height < 1.79:
			for target in ((228,219,202),(137,132,121)):
				hits = sum(max(abs(a-b) for a,b in zip(_rgb(s,x,y),target))<=9
					for x,y in ((580,116),(989,144),(1168,118),(1074,117),(633,146)))
				if hits>=4 and sum(_lum(s,x,157)<80 for x in (584,972,1130))>=2:
					return 'wide'
	except Exception:
		log.debug("AD2 layout unavailable")
	# Confirmed AD2 client, including startup before JUCE paints the header.
	if (s.win_width,s.win_height)==(1266,728):
		return 'wide'
	return 'previous' 

def _widePage(s):
	try:
		values=[min(_lum(s,x,y) for y in (152,153,154)) for x in (1010,1108,1190,1271,1353)]
		low,second=sorted(values)[:2]
		if second-low>=32 and 115<=low<=175:
			return values.index(low)+1
	except Exception:
		pass
	return None

class AD2Skip(Dialog):
	def __init__(self,s):
		super().__init__("Skip the tour?",s,_pt(s,655,389),0,0x262626,())
		msg=AD25DarkWelcomeText("No problem. You'll find it under Tutorials in the top right menu whenever you're ready.",
			s,_pt(s,667,444),_pt(s,1020,483),())
		msg.dialog=self
		self.add(msg)
		p=_pt(s,980,528)
		self.close_button=AD25WelcomeButton("Close",self,p.x,p.y)
		self.close_button.opt=("CANCEL","OK")
		self.add(self.close_button)

	def isFocusable(self):
		try:
			return (all(all(31<=v<=45 for v in _rgb(self.sibi,x,y))
				for x,y in ((655,389),(660,550),(948,545),(1010,550),(690,523)))
				and all(min(_rgb(self.sibi,x,y))>=210 for x,y in ((948,521),(1011,534)))
				and any(_lum(self.sibi,x,y)>160 for y in (409,412,415) for x in range(668,700,2)))
		except Exception:
			return False

class AD2WideMenu(AD25TopMenuButton):
	def __init__(self,s):
		super().__init__(s)
		self.button=s.MXY(_pt(s,1449,132))
		self.items=tuple(zip(("Initialize Addictive Drums 2","UI Scaling & Settings","MIDI Mapping",
			"Product Status","Refresh MIDI Library","Open External MIDI folder","Audio Recorder",
			"Open User folder","Addictive Drums 2 User Guide","Addictive Drums 2 Keymap","Tutorials",
			"Go to xlnaudio.com","About Addictive Drums 2"),(172,196,220,244,277,301,325,349,382,406,430,463,496)))
		self.points=[s.MXY(_pt(s,1330,y)) for _,y in self.items]

	def visible(self):
		try:
			for y in (260,365,446):
				v=[_lum(self.sibi,1278,y+i) for i in range(-3,4)]
				if not (max(v)-min(v)>=25 and max(v)<125 and min(v)<65):
					return False
			return True
		except Exception:
			return False

	def getTextInfo(self):
		self.opened=self.visible()
		return super().getTextInfo()

	def onEscape(self):
		if not self.visible():
			self.opened=False
			return False
		self.button.leftClick()
		self.opened=False
		self.sibi.speakAfter(200)
		return True

	def onEnter(self):
		if not self.visible():
			if self.opened:
				self.opened=False
				self.sibi.speakAfter(0)
				return True
			self.button.leftClick()
			self.index=1
			self.opened=True
			self.sibi.speakAfter(250)
			return True
		if not self.opened:
			self.opened=True
			self.index=1
			self.sibi.speakAfter(0)
			return True
		if self.index==0:
			self.speak("Initialize Addictive Drums 2, unavailable here to protect the current kit")
			return True
		if self.index==2:
			self.sibi.ad25_preset_browser_open=False
			self.sibi.ad25_midi_mapping_open=True
			self.sibi.ad25_midi_tutorial_open=True
		self.points[self.index].moveTo()
		time.sleep(.05)
		winUser.mouse_event(winUser.MOUSEEVENTF_LEFTDOWN,0,0,0,0)
		winUser.mouse_event(winUser.MOUSEEVENTF_LEFTUP,0,0,0,0)
		self.opened=False
		self.sibi.speakFocusAfter(300)
		return True

def _browserVisible(s):
	try:
		return (all(min(_rgb(s,x,y))>205 and max(_rgb(s,x,y))-min(_rgb(s,x,y))<12
			for x,y in ((1295,748),(1360,759))) and all(_lum(s,x,y)<66
			for x,y in ((1275,755),(1160,726),(990,202),(1120,690))))
	except Exception:
		return False

class AD2WideBrowser(Dialog):
	def isFocusable(self):
		return _browserVisible(self.sibi)

class AD2WideList(AD25OCRList):
	def __init__(self,s,packs):
		Control.__init__(self,"Preset collections" if packs else "Preset results",s,())
		self.type="Choose"
		self.packs=packs
		self.index=0
		self.ys=list(range(219,801,44)) if packs else list(range(279,728,32))
		l,r,h=(246,408,17) if packs else (705,1028,11)
		self.rows=[s.Box(_pt(s,l,y-h),_pt(s,r,y+h)) for y in self.ys]
		self.scroll=s.MXY(_pt(s,335 if packs else 859,562))
		self.skip_empty=True
		self.activate_on_move=True

	def focusSet(self):
		Control.focusSet(self)
		x=432 if self.packs else 1017
		values=[_lum(self.sibi,x,y) for y in self.ys]
		self.index=values.index(max(values)) if max(values)>80 and values.count(max(values))==1 else 0

	def _move(self,direction):
		if not _browserVisible(self.sibi):
			return
		old=self.index
		super()._move(direction)
		if old!=self.index:
			return
		# Compare only rows near the boundary to avoid 30 OCR reads on the NVDA thread.
		edge=0 if direction<0 else len(self.rows)-1
		anchor=self.rows[edge].getText()
		if not anchor:
			return
		self.scroll.mouseScroll(-120*direction)
		time.sleep(.18)
		if not _browserVisible(self.sibi):
			return
		if self.rows[edge].getText()==anchor:
			self.speak("Start of list" if direction<0 else "End of list")
			return
		for n in range(1,6):
			if self.rows[edge-direction*n].getText()==anchor:
				self.index=edge-direction*n
				super()._move(direction)
				return
		self.index=edge
		self.speak("List scrolled. Check the row before selecting.")

	def onEnter(self):
		if _browserVisible(self.sibi) and self.rows[self.index].getText():
			self.rows[self.index].leftClick()
			self.sibi.speakAfter(250)
		return True

	def onHome(self):
		self.index=0
		return self.onEnter()

	def onEnd(self):
		self.index=len(self.rows)-1
		return self.onEnter()

class AD2WideSearch(Clickable):
	def onEnter(self):
		if _browserVisible(self.sibi):
			self.box.leftClick()
			self.speak("Search presets")
		return True

def _wideBrowser(s):
	d=AD2WideBrowser("Choose Preset",s,_pt(s,1295,748),0,0xe8e8e8,())
	s.addDialog(d)
	def p(x,y):
		return _pt(s,x,y)
	cancel=AD25DialogCloseBtn("Cancel",s,p(1190,747),p(1267,763),"ad25_preset_browser_open",("CANCEL",))
	for ctrl in (AD2WideList(s,True),
		AD2WideSearch("Search presets",s,p(712,235),p(831,255),("dynamic_text","silent_action","focus_will_move")),
		AD2WideList(s,False),
		Label("Current preset",s,p(1095,369),p(1454,414),("dynamic_text",)),
		cancel,AD25DialogCloseBtn("OK",s,p(1290,747),p(1362,763),"ad25_preset_browser_open",("OK",))):
		ctrl.onEscape=cancel.onEnter
		d.add(ctrl)

	_extraBrowser(s,d,cancel,p)

_stripX=(255,337,419,501,583,665,747,829,911,993,1086,1168,1250,1433)

def _syncChannel(s,items):
	try:
		values=[_lum(s,x-29,594) for x in _stripX]
		if sorted(values)[-1]-sorted(values)[-2]>9:
			name=items[values.index(max(values))][0]
			s.ad25_selected_channel=name
			s.ad25_bus_channel_selected=name=="Bus"
	except Exception:
		log.debug("AD2 channel highlight unavailable")

def _eq(s,add,prefix,band,x,param,y):
	cy={400:531,414:544,428:558}[y]
	add(AD25EQValue("%sEQ band %d %s"%(prefix,band,param),s,
		_pt(s,x-24,cy-6),_pt(s,x+24,cy+6),()))

def _switch(s,name,x,y):
	p=_pt(s,x,y)
	return AD25PointSwitch(name,s,p,p,0,(0x77756e,0xaaa69c,0x333333),
		(0xd7a34b,0xf1c56e,0x51bee6),("say_enabled",))

def _adjust(s,name,x,y,cls=AD25Adjust):
	p=_pt(s,x,y)
	return cls(name,s,p.x,p.y)

def _wideMixer(s,add):
	for i,((name,_),x) in enumerate(zip(AD25MixerChannelChooser.items,_stripX)):
		add(AD25LevelBar(name+" level",s,_pt(s,x+3,671),_pt(s,x+3,780),
			0xd7d3c8,(0x696760,0x272824),()),2)
		add(_adjust(s,name+" pan",x,642),2)
		add(_switch(s,name+" mute",x-24,666),3)
		if name!="Master":
			add(_switch(s,name+" solo",x-24,685),3)
		if i<12:
			add(_adjust(s,name+" send to Bus",x,587,AD25BusSendAdjust),3,
				lambda:getattr(s,"ad25_selected_channel","")=="Bus")
	master=lambda:getattr(s,"ad25_selected_channel","")=="Master"
	add(AD2Choice(s,"Master insert type",508,378,442,405,("Comp & Dist","Tape & Shape","Master Bus"),(844,587)),1,master)
	add(_switch(s,"Master insert module",261,379),1,master)
	_masterExtras(s,add)
	for name,y in (("Heat",402),("Air",434)):
		add(_adjust(s,"Master "+name,1433,y),1,lambda:getattr(s,"ad25_selected_channel","")=="Master")

class AD2Reverb(AD25FXAdjust):
	def focusSet(self):
		super().focusSet()
		try:
			header=self.header.getText().upper()
		except Exception:
			header=""
		a,b,m=self.labels
		self.name=self.prefix+"Reverb "+(m if "MODERN" in header else b if "CONVOLUTION" in header else a if "CLASSIC" in header else "/".join(dict.fromkeys(self.labels)))

class AD2Modifier(AD25Adjust):
	def focusSet(self):
		s=self.sibi
		p=_pt(s,717,455+33*s.ad25_midi_articulations.index)
		self.kbox=Box(s.hwnd,s.xScale(p),s.yScale(p))
		super().focusSet()

def _wideFX(tab,s):
	for n,off in ((1,-193),(2,0)):
		prefix="FX %d "%n
		tab.add(_switch(s,prefix+"Delerb",230,366+off))
		tab.add(AD2Choice(s,prefix+"Reverb engine",957,366+off,878,393+off,("Classic Reverb","Modern Reverb","Convolution Reverb"),(844,587)))
		for name,x,y in (("Delay time",290,417),("Delay feedback",360,417),("Delay swing",290,491),
			("Delay ping pong",360,491),("Delay range",424,448),("Delay level",575,526),
			("Reverb predelay",756,502),("Reverb decay",812,502),("Reverb damp",868,502),
			("Reverb swirl",924,502),("Duck amount",1006,447),("Trigger gate hold",1309,448),
			("Trigger gate release",1309,501),("Trigger gate floor",1365,480),("Output level",1433,422)):
			if x in (812,868,924):
				c=_adjust(s,prefix+name,x,y+off,AD2Reverb)
				c.header=s.Box(_pt(s,710,355+off),_pt(s,920,377+off))
				c.labels=(name.split()[-1],{812:"length",868:"stretch",924:"predrive"}[x],{812:"decay",868:"size",924:"predrive"}[x])
				c.prefix=prefix
				tab.add(c)
			else:
				tab.add(_adjust(s,prefix+name,x,y+off,AD25FXAdjust))
		for name,x,y in (("previous reverb type",735,421),("next reverb type",944,421),
			("routing pre",1415,493),("routing post",1449,493)):
			p=_pt(s,x,y+off)
			tab.add(Clickable(prefix+name,s,p,p,("silent_action",)))
		for i,x in enumerate((1140,1232),1):
			for param,y in (("frequency",500),("gain",513),("Q",526)):
				tab.add(AD25EQValue("%sEQ band %d %s"%(prefix,i,param),s,
					_pt(s,x-28,y+off-6),_pt(s,x+28,y+off+6),()))
		for name,y in (("kick",388),("snare",404),("toms",420)):
			tab.add(_switch(s,prefix+"Trigger gate "+name,1285,y+off))
	for (name,_),x in zip(AD25MixerChannelChooser.items,_stripX):
		for n,y in ((1,573),(2,587)):
			tab.add(_adjust(s,name+" send to FX "+str(n),x,y,AD25FXAdjust))
	for n,y in ((1,689),(2,761)):
		tab.add(_adjust(s,"FX %d return level"%n,1341,y,AD25FXAdjust))

def _wideBeats(tab,s):
	def click(name,x,y):
		p=_pt(s,x,y)
		tab.add(Clickable(name,s,p,p,("silent_action",)))
	tab.add(AD2BeatFilter(s,"Style filter",447,379,("All","Blues","Dance","Funk","Gospel","Hip Hop","Indie Alternative","Jazz","Latin","Metal","Percussion","Pop","Pop Rock","Punk","Reggae","Retro Pop Rock","Rock","Soul")))
	tab.add(AD2BeatFilter(s,"Tempo filter",607,593,("All","Host plus or minus 10 bpm","Host plus or minus 20 bpm")))
	tab.add(AD2BeatFilter(s,"Time signature filter",748,761,("All","12/8","3/4","4/4","4/8","5/8","6/4","6/8","7/8")))
	for name,x,y in (("Include beats",874,174),("Include fills",942,174),("Grid search",437,231)):
		tab.add(_switch(s,name,x,y))
	tab.add(Clickable("Beat search",s,_pt(s,888,188),_pt(s,1028,207),
		("dynamic_text","silent_action","focus_will_move")))
	for name,left,right,y,step,count in (("MIDI pack",277,419,209,44,11),
		("Main beat or song",430,683,285,27,16),("Beat variant",850,1038,285,27,16)):
		ctrl=AD25OCRList(name,s,0,1,0,1,0,True,True)
		ctrl.type="Choose"
		ctrl.rows=[s.Box(_pt(s,left,k-11),_pt(s,right,k+11)) for k in range(y,y+step*count,step)]
		tab.add(ctrl)
	for i in range(16):
		click("Favorite variant %d"%(i+1),1101,285+i*27)
	click("Shortlist",1426,175)
	tab.add(_switch(s,"Beat Transformer",1137,175))
	for name,x in (("Transformer range",1164),("Accent grid 1 quarter",1241),
		("Accent grid 1 eighth",1298),("Random timing",1375),("Random velocity",1432)):
		tab.add(_adjust(s,name,x,383,AD25FXAdjust))
	for i,name in enumerate(("Other","Ride","Toms","Hihat","Snare","Kick")):
		y=484+25*i
		tab.add(_adjust(s,name+" velocity",1224,y,AD25FXAdjust))
		tab.add(_switch(s,name+" mute",1281,y))
		tab.add(_switch(s,name+" solo",1303,y))
		if 1<=i<=3:
			click(name+" reassign",1406,y)
	click("Preview selected beat",503,722)
	click("Speed",1180,678)
	click("Length",1324,678)
	click("Reset all beat transformations",1426,659)
	tab.add(_switch(s,"Record MIDI",1364,729))
	click("Mark first beat in host",1364,769)



def _insert(s,c,channel):
	compact=channel in ("Master","Bus")
	amb=channel in ("Overhead","Room")
	label=c.name.lower()
	if isinstance(c,AD25EQValue):
		return c
	if compact:
		values={"compressor threshold":(266,475),"compressor ratio":(306,433),
			"compressor attack":(306,483),"compressor release":(306,533),
			"distortion focus":(387,489),"distortion amount":(440,534),"distortion mix":(492,534),
			"tape drive":(905,452),"tape bottom":(905,533),"shape attack":(980,452),
			"shape sustain":(980,533),"saturator threshold":(1098,481),
			"noise decay":(1174,433),"noise level":(1174,534),"cut range":(1241,479),
			"output trim":(1433,477 if channel=="Master" else 421)}
		dots={"compressor":(261,401),"distortion":(372,401),"eq":(533,379),
			"tape":(880,401),"shape":(953,401),"saturator":(1068,401),"noise":(1151,379),"cut":(1220,379)}
	else:
		tape,shape,sat=(1040,1114,1232) if amb else (1161,1235,1353)
		values={"kick beater front":(270,538),"snare top bottom":(270,540),"snare buzz":(270,399),
			"noise decay":(395,433),"noise level":(395,534),"compressor threshold":(446,474),
			"compressor ratio":(486,433),"compressor attack":(486,483),"compressor release":(486,533),
			"distortion focus":(567,483),"distortion amount":(620,534),"distortion mix":(672,534),
			"tape drive":(tape,452),"tape bottom":(tape,533),"shape attack":(shape,452),
			"shape sustain":(shape,533),"saturator threshold":(sat,477),"output trim":(1433,421)}
		dots={"noise":(372,379),"compressor":(442,401),"distortion":(552,401),"eq":(712,379),
			"tape":(tape-26,401),"shape":(shape-27,401),"saturator":(sat-30,401)}
	values.update({"trigger gate hold":(1309,473),"trigger gate release":(1309,534),"trigger gate floor":(1365,497)})
	dots.update({"trigger gate kick":(1285,401),"trigger gate snare":(1285,418),"trigger gate toms":(1285,434)})
	if isinstance(c,AD25Adjust):
		for key,xy in values.items():
			if label.endswith(key):
				return _adjust(s,c.name,*xy)
	if isinstance(c,AD25SwitchBtn):
		for key,xy in dots.items():
			if label.endswith(key):
				p=_pt(s,*xy)
				return AD25PointSwitch(c.name,s,p,p,0,c.off_colors,c.on_colors,("say_enabled",))
	if label.endswith("noise type"):
		x=(1148 if "previous" in label else 1199) if compact else (369 if "previous" in label else 420)
		p=_pt(s,x,402)
		return Clickable(c.name,s,p,p,("silent_action",))
	return c

def _midiLayer(s):
	"""Do not infer a committed or cancelled mapping from the click alone."""
	try:
		# Neutral OK fill plus dark Cancel interior and card margin.
		if not all(min(_rgb(s,x,y))>206 and max(_rgb(s,x,y))-min(_rgb(s,x,y))<15
				for x,y in ((1246,769),(1306,777))):
			return None
		if not all(_lum(s,x,y)<70 for x,y in ((1156,773),(1329,774),(1392,716))):
			return None
		if (all(30<=_lum(s,x,y)<=49 for x,y in ((651,344),(660,604),(1040,597)))
			and all(_lum(s,x,y)>205 for x,y in ((949,572),(1011,580)))):
			return "tutorial"
		return "mapping"
	except Exception:
		return None

class AD2MidiAction(CloseBtn):
	def __init__(self,s,name,x,y,layer,opt=()):
		p=_pt(s,x,y)
		super().__init__(name,s,p,p,opt)
		self.layer=layer

	def onEnter(self):
		if _midiLayer(self.sibi)!=self.layer:
			self.speak("MIDI Mapping has changed. Check focus.")
			return True
		self.box.getBox().leftClick()
		self.sibi.speakFocusAfter(350)
		return True

def _wideMidiTutorial(s):
	t=AD25MidiTutorial(s)
	close=AD2MidiAction(s,"Close",708,576,"tutorial",("CANCEL",))
	page=Label("Tutorial page",s,_pt(s,819,566),_pt(s,869,586),("dynamic_text",))
	nxt=AD2MidiAction(s,"Next",980,576,"tutorial")
	for c in (close,page,nxt):
		c.onEscape=close.onEnter
		t.add(c)
	s.addDialog(t)

class AD2WideRoute(Control):
	labels=tuple(row[0] for row in AD25SeparateOutput.items)
	allRows=(702,735,759,792,816)
	rows=(613,646,670,703,727)

	def __init__(self,s,name,x):
		super().__init__(name,s,())
		self.type="Routing menu"
		self.button=s.MXY(_pt(s,x,783))
		self.left=max(211,x-131)
		self.opened=False
		self.panel=None
		self.current=None
		self.index=0

	def _selected(self):
		try:
			levels=[(_lum(self.sibi,self.left+13,y),_lum(self.sibi,self.left+251,y)) for y in self.rows]
		except Exception:
			return None
		found=[i for i,(a,b) in enumerate(levels) if 85<=min(a,b) and max(a,b)<=135]
		if len(found)==1 and all(i in found or (30<=min(a,b) and max(a,b)<=72) for i,(a,b) in enumerate(levels)):
			return found[0]
		return None

	def _panel(self):
		# Only accept the two horizontal dividers of a visible routing submenu.
		found=[]
		for left in (self.left+272,self.left-332):
			if left<211 or left+328>1477:continue
			try:
				if all(72<=_lum(self.sibi,left+dx,y)<=115 and
						30<=_lum(self.sibi,left+dx,y-3)<=68 and
						30<=_lum(self.sibi,left+dx,y+3)<=68
						for dx in (50,170,295) for y in (718,775)):
					found.append(left)
			except Exception:
				return None
		return found[0] if len(found)==1 else None

	def getTextInfo(self):
		if self.opened and self.current is None:
			return self.type,self.name,"Routing unavailable. Press Escape."
		if self.panel is not None:
			return self.type,"All Channels",self.labels[self.index]+", Enter to apply to all channels"
		if self.opened:
			return self.type,self.name,self.labels[self.index]+(", selected" if self.index==self.current else "")
		return self.type,self.name,"Press Enter to check routing"

	def onEnter(self):
		if not self.opened:
			self.button.leftClick()
			time.sleep(.1)
			self.current=self._selected()
			if self.current is None:
				self.speak("Routing menu not recognized. Press Escape to cancel.")
				self.opened=True
				return True
			self.index=self.current
			self.opened=True
			self.sibi.speakAfter(0)
			return True
		if self.current is None or self._selected()!=self.current:
			self.speak("Routing changed or unavailable. Press Escape to cancel.")
			return True
		if self.panel is not None:
			if self._panel()!=self.panel:
				self.speak("All Channels menu unavailable. Press Escape.")
				return True
			self.sibi.MXY(_pt(self.sibi,self.panel+160,self.allRows[self.index])).leftClick()
			self.panel=None
			self.opened=False
			self.speak("All Channels, "+self.labels[self.index])
			return True
		if self.index==5:
			self.sibi.MXY(_pt(self.sibi,self.left+246,760)).leftClick()
			time.sleep(.15)
			self.panel=self._panel()
			if self.panel is None:
				self.speak("All Channels menu unavailable. Press Escape.")
				return True
			self.index=0
			self.sibi.speakAfter(0)
			return True
		self.sibi.MXY(_pt(self.sibi,self.left+130,self.rows[self.index])).leftClick()
		self.opened=False
		self.speak(self.name+", "+self.labels[self.index])
		return True

	def _move(self,step):
		if self.opened and self.current is not None:
			self.index=max(0,min(4 if self.panel is not None else 5,self.index+step))
			self.sibi.speakAfter(0)
		else:
			self.speak("Press Escape to cancel" if self.opened else "Press Enter to check routing")
		return True

	def onUp(self):
		return self._move(-1)

	def onDown(self):
		return self._move(1)

	def onRight(self):
		if self.opened and self.panel is None and self.index==5:
			return self.onEnter()
		return self.opened

	def onEscape(self):
		if not self.opened:return False
		self.sibi.MXY(_pt(self.sibi,844,587)).leftClick()
		self.opened=False
		self.panel=None
		self.sibi.speakAfter(0)
		return True

	def focusLost(self):
		if self.opened and self._selected() is not None:
			self.sibi.MXY(_pt(self.sibi,844,587)).leftClick()
		self.opened=False
		self.panel=None
		super().focusLost()

class AD2Choice(Control):
	def __init__(self,s,name,x,y,probe,first,labels,cancel):
		super().__init__(name,s,())
		self.type="Menu"
		self.button=s.MXY(_pt(s,x,y))
		self.probe,self.first,self.labels,self.cancel=probe,first,labels,cancel
		self.index=None

	def target(self,i):return self.probe+55,self.first+i*24

	def selected(self):
		try:
			a=[_lum(self.sibi,self.probe,self.first+24*i) for i in range(len(self.labels))]
			found=[i for i,v in enumerate(a) if 88<=v<=138]
			if len(found)==1 and all(32<=v<=70 or i==found[0] for i,v in enumerate(a)):
				return found[0]
		except Exception:pass
		return None

	def getTextInfo(self):
		return self.type,self.name,"Enter to open" if self.index is None else self.labels[self.index]

	def onEnter(self):
		if self.index is None:
			self.button.leftClick()
			time.sleep(.14)
			self.index=self.selected()
			if self.index is None:
				self.sibi.MXY(_pt(self.sibi,*self.cancel)).leftClick()
				self.speak("Menu unavailable")
			else:self.sibi.speakAfter(0)
			return True
		i=self.index
		self.index=None
		if self.selected() is None:
			self.speak("Menu unavailable")
			return True
		self.sibi.MXY(_pt(self.sibi,*self.target(i))).leftClick()
		self.speak(self.labels[i])
		return True

	def _move(self,step):
		if self.index is not None:
			self.index=(self.index+step)%len(self.labels)
		self.sibi.speakAfter(0)
		return True

	def onUp(self):return self._move(-1)
	def onDown(self):return self._move(1)

	def onEscape(self):
		if self.index is None:return False
		self.index=None
		if self.selected() is not None:self.sibi.MXY(_pt(self.sibi,*self.cancel)).leftClick()
		self.sibi.speakAfter(0)
		return True

	def focusLost(self):
		if self.index is not None:self.onEscape()
		super().focusLost()

class AD2Tags(Control):
	def __init__(self,s,name,rows):
		super().__init__(name,s,())
		self.type="Tags"
		self.index=0
		self.entries=[(text,left,y) for y,row in rows for left,text in row]
	def getTextInfo(self):
		text,left,y=self.entries[self.index]
		samples=[_rgb(self.sibi,left+dx,y+dy) for dx,dy in ((3,0),(4,-4),(4,4),(8,-7),(13,7))]
		active=sum(r>110 and r-b>18 for r,g,b in samples)>=2
		return self.type,self.name,text+(", selected" if active else ", not selected")
	def onUp(self):
		self.index=(self.index-1)%len(self.entries)
		self.sibi.speakAfter(0)
		return True
	def onDown(self):
		self.index=(self.index+1)%len(self.entries)
		self.sibi.speakAfter(0)
		return True
	def onEnter(self):
		if _browserVisible(self.sibi):
			text,left,y=self.entries[self.index]
			self.sibi.MXY(_pt(self.sibi,left+10,y)).leftClick()
			self.sibi.speakAfter(220)
		return True

class AD2Favorite(Control):
	def __init__(self,s,results):
		super().__init__("Favorite",s,())
		self.results=results
	def getTextInfo(self):
		return "Button",self.name,self.results.rows[self.results.index].getText()
	def onEnter(self):
		r=self.results
		if _browserVisible(self.sibi) and r.rows[r.index].getText():
			self.sibi.MXY(_pt(self.sibi,1057,r.ys[r.index])).leftClick()
			self.sibi.speakAfter(200)
		return True

class AD2CollectionDialog(Dialog):
	def isFocusable(self):
		try:
			return all(31<=_lum(self.sibi,x,y)<=45 for x,y in ((600,305),(1085,505),(600,450))) and 100<_lum(self.sibi,1295,748)<130 and _lum(self.sibi,700,423)<30
		except Exception:return False

def _extraBrowser(s,d,cancel,p):
	def button(name,x,y,opt=("silent_action",)):
		return Clickable(name,s,p(x,y),p(x,y),opt)
	for name,rows in (
		("Genre",[(239,[(455,"Pop"),(490,"Rock"),(532,"Metal"),(576,"Indie")]),(263,[(455,"Hip Hop"),(513,"Soul"),(551,"R&B"),(585,"Gospel")]),(287,[(455,"Funk"),(496,"Disco"),(540,"Jazz"),(578,"Country")]),(311,[(455,"Folk"),(492,"Latin"),(532,"Global"),(583,"Classical")]),(335,[(455,"Cinematic"),(525,"Electronic")])]),
		("Vibe",[(405,[(455,"Acoustic"),(517,"Synthetic")]),(429,[(455,"Percussion"),(531,"Experimental")]),(453,[(455,"Modern"),(513,"Vintage"),(570,"Lo-Fi"),(612,"HiFi")]),(477,[(455,"Soft"),(494,"Aggressive"),(568,"1950s")]),(501,[(455,"1960s"),(503,"1970s"),(550,"1980s"),(597,"1990s")]),(525,[(455,"2000s"),(503,"2010s"),(550,"2020s")]),(549,[(455,"In-Your-Face"),(542,"Studio")]),(573,[(455,"Big Stage"),(523,"Hall"),(557,"Ambient")]),(597,[(455,"Trashy")])]),
		("Function",[(663,[(455,"Dead"),(498,"Dampened"),(572,"Muffled")]),(687,[(455,"Resonant"),(522,"Deep"),(567,"Snappy")]),(711,[(455,"Punchy"),(510,"Smashed"),(575,"Gated")]),(735,[(455,"Processed"),(527,"Clean"),(573,"Saturated")]),(759,[(455,"Fat"),(487,"Thin"),(525,"Bright"),(573,"Dark")])])):
		c=AD2Tags(s,name,rows)
		c.onEscape=cancel.onEnter
		d.add(c)
	sort=AD2Choice(s,"Sort",1043,244,894,277,("A-Z","Z-A","New-Old","Old-New","Explore page order"),(814,204))
	d.add(sort)
	for c in (button("Clear tags",613,176),AD2Favorite(s,d.ctrl[3]),button("Create Preset Collection",423,351,("focus_will_move",)),
		Label("Preset details",s,p(1190,510),p(1458,670),("dynamic_text",)),button("Set as startup",1380,461)):
		c.onEscape=cancel.onEnter
		d.add(c)
	child=AD2CollectionDialog("Create Preset Collection",s,p(600,305),0,0,())
	s.addDialog(child)
	close=button("Cancel",933,477,("CANCEL","focus_will_move"))
	for c in (button("Name",802,423,("focus_will_move",)),button("Random name",1044,423),close,button("Create",1022,477,("OK","focus_will_move"))):
		c.onEscape=close.onEnter
		child.add(c)

class AD2BeatFilter(AD2Choice):
	def __init__(self,s,name,x,probe,labels):
		super().__init__(s,name,x,198,probe,224,labels,(690,174))
		self.points=[(probe,224+i*24) for i in range(len(labels))]
		if name=="Style filter":
			self.points=[(379,224)]+[(379,272+24*i) for i in range(8)]+[(505,224+24*i) for i in range(9)]
	def selected(self):
		try:
			v=[_lum(self.sibi,x,y) for x,y in self.points]
			found=[i for i,a in enumerate(v) if 86<=a<=140]
			if len(found)==1 and all(i in found or 30<=a<=78 for i,a in enumerate(v)):
				return found[0]
		except Exception:pass
		return None
	def target(self,i):
		x,y=self.points[i]
		return x+22,y

def _masterBus(s):
	try:
		# Compare light gaps and strokes in MASTER BUS against COMP & DIST.
		light=sum(_lum(s,x,y) for x,y in ((273,376),(279,379),(281,376),(288,376),(280,382)))
		dark=sum(_lum(s,x,y) for x,y in ((271,376),(272,376),(277,376),(278,376),(282,378)))
		return light-dark>160
	except Exception:return False

def _masterExtras(s,add):
	def active():
		return getattr(s,"ad25_selected_channel","")=="Master" and _masterBus(s)
	for key,x,y in (("Bus Comp",261,401),("Saturate",372,401)):
		add(_switch(s,"Master "+key,x,y),1,active)
	for key,x,y in (("Bus compressor threshold",266,475),("Bands",306,484),("Bus mix",306,533),
			("Saturate focus",387,480),("Saturate amount",440,533),("Saturate mix",492,533)):
		add(_adjust(s,"Master "+key,x,y),1,active)
	for key,x,y in (("Previous mode",284,433),("Next mode",329,433),("Previous saturation type",428,458),("Next saturation type",502,458)):
		p=_pt(s,x,y)
		add(Clickable("Master "+key,s,p,p,("silent_action",)),1,active)

def _adRender(w,h,rgb,threshold):
    line=[(19595*rgb[i]+38470*rgb[i+1]+7471*rgb[i+2]+32768)//65536 for i in range(0,len(rgb),3)]
    def axis(n):
        result=[]
        for i in range(6*n):
            j,a=divmod(2*i-5,12)
            result.append((max(0,j),min(n-1,j+1),a))
        return result
    xs=axis(w)
    out=bytearray([255])*(6*w+48)*(6*h+48)
    for row,(u,v,b) in enumerate(axis(h)):
        for col,(l,r,a) in enumerate(xs):
            p=line[u*w+l]*(12-a)+line[u*w+r]*a
            q=line[v*w+l]*(12-a)+line[v*w+r]*a
            if p*(12-b)+q*b>144*threshold:
                out[(row+24)*(6*w+48)+col+24]=0
    return bytes(out)


def _adField(control):
    if not _wide(control.sibi) or (control.sibi.win_width,control.sibi.win_height)!=(1266,728):
        return None
    name=control.name.lower()
    if isinstance(control,AD25KitSlot):
        return control.volume.x,control.volume.y+64,30,"level" if control.volume.y>150 else "dB"
    if isinstance(control,AD25LevelBar):
        if name=="global velocity":return 391,219,72,"global"
        if name.endswith(" level"):
            return control.rbox.left,705,30,"dB"
        return None
    x,y=control.kbox.left,control.kbox.top
    if name in ("master heat","master air"):return x,y+27,19,"percent"
    if name.startswith("explore "):return x,y+46,26 if "room" in name else 30,"level"
    if name.startswith("fx "):
        if name.endswith(("delay feedback","delay swing","delay ping pong")):return x,y+48,20 if "feedback" in name else 19,"percent"
        if name.endswith("reverb predelay"):return x,y+47,28,"pre"
        if " reverb " in name and x==657:return x,y+47,21,"revPercent"
        if " reverb " in name:return x,y+47,19 if x==713 else 21,"percent"
        if name.endswith("return level"):return x,y+48,30,"level"
        if name.endswith("output level"):return x,y+47,30,"level"
    if " send to fx " in name:return x,y+27,20,"percent"
    if name.startswith(("accent grid ","random timing","random velocity")):return x,y+46,19,"percent"
    if name=="transformer range":return x,y+62,33,"range"
    if name.endswith(" velocity"):return x,y+24,19,"percent"
    if name.endswith("noise level"):return x,y+47,26,"level"
    if name.endswith("noise decay"):return x,y+47,23,"seconds"
    if name.endswith("noise filter"):return x,y+47,33,"filter"
    if name.endswith("output trim"):return x,y+47,30,"level"
    if name in ("master bus mix","master saturate amount","master saturate mix"):return x,y+48,19,"percent"
    if name=="master bands":return x,y+46,61,"bands"
    if name=="master saturate focus":return x,466,50,"bandHz"
    if name=="kick beater front":return x,y+27,19,"percent"
    if name=="velocity modifier":return x,y+24,66,"modifier"
    if name=="foot close sensitivity":return x,y+24,75,"close"
    if name=="foot splash sensitivity":return x,y+24,77,"splash"
    if name.endswith("compressor threshold"):
        return x,460,25 if name.startswith("master ") else 30,"dB"
    if name.endswith(("compressor attack","compressor release")):
        return x,y+47,30,"ms"
    if name.endswith("compressor ratio"):
        return x,y+47,25,"ratio"
    if name in ("overhead level","room level"):
        return x,y+46,30,"dB"
    if name.endswith(" pan"):
        if x<835:return x,y+26,19,"mono"
        return x,y+26,64,"pan"
    return None

def _adThresholds(kind,half):
    if kind=="revPercent":return (103,108)
    if kind=="dB":return (122,140)
    if kind=="ratio":return (115,103)
    if kind=="percent" and half==19:return (115,112)
    return (122,148) if kind in ("dB","ratio","ms","pan") else (115,103)

def _adParse(text,kind):
    import re
    if kind=="revPercent":kind="percent"
    text=text.replace(chr(8722),"-").replace(chr(8211),"-").replace(",",".").strip()
    prefixes={"modifier":"Velocity Modifier","close":"Foot Close Sensitivity","splash":"Foot Splash Sensitivity","global":"Global Velocity"}
    if kind in prefixes:
        prefix=prefixes[kind]+":"
        if not text.lower().startswith(prefix.lower()):return ""
        text=text[len(prefix):].strip()
    if kind in ("range","global"):
        m=re.fullmatch(r"(\d{1,3})\s*-\s*(\d{1,3})"+(r"\s*%" if kind=="range" else ""),text)
        if m and int(m[1])<=int(m[2])<=(100 if kind=="range" else 127):
            return m[1]+" - "+m[2]+("%" if kind=="range" else "")
    if kind=="mono":return "0" if text=="0" else ""
    if kind in ("percent","modifier","close","splash"):
        pct=kind in ("percent","modifier")
        m=re.fullmatch(r"([+-]?\d{1,3})"+(r"\s*%" if pct else ""),text)
        if m and abs(int(m[1]))<=(200 if pct else 100):return m[1]+("%" if pct else "")
    if kind=="bands" and re.fullmatch(r"(?:100|[0-9]{1,2})%\s+(?:Single|Multi) Band",text,re.I):return text
    if kind=="bandHz":
        m=re.fullmatch(r"(\d{1,5})\s*-\s*(\d{1,5})\s*Hz",text,re.I)
        if m and 0<int(m[1])<int(m[2])<=20000:return m[1]+" - "+m[2]+" Hz"
    if kind=="filter":
        if text.lower()=="filter off":return "Filter off"
        if re.fullmatch(r"\d{1,5}(?:\.\d{1,2})?\s*k?Hz",text,re.I):return text
    if kind=="seconds" and re.fullmatch(r"\d{1,2}\.\d{1,2}\s*s",text):return text
    if kind=="pre":kind="ms"
    if kind=="level":kind="dB"
    if kind=="dB" and re.fullmatch(r"-(?:oo|\u221e)\s*dB",text,re.I):return "minus infinity dB"
    if kind=="ratio":
        m=re.fullmatch(r"([1-8][.]\d{1,2})\s*:\s*1",text)
        if m and float(m[1])<=8:
            return m[1]+" : 1"
    if kind=="pan":
        m=re.fullmatch(r"Pan[:.]?\s*([+-]?\d{1,3}|O)\s*%?\s*(?:Width[:.]?\s*([+-]?\d{1,3})%)?",text,re.I)
        if m:
            pan=m[1].upper().replace("O","0")
            if abs(int(pan))<=100 and abs(int(m[2] or 0))<=100:
                return "Pan "+pan+(", Width "+m[2]+"%" if m[2] else "")
    if kind=="ms":
        m=re.fullmatch(r"(\d{1,3})\s*ms",text,re.I)
        if m and int(m[1])<=400:return m[1]+" ms"
    if kind in ("dB","ms"):
        m=re.fullmatch(r"([+-]?\d{1,3}[.]\d{1,2})\s*"+kind,text,re.I)
        if m and ((kind=="dB" and -120<=float(m[1])<=24) or (kind=="ms" and 0<=float(m[1])<=400)):
            return m[1]+" "+kind
    return ""

def _adPrepare(rgb,w,kind):
    # Validate against the source pixels before thresholding or OCR.
    if kind=="mono":
        parts=_adGlyphs(rgb,w)
        if len(parts) in (2,3,4):
            l,width,bits=parts[0]
            arrows=[k for k,v in _adPatterns().items() if k in ("<",">") and
                    min(bin(bits^b).count("1")+abs(width-u) for u,b in v)<=4]
            if len(arrows)==1 and l<0 and all(3<=g[1]<=7 for g in parts[1:]):
                cut=w//2+l+width
                out=bytearray(rgb)
                for y in range(14):
                    out[y*w*3:(y*w+cut)*3]=bytes([48])*(3*cut)
                return bytes(out),arrows[0],None
        return rgb,"",None
    if kind not in ("seconds","dB","level"):return rgb,"",None
    grey=[(rgb[i]+2*rgb[i+1]+rgb[i+2])//4 for i in range(0,len(rgb),3)]
    cols=[max(grey[x::w])>115 for x in range(w)]
    if not any(cols):return rgb,"",None
    if kind!="seconds":
        start=cols.index(True)
        end=next((x for x in range(start,w) if not cols[x]),w)
        rows=[y for y in range(14) if max(grey[y*w+start:y*w+end])>115]
        dash=3<=end-start<=6 and len(rows)<=2 and 6<=min(rows)<=8
        return rgb,"",dash
    # Match an isolated lowercase s. A full-height 5, a joined ms or a
    # missing suffix must not be interpreted as a seconds unit.
    end=w-cols[::-1].index(True)
    start=end-5
    if start<10 or any(cols[start-3:start]) or not any(cols[:start-3]):
        return rgb,"",None
    template=("01110","11000","11100","00111","10011","11110")
    rows=[y for y in range(14) if max(grey[y*w+start:y*w+end])>115]
    if len(rows)!=6 or rows[-1]-rows[0]!=5 or not 4<=rows[0]<=6:
        return rgb,"",None
    errors=sum((grey[(rows[0]+y)*w+start+x]>115)!=(bit=="1")
               for y,row in enumerate(template) for x,bit in enumerate(row))
    if errors>4:return rgb,"",None
    clean=bytearray(rgb)
    for y in range(14):
        clean[(y*w+start)*3:(y*w+end)*3]=bytes([48])*15
    return bytes(clean)," s",None

def _adVerified(text,kind,suffix,dash):
    if kind=="mono" and suffix in ("<",">"):
        if text.isascii() and text.isdigit() and 0<int(text)<=100:
            return ("Left " if suffix=="<" else "Right ")+text
        return ""
    value=_adParse(text+suffix,kind)
    if value and dash is not None and value.startswith(("-", "minus "))!=dash:
        return ""
    return value

def _adGlyphs(rgb,w):
    import re
    grey=[(rgb[i]+2*rgb[i+1]+rgb[i+2])//4 for i in range(0,len(rgb),3)]
    cols=['1' if max(grey[y*w+x] for y in range(2,12))>120 else '0' for x in range(w)]
    out=[]
    for match in re.finditer("1+","".join(cols)):
        l,r=match.span()
        if r<=w//2-14 or l>=w//2+14:continue
        if r-l>11:return []
        bits=0
        for y in range(3,11):
            for x in range(10):
                bits=(bits<<1)|int(x<r-l and grey[y*w+l+x]>120)
        out.append((l-w//2,r-l,bits))
    return out

def _adPatterns():
    return {'>': [(6, 865219014413385984), (6, 865183830041362688)], '1': [(5, 530012067109917543302112), (5, 530012067109917543302112), (5, 1057957810371453342679040)], '0': [(6, 567035385678941676421600), (6, 567035385678941676421600), (6, 567625681489300382597600), (6, 529901783367258280395200), (6, 567035385397466666156512), (6, 567035385397466666156512), (6, 567034773189392320479712), (6, 945119563736785355243520), (6, 359804626726091017912320)], '<': [(6, 54290449145364480)], '2': [(5, 567680138258894438532064), (5, 529901782856689580245984)], '5': [(5, 1171737761078417298129856), (5, 1171737761113532950675904), (6, 566979415170680055710176), (5, 1172032908983527931478464), (6, 566979991631432359117280)], '%': [(9, 468188687316122113026444), (9, 1068021392145089216805132), (9, 1068021392145089216805132), (9, 1068021392145089216805132), (9, 1068021392285826839370140), (9, 1148652182707128642988430), (9, 841633166785821964122112)], '6': [(5, 567606892700095428198880)]}

def _adGlyphValue(rgb,w,kind):
    if kind not in ("mono","revPercent","percent"):return None
    glyphs=_adGlyphs(rgb,w)
    patterns=_adPatterns()
    result=""
    for l,width,bits in glyphs:
        scores=sorted((min(bin(bits^v).count("1")+abs(width-u) for u,v in arr),k) for k,arr in patterns.items())
        if scores[0][0]>4 or scores[1][0]-scores[0][0]<3:return None
        result+=scores[0][1]
    if kind=="mono":
        if result=="0":return "0"
        if len(result) in (3,4) and result[0] in "<>" and result[1:].isdigit() and 0<int(result[1:])<=100:
            return ("Left " if result[0]=="<" else "Right ")+result[1:]
    elif result.endswith("%") and result[:-1].isdigit() and int(result[:-1])<=100:
        return result
    return None

def _adRead(ctrl):
    field=_adField(ctrl)
    if not field:
        return False
    import api,wx,threading,os,tempfile
    from logHandler import log
    from .tesseract_runtime import run_tsv
    from .value_popup import ocr_words
    s=ctrl.sibi
    token=s.ad_value_token=object()
    x,y,half,kind=field
    def stale():
        return s.ad_value_token is not token
    def active():
        try:
            return not stale() and api.getFocusObject().windowHandle==s.hwnd and s.getFocused() is ctrl
        except Exception:
            return False
    def deliver(value):
        if active():
            log.info("AD2VALUE dark %s result=%r",ctrl.name,value)
            speech.speakMessage(ctrl.name+", "+(value or "value unavailable"))
    def worker(rgb):
        path=None
        try:
            import zlib,struct
            def chunk(tag,data):
                return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
            direct=_adGlyphValue(rgb,half*2,kind)
            if direct is not None:
                wx.CallAfter(deliver,direct)
                return
            rgb,suffix,dash=_adPrepare(rgb,half*2,kind)
            values=[]
            w=half*12+48
            h=132
            with tempfile.NamedTemporaryFile(suffix=".png",prefix="ad2_read_",delete=False) as f:
                path=f.name
            for th in _adThresholds(kind,half):
                if stale():return
                pixels=_adRender(half*2,14,rgb,th)
                data=b"".join(b"\0"+pixels[i:i+w] for i in range(0,len(pixels),w))
                with open(path,"wb") as f:
                    f.write(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,0,0,0,0))+
                        chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b""))
                tsv,meta=run_tsv(path,timeout=2,psm=7,cancel_check=stale)
                if meta.get("status")!="ok":break
                values.append(_adVerified(ocr_words(tsv,30 if th==122 or kind in ("seconds","ratio") else 0),kind,suffix,dash))
                if not values[-1]:break
            wx.CallAfter(deliver,values[0] if len(values)==2 and values[0]==values[1] else "")
        except Exception:
            log.exception("AD2VALUE dark OCR failed")
            wx.CallAfter(deliver,"")
        finally:
            if path:
                try:os.remove(path)
                except OSError:pass
    def grab():
        if not active():return
        try:
            pt=POINT(0,0)
            if not windll.user32.ClientToScreen(s.hwnd,byref(pt)):
                return deliver("")
            screen=wx.ScreenDC()
            bmp=wx.Bitmap(half*2,14)
            dc=wx.MemoryDC()
            dc.SelectObject(bmp)
            try:
                ok=dc.Blit(0,0,half*2,14,screen,pt.x+x-half,pt.y+y-7)
            finally:
                dc.SelectObject(wx.NullBitmap)
            if not ok:return deliver("")
            rgb=bytes(bmp.ConvertToImage().GetData())
            threading.Thread(target=worker,args=(rgb,),daemon=True,name="AD2-dark-value").start()
        except Exception:
            log.exception("AD2VALUE dark capture failed")
            deliver("")
    wx.CallLater(105,grab)
    return True


class AD2(SIBINVDA):
	"""Addictive Drums 2.5+ overlay, rebuilt for the redesigned UI."""

	sname = "Addictive Drums 2"

	def event_gainFocus(self):
		if getattr(self.sibi,"ad2_layout",None)=="previous" and _layout(self.sibi) in ("wide","classic"):
			# A newly-created JUCE editor can still be blank when first inspected.
			old=self.sibi
			try:
				self.defineSIBI()
				self.sibi.speakAfter=self.speakAfter
				self.sibi.speakFocusAfter=self.speakFocusAfter
				self.sibi.speakInFocusAfter=self.speakInFocusAfter
				gSIBI[self.windowHandle]=self.sibi
			except Exception:
				self.sibi=old
				log.exception("AD2 delayed layout detection")
		# Temporary positive identification while adapting the redesigned host.
		speech.speakMessage("AD2 overlay ready")
		log.info("AD2 2.5 overlay gained focus on hwnd %d" % self.windowHandle)
		super(AD2, self).event_gainFocus()

	def script_ad2FocusNext(self, gesture):
		try:
			log.info("AD2 2.5 overlay received Tab")
			if _wide(self.sibi):
				ctrl=self.sibi.getFocused()
				if isinstance(ctrl,AD2WideMenu) and ctrl.visible():
					ctrl.onEscape()
					return
			self.sibi.focusNext()
			self.speakOnFocus()
		except Exception:
			log.exception("AD2 2.5 Tab navigation failed")

	def script_ad2FocusPrevious(self, gesture):
		try:
			log.info("AD2 2.5 overlay received Shift+Tab")
			if _wide(self.sibi):
				ctrl=self.sibi.getFocused()
				if isinstance(ctrl,AD2WideMenu) and ctrl.visible():
					ctrl.onEscape()
					return
			self.sibi.focusPrevious()
			self.speakOnFocus()
		except Exception:
			log.exception("AD2 2.5 Shift+Tab navigation failed")

	__gestures = {
		"kb:tab": "ad2FocusNext",
		"kb:shift+tab": "ad2FocusPrevious",
	}

	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, 1170, 700, ("block_arrows",))
		sibi = self.sibi
		sibi.ad2_layout=_layout(sibi)
		log.info("AD2 layout %s client %dx%d hwnd %s" % (sibi.ad2_layout,sibi.win_width,sibi.win_height,sibi.hwnd))
		if sibi.ad2_layout=="classic":
			from .ad2 import AD2 as Classic
			return Classic.defineSIBI(self)
		# Modal state belongs to this native window instance.  Never inherit a
		# stale Choose Preset or MIDI Mapping state when the overlay is rebuilt.
		sibi.ad25_preset_browser_open = False
		sibi.ad25_midi_mapping_open = False
		sibi.ad25_midi_tutorial_open = False

		# Keep page state inside the overlay instead of detecting theme colours.
		# The page selector is one Tab stop; Left/Right changes page and only the
		# selected page contributes controls to the remaining Tab order.
		pages = AD2PageTabs("Pages", sibi)
		sibi.add(pages)
		explore = FixedTab("Explore", sibi, Pt(756, 31), Pt(804, 46),
			Pt(780, 38), 0, 0, ())
		kit = FixedTab("Kit", sibi, Pt(846, 31), Pt(882, 46),
			Pt(864, 38), 0, 0, ())
		edit = FixedTab("Edit", sibi, Pt(918, 31), Pt(956, 46),
			Pt(937, 38), 0, 0, ())
		fx = FixedTab("FX", sibi, Pt(992, 31), Pt(1020, 46),
			Pt(1006, 38), 0, 0, ())
		beats = FixedTab("Beats", sibi, Pt(1050, 31), Pt(1106, 46),
			Pt(1078, 38), 0, 0, ())
		if _wide(sibi):
			def makePage(name,x):
				p=_pt(sibi,x,132)
				return FixedTab(name,sibi,p,p,p,0,0,())
			explore,kit,edit,fx,beats=[makePage(n,x) for n,x in zip(
				("Explore","Kit","Edit","FX","Beats"),(1046,1137,1219,1300,1383))]
			pages.last_active=_widePage(sibi) or 3
		for page in (explore, kit, edit, fx, beats):
			pages.add(page)

		# Controls shared by all pages.
		if _wide(sibi):
			p=_pt(sibi,492,132)
			sibi.add(OpenBtn("Play or stop preview",sibi,p,p,None,None,("silent_action",)))
			sibi.add(_adjust(sibi,"Tempo",607,132))
		else:
			sibi.add(OpenBtn("Play or stop preview", sibi, Pt(268, 25), Pt(268, 25),
			None, None, ("silent_action",)))
			sibi.add(AD25Adjust("Tempo", sibi, 365, 25))
		if _wide(sibi):
			for name,x in (("Undo",1429),("Redo",1457)):
				p=_pt(sibi,x,816)
				sibi.add(Clickable(name,sibi,p,p,("silent_action",)))
		sibi.add(AD25Preset(sibi))
		sibi.add(AD2WideMenu(sibi) if _wide(sibi) else AD25TopMenuButton(sibi))
		_AD25ExploreControls(explore, sibi)

		# New Kit layout: six cards per row, each with a model caption, image and
		# independent vertical level slider.
		kit.add(AD25SectionSelector("Kit page section", sibi,
			"ad25_kit_section", ("Kit pieces", "Separate outputs")))

		def addKitSection(ctrl, section):
			ctrl.isFocusable = lambda section=section: \
				getattr(sibi, "ad25_kit_section", 0) == section
			kit.add(ctrl)

		kit_names = (
			"Cymbal 1", "Cymbal 2", "Cymbal 3", "Cymbal 4", "Cymbal 5", "Cymbal 6",
			"Tom 1", "Tom 2", "Tom 3", "Tom 4", "Ride 1", "Ride 2",
			"Kick", "Snare", "HiHat", "Flexi 1", "Flexi 2", "Flexi 3",
		)
		for i, name in enumerate(kit_names):
			row, col = divmod(i, 6)
			addKitSection(AD25KitSlot(name, sibi,
				col * 195, 47 + row * 128), 0)

		# The lower mixer is shared with other pages.  Levels and Mute/Solo are
		# exposed once in Edit; Kit keeps only its page-specific output routing.
		kit_channels = (("Kick", 39), ("Snare", 115), ("Hihat", 192),
			("Tom 1", 269), ("Tom 2", 346), ("Tom 3", 423), ("Tom 4", 500),
			("Flexi 1", 577), ("Flexi 2", 654), ("Flexi 3", 731),
			("Overhead", 808), ("Room", 885), ("Bus", 962), ("Master", 1110))
		for name, x in kit_channels:
			if name != "Master":
				# The redesigned Separate Output control is the small down-arrow
				# below the phase button.  It toggles a fixed VST output directly;
				# there is no popup menu.  Keep the hit/state point on the coloured
				# centre of the arrow so Enter both toggles and reports On/Off.
				if _wide(sibi):
					xpos=1225 if name=="Bus" else _stripX[[c[0] for c in kit_channels].index(name)]-24
					addKitSection(AD2WideRoute(sibi,name+" separate output",xpos),1)
					continue
				addKitSection(AD25SeparateOutput(
					name + " separate output", sibi, x), 1)

		_AD25EditControls(edit, sibi)
		_AD25FXControls(fx, sibi)
		_AD25BeatsControls(beats, sibi)
		if _wide(sibi): sibi.addDialog(AD2Skip(sibi))
		sibi.addDialog(AD25DarkWelcome(sibi))
		sibi.addDialog(AD25WelcomeDialog(sibi))
		sibi.addDialog(AD25WelcomeDialog(sibi, exit_prompt=True))
		if not _wide(sibi):_AD25BeatsDialogs(sibi)
		_AD25MidiDialogs(sibi)
		_AD25PresetBrowser(sibi)

# Addictive keys

class AKPresetList(VList):

	def focusSet(self):
		super(VList,self).focusSet()
		n, shift = self.vlist.selection()
		if n < 0:
			n = 0
		self.vlist.leftClick(n, shift)
		time.sleep(0.2)

	def onUp(self):
		box = Box(self.sibi.hwnd, 501, 533, 502, 534)
		box.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True

	def onDown(self):
		box = Box(self.sibi.hwnd, 582, 533, 583, 534)
		box.leftClick()
		self.sibi.speakAfter(self.reactionTime())
		return True

	
class AK(SIBINVDA):
	sname = "Addictive keys"
	
	def defineSIBI(self):
		self.sibi = SIBI(self.windowHandle, 1100, 700, ("block_arrows"))

		self.sibi.add( OpenBtn("Preset", self.sibi, Pt(114, 28), Pt(300, 45), None, None, ("dynamic_text","silent_action")) )
		self.sibi.add( OpenBtn("Save preset", self.sibi, Pt(380, 47), Pt(380, 47), 0x000000, 0xa2acc1, ("slow_reaction",)) ) 

		######
		dlg = Dialog("Preset Browser", self.sibi, Pt(248, 105), 0x050917, 0xd4c2a7, set())
		self.sibi.addDialog(dlg)
		dlg.add( Clickable("Filter by name", self.sibi, Pt(524,161), Pt(621,177), ("dynamic_text", "silent_action")) )
		dlg.add( AKPresetList("Preset", self.sibi, Pt(264, 190), Pt(618, 226), Pt(264, 230), Pt(264, 513), 0x182438, 0x29354a, ("slow_reaction",)) )
		dlg.add( Clickable("Set as startup", self.sibi, Pt(844, 495), Pt(844, 495), ("silent_action",)) ) 
		dlg.add( OpenBtn("OK", self.sibi, Pt(460, 580), Pt(460, 580), None, None, ("OK",)) )
		dlg.add( OpenBtn("Cancel", self.sibi, Pt(576, 580), Pt(576, 580), None, None, ("CANCEL",)) )

		###
		dlg = Dialog("Save preset", self.sibi, Pt(549, 93), 0x03040d, 0xe0cfbb, ())
		self.sibi.addDialog(dlg)
		dlg.add( Clickable("Name", self.sibi, Pt(398, 161), Pt(617, 176), ("dynamic_text", "silent_action")) ) 
		dlg.add( OpenBtn("Save", self.sibi, Pt(349, 359), Pt(349, 359), 0x0e121b, 0x2c3948, ("OK",)) )
		dlg.add( OpenBtn("Cancel", self.sibi, Pt(673, 359), Pt(673, 359), None, None, ("CANCEL",)) )

