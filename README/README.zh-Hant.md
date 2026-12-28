# MDC FaceDetector

[English](../README.md) | [简体中文](README.zh-Hans.md) | **繁體中文** | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)

基於 YuNet 的輕量級人臉偵測函式庫。

MDC FaceDetector 是 [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture) 的開源元件。

人臉偵測核心來自 [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet)。Python 繫結以 Wwupup 開發的 [slimeface](../LICENSE.slimeface) 為基礎，執行時不需要 NumPy。

## 為什麼選擇 MDC FaceDetector？

- **輕量化**：執行時不依賴任何第三方 Python 套件，無須安裝 NumPy 或 OpenCV。
- **離線可用**：YuNet 模型權重已編譯至擴充模組，首次偵測也不必連線下載模型。
- **不需要顯示卡**：自動選擇可用的 AVX-512、AVX2 或 NEON 加速後端，不支援時改用通用版本。
- **直接處理像素資料**：`detectRGB()` 和 `detectBGR()` 分別接受緊密排列的 RGB 和 BGR 位元組資料，無須先轉成 NumPy 陣列。

## 從原始碼安裝

安裝 C++17 編譯器後，在專案根目錄執行 `python -m pip install .`。

[在本機編譯 MDC FaceDetector — Windows / Linux / macOS](BUILD.zh-Hant.md)

## 使用範例

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # 請替換為緊密排列的 RGB 像素資料。
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

請依 RGB 順序傳入剛好 `width * height * 3` 位元組的資料。若未偵測到人臉，則回傳空串列。

## CPU 後端選擇

匯入模組時，x86-64 版本會先嘗試 AVX-512，再嘗試 AVX2 搭配 FMA。ARM64 版本會嘗試 NEON。若沒有可用且受支援的加速版本，則改用通用實作。可透過 `mdc_facedetector.backend` 查看目前的後端。若要停用加速，請在匯入前設定 `MDC_FACEDETECTOR_GENERIC=1`。建置可攜式 wheel 套件時，請勿全域啟用針對本機 CPU 的編譯選項。

## 授權條款

MDC FaceDetector 的原創程式碼採用 [MIT 授權條款](../LICENSE)。沿用的 [slimeface](../LICENSE.slimeface) 程式碼與隨附的 [YuNet 程式碼](../vendor/yunet/LICENSE) 仍適用各自原有的 BSD 授權條款。
