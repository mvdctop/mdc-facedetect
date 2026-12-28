# MDC FaceDetector

YuNet 기반의 경량 얼굴 검출 라이브러리입니다.

[English](../README.md) | [简体中文](README.zh-Hans.md) | [繁體中文](README.zh-Hant.md) | [日本語](README.ja.md) | **한국어** | [Español](README.es.md)

MDC FaceDetector는 [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture) 프로젝트의 오픈 소스 구성 요소입니다.

얼굴 검출 코어는 [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet)에서 가져왔습니다. Python 바인딩은 Wwupup의 [slimeface](../LICENSE.slimeface)를 기반으로 합니다. 실행 시 NumPy가 필요하지 않습니다.

## MDC FaceDetector의 장점

- **가벼운 설치**: 실행 시 외부 Python 패키지에 의존하지 않습니다. NumPy나 OpenCV도 필요 없습니다.
- **오프라인 사용**: YuNet 가중치가 확장 모듈에 내장되어 있어 처음 실행할 때도 모델을 다운로드하지 않습니다.
- **GPU 불필요**: 사용 가능한 AVX-512, AVX2 또는 NEON 백엔드를 자동으로 선택하고, 지원하지 않으면 범용 백엔드를 사용합니다.
- **픽셀 데이터 직접 입력**: NumPy 배열로 변환하지 않고 패딩 없는 RGB 또는 BGR 바이트를 `detectRGB()` 또는 `detectBGR()`에 전달할 수 있습니다.

## 소스에서 설치하기

C++17을 지원하는 컴파일러를 설치한 후 프로젝트 루트 디렉터리에서 `python -m pip install .`을 실행하세요.

[MDC FaceDetector 로컬 빌드 — Windows / Linux / macOS](BUILD.ko.md)

## 사용 예시

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # 빈틈없이 배열된 RGB 픽셀 데이터로 바꾸세요.
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

RGB 순서로 정확히 `width * height * 3`바이트를 전달하세요. 얼굴이 검출되지 않으면 빈 리스트를 반환합니다.

## CPU 백엔드 선택

모듈을 불러올 때 x86-64 빌드는 먼저 AVX-512를 시도한 다음 AVX2와 FMA의 조합을 시도합니다. ARM64 빌드는 NEON을 시도합니다. 지원되는 가속 버전을 사용할 수 없으면 범용 구현을 사용합니다. 현재 백엔드는 `mdc_facedetector.backend`에서 확인할 수 있습니다. 가속을 끄려면 모듈을 불러오기 전에 `MDC_FACEDETECTOR_GENERIC=1`을 설정하세요. 이식 가능한 wheel 패키지를 빌드할 때는 빌드 머신의 CPU에 맞춘 컴파일 옵션을 전역으로 적용하지 마세요.

## 라이선스

MDC FaceDetector에서 자체 개발한 코드에는 [MIT 라이선스](../LICENSE)가 적용됩니다. [slimeface](../LICENSE.slimeface)에서 가져온 코드와 함께 배포되는 [YuNet 코드](../vendor/yunet/LICENSE)에는 각각 기존 BSD 라이선스가 적용됩니다.
