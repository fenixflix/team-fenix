# -*- coding: utf-8 -*-
"""Runtime de carga do Team Fenix Protect v5.

Este arquivo NAO contem codigo do addon. Ele apenas:
  1. abre o container .fbc do modulo;
  2. confere a assinatura HMAC-SHA256;
  3. decifra (SHAKE256 em modo fluxo) e descomprime (zlib);
  4. executa o bytecode no modulo que o chamou.

Formato do container (.fbc), little-endian:
    magic  4s  "FBX1"
    fmt    B   1
    count  B   quantidade de variantes
    por variante:
        major B, minor B
        salt  16s
        nonce 12s
        clen  I
        ct    clen
        tag   32s
"""

import builtins as _bi
import hashlib as _hl
import hmac as _hm
import marshal as _ms
import os as _os
import struct as _st
import sys as _sys
import types as _ty
import zlib as _zl

_MAGIC = b'FBX1'
_FMT = 1
_MASK = bytes.fromhex('5c08efb2951fa717be8750230565b160710c38b0abe89b66b1d8144707410adb')
_KEY = bytes.fromhex('d015e39e3e218722f1987d6f85e9865843bfed2133a54d53252d35eeec18dd9e')


def _fail():
    raise RuntimeError('x')


def _master():
    return bytes(_a ^ _b for _a, _b in zip(_KEY, _MASK))


def _hkdf(_salt, _info, _length):
    _prk = _hm.new(_salt, _master(), _hl.sha256).digest()
    _out = bytearray()
    _blk = b''
    _i = 1
    while len(_out) < _length:
        _blk = _hm.new(_prk, _blk + _info + bytes((_i,)), _hl.sha256).digest()
        _out.extend(_blk)
        _i += 1
    return bytes(_out[:_length])


def _unxor(_data, _stream):
    _n = len(_data)
    return (int.from_bytes(_data, 'big') ^ int.from_bytes(_stream, 'big')).to_bytes(_n, 'big')


def _guard():
    # Instrumentacao basica: trace/profile ativos ou builtins trocados.
    if _sys.gettrace() is not None or _sys.getprofile() is not None:
        _fail()
    for _name in ('exec', 'eval', 'compile', '__import__'):
        _fn = getattr(_bi, _name, None)
        if getattr(_fn, '__self__', None) is not _bi:
            _fail()
    if getattr(_ms.loads, '__self__', None) is not _ms:
        _fail()


def _read(_path):
    try:
        with open(_path, 'rb') as _fh:
            return _fh.read()
    except OSError:
        _fail()


def _payload(_raw, _rel, _major, _minor):
    if len(_raw) < 6 or _raw[:4] != _MAGIC or _raw[4] != _FMT:
        _fail()

    _count = _raw[5]
    _pos = 6
    _ver = ('%d.%d' % (_major, _minor)).encode('ascii')
    _aad = _MAGIC + bytes((_FMT, _major, _minor)) + b'|' + _rel

    for _ in range(_count):
        if _pos + 2 > len(_raw):
            _fail()
        _vmaj = _raw[_pos]
        _vmin = _raw[_pos + 1]
        _pos += 2

        _salt = _raw[_pos:_pos + 16]
        _nonce = _raw[_pos + 16:_pos + 28]
        _pos += 28

        if _pos + 4 > len(_raw):
            _fail()
        _clen = _st.unpack_from('<I', _raw, _pos)[0]
        _pos += 4

        _ct = _raw[_pos:_pos + _clen]
        _pos += _clen
        _tag = _raw[_pos:_pos + 32]
        _pos += 32

        if len(_ct) != _clen or len(_tag) != 32:
            _fail()
        if _vmaj != _major or _vmin != _minor:
            continue

        _keys = _hkdf(_salt, b'fenix/' + _rel + b'/' + _ver, 64)
        _mac = _hm.new(_keys[32:], _aad + _ct, _hl.sha256).digest()
        if not _hm.compare_digest(_mac, _tag):
            _fail()

        _stream = _hl.shake_256(b'TFX1' + _keys[:32] + _nonce).digest(_clen)
        return _zl.decompress(_unxor(_ct, _stream))

    _fail()


def _f(_name, _file):
    _guard()

    _abs = _os.path.abspath(_file)
    _root = _os.path.dirname(_os.path.abspath(__file__))
    try:
        _rel = _os.path.relpath(_abs, _root).replace('\\', '/').encode('utf-8')
    except ValueError:
        _fail()

    _major, _minor = _sys.version_info[:2]
    _raw = _read(_os.path.splitext(_abs)[0] + '.fbc')

    try:
        _code = _ms.loads(_payload(_raw, _rel, _major, _minor))
    except Exception:
        _fail()

    if type(_code) is not _ty.CodeType:
        _fail()

    _mod = _sys.modules.get(_name)
    if _mod is not None:
        _glob = _mod.__dict__
    else:
        _glob = _sys._getframe(1).f_globals

    _ty.FunctionType(_code, _glob)()
