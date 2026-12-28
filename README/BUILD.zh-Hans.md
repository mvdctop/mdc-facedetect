# 本地编译 MDC FaceDetector

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

在仓库根目录执行命令。使用 CPython 3.15 时，将 `py -3.14` 或 `python3` 换成 `py -3.15` 或 `python3.15`，在新虚拟环境中重新构建。

## 1. 准备编译环境

### Windows x64 (PowerShell)

安装 64 位 Python 和 Visual Studio 2022 Build Tools，勾选“使用 C++ 的桌面开发”，包括 MSVC v143 和 Windows SDK。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

如果 PowerShell 不允许激活，后续请用 `.venv\Scripts\python.exe` 代替 `python`。

### Linux (x86_64 / aarch64)

使用支持 C++17 的 GCC 或 Clang，并安装与 Python 解释器匹配的开发头文件。按发行版选择安装命令。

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

Linux 默认关闭 OpenMP。使用兼容的 GCC 时，可在首次构建前执行 `export MDC_OPENMP=1`。目标系统也需要 OpenMP 运行库。

### macOS (Intel / Apple Silicon)

安装 Python 3.9+ 和 Xcode 命令行工具。若已安装工具可跳过第一行，否则请等待安装完成再继续。

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

Apple Silicon 上请使用平台标识以 `arm64` 结尾的原生 Python 来构建 NEON。当前项目对 `universal2` 只构建通用后端。

## 2. 将内置 YuNet 编译成 Python 库

无需单独编译 YuNet，也无需 CMake、OpenCV 或 NumPy。`clone.sh` 仅供维护者同步固定的上游版本，会覆盖本地同名源码。

`setup.py` 为每个后端编译并链接 pybind11 绑定、推理算子、网络结构和内置权重。无需另行下载模型。

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

检查当前解释器并安装构建工具。首次构建通常需要联网安装 `pyproject.toml` 中的依赖。

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

仅供本机使用，直接编译安装：

```bash
python -m pip install .
```

如需分发 wheel，改用以下命令：

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

`dist/` 中的 `.tar.gz` 是源码包，`.whl` 是编译好的安装包。安装 wheel 时需匹配系统、架构和 Python ABI。本地 Linux 构建不保证符合 manylinux 要求。

| 平台 | 扩展 | 后端 |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

导入时自动选择后端，必要时回退到 `generic`。构建可移植 wheel 时不要全局添加 `-march=native` 或 `/arch:AVX2`。

## 3. 验证安装

安装包名为 `mdc-facedetector`，导入名为 `mdc_facedetector`。

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

检查安装文件并运行测试。pytest 和 psutil 仅用于测试。

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

缺少 `Python.h` 时请检查开发头文件。wheel 不兼容时请核对 Python 版本和目标架构。
