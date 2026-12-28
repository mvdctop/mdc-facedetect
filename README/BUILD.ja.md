# MDC FaceDetector のローカルビルド

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

リポジトリのルートで実行します。CPython 3.15 では `py -3.14` または `python3` を `py -3.15` または `python3.15` に置き換え、新しい仮想環境でビルドしてください。

## 1. ビルド環境の準備

### Windows x64 (PowerShell)

64 ビット版 Python と Visual Studio 2022 Build Tools をインストールし、「C++ によるデスクトップ開発」で MSVC v143 と Windows SDK を選択します。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

PowerShell で有効化できない場合は、以降の `python` を `.venv\Scripts\python.exe` に置き換えてください。

### Linux (x86_64 / aarch64)

C++17 対応の GCC または Clang と、使用する Python に合った開発用ヘッダーが必要です。ディストリビューションに応じて選択してください。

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

Linux では OpenMP は既定で無効です。対応する GCC で初回ビルド前に `export MDC_OPENMP=1` を実行すると有効になります。実行先にも OpenMP ランタイムが必要です。

### macOS (Intel / Apple Silicon)

Python 3.9 以上と Xcode Command Line Tools を用意します。ツールがインストール済みなら最初の行を省略し、未導入ならインストール完了後に続行します。

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

Apple Silicon で NEON を使うにはプラットフォーム名が `arm64` で終わるネイティブ版 Python を使用します。`universal2` では汎用版のみビルドされます。

## 2. 同梱の YuNet から Python パッケージをビルドする

YuNet の個別ビルドや CMake、OpenCV、NumPy は不要です。保守用の `clone.sh` は指定の上流リビジョンでローカルのソースを上書きします。

`setup.py` はバックエンドごとに pybind11 バインディング、推論処理、ネットワーク、内蔵の重みをコンパイルしてリンクします。モデルのダウンロードは不要です。

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

使用中の Python を確認し、ビルドツールをインストールします。初回は通常 `pyproject.toml` の依存パッケージを取得するためにネット接続が必要です。

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

ローカルで使う場合は直接ビルドしてインストールします。

```bash
python -m pip install .
```

wheel を配布する場合は代わりに次を実行します。

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

`dist/` の `.tar.gz` はソース、`.whl` はビルド済みパッケージです。OS、アーキテクチャ、Python ABI が一致する環境で使用してください。Linux でのローカルビルドは manylinux 互換とは限りません。

| 環境 | 拡張子 | バックエンド |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

インポート時にバックエンドが選択され、必要に応じて `generic` に切り替わります。配布用 wheel では `-march=native` や `/arch:AVX2` を全体に指定しないでください。

## 3. インストールの確認

パッケージ名は `mdc-facedetector`、インポート名は `mdc_facedetector` です。

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

インストールされたファイルを確認してテストを実行します。pytest と psutil はテスト専用です。

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

`Python.h` が見つからない場合は開発用ヘッダーを、wheel に互換性がない場合は Python のバージョンと対象アーキテクチャを確認してください。
