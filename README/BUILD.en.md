# Build MDC FaceDetector locally

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

Run all commands from the repository root. For CPython 3.15, replace `py -3.14` or `python3` with `py -3.15` or `python3.15` and build in a fresh virtual environment.

## 1. Prepare your environment

### Windows x64 (PowerShell)

Install 64-bit Python and Visual Studio 2022 Build Tools. Select **Desktop development with C++**, including MSVC v143 and the Windows SDK.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use `.venv\Scripts\python.exe` instead of `python` below.

### Linux (x86_64 / aarch64)

Use GCC or Clang with C++17 and development headers matching your Python interpreter. Choose the command for your distribution.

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

OpenMP is optional on Linux. With a compatible GCC, run `export MDC_OPENMP=1` before the first build. The target system needs the OpenMP runtime too.

### macOS (Intel / Apple Silicon)

Install Python 3.9+ and Xcode Command Line Tools. Skip the first line if the tools are installed; otherwise wait for installation to finish.

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

On Apple Silicon use native Python with a platform tag ending in `arm64` for NEON. This project builds only the generic backend for `universal2`.

## 2. Build the Python package from vendored YuNet

No separate YuNet build, CMake, OpenCV or NumPy is required. `clone.sh` is for maintainers only: it overwrites local sources with the pinned upstream revision.

For each backend, `setup.py` links the pybind11 bindings with the inference code, network and embedded weights. No model download is needed.

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

Check the active interpreter and install the build tools. The first build normally needs internet access to install dependencies from `pyproject.toml`.

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

For local use, compile and install directly:

```bash
python -m pip install .
```

To distribute a wheel, use these commands instead:

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

In `dist/`, `.tar.gz` contains sources and `.whl` is the compiled package. Install the wheel on a matching OS, architecture and Python ABI. A local Linux build is not necessarily manylinux compatible.

| Platform | Extension | Backends |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

The package selects a backend at import time and falls back to `generic`. Avoid global `-march=native` or `/arch:AVX2` flags for portable wheels.

## 3. Verify installation

Check the installed `mdc-facedetector` package by importing `mdc_facedetector`.

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

List the installed files and run the tests. Only the tests require pytest and psutil.

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

If `Python.h` is missing, check the development headers. For incompatible wheels, check the Python version and target architecture.
