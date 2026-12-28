from pathlib import Path
import os
import sys
import sysconfig
from copy import copy
from setuptools.command.build_ext import build_ext

from setuptools import setup
from pybind11.setup_helpers import Pybind11Extension

from ast import literal_eval

__version__ = literal_eval(next(line.split('=', 1)[1].strip() for line in
    Path('src/mdc_facedetector/__init__.py').read_text(encoding='utf8').splitlines()
    if line.startswith('__version__ =')))

# ShiqiYu/YuNet 6e55db2de7f008c093048cc69384d98780a60cb4
class VariantBuild(build_ext):
    def build_extension(self, ext):
        # Each variant needs its own object cache, even for parallel builds.
        worker = copy(self)
        worker.build_temp = str(Path(self.build_temp) / ext.name.split('.')[-1])
        build_ext.build_extension(worker, ext)


def variant(name, flags=()):
    macros = [('MDC_MODULE', '_' + name)]
    if name != 'core':
        macros.append(('_ENABLE_' + name.upper(), '1'))
    return Pybind11Extension(
        'mdc_facedetector._' + name,
        ['src/main.cpp', 'vendor/yunet/facedetectcnn.cpp',
         'vendor/yunet/facedetectcnn-model.cpp', 'vendor/yunet/facedetectcnn-data.cpp'],
        include_dirs=['vendor/yunet'], define_macros=macros,
        depends=['vendor/yunet/facedetectcnn.h', 'vendor/yunet/facedetection_export.h'],
        extra_compile_args=(['/utf-8', '/openmp'] if windows else openmp) + list(flags),
        extra_link_args=openmp,
        cxx_std=17,
    )


windows = sys.platform == 'win32'
openmp = ['-fopenmp'] if sys.platform.startswith('linux') and os.getenv('MDC_OPENMP') == '1' else []
target = sysconfig.get_platform().lower()
mdc_facedetector_modules = [variant('core')]
if target.endswith(('amd64', 'x86_64')):
    mdc_facedetector_modules.extend([
        variant('avx2', ['/arch:AVX2'] if windows else ['-mavx2', '-mfma']),
        variant('avx512', ['/arch:AVX512'] if windows else ['-mavx512f', '-mfma']),
    ])
elif target.endswith(('arm64', 'aarch64')):
    mdc_facedetector_modules.append(variant('neon'))

long_description = Path('README.md').read_text(encoding='utf-8')

setup(
    name="mdc-facedetector",
    keywords = ["face detection"],
    version = __version__,
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="mvdctop",
    author_email="support@mvdc.top",
    url="https://github.com/mvdctop/mdc-facedetector",
    description="A lightweight face detection library based on YuNet.",
    license="MIT AND BSD-3-Clause",
    packages=["mdc_facedetector"],
    package_dir={"mdc_facedetector": "src/mdc_facedetector"},
    python_requires=">=3.9",
    classifiers=[
        "Programming Language :: Python",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3 :: Only",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Programming Language :: Python :: 3.15",
        "Programming Language :: C++",
        "Operating System :: POSIX :: Linux",
        "Operating System :: Microsoft :: Windows",
        "Development Status :: 4 - Beta",
        "Topic :: Scientific/Engineering",
        "Topic :: Software Development",
        "Intended Audience :: Developers",
    ],
    cmdclass={'build_ext': VariantBuild},
    ext_modules=mdc_facedetector_modules,
    license_files=['LICENSE', 'LICENSE.slimeface', 'vendor/yunet/LICENSE'],
)
