# MDC FaceDetector

Una biblioteca ligera de detección facial basada en YuNet.

[English](../README.md) | [简体中文](README.zh-Hans.md) | [繁體中文](README.zh-Hant.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | **Español**

MDC FaceDetector es un componente de código abierto de [mvdctop/Movie_Data_Capture](https://github.com/mvdctop/Movie_Data_Capture).

El núcleo de detección de rostros proviene de [ShiqiYu/YuNet](https://github.com/ShiqiYu/YuNet). La interfaz de Python se basa en [slimeface](../LICENSE.slimeface), de Wwupup. No se necesita NumPy en tiempo de ejecución.

## ¿Por qué elegir MDC FaceDetector?

- **Ligero:** No requiere paquetes de Python de terceros en tiempo de ejecución, ni siquiera NumPy u OpenCV.
- **Funciona sin conexión:** Los pesos de YuNet están integrados en la extensión. No hay que descargar el modelo al usarlo por primera vez.
- **Sin GPU:** Selecciona automáticamente un motor compatible con AVX-512, AVX2 o NEON. Si ninguno está disponible, usa el motor genérico.
- **Entrada directa de píxeles:** `detectRGB()` y `detectBGR()` aceptan bytes RGB y BGR compactos, sin convertirlos en un array de NumPy.

## Instalación desde el código fuente

Instala un compilador compatible con C++17 y ejecuta `python -m pip install .` en el directorio raíz del proyecto.

[Compilar MDC FaceDetector localmente — Windows / Linux / macOS](BUILD.es.md)

## Ejemplo de uso

```python
from mdc_facedetector import detectRGB

width, height = 128, 128
rgb = bytes(width * height * 3)  # Sustituye estos datos por píxeles RGB contiguos sin relleno.
faces = detectRGB(width, height, rgb)
for x, y, w, h, confidence in faces:
    print(x, y, w, h, confidence)
```

Pasa exactamente `width * height * 3` bytes en orden RGB. Si no se detecta ningún rostro, la función devuelve una lista vacía.

## Selección de la implementación según la CPU

Al importar el módulo, las versiones para x86-64 prueban primero AVX-512 y después AVX2 con FMA. Las versiones para ARM64 prueban NEON. Si no hay una variante compatible disponible, se usa la implementación genérica. Consulta `mdc_facedetector.backend` para ver la implementación activa. Para desactivar la aceleración, establece `MDC_FACEDETECTOR_GENERIC=1` antes de importar el módulo. Al generar paquetes wheel portátiles, no apliques globalmente opciones de compilación específicas de la CPU local.

## Licencias

Las contribuciones originales a MDC FaceDetector se distribuyen bajo la [licencia MIT](../LICENSE). El código heredado de [slimeface](../LICENSE.slimeface) y el [código de YuNet](../vendor/yunet/LICENSE) incluido conservan sus respectivas licencias BSD originales.
