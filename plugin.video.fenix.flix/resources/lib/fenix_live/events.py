# -*- coding: utf-8 -*-  # Protect by Team Fênix
import hashlib as _h
import os as _o
import sys as _s

_d = _o.path.dirname(_o.path.abspath(__file__))
while _d and not _o.path.isfile(_o.path.join(_d, 'addon.xml')):
    _p = _o.path.dirname(_d)
    if _p == _d:
        break
    _d = _p
_cp = _o.path.join(_d, '_fenix_core.py')
try:
    _raw = open(_cp, 'rb').read()
except OSError:
    raise ImportError('Team Fenix Protect: runtime ausente')
if _h.sha256(_raw).hexdigest() != 'd8e5f79873317323183447118c20d42e3e09aa22b042cdef93d0346c45dcd224':
    raise ImportError('Team Fenix Protect: runtime adulterado')
import importlib.util as _u
if _d not in _s.path:
    _s.path.insert(0, _d)
_n = '_fenix_core_' + _h.sha256(_d.encode('utf-8')).hexdigest()[:12]
_spec = _u.spec_from_file_location(_n, _cp)
_c = _u.module_from_spec(_spec)
_s.modules[_n] = _c
_spec.loader.exec_module(_c)
_c._f(__name__, __file__)
