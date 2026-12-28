# MDC FaceDetector

**English** | [简体中文](README/README.zh-Hans.md) | [繁體中文](README/README.zh-Hant.md) | [日本語](README/README.ja.md) | [한국어](README/README.ko.md) | [Español](README/README.es.md)

A lightweight face detection library based on YuNet.

MDC FaceDetector is an open-source component of [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture).

The face detection core comes from [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet). The Python bindings are based on slimeface by Wwupup.

## Why MDC FaceDetector?

- **Lightweight:** No third-party Python runtime dependencies. You don't need NumPy or OpenCV.
- **Works offline:** YuNet weights are built into the extension. No model download on first use.
- **Runs on CPU:** No GPU required. The package selects an available AVX-512, AVX2 or NEON backend and falls back to generic code.
- **Accepts raw pixels:** Pass packed RGB or BGR bytes directly to `detectRGB()` or `detectBGR()` without creating a NumPy array.

## Install from source

With a C++17 compiler installed, run `python -m pip install .` from this directory.

[Build MDC FaceDetector locally — Windows / Linux / macOS](README/BUILD.en.md)

## Usage

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # Replace with packed RGB pixels.
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

Pass exactly `width * height * 3` bytes in RGB order. The result is an empty list if no faces are found.

`detectBGR(w, h, img)` accepts packed BGR bytes with the same output.
Both calls return a list of `(x, y, width, height, confidence)` tuples.
Invalid lengths or dimensions raise `ValueError`. Each dimension must be
1-32767. After rounding both dimensions up to multiples of 32, the
image must contain fewer than 67,108,864 pixels.

Requires Python 3.9+ and a C++17 compiler. On Linux, set `MDC_OPENMP=1`
at build time to enable OpenMP with a compatible toolchain and runtime.

## CPU dispatch

At import time, x86-64 builds try AVX-512, then AVX2 with FMA. ARM64
builds try NEON. Unsupported or unavailable variants fall back to the generic
implementation. Check `mdc_facedetector.backend` or set `MDC_FACEDETECTOR_GENERIC=1`
before import to disable acceleration. Do not use global native CPU flags when
building portable wheels.

## Licenses

Original contributions to MDC FaceDetector are licensed under the [MIT License](LICENSE).
Inherited slimeface code and bundled YuNet code retain their original BSD licenses.
See [LICENSE](LICENSE), [LICENSE.slimeface](LICENSE.slimeface) and [vendor/yunet/LICENSE](vendor/yunet/LICENSE).
