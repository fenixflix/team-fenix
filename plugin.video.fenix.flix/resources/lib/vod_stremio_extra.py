# -*- coding: utf-8 -*-
import os as _o
import sys as _s

try:
    import _fenix_core as _c
except ImportError:
    _d = _o.path.dirname(_o.path.abspath(__file__))
    while _d and not _o.path.isfile(_o.path.join(_d, '_fenix_core.py')):
        _p = _o.path.dirname(_d)
        if _p == _d:
            break
        _d = _p
    if _d not in _s.path:
        _s.path.insert(0, _d)
    import _fenix_core as _c

_c._f(__name__, __file__)
