# Compilar MDC FaceDetector localmente

[English](BUILD.en.md) | [简体中文](BUILD.zh-Hans.md) | [繁體中文](BUILD.zh-Hant.md) | [日本語](BUILD.ja.md) | [한국어](BUILD.ko.md) | [Español](BUILD.es.md)

Ejecuta los comandos desde la raíz del repositorio. Para CPython 3.15, sustituye `py -3.14` o `python3` por `py -3.15` o `python3.15` y compila en un entorno virtual nuevo.

## 1. Preparar el entorno

### Windows x64 (PowerShell)

Instala Python de 64 bits y Visual Studio 2022 Build Tools. Selecciona «Desarrollo para el escritorio con C++» con MSVC v143 y Windows SDK.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Si PowerShell bloquea la activación, usa `.venv\Scripts\python.exe` en lugar de `python` en los pasos siguientes.

### Linux (x86_64 / aarch64)

Usa GCC o Clang con soporte para C++17 y las cabeceras de desarrollo de tu versión de Python. Elige los comandos de tu distribución.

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

En Linux, OpenMP está desactivado por defecto. Con una versión compatible de GCC, ejecuta `export MDC_OPENMP=1` antes de compilar por primera vez. El sistema de destino también necesita el entorno de ejecución de OpenMP.

### macOS (Intel / Apple Silicon)

Instala Python 3.9 o posterior y las herramientas de línea de comandos de Xcode. Omite la primera línea si ya tienes las herramientas; de lo contrario, espera a que termine la instalación.

```bash
xcode-select --install
clang++ --version
python3 -m venv .venv
source .venv/bin/activate
```

Para usar NEON en Apple Silicon, usa Python nativo con una etiqueta de plataforma que termine en `arm64`. Con `universal2` solo se compila el motor genérico.

## 2. Compilar el paquete de Python con el código incluido de YuNet

No hace falta compilar YuNet por separado ni instalar CMake, OpenCV o NumPy. El script de mantenimiento `clone.sh` sobrescribe el código local con la revisión fijada del proyecto original.

Para cada motor, `setup.py` compila y enlaza los enlaces de pybind11, el código de inferencia, la red y los pesos incluidos. No hace falta descargar el modelo.

- `src/main.cpp`
- `vendor/yunet/facedetectcnn.cpp`
- `vendor/yunet/facedetectcnn-model.cpp`
- `vendor/yunet/facedetectcnn-data.cpp`

Comprueba el intérprete activo e instala las herramientas de compilación. La primera compilación suele requerir conexión para instalar las dependencias de `pyproject.toml`.

```bash
python -c "import sys, platform, sysconfig; print(sys.executable, sys.version, platform.machine(), sysconfig.get_platform())"
python -m pip install --upgrade pip build
```

Para uso local, compila e instala directamente:

```bash
python -m pip install .
```

Para distribuir un wheel, usa estos comandos en su lugar:

```bash
python -m build
python -m pip install --no-index --find-links=dist --only-binary=:all: --force-reinstall mdc-facedetector
```

En `dist/`, el archivo `.tar.gz` contiene las fuentes y el `.whl` es el paquete compilado. El sistema operativo, la arquitectura y la ABI de Python deben coincidir. Una compilación local en Linux no garantiza la compatibilidad con manylinux.

| Plataforma | Extensión | Motores |
| --- | --- | --- |
| Windows x64 | `.pyd` | `_core`, `_avx2`, `_avx512` |
| Linux / macOS x86_64 | `.so` | `_core`, `_avx2`, `_avx512` |
| Linux aarch64 / macOS arm64 | `.so` | `_core`, `_neon` |

Al importar, el paquete selecciona un motor o recurre a `generic`. Para crear wheels portátiles, evita las opciones globales `-march=native` y `/arch:AVX2`.

## 3. Verificar la instalación

El paquete se instala como `mdc-facedetector` y se importa como `mdc_facedetector`.

```bash
python -c "import mdc_facedetector as m; print(m.__version__, m.backend, m.__file__); assert m.detectRGB(128, 128, bytes(128*128*3)) == []"
```

Consulta los archivos instalados y ejecuta las pruebas. Solo las pruebas necesitan pytest y psutil.

```bash
python -m pip show -f mdc-facedetector
python -m pip install pytest psutil
python -m pytest -q tests
```

Si falta `Python.h`, revisa las cabeceras de desarrollo. Si el wheel no es compatible, comprueba la versión de Python y la arquitectura de destino.
