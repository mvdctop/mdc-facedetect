import os
from importlib import import_module

from . import _core


def _select_backend(candidates):
    for name in candidates:
        try:
            return name, import_module('._' + name, __name__)
        except ImportError:
            continue
    return 'generic', _core


backend, _native = _select_backend(
    [] if os.getenv('MDC_FACEDETECTOR_GENERIC') == '1' else _core.cpu_backends()
)


__version__ = '1.0.0'
__all__ = ['detectRGB', 'detectBGR', 'backend', '__version__']
Face = tuple[int, int, int, int, int]


def detectRGB(w: int, h: int, img: bytes) -> list[Face]:
    """Return (x, y, width, height, confidence) tuples for packed RGB bytes."""
    return _native.detectRGB(w, h, img)


def detectBGR(w: int, h: int, img: bytes) -> list[Face]:
    """Like detectRGB, but accepts packed BGR bytes."""
    return _native.detectBGR(w, h, img)
