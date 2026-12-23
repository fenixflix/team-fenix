# -*- coding: utf-8 -*-
import base64 as _b64
import hashlib as _hl
import hmac as _hm
import json as _js
import marshal as _ms
import os as _os
import re as _re
import struct as _st
import sys as _sys
import types as _ty
import zlib as _zl

_MG = b'FBX1'
_FM = 2
_MN = '_fenix_manifest.bin'
_XM = b'FXM2'
_PN = int('c7871d013b1d05b7c04dee15275fb2d21b3686a980cd59c530934c88c28401e1a45a72d684ea679dd96f70ac99bbb0dabeb6d7402f429cd630c1e591a4f2fa833a664d31a64306319dbde5263984998528e07edc0b96eafb5a60a0e019e508903a4df52e615865ad2df217cd7f1861d88707680d3c6b5236d103d1c6f809fbd0983443e816f516f0c7bc91bf07b36228228dbb6a617f7a74a3ec673dab7007e85af720b5d3ab5aa3cbe8a7767553699bedaca898ccd6887642e010dfdba818d14aa31bfe567b86f57e50ee3ee6757731f8f17808bb0ce2ed0050b7ed9c1434740cd81a96df6448a5f4a54b69b7d2519ddec72c7e3ab8c73b827a53edf652a5a1', 16)
_PE = 65537
_DI = bytes.fromhex('3031300d060960864801650304020105000420')
_KA = (155,215,116,64,133,11,31,150,249,134,234,191,127,19,206,183,57,98,216,225,126,108,201,145,120,162,126,125,178,243,179,35)
_KF = 'resources/.fxk'
_MC = None
_VA = False
_VC = False
_SE = False
_VER = set()
_CRIT = ('.py', '.fbc', '.xml', '.dat', '.bin', '.fxk', '.json', '.cfg', '.ini')
_EXEC = ('.py', '.pyc', '.pyo', '.pyd', '.so', '.dll', '.dylib', '.fbc')


def _fail(_c):
    raise ImportError('Team Fenix Protect: modulo invalido [%s]' % _c)


def _root():
    return _os.path.dirname(_os.path.abspath(__file__))


def _read(_p):
    try:
        with open(_p, 'rb') as _f:
            return _f.read()
    except OSError:
        _fail('E1')


def _canon(_r):
    if _r.startswith(b'\xef\xbb\xbf'):
        _r = _r[3:]
    _r = _r.replace(b'\r\n', b'\n').replace(b'\r', b'\n')
    _m = _re.search(rb'<addon\b([^>]*)>', _r, _re.S)
    if not _m:
        return _r
    _at = _re.findall(rb'([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*"([^"]*)"',
                      _m.group(1))
    _kp = sorted((_k, _v) for _k, _v in _at if _k != b'version')
    _rt = b'<addon' + b''.join(b' ' + _k + b'="' + _v + b'"'
                               for _k, _v in _kp) + b'>'
    return _r[:_m.start()] + _rt + _r[_m.end():]


def _rsa(_s, _m):
    _k = (_PN.bit_length() + 7) // 8
    if len(_s) != _k:
        return False
    _x = int.from_bytes(_s, 'big')
    if _x >= _PN:
        return False
    _e = pow(_x, _PE, _PN).to_bytes(_k, 'big')
    if not _e.startswith(b'\x00\x01'):
        return False
    _i = _e.find(b'\x00', 2)
    if _i < 10:
        return False
    if _e[2:_i] != b'\xff' * (_i - 2):
        return False
    if not _hm.compare_digest(_e[_i + 1:], _DI + _hl.sha256(_m).digest()):
        return False
    return True


def _manifest():
    global _MC
    if _MC is not None:
        return _MC
    _rt = _root()
    _raw = _read(_os.path.join(_rt, _MN))
    _k = (_PN.bit_length() + 7) // 8
    if len(_raw) < 8 + _k or _raw[:4] != _XM:
        _fail('E2')
    _n = _st.unpack_from('<I', _raw, 4)[0]
    if len(_raw) != 8 + _n + _k:
        _fail('E2')
    _body = _raw[8:8 + _n]
    if not _rsa(_raw[8 + _n:], _raw[:8 + _n]):
        _fail('E3')
    try:
        _d = _js.loads(_body.decode('utf-8'))
    except Exception:
        _fail('E2')
    if _d.get('fmt') != 2 or not isinstance(_d.get('files'), dict):
        _fail('E2')
    if _hl.sha256(_read(_os.path.join(
            _rt, '_fenix_core.py'))).hexdigest() != _d.get('core_sha256'):
        _fail('E4')
    if _hl.sha256(_canon(_read(_os.path.join(
            _rt, 'addon.xml')))).hexdigest() != _d.get('addon_xml'):
        _fail('E5')
    _MC = _d
    return _d


