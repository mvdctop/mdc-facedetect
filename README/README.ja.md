# MDC FaceDetector

[English](../README.md) | [简体中文](README.zh-Hans.md) | [繁體中文](README.zh-Hant.md) | **日本語** | [한국어](README.ko.md) | [Español](README.es.md)

YuNet をベースにした軽量な顔検出ライブラリです。

MDC FaceDetector は [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture) のオープンソースコンポーネントです。

顔検出のコアには [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet) を採用しています。Python バインディングは Wwupup 氏の [slimeface](../LICENSE.slimeface) をベースにしています。実行時に NumPy は不要です。

## MDC FaceDetector の特長

- **軽量**：実行時にサードパーティ製の Python パッケージは不要です。NumPy や OpenCV も必要ありません。
- **オフラインで利用可能**：YuNet の重みは拡張モジュールに組み込まれており、初回の検出時もモデルのダウンロードは不要です。
- **GPU 不要**：利用可能な AVX-512、AVX2、NEON バックエンドを自動選択し、非対応の場合は汎用版を使用します。
- **画素データを直接入力**：NumPy 配列に変換せず、パディングのない RGB または BGR のバイト列を `detectRGB()` または `detectBGR()` に渡せます。

## ソースからのインストール

C++17 対応のコンパイラをインストールし、プロジェクトのルートディレクトリで `python -m pip install .` を実行します。

[MDC FaceDetector のローカルビルド — Windows / Linux / macOS](BUILD.ja.md)

## 使用例

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # 隙間なく並べた RGB ピクセルデータに置き換えてください。
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

RGB 順に並べたデータをちょうど `width * height * 3` バイト渡してください。顔が検出されなかった場合は空のリストを返します。

## CPU バックエンドの選択

インポート時に、x86-64 版はまず AVX-512、次に AVX2 と FMA の組み合わせを試します。ARM64 版は NEON を試します。利用可能な対応版がなければ汎用実装を使用します。現在のバックエンドは `mdc_facedetector.backend` で確認できます。高速化を無効にするには、インポート前に `MDC_FACEDETECTOR_GENERIC=1` を設定してください。移植性のある wheel をビルドする際は、ビルド環境の CPU に特化したコンパイルオプションを全体に適用しないでください。

## ライセンス

MDC FaceDetector 独自のコードには [MIT ライセンス](../LICENSE) が適用されます。[slimeface](../LICENSE.slimeface) から引き継いだコードと同梱の [YuNet コード](../vendor/yunet/LICENSE) には、それぞれ元の BSD ライセンスが引き続き適用されます。
