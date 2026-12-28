# MDC FaceDetector

基于 YuNet 的轻量级人脸检测库。

[English](../README.md) | **简体中文** | [繁體中文](README.zh-Hant.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)

MDC FaceDetector 是 [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture) 的开源组件。

人脸检测核心来自 [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet)。Python 绑定基于 Wwupup 开发的 [slimeface](../LICENSE.slimeface)。

## 为什么选择 MDC FaceDetector？

- **轻量化**：运行时不依赖任何第三方 Python 包，无需安装 NumPy 或 OpenCV。
- **离线可用**：YuNet 模型权重已编译到扩展中，首次检测也无需联网下载模型。
- **无需显卡**：自动选择可用的 AVX-512、AVX2 或 NEON 加速后端，不支持时回退到通用实现。
- **直接处理像素数据**：`detectRGB()` 和 `detectBGR()` 分别接收紧密排列的 RGB 和 BGR 字节数据，无需先转换成 NumPy 数组。

## 从源码安装

安装 C++17 编译器后，在项目根目录运行 `python -m pip install .`。

[本地编译 MDC FaceDetector — Windows / Linux / macOS](BUILD.zh-Hans.md)

## 使用示例

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # 替换为紧密排列的 RGB 像素数据。
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

按 RGB 顺序传入恰好 `width * height * 3` 字节的数据。未检测到人脸时返回空列表。

## CPU 后端选择

导入模块时，x86-64 版本先尝试 AVX-512，再尝试 AVX2 和 FMA。ARM64 版本尝试 NEON。若没有可用且受支持的加速版本，则使用通用实现。可通过 `mdc_facedetector.backend` 查看当前后端。要禁用加速，请在导入前设置 `MDC_FACEDETECTOR_GENERIC=1`。构建可移植的 wheel 包时，请勿全局启用针对本机 CPU 的编译选项。

## 许可证

MDC FaceDetector 的原创代码采用 [MIT 许可证](../LICENSE)。沿用的 [slimeface](../LICENSE.slimeface) 代码和随附的 [YuNet 代码](../vendor/yunet/LICENSE) 保留各自原有的 BSD 许可证。
