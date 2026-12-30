# OCR module for SIBIAC add-on
Original companion by Alexey Zhelezov (AZ). Metadata and documentation by Wengweng Chen.

## OCR provenance · 舊版 OCR 來源
- pdf.ttf matches [Tesseract 3d00d3b](https://github.com/tesseract-ocr/tesseract/blob/3d00d3bd942b20e3bc76078d27e642f9822fd8ad/tessdata/pdf.ttf), Git blob 8affa23180a49f38ab66b095fabce1c299a7ee93. [Apache 2.0 at that revision](https://github.com/tesseract-ocr/tesseract/blob/3d00d3bd942b20e3bc76078d27e642f9822fd8ad/LICENSE). 字型和該提交完全一致，附該版專案授權於 OCR 套件的 licenses/Tesseract-Apache-2.0.txt。
- eng.traineddata matches [tessdata 4.00](https://github.com/tesseract-ocr/tessdata/tree/4.00), Git blob 561883fac89c2b0c4923d9ddf5b1d1f69897fc1f. The project [added Apache 2.0 later](https://github.com/tesseract-ocr/tessdata/pull/123). 舊模型來源已確認，該標籤未附 LICENSE，補入授權時英文檔已換版。
- libtesseract-3.dll reports 3.05.00dev. Exact build and linked components remain unverified. 此版本字串不足以確認建置來源與相依元件。原有公告保留於 appModules/tesseract。
