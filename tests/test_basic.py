import mdc_facedetect


def test_blank_rgb():
    assert mdc_facedetect.detectRGB(128, 128, bytes(128 * 128 * 3)) == []


def test_dispatch(monkeypatch):
    calls = []

    def load(module, package):
        calls.append(module)
        if module == '._avx512':
            raise ImportError
        return mdc_facedetect._core

    monkeypatch.setattr(mdc_facedetect, 'import_module', load)
    select = mdc_facedetect._select_backend
    assert select([])[0] == 'generic'
    assert not calls
    assert select(['avx512', 'avx2'])[0] == 'avx2'
    assert calls == ['._avx512', '._avx2']
    assert select(['avx512'])[0] == 'generic'
    assert select(['neon'])[0] == 'neon'


def test_available_backends():
    from importlib import import_module
    import os
    names = mdc_facedetect._core.cpu_backends()
    expected = names[0] if names and os.getenv('MDC_FACEDETECT_GENERIC') != '1' else 'generic'
    assert mdc_facedetect.backend == expected
    for name in ['core'] + names:
        module = import_module('mdc_facedetect._' + name)
        assert module.detectRGB(128, 128, bytes(128 * 128 * 3)) == []