def _master():
    _d = _manifest()
    _a = bytes((_v ^ ((_i * 37 + 11) & 255)) for _i, _v in enumerate(_KA))
    try:
        _b = _b64.b64decode(_d['shard_b'])
        _c = _read(_os.path.join(_root(), _KF))
        _e = _b64.b64decode(_d['shard_d'])
    except Exception:
        _fail('E6')
    if len(_c) < 48 or _c[:4] != b'FXK1':
        _fail('E6')
    _c = _c[16:48]
    if len(_a) != 32 or len(_b) != 32 or len(_c) != 32 or len(_e) != 32:
        _fail('E6')
    return bytes(_x ^ _y ^ _z ^ _w
                 for _x, _y, _z, _w in zip(_a, _b, _c, _e))


def _hkdf(_s, _i, _l):
    _p = _hm.new(_s, _master(), _hl.sha256).digest()
    _o = bytearray()
    _b = b''
    _n = 1
    while len(_o) < _l:
        _b = _hm.new(_p, _b + _i + bytes((_n,)), _hl.sha256).digest()
        _o.extend(_b)
        _n += 1
    return bytes(_o[:_l])


def _unxor(_d, _s):
    return bytes(_a ^ _b for _a, _b in zip(_d, _s))


def _code_roots(_d):
    """Pastas que ja tinham .py/.fbc no manifesto no momento do build, sem as
    que ficam contidas em outra (evita caminhar duas vezes na mesma arvore).
    So e usado quando fast_scan esta ligado; veja _scan_extra.
    """
    _raw = set()
    for _rel in _d['files']:
        if _rel.lower().endswith(('.py', '.fbc')):
            _raw.add(_rel.rsplit('/', 1)[0] if '/' in _rel else '')
    _roots = set()
    for _r in _raw:
        if _r == '':
            _roots.add(_r)
            continue
        _covered = False
        for _o in _raw:
            if _o and _o != _r and _r.startswith(_o + '/'):
                _covered = True
                break
        if not _covered:
            _roots.add(_r)
    return _roots


def _scan_extra():
    global _SE
    if _SE:
        return
    _d = _manifest()
    _rt = _root()
    if not _d.get('fast_scan', False):
        # Padrao (igual as versoes anteriores): varre o addon inteiro, skins
        # e midia inclusive. Mais lento, mas pega um executavel extra em
        # QUALQUER pasta, nao so onde ja havia codigo no build.
        for _dp, _dn, _fn in _os.walk(_rt):
            _dn[:] = [_x for _x in _dn if _x != '__pycache__']
            for _name in _fn:
                if not _name.lower().endswith(_EXEC):
                    continue
                _rel = _os.path.relpath(_os.path.join(_dp, _name),
                                        _rt).replace('\\', '/')
                if _rel != '_fenix_core.py' and _rel not in _d['files']:
                    _fail('E8')
        _SE = True
        return
    # fast_scan: so varre as pastas que ja tinham codigo no build (e tudo o
    # que ficar dentro delas), pulando skins/midia/screenshots por completo.
    # Isso detecta um .py/.fbc extra colocado numa pasta de codigo existente,
    # mas NAO detecta um extra colocado numa pasta que so tinha recursos
    # (imagem, xml de skin etc.) no build original.
    for _croot in _code_roots(_d):
        _base = _rt if not _croot else _os.path.join(_rt, *_croot.split('/'))
        if _croot == '':
            try:
                _entries = _os.listdir(_base)
            except OSError:
                continue
            for _name in _entries:
                _full = _os.path.join(_base, _name)
                if not _os.path.isfile(_full):
                    continue
                if not _name.lower().endswith(_EXEC):
                    continue
                if _name != '_fenix_core.py' and _name not in _d['files']:
                    _fail('E8')
            continue
        for _dp, _dn, _fn in _os.walk(_base):
            _dn[:] = [_x for _x in _dn if _x != '__pycache__']
            for _name in _fn:
                if not _name.lower().endswith(_EXEC):
                    continue
                _rel = _os.path.relpath(_os.path.join(_dp, _name),
                                        _rt).replace('\\', '/')
                if _rel not in _d['files']:
                    _fail('E8')
    _SE = True


def _verify_code():
    global _VC
    if _VC:
        return
    _d = _manifest()
    _rt = _root()
    for _rel, _dg in _d['files'].items():
        if not _rel.lower().endswith(('.py', '.fbc')):
            continue
        _p = _os.path.join(_rt, *_rel.split('/'))
        if not _os.path.isfile(_p):
            _fail('E7')
        if _hl.sha256(_read(_p)).hexdigest() != _dg:
            _fail('E7')
        _VER.add(_rel)
    _VC = True


