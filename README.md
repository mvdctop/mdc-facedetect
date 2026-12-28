# mdc-facedetect

The face detection core comes from [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet). The Python bindings are based on slimeface by Wwupup. No NumPy runtime dependency.

**Author:** mvdctop (<support@mvdc.top>)

## Install from source

With a C++17 compiler installed, run `python -m pip install .` from this directory.

## Usage

```python
from mdc_facedetect import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # Replace with packed RGB pixels.
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

Pass exactly `width * height * 3` bytes in RGB order. The result is an empty list if no faces are found.

## CPU dispatch

At import time, x86-64 builds try AVX-512, then AVX2 with FMA. ARM64
builds try NEON. Unsupported or unavailable variants fall back to the generic
implementation. Check `mdc_facedetect.backend` or set `MDC_FACEDETECT_GENERIC=1`
before import to disable acceleration. Do not use global native CPU flags when
building portable wheels.

## Licenses

Original contributions to mdc-facedetect are licensed under the [MIT License](LICENSE).
Inherited slimeface code and bundled YuNet code retain their original BSD licenses.
See [LICENSE.slimeface](LICENSE.slimeface) and [vendor/yunet/LICENSE](vendor/yunet/LICENSE).
