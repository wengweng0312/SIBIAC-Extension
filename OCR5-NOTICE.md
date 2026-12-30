# SIBIAC Extension · OCR 5 source companion / OCR 5 原始碼配套

For the Windows x64 OCR 5 runtime in 0.3p81-beta9. Source and notices only. Do not install this archive as an NVDA add-on. Users do not need these sources to run OCR. This archive does not cover the separate legacy OCR package or libsibiac.dll.

適用於 Beta 9 主套件內的 OCR 5。這是原始碼和授權資料，使用者無須安裝。舊版 OCR 及 libsibiac.dll 不在本包範圍內。

## Distribution terms / 散布條件

The proposed distribution of the linked OCR 5 executable and libraries as a combined work uses GNU GPL version 3. See GPL-3.0.txt. Each component retains its own copyright and license. This statement does not relicense SIBIAC, the OCR model, or the individual upstream sources. No warranty. See licenses/ and tesseract5/doc/ for notices.

本配套對 OCR 5 執行檔與其連結程式庫的組合採 GPL 第 3 版的散布方案。各元件保留原條款，不變更 SIBIAC、英文模型或各上游原始碼的授權。軟體不提供擔保。

- JBIG-KIT 2.1, Copyright 1995–2014 Markus Kuhn. MSYS2 mingw-w64-jbigkit 2.1-5. The package label reads GPL-2.0. The three linked implementations jbig.c, jbig_ar.c and jbig85.c permit GPL version 2 or later. Version 3 is selected for this combination. licenses/mingw-w64-jbigkit/0-COPYING retains the upstream version 2 text. The unmodified source package contains the MSYS2 build patches.
- Tesseract 5.5.3 and the separate tessdata_fast English model retain Apache 2.0 notices. See tesseract5/doc/LICENSE and licenses/fast-LICENSE. The model is identified in components.csv, not bundled in this archive.
- This runtime uses shared libraries including GNU libiconv, libintl, libidn2 and libunistring. See LGPL-2.1.txt, LGPL-3.0.txt and licenses/ for the applicable terms. You may modify or replace the LGPL libraries and reverse engineer for debugging such modifications. To test a replacement, close NVDA, back up the add-on and replace the corresponding DLL in sibiac_x64/tesseract5 with an ABI-compatible Windows x64 build of the same filename. Restart NVDA. Restore the backup to revert. Local package reconstruction checksums identify the reference build only.
- GCC runtime library terms and exception are included in licenses/gcc-license.txt and licenses/gcc-runtime.txt. No blanket exception is claimed.

## Sources and build references / 來源及建置索引

Verify archives against SOURCE-SHA256.txt under sources/. Match each file with components.csv and imports.json. Source archives are provided unchanged. Upstream recipes may access the network and install build dependencies. Review them in a disposable build environment first.

1. Tesseract engine and executable — sources/tesseract-5.5.3.tar.gz, see tesseract-5.5.3/nsis/build.sh and the upstream build files for the Windows x64 cross-build. The cited upstream distribution is https://github.com/tesseract-ocr/tesseract/releases/tag/5.5.3 .
2. MSYS2 — extract the .src.tar.zst indicated for each DLL, retain patches, and use the included PKGBUILD for MINGW64. The winpthreads source includes a Git repository pinned by the recipe. JBIG-KIT's useLibtool.all.patch lists the three objects in libjbig-0.dll.
3. GCC — see the two Debian .dsc files and adjacent source archives. Unpack each with dpkg-source -x and consult debian/rules for gcc-14 and gcc-mingw-w64, targeting x86_64-w64-mingw32 POSIX.
4. The supplied recipes describe upstream builds. No byte-identical rebuild is claimed. See imports.json for direct and delay-load dependencies, not a runtime trace.

請依 components.csv 尋找來源，在 sources 目錄對照 SOURCE-SHA256.txt。上游建置腳本可能安裝相依套件，請先在隔離環境檢視。保留各套件補丁與建置規則。可自行修改並替換 LGPL 程式庫，亦可為除錯這些修改進行逆向工程。關閉 NVDA、備份附加元件後，將同檔名、介面相容的 Windows x64 DLL 放回 sibiac_x64/tesseract5 並重啟。若需復原，還原備份。未宣稱可逐位元重建。

https://www.cl.cam.ac.uk/~mgk25/jbigkit/
https://www.apache.org/licenses/GPL-compatibility.html
https://spdx.org/licenses/GPL-3.0-only.html
https://spdx.org/licenses/LGPL-3.0-only.html