def _verify_all():
    global _VA
    if _VA:
        return
    _d = _manifest()
    _scan_extra()
    _verify_code()
    if not _d.get('verify_all', True):
        _VA = True
        return
    _rt = _root()
    for _rel, _dg in _d['files'].items():
        if not _rel.lower().endswith(_CRIT):
            continue
        if _rel in _VER:
            continue
        _p = _os.path.join(_rt, *_rel.split('/'))
        if not _os.path.isfile(_p):
            _fail('E7')
        if _hl.sha256(_read(_p)).hexdigest() != _dg:
            _fail('E7')
        _VER.add(_rel)
    _VA = True


def _payload(_raw, _rel, _maj, _min):
    _d = _manifest()
    try:
        _rs = _rel.decode('utf-8')
    except Exception:
        _fail('E9')
    if not _rs.endswith('.py'):
        _fail('E9')
    _fr = _rs[:-3] + '.fbc'
    _dg = _d['files'].get(_fr)
    if not isinstance(_dg, str) or len(_dg) != 64:
        _fail('E9')
    if _fr not in _VER:
        if _hl.sha256(_raw).hexdigest() != _dg:
            _fail('E10')
        _VER.add(_fr)
    if len(_raw) < 6 or _raw[:4] != _MG or _raw[4] != _FM:
        _fail('E11')
    _cnt = _raw[5]
    _pos = 6
    _ver = ('%d.%d' % (_maj, _min)).encode('ascii')
    _aid = _d['addon_id'].encode('utf-8')
    _bid = bytes.fromhex(_d['build_id'])
    _aad = (_MG + bytes((_FM, _maj, _min)) + b'|' + _aid + b'|' +
            _bid + b'|' + _rel)
    _seen = []
    for _ in range(_cnt):
        if _pos + 2 > len(_raw):
            _fail('E11')
        _vm = _raw[_pos]
        _vn = _raw[_pos + 1]
        _pos += 2
        _seen.append('%d.%d' % (_vm, _vn))
        _salt = _raw[_pos:_pos + 16]
        _nonce = _raw[_pos + 16:_pos + 28]
        _pos += 28
        if _pos + 4 > len(_raw):
            _fail('E11')
        _cl = _st.unpack_from('<I', _raw, _pos)[0]
        _pos += 4
        _ct = _raw[_pos:_pos + _cl]
        _pos += _cl
        _tag = _raw[_pos:_pos + 32]
        _pos += 32
        if len(_ct) != _cl or len(_tag) != 32:
            _fail('E11')
        if _vm != _maj or _vn != _min:
            continue
        _keys = _hkdf(_salt, b'fenix/' + _aid + b'/' + _rel + b'/' +
                      _ver + b'/' + _bid, 64)
        if not _hm.compare_digest(
                _hm.new(_keys[32:], _aad + _ct, _hl.sha256).digest(), _tag):
            _fail('E12')
        _stream = _hl.shake_256(b'TFX2' + _keys[:32] + _nonce).digest(_cl)
        try:
            return _zl.decompress(_unxor(_ct, _stream))
        except Exception:
            _fail('E13')
    _fail('E14 %s' % (','.join(_seen) or '-'))


def _verify(_rel, _fbc):
    _d = _manifest()
    _rs = _rel.decode('utf-8')
    _dg = _d['files'].get(_rs)
    if not isinstance(_dg, str):
        _fail('E15')
    if _rs not in _VER:
        if _hl.sha256(_read(_os.path.join(
                _root(), *_rs.split('/')))).hexdigest() != _dg:
            _fail('E15')
        _VER.add(_rs)


def _f(_name, _file):
    _manifest()
    _scan_extra()
    _verify_code()
    _verify_all()
    _rt = _root()
    _abs = _os.path.abspath(_file)
    try:
        _rel = _os.path.relpath(_abs, _rt).replace('\\', '/').encode('utf-8')
    except ValueError:
        _fail('E16')
    if _rel.startswith(b'./'):
        _rel = _rel[2:]
    _maj, _min = _sys.version_info[:2]
    _fbc = _os.path.splitext(_abs)[0] + '.fbc'
    _verify(_rel, _fbc)
    _raw = _read(_fbc)
    try:
        _code = _ms.loads(_payload(_raw, _rel, _maj, _min))
    except ImportError:
        raise
    except Exception:
        _fail('E17')
    if type(_code) is not _ty.CodeType:
        _fail('E17')
    _mod = _sys.modules.get(_name)
    if _mod is not None:
        _glob = _mod.__dict__
    else:
        _glob = _sys._getframe(1).f_globals
    _ty.FunctionType(_code, _glob)()
