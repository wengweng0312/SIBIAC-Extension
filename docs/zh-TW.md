# SIBIACT 使用手冊
原作者 Alexey Zhelezov（AZ）。Wengweng Chen 延伸開發與音樂工作流程設計，OpenAI Codex 協助實作。這是社群延伸版。此為公開測試版，更新前請備份。
其他原始模組包含 Addictive Keys、GTune、Guitar Rig 5、Absynth、EZmix 2、X-Touch 及 Melodyne 獨立版。細節請參閱英文上游說明。
## 安裝與回復
適用於 Windows x64、64 位元 NVDA 及 REAPER。可攜版 NVDA 2026.3.1 曾在乾淨設定載入前一版的相同程式碼。其他版本仍需測試。先備份 NVDA 設定及原先兩個安裝包。請用可復原的 REAPER 工程副本練習。
先安裝 sibiac_ocr_x64，再安裝 sibiac_x64。依 NVDA 提示重新啟動，確認附加元件商店的已安裝清單中兩者都啟用。已有同名版本時請先備份，勿同時啟用重複副本。此版不提供 Auto Overlay，不需要本機 AI。舊版 OCR 和主程式內的 OCR 5 各有用途。
若 NVDA 啟動異常，按 Windows 加 R，安裝版可輸入 nvda -r --disable-addons。可攜版需改用該副本 nvda.exe 的完整路徑。停用或移除有問題的版本，裝回原先配對的兩包，再正常啟動。不要刪除整份使用者設定。
## 找到外掛
在 REAPER 的 FX 清單選取 VST3 外掛，按 Tab 進入外掛本身，或開啟浮動 FX 視窗。若仍聽到 REAPER 的預設或參數按鈕，焦點仍在宿主。請讓編輯器完整可見，避免遮擋及最小化。Tab 和 Shift 加 Tab 切換控制項。先聽名稱，再按方向鍵或 Enter。
## Addictive Drums 2
以下為新版介面。停在頁籤名稱時用左右鍵切換 Explore、Kit、Edit、FX、Beats。聽到 Sections 時用左右鍵切換區段，Tab 進入。舊版介面和不同尺寸的項目可能不同。
選音色。Tab 到 Preset，按 Enter。用 Tab 找 Preset collections 或音色包清單，上下鍵選擇，再到 Preset results 用上下鍵瀏覽，Enter 點選。部分清單移動時立即載入。聽到清單捲動提示時先核對名稱。若有 Current preset 可核對目前音色，再到 OK 確認或 Cancel 離開。取消不保證還原之前的變更。
調音量與聲像。切到 Edit，在 Edit page section 用左右鍵選 Mixer levels。Tab 找 Kick level 或 Snare level，用上下鍵調整。在有提供 Pan 的寬版介面，繼續 Tab 到同一通道的 pan 再按上下鍵。讀不出數值時先試聽，不要連續盲調。
調鼓件與效果。Edit 的 Kit piece and sound controls 提供鼓件與音色控制。Mixer channel and inserts 內的 Mixer channel 用上下鍵選通道，Enter 啟用。Mixer switches and routing 提供靜音、獨奏等依通道而異的項目。Kit 的 Separate outputs 是路由選單，並非開關。Enter 展開，上下鍵選擇，確認目的地再執行。Route All Channels 會影響多個通道。請先確認 REAPER 輸出配置。
Explore 的部分功能只在 1266 × 728 的外掛客戶區驗證過。選單、首次啟動教學、MIDI Mapping 與原生對話框依版本而異。若焦點交回 Windows，使用原生 Tab、Enter 和 Esc。
## Melodyne VST3
先讓 Melodyne 完成音訊分析，確認有可播放的人聲。Tab 到 Editor，用左或右鍵選一顆音符（Blob）。按 Control 加 B 只確認有沒有找到音符，不報讀音高。Page Up 或 Page Down 切換小節，Space 播放或停止。跟隨會嘗試選取播放位置附近的音符。空白段落、其他音軌、捲動和縮放都可能使定位失敗。
修音。按 F2 選 Pitch，用左右鍵重新選音，按一下 F8 鎖定試聽。上下鍵調整，Alt 加上下鍵微調。再次按 F8 或 Esc 解除。鎖定中部分播放鍵會被攔截。請先解除，再用 Space 聽完整樂句。合成試聽與實際人聲可能有音高差異。
其他工具。F2 快按兩次選 Pitch modulation，三次選 Pitch drift。在這兩種子工具中，F8 會切回 Pitch 並鎖定原音調整音高，Shift 加 F8 則切回 Pitch 並進入精準切割。請放開按鍵，等候工具切換。F3 選 Formant，F4 選 Amplitude。要調整共振峰或音量，用對應的主要工具重新選音再按 F8。切換工具可能解除鎖定。請依報讀確認後再調整。
時間。單按 F5 選 Time，左右鍵選音，F8 鎖定。預設移動整顆音符。Shift 加左選音頭，Shift 加右選音尾，Shift 加上或下回整顆。Alt 加左右鍵移動。移動相連音可能影響鄰音，步幅以畫面像素計算，並非固定毫秒。
快按三次 F5 選 Attack speed，確認工具名稱與百分比，選音後 F8 鎖定，Alt 加左右鍵調整。這個動作實際上是垂直拖動。快按兩次的 Time handle 沒有相同的鎖定支援。
精準切割。選 Pitch 和目標音符，按 Shift 加 F8 進入。按住 Alt 配合左右鍵掃聽，放開 Alt 結束拖動。確認位置後按 S 切割。Esc 取消尚未執行的動作。若太靠近邊界或位置未確認，請重新選音，不要連按 S。結果未確認時也可能已切割，先用左右鍵檢查。
移動既有分隔線。在精準切割模式按 Shift 加 Alt 加左或右選擇該側分隔線。放開組合鍵，聽到所選側後再用 Alt 加左右鍵掃聽新位置，放開 Alt，按 S 移動。這會改變分音位置，與移動整顆音符的節奏不同。F6 是原生分隔工具。
## 自訂與排錯
NVDA 功能表的偏好設定中開啟輸入手勢，搜尋 SIBIACT Melodyne。指令分類全域可見，執行時要在對應的 Melodyne 編輯區。其他附加元件也可能占用相同按鍵。改鍵後以下表格仍列出附加元件預設。掃聽建議單鍵或 Alt 組合鍵。按鍵欄的斜線表示替代鍵。
若按鍵無效，先解除試聽，關閉彈出選單，確認焦點和工具，重新用左右鍵選音。不要在拖動時切換視窗。安裝或改語言後重啟 NVDA。附加元件提示隨 NVDA 使用繁中或英文，原生工具名稱和 OCR 內容保留原文。
## 診斷資料與隱私
預設關閉。在 NVDA 設定選 SIBIACT Melodyne，勾選儲存 Melodyne 診斷紀錄，按套用或確定。重現一次後回到同一頁，按開啟診斷資料夾。也可按 Windows 加 R 輸入 %LOCALAPPDATA%\SIBIACT\Diagnostics。
follow 對應播放跟隨，pause 對應暫停，cut-failures 對應切割，location-failures 對應定位，cycle-diagnostic 對應試聽。檔案可能包括整個外掛視窗、音符、時間與操作資訊。關閉後保留既有檔案，先前排隊的寫入仍可能完成。無需時可自行刪除這些診斷檔。此功能不會自動上傳。NVDA 自身的日誌由 NVDA 管理。
回報時請提供兩個附加元件版本、NVDA 與外掛版本、縮放比例、操作步驟、預期與實際報讀。分享前檢查並遮蔽私人內容。請勿直接提交工程、人聲、完整日誌或未審閱的壓縮檔。
## Melodyne 預設手勢


