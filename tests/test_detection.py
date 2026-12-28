import os
import subprocess
import sys
import zlib
from importlib import import_module
from pathlib import Path

import pytest
import mdc_facedetector as detector

RGB = zlib.decompress(Path(__file__).with_name('astronaut.rgb.zlib').read_bytes())


@pytest.mark.parametrize('detect', [detector.detectRGB, detector.detectBGR])
@pytest.mark.parametrize('args', [(0, 1, b''), (1, -1, b''), (32768, 1, b''),
                                  (8192, 8192, b''), (1, 1, b'ab'), (1, 1, b'abcd')])
def test_invalid_input(detect, args):
    with pytest.raises(ValueError):
        detect(*args)


@pytest.mark.parametrize('size', [(1, 1), (31, 33), (127, 95), (129, 135)])
def test_padding(size):
    assert detector.detectRGB(*size, bytes(size[0] * size[1] * 3)) == []


def test_face_and_channels():
    bgr = bytearray(RGB)
    bgr[0::3], bgr[2::3] = RGB[2::3], RGB[0::3]
    reference, = detector._core.detectRGB(128, 128, RGB)
    assert reference[:4] == pytest.approx((30, 31, 69, 88), abs=4)
    assert 80 <= reference[4] <= 100
    for name in ['core'] + detector._core.cpu_backends():
        module = import_module('mdc_facedetector._' + name)
        face, = module.detectRGB(128, 128, RGB)
        assert face == pytest.approx(reference, abs=1)
        assert module.detectBGR(128, 128, bytes(bgr)) == [face]


def test_concurrent_first_call_generic():
    subprocess.run([sys.executable, '-c', """
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import sys, mdc_facedetector as m
assert m.backend == 'generic'
image = sys.stdin.buffer.read()
barrier = Barrier(4)
def run(_):
    barrier.wait()
    return m.detectRGB(128, 128, image)
with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, range(4)))
assert results[0] and results == [results[0]] * 4
"""], input=RGB, check=True, timeout=60,
                   env=dict(os.environ, MDC_FACEDETECTOR_GENERIC='1', OMP_NUM_THREADS='1'))


def test_repeated_calls_memory():
    process = pytest.importorskip('psutil').Process()
    pixels = bytes(256 * 256 * 3)
    for _ in range(8):
        detector.detectRGB(256, 256, pixels)
    before = process.memory_info().rss
    for _ in range(100):
        detector.detectRGB(256, 256, pixels)
    assert process.memory_info().rss - before < 12 * 1024 * 1024
