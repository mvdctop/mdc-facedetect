import os
import warnings
from importlib import import_module

from . import _core


def _select_backend(candidates):
    for name in candidates:
        try:
            return name, import_module('._' + name, __name__).detectRGB
        except ImportError:
            continue
    return 'generic', _core.detectRGB


backend, c_detectRGB = _select_backend(
    [] if os.getenv('MDC_FACEDETECT_GENERIC') == '1' else _core.cpu_backends()
)


def detectRGB(w: int, h: int, img: bytes):
    '''
    @param width: int, image width
    @param height: int, image height
    @param bytes: bytes, image RGB date in bytes
    
    @return: 
        bboxe_and_confs: list[list[int]], each inner list is of form [x, y, w, h, confidence]
    '''
    if h > 960 or w > 960:
        warnings.warn(f'Image size ({w}, {h}) is too large, it may cause detection performance degradation.')
    return c_detectRGB(w, h, img)
