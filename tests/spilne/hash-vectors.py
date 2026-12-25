#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
# Повторно використано з juv4uk/ecosystem/scripts/spilne/hash-vectors.py; коміт e50eb05c2b8ff72f389bde311575bbf317779fa7
"""Спільні проби CRC32 і SHA-256: перевірка файла проб мовою Python.

    python3 hash-vectors.py [шлях до hash-vectors.tsv]

Читає hash-vectors.tsv (назва, вхід у hex, crc32, sha256) і для кожного рядка
рахує відповідь сам: zlib.crc32 і hashlib.sha256. Код виходу 1, якщо хоч один
рядок не збігся. Той самий файл перевіряє друга мова - hash-vectors.mjs.
"""
import hashlib
import os
import sys
import zlib


def read_vectors(path):
    rows = []
    with open(path, encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 4:
                raise ValueError(f"рядок {number}: треба 4 стовпці через табуляцію, а маємо {len(parts)}")
            name, data_hex, crc, sha = parts
            rows.append((number, name, bytes.fromhex(data_hex), crc, sha))
    return rows


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "hash-vectors.tsv")
    rows = read_vectors(path)
    bad = 0
    for number, name, data, crc, sha in rows:
        got_crc = f"{zlib.crc32(data) & 0xFFFFFFFF:08x}"
        got_sha = hashlib.sha256(data).hexdigest()
        if got_crc != crc:
            print(f"НІ  рядок {number} «{name}»: crc32 {got_crc}, а у файлі {crc}")
            bad += 1
        if got_sha != sha:
            print(f"НІ  рядок {number} «{name}»: sha256 {got_sha}, а у файлі {sha}")
            bad += 1
    print(f"Python: перевірено {len(rows)} проб, розбіжностей {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
