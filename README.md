# SIBIAC Extension · 0.3p81-beta9
[繁體中文手冊](docs/zh-TW.md) · [English guide](docs/en.md) · [Credits](CREDITS.md) · [Release notes](CHANGELOG.md) · [Component review](REVIEW.md)
## 中文
SIBIAC Extension 是獨立的社群延伸版。兩個套件都沿用原版識別碼，安裝會取代同名套件。請先備份，勿與原版並裝。NVDA 設定與輸入手勢仍請搜尋 SIBIACT Melodyne。

Windows x64 NVDA 音樂工作者的 SIBIAC 社群延伸版。從 REAPER 使用 Melodyne VST3、Addictive Drums 2 等外掛，透過鍵盤定位、試聽、編輯與讀取畫面資訊。原作者 Alexey Zhelezov（AZ）。感謝原始專案與各模組貢獻者。此分支由 Wengweng Chen 延伸開發，並非原作者官方發布。
[下載 Beta 9](https://github.com/wengweng0312/SIBIAC-Extension/releases/tag/v0.3p81-beta9)。先安裝 sibiac_ocr_x64.nvda-addon，再安裝 sibiac_x64.nvda-addon。依提示重啟 NVDA。原始碼 ZIP 不能直接安裝。
## English
SIBIAC Extension is an independent community edition. Both add-ons retain their upstream IDs and replace the corresponding originals. Back up first. In NVDA settings and Input Gestures, search for SIBIACT Melodyne.

Community extension of Alexey Zhelezov’s SIBIAC for blind musicians using NVDA on Windows x64. It supports keyboard navigation, audition and editing in selected plug-ins such as Melodyne VST3 and Addictive Drums 2 in REAPER. Maintained here by Wengweng Chen. This is an independent branch.
[Download Beta 9](https://github.com/wengweng0312/SIBIAC-Extension/releases/tag/v0.3p81-beta9). Install sibiac_ocr_x64.nvda-addon first, then sibiac_x64.nvda-addon. Restart NVDA as prompted. The source ZIP is not installable.
## Local reproduction
Use Python 3.10 or later. Extract the two release .nvda-addon ZIP files to inputs/sibiac_x64 and inputs/sibiac_ocr_x64 respectively. Run `python rebuild.py inputs output` with a new output directory. This verifies file contents against INPUTS.json and repackages the add-ons without compiling native components. See OCR5-NOTICE.md and the separate OCR 5 source archive on the release page.
## Feedback
[問題回報範本 / Issue template](.github/ISSUE_TEMPLATE/bug.md). Do not attach private audio or unreviewed diagnostic files.
