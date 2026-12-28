# MDC FaceDetector 로컬 빌드

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

저장소 루트에서 실행하세요. CPython 3.15를 사용하려면 `py -3.14` 또는 `python3` 대신 `py -3.15` 또는 `python3.15`를 사용하고 새 가상 환경에서 빌드하세요.

## 1. 빌드 환경 준비

### Windows x64 (PowerShell)

64비트 Python과 Visual Studio 2022 Build Tools를 설치하세요. ‘C++를 사용한 데스크톱 개발’에서 MSVC v143과 Windows SDK를 선택하세요.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

PowerShell에서 활성화가 차단되면 이후 명령의 `python` 대신 `.venv\Scripts\python.exe`를 사용하세요.

### Linux (x86_64 / aarch64)

C++17을 지원하는 GCC 또는 Clang과 Python 버전에 맞는 개발 헤더가 필요합니다. 배포판에 맞는 명령을 선택하세요.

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

Linux에서 OpenMP는 기본적으로 꺼져 있습니다. 호환되는 GCC를 사용한다면 첫 빌드 전에 `export MDC_OPENMP=1`을 실행하세요. 대상 시스템에도 OpenMP 런타임이 필요합니다.

### macOS (Intel / Apple Silicon)

Python 3.9 이상과 Xcode 명령줄 도구를 설치하세요. 도구가 이미 설치되어 있다면 첫 줄을 건너뛰고, 아니라면 설치가 끝날 때까지 기다리세요.

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

Apple Silicon에서 NEON을 빌드하려면 플랫폼 태그가 `arm64`로 끝나는 네이티브 Python을 사용하세요. `universal2`에서는 범용 백엔드만 빌드됩니다.

## 2. 내장 YuNet을 Python 패키지로 빌드하기

YuNet을 별도로 빌드할 필요가 없으며 CMake, OpenCV, NumPy도 필요 없습니다. 유지보수용 `clone.sh`는 고정된 업스트림 버전으로 로컬 소스를 덮어씁니다.

`setup.py`는 백엔드별로 pybind11 바인딩, 추론 코드, 네트워크 구조와 내장 가중치를 컴파일하고 링크합니다. 모델을 따로 다운로드할 필요가 없습니다.

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

활성 인터프리터를 확인하고 빌드 도구를 설치하세요. 첫 빌드에서는 보통 `pyproject.toml`의 의존성을 설치하기 위해 인터넷 연결이 필요합니다.

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

로컬에서만 사용하려면 바로 빌드하고 설치하세요.

```bash
python -m pip install .
```

wheel을 배포하려면 대신 다음 명령을 실행하세요.

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

`dist/`의 `.tar.gz`는 소스이고 `.whl`은 빌드된 패키지입니다. 운영체제, 아키텍처, Python ABI가 일치하는 환경에 설치하세요. 로컬 Linux 빌드는 manylinux 호환을 보장하지 않습니다.

| 플랫폼 | 확장자 | 백엔드 |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

가져올 때 백엔드를 자동으로 선택하며 필요하면 `generic`을 사용합니다. 이식 가능한 wheel을 빌드할 때는 `-march=native` 또는 `/arch:AVX2`를 전역으로 설정하지 마세요.

## 3. 설치 확인

패키지 이름은 `mdc-facedetector`이고 가져올 때는 `mdc_facedetector`를 사용합니다.

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

설치된 파일을 확인하고 테스트를 실행하세요. pytest와 psutil은 테스트에만 필요합니다.

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

`Python.h`가 없다면 개발 헤더를 확인하세요. wheel이 호환되지 않으면 Python 버전과 대상 아키텍처를 확인하세요.
