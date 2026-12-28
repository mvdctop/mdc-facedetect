# 在本機編譯 MDC FaceDetector

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

請在儲存庫根目錄執行指令。使用 CPython 3.15 時，將 `py -3.14` 或 `python3` 換成 `py -3.15` 或 `python3.15`，並在新的虛擬環境中重新建置。

## 1. 準備編譯環境

### Windows x64 (PowerShell)

安裝 64 位元 Python 和 Visual Studio 2022 Build Tools，選取「使用 C++ 的桌面開發」，包含 MSVC v143 和 Windows SDK。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

若 PowerShell 禁止啟用環境，後續請用 `.venv\Scripts\python.exe` 取代 `python`。

### Linux (x86_64 / aarch64)

使用支援 C++17 的 GCC 或 Clang，並安裝與 Python 直譯器相符的開發標頭檔。請依發行版選擇指令。

```bash
# Debian / Ubuntu
sudo apt update
sudo apt install build-essential python3-dev python3-venv
```

```bash
# Fedora
sudo dnf install gcc-c++ python3-devel python3-pip
```

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Linux 預設停用 OpenMP。使用相容的 GCC 時，可在首次建置前執行 `export MDC_OPENMP=1`。目標系統也需要 OpenMP 執行階段程式庫。

### macOS (Intel / Apple Silicon)

安裝 Python 3.9 以上版本與 Xcode 命令列工具。若已安裝工具可略過第一行，否則請等待安裝完成。

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

Apple Silicon 上請使用平台標記以 `arm64` 結尾的原生 Python 來建置 NEON。目前 `universal2` 僅建置通用後端。

## 2. 將內附的 YuNet 編譯成 Python 套件

不必另外編譯 YuNet，也不需要 CMake、OpenCV 或 NumPy。`clone.sh` 僅供維護者同步指定的上游版本，會覆寫本機同名原始碼。

`setup.py` 會為各後端編譯並連結 pybind11 繫結、推論運算子、網路結構與內建權重。無須另外下載模型。

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

檢查目前的直譯器並安裝建置工具。首次建置通常需連線安裝 `pyproject.toml` 中的相依套件。

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

僅在本機使用時，直接編譯安裝：

```bash
python -m pip install .
```

若要散布 wheel，請改用以下指令：

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

`dist/` 中的 `.tar.gz` 是原始碼套件，`.whl` 是編譯好的安裝套件。安裝 wheel 時須符合系統、架構和 Python ABI。本機 Linux 建置不保證符合 manylinux 要求。

| 平台 | 擴充模組 | 後端 |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

匯入時會自動選擇後端，必要時改用 `generic`。建置可攜式 wheel 時請勿全域設定 `-march=native` 或 `/arch:AVX2`。

## 3. 驗證安裝

安裝套件名稱為 `mdc-facedetector`，匯入名稱為 `mdc_facedetector`。

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

檢查安裝檔案並執行測試。pytest 和 psutil 僅供測試使用。

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

缺少 `Python.h` 時請檢查開發標頭檔。wheel 不相容時請核對 Python 版本與目標架構。
