#!/usr/bin/env python3
"""Спільні проби через власний код шахів: SHA-256 і Base64 із training/checksums.py.

Раніше tests/spilne/* перевіряли самі себе: власні копії SHA-256 і Base64
усередині проб. Тепер ці самі таблиці проганяються через код, яким
користується training/replay.py, тож зіпсований код шахів робить пробу
червоною.

Запуск: python3 tests/test_spilne_vectors.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from training.checksums import decode_b64, encode_b64, sha256_hex  # noqa: E402

SPILNE = ROOT / "tests" / "spilne"


def rows(path: Path) -> list[list[str]]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        out.append(line.split("\t"))
    return out


def check_hash_vectors() -> int:
    checked = 0
    for name, hex_input, _crc32, sha256 in rows(SPILNE / "hash-vectors.tsv"):
        data = bytes.fromhex(hex_input)
        got = sha256_hex(data)
        if got != sha256:
            raise AssertionError(f"sha256 {name}: чекали {sha256}, маємо {got}")
        checked += 1
    return checked


def check_codec_vectors() -> int:
    checked = 0
    for name, hex_input, base64_expected, _base64url, _hex_upper in rows(SPILNE / "codec-vectors.tsv"):
        data = bytes.fromhex(hex_input)
        got = encode_b64(data)
        if got != base64_expected:
            raise AssertionError(f"base64 {name}: чекали {base64_expected!r}, маємо {got!r}")
        back = decode_b64(base64_expected)
        if back != data:
            raise AssertionError(f"base64 назад {name}: чекали {data.hex()}, маємо {back.hex()}")
        checked += 1
    return checked


def check_bad_codec() -> int:
    checked = 0
    for name, kind, value, _why in rows(SPILNE / "codec-bad.tsv"):
        if kind != "base64":
            continue
        if value == "":
            continue
        try:
            decode_b64(value)
        except ValueError:
            checked += 1
            continue
        raise AssertionError(f"хибний base64 {name}: {value!r} прийнято")
    return checked


def main() -> int:
    hashes = check_hash_vectors()
    codecs = check_codec_vectors()
    bad = check_bad_codec()
    print(f"SPILNE-VECTORS-PASS: sha256 {hashes}, base64 {codecs}, хибних {bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