### SIBIACT Melodyne — 音符編輯

- shift+leftArrow — Time 鎖定時選擇音頭
- shift+rightArrow — Time 鎖定時選擇音尾
- shift+upArrow / shift+downArrow — Time 鎖定時選擇整顆音符
- f8 — 鎖定或解除音符循環試聽
- upArrow — 鎖定時向上調整目前工具
- downArrow — 鎖定時向下調整目前工具
- alt+upArrow — 鎖定時向上微調目前工具
- alt+downArrow — 鎖定時向下微調目前工具
- = / equals / alt+= / alt+equals — 加快拖動速度
- - / minus / alt+- / alt+minus — 減慢拖動速度
- numpadAdd / numpadPlus / numLock+numpadPlus — 加快數字鍵盤拖動速度
- numpadSubtract / numpadMinus / numLock+numpadMinus — 減慢數字鍵盤拖動速度
- leftArrow — 選取上一顆音符並追蹤位置
- rightArrow — 選取下一顆音符並追蹤位置

### SIBIACT Melodyne — 精準切割

- shift+alt+leftArrow — 選擇左分隔線，掃聽後按 S 移動
- shift+alt+rightArrow — 選擇右分隔線，掃聽後按 S 移動
- shift+f8 — 進入或退出精準切割模式
- alt+leftArrow — 向左掃聽，請用單鍵或 Alt 組合
- alt+rightArrow — 向右掃聽，請用單鍵或 Alt 組合
- s — 在鎖定的試聽位置切割
- escape — 取消切割或解除試聽

### SIBIACT Melodyne — 播放與定位

- space — 從選取音符或目前位置播放與停止
- control+space — REAPER 播放或停止並移動編輯游標
- alt+space — 定位播放位置
- control+f8 — 建立所選音符的時間範圍
- 未指派 — 切換所選音符循環播放
- w — 回到專案開頭
- pageUp — 移至上一小節並同步選音
- pageDown — 移至下一小節並同步選音

### SIBIACT Melodyne — 工具與資訊

- 未指派 — 手動保存 Melodyne 定位異常診斷
- f1 — 切換主工具並追蹤狀態
- f2 — 切換音高工具並報讀
- f3 — 切換共振峰工具並報讀
- f4 — 切換音量工具並報讀
- f5 — 切換時間工具並報讀
- f6 — 切換分隔工具並報讀
- control+b — 確認能否找到所選音符
- control+shift+p — 診斷音高檢查器位置
