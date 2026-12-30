# SIBIACT user guide
Original author Alexey Zhelezov (AZ). Community extensions and music workflows by Wengweng Chen, with implementation assistance from OpenAI Codex. Community beta. Back up before updating.
Other historical overlays include Addictive Keys, GTune, Guitar Rig 5, Absynth, EZmix 2, X-Touch and standalone Melodyne. See the upstream notes for historical coverage.
## Installation and recovery
Use Windows x64, 64-bit NVDA and REAPER. The preceding build with the same Python code loaded in a clean NVDA 2026.3.1 portable profile. Other versions need testing. Back up your NVDA settings and both original packages. Practice on a disposable project copy.
Install sibiac_ocr_x64 first and sibiac_x64 second. Restart NVDA as prompted and check that both are enabled in the installed list in the Add-on Store. Back up existing versions before replacing them. Avoid duplicate copies. This edition omits Auto Overlay and needs no local AI. Legacy OCR and the OCR 5 runtime in the main package serve different functions.
If startup fails, press Windows+R and run nvda -r --disable-addons for an installed copy. For portable NVDA substitute the full path to that copy of nvda.exe. Disable or remove the affected version, restore the previous pair and restart normally. Keep your user configuration.
## Find the plug-in
Select the VST3 effect in the REAPER FX chain. Tab into its editor or open a floating FX window. Hearing REAPER preset or parameter buttons means focus is still in the host. Keep the editor fully visible and unobstructed. Tab and Shift+Tab move through controls. Listen for a name before using arrows or Enter.
## Addictive Drums 2
These instructions describe the redesigned interface. On a page tab use Left and Right to switch between Explore, Kit, Edit, FX and Beats. At Sections use Left and Right to choose a section and Tab to enter it. Older layouts and other sizes may offer different controls.
Choose a sound. Tab to Preset and press Enter. Tab to Preset collections or the pack list, use Up and Down, then Tab to Preset results. Browse with Up and Down and press Enter to select. Some lists load a sound as you move. After a scroll announcement check the row name again. Check Current preset where available, then use OK or Cancel. Cancel may leave earlier changes in place.
Adjust a channel. Go to Edit. At Edit page section select Mixer levels with Left or Right. Tab to Kick level or Snare level and adjust with Up and Down. In supported wide layouts Tab to the same channel’s pan and adjust with Up and Down. If the value cannot be read, listen before making another change.
Kit and effects. In Edit, Kit piece and sound controls contains individual instruments. In Mixer channel and inserts use Up and Down on Mixer channel and press Enter to activate it. Mixer switches and routing includes mute and solo where available. In Kit, Separate outputs presents routing choices. Enter opens the menu. Use Up and Down and verify the destination before applying it. Route All Channels affects multiple channels. Check REAPER output routing first.
Some Explore features have only been checked at a plug-in client size of 1266 × 728. Menus, first-run tours, MIDI Mapping and native dialogs can vary by version. When Windows takes focus use native Tab, Enter and Esc.
## Melodyne VST3
Finish analyzing the audio and confirm that the vocal plays. Tab to Editor. Use Left or Right to select a note (blob). Control+B reports whether the note was found. It does not announce its pitch. Page Up and Page Down navigate measures. Space starts or stops playback. Following tries to select a nearby note. Gaps, a different track, scrolling or zoom changes may prevent a match.
Pitch. Press F2 for Pitch, reselect with Left or Right and press F8 once to lock audition. Adjust with Up and Down or fine-tune with Alt+Up and Alt+Down. Press F8 again or Esc to release. Some playback commands are blocked while locked. Release first and use Space to check the phrase. Synthesized audition pitch can differ from the recorded voice.
Other tools. Press F2 twice quickly for Pitch modulation or three times for Pitch drift. In either subtool, F8 returns to Pitch to adjust the selected note. Shift+F8 returns to Pitch for precision splitting. Release the keys and wait for the switch. F3 selects Formant and F4 selects Amplitude. For formants or volume choose the primary tool, reselect the note and press F8. Switching tools can release the lock. Check the announcement before editing.
Timing. Press F5 once for Time, select with Left or Right and press F8. The whole note is selected initially. Shift+Left chooses the start, Shift+Right the end and Shift+Up or Shift+Down the whole note. Move with Alt+Left or Alt+Right. Connected notes can affect their neighbors. Steps use screen pixels and have no fixed duration.
Press F5 three times quickly for Attack speed. Check the tool and percentage, select the note, lock with F8 and adjust with Alt+Left or Alt+Right. These commands perform a vertical drag. The double-press Time handle tool does not support the same lock.
Precision splitting. Select Pitch and a note. Press Shift+F8. Hold Alt and use Left or Right to scrub. Release Alt to finish dragging. Press S to split at the intended point. Esc cancels a pending action. If near a boundary or the position is unconfirmed, reselect the note. If a split result is unconfirmed the split may already have occurred. Check with Left and Right before repeating S.
Move a separator. In precision mode use Shift+Alt+Left or Shift+Alt+Right to choose the existing separator on that side. Release the keys, listen for the side and scrub to a new point with Alt+Left or Alt+Right. Release Alt and press S to move the separator. This changes where notes are divided. Use Time to shift a whole note in rhythm. F6 selects the native separation tool.
## Customization and troubleshooting
Open Input Gestures in NVDA Preferences and search for SIBIACT Melodyne. Categories are globally visible. Commands run in the relevant Melodyne editor context. Other add-ons can claim the same keys. The table shows defaults even after reassignment. Use a single key or an Alt combination for scrubbing. Slashes separate alternatives.
If a command fails, release audition, dismiss menus, check focus and the active tool, then reselect with Left or Right. Avoid switching windows during a drag. Restart NVDA after installation or language changes. Custom prompts follow NVDA in Traditional Chinese or English. Native labels and OCR retain their original text.
## Diagnostic files and privacy
Off by default. In NVDA Settings open SIBIACT Melodyne, enable Save Melodyne diagnostics and choose Apply or OK. Reproduce once. Return to the panel and choose Open diagnostics folder. Alternatively press Windows+R and enter %LOCALAPPDATA%\SIBIACT\Diagnostics.
Use follow for playback tracking, pause for pauses, cut-failures for splits, location-failures for positioning and cycle-diagnostic for audition. Files can contain the whole plug-in window, notes, timestamps and action details. Disabling keeps old files and previously queued writes may finish. You can delete the diagnostic files when no longer needed. No automatic upload. NVDA manages its own logs separately.
Report both package versions, NVDA and plug-in versions, display scaling, steps, expected result and actual speech. Review and redact private material before sharing. Keep projects, vocals, full logs and unreviewed archives out of public reports.
## Default Melodyne gestures


