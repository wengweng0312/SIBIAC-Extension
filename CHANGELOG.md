# Release notes · 更新說明
## 0.3p81-beta9 · OCR 0.2p02
SIBIAC Extension · 僅更新專案名稱、說明、來源及授權文件。No runtime changes.

## 0.3p81-beta8
Pitch Modulation 和 Pitch Drift 更新。在這兩種子工具中，F8 會切回 Pitch 並鎖定原音調整音高，Shift 加 F8 則切回 Pitch 並進入精準切割。請放開按鍵，等候工具切換。
Pitch Modulation and Pitch Drift updated. In either subtool, F8 returns to Pitch to adjust the selected note. Shift+F8 returns to Pitch for precision splitting. Release the keys and wait for the switch.
## 0.3p81-beta7
Pitch Modulation 和 Pitch Drift 支援 F8 鎖定試聽與 Alt 加上下鍵微調。
F8 audition and Alt+Up/Down adjustment for Pitch Modulation and Pitch Drift.
## 0.3p81-beta6
Melodyne 更新原生選音追蹤、分隔線預覽與精準切割距離判定。可辨識兩側分隔線時，切點離左線至少 5 像素、右線至少 6 像素。其他定位檢查仍適用。
Melodyne improves native note tracking, separator preview and split clearance. With verified separators, allow at least 5 pixels from the left and 6 from the right. Other position checks still apply.
## 0.3p81-beta5 · 2026-12-30
Third-party provenance, license files and companion manifest attribution. 補齊上游比對紀錄、授權資料與配套套件修改標示。
## 0.3p81-beta4 · 2026-12-30
Modified by Wengweng Chen. Updated credits and modification notices, including xln.py. No runtime logic changes. 補齊已辨識的修改標示，保留原始署名，未更動程式邏輯。
## 0.3p81-beta3 · 2026-12-30
新增中英文鍵盤手冊與上游說明連結、授權文字與元件清冊。保留 Beta 2 所有 Python 程式及相依檔。未更動 OCR 0.2p01。
Added bilingual guides, links to the historical documentation, licensing material and an inventory. Python and native runtime files match Beta 2. Companion OCR 0.2p01 unchanged.
## 0.3p81-beta2
新增預設關閉的 Melodyne 診斷紀錄與資料夾按鈕。Optional local Melodyne diagnostics, off by default.
## 0.3p81-beta1
移除實驗性 Auto Overlay，保留 VG 與 XLN 所需的截圖功能。排除開發快取與非必要的 sibiact.exe。Removed experimental Auto Overlay, kept the shared image helpers and excluded development caches and sibiact.exe.
## Test scope · 測試範圍
Beta 2 was loaded in isolated NVDA 2026.3.1 AMD64 with Chinese and English profiles. Diagnostic output used synthetic frames. Real project editing, other computers, upgrades and a full plug-in compatibility matrix have not been verified for this package. Legacy overlays are retained without a new compatibility claim.
Beta 2 已實測隔離可攜版中英文載入及模擬畫面存檔。新版尚未完整驗證安裝升級、跨機與所有實際外掛操作。保留的舊模組不代表重新驗收過。