### SIBIACT Melodyne — Note editing

- shift+leftArrow — Select note start while the Time tool is locked
- shift+rightArrow — Select note end while the Time tool is locked
- shift+upArrow / shift+downArrow — Select the whole note while the Time tool is locked
- f8 — Lock or release looped note audition
- upArrow — Adjust the locked tool upward
- downArrow — Adjust the locked tool downward
- alt+upArrow — Fine-tune the locked tool upward
- alt+downArrow — Fine-tune the locked tool downward
- = / equals / alt+= / alt+equals — Increase drag speed
- - / minus / alt+- / alt+minus — Decrease drag speed
- numpadAdd / numpadPlus / numLock+numpadPlus — Increase drag speed with the numeric keypad
- numpadSubtract / numpadMinus / numLock+numpadMinus — Decrease drag speed with the numeric keypad
- leftArrow — Select previous note and track its position
- rightArrow — Select next note and track its position

### SIBIACT Melodyne — Precision splitting

- shift+alt+leftArrow — Select left separator, scrub, then press S to move it
- shift+alt+rightArrow — Select right separator, scrub, then press S to move it
- shift+f8 — Enter or exit precision split mode
- alt+leftArrow — Scrub left with a single key or an Alt combination
- alt+rightArrow — Scrub right with a single key or an Alt combination
- s — Split at the locked audition position
- escape — Cancel the split or release audition

### SIBIACT Melodyne — Playback and navigation

- space — Play or stop from the selected note or current position
- control+space — Play or stop in REAPER and move the edit cursor
- alt+space — Locate playback position
- control+f8 — Create a time selection for the selected notes
- Unassigned — Toggle looping the selected notes
- w — Go to project start
- pageUp — Go to previous measure and follow the note
- pageDown — Go to next measure and follow the note

### SIBIACT Melodyne — Tools and information

- Unassigned — Save Melodyne positioning diagnostics manually
- f1 — Switch main tool and track its state
- f2 — Switch pitch tool and announce it
- f3 — Switch formant tool and announce it
- f4 — Switch amplitude tool and announce it
- f5 — Switch time tool and announce it
- f6 — Switch separation tool and announce it
- control+b — Check whether the selected note was found
- control+shift+p — Check pitch inspector position
