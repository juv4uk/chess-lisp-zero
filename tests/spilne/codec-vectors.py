#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-VOLNOSTI
# Повторно використано з juv4uk/ecosystem/scripts/spilne/codec-vectors.py; коміт bb5880d44f8fa56f2fed148da9891d65cfd2971f
"""Спільні проби Base64 і шістнадцяткового: перевірка файлів проб мовою Python.

    python3 codec-vectors.py [тека з пробами]

Читає codec-vectors.tsv (назва, вхід у hex, base64, base64url, hex-великі) і
codec-bad.tsv (назва, вид, значення, чому). Кодувальники тут власні, не з
бібліотеки: так проба перевіряє і бібліотеку, і себе. Код виходу 1, якщо хоч
щось не збіглося. Ті самі файли перевіряє друга мова - codec-vectors.mjs.
"""
import os
import sys

STD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
URL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"


def encode(data, alphabet, pad):
    out = []
    for i in range(0, len(data), 3):
        chunk = data[i:i + 3]
        n = len(chunk)
        bits = int.from_bytes(chunk + b"\x00" * (3 - n), "big")
        keep = {1: 2, 2: 3, 3: 4}[n]
        chars = [alphabet[(bits >> shift) & 63] for shift in (18, 12, 6, 0)][:keep]
        if pad and n < 3:
            chars += ["="] * (4 - keep)
        out.extend(chars)
    return "".join(out)


def decode(text, alphabet, pad):
    if pad:
        if len(text) % 4:
            raise ValueError("довжина не кратна чотирьом")
    elif len(text) % 4 == 1:
        raise ValueError("довжина 1 за модулем 4")
    body = text.rstrip("=") if pad else text
    if pad and "=" in body:
        raise ValueError("'=' лише в кінці")
    if pad and len(text) - len(body) > 2:
        raise ValueError("зайве '='")
    for ch in body:
        if ch not in alphabet:
            raise ValueError(f"символ {ch!r} поза абеткою")
    out = bytearray()
    for i in range(0, len(body), 4):
        chunk = body[i:i + 4]
        bits = 0
        for ch in chunk:
            bits = (bits << 6) | alphabet.index(ch)
        bits <<= 6 * (4 - len(chunk))
        full = bits.to_bytes(3, "big")
        out += full[:len(chunk) - 1]
    if encode(bytes(out), alphabet, pad) != text:
        raise ValueError("неканонічне: молодші біти не нулі")
    return bytes(out)


def decode_hex(text):
    if len(text) % 2:
        raise ValueError("непарна довжина")
    for ch in text:
        if ch not in "0123456789abcdefABCDEF":
            raise ValueError(f"літера {ch!r} поза hex-абеткою")
    return bytes.fromhex(text)


def read_tsv(path, columns):
    rows = []
    with open(path, encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != columns:
                raise ValueError(f"{os.path.basename(path)} рядок {number}: треба {columns} стовпців через табуляцію, а маємо {len(parts)}")
            rows.append((number, parts))
    return rows


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    good = read_tsv(os.path.join(folder, "codec-vectors.tsv"), 5)
    bad = read_tsv(os.path.join(folder, "codec-bad.tsv"), 4)
    wrong = 0

    for number, (name, data_hex, b64, b64u, upper) in good:
        data = decode_hex(data_hex)
        if data.hex() != data_hex:
            print(f"НІ  рядок {number} «{name}»: вхід не малий hex: {data_hex}")
            wrong += 1
        got = (encode(data, STD, True), encode(data, URL, False), data.hex().upper())
        for label, value, want in zip(("base64", "base64url", "hex-великі"), got, (b64, b64u, upper)):
            if value != want:
                print(f"НІ  рядок {number} «{name}»: {label} {value}, а у файлі {want}")
                wrong += 1
        if decode(b64, STD, True) != data:
            print(f"НІ  рядок {number} «{name}»: base64 не вертається у вхід")
            wrong += 1
        if decode(b64u, URL, False) != data:
            print(f"НІ  рядок {number} «{name}»: base64url не вертається у вхід")
            wrong += 1
        if decode_hex(upper) != data:
            print(f"НІ  рядок {number} «{name}»: hex-великі не вертаються у вхід")
            wrong += 1

    for number, (name, kind, value, _why) in bad:
        try:
            if kind == "hex":
                decode_hex(value)
            elif kind == "base64":
                decode(value, STD, True)
            elif kind == "base64url":
                decode(value, URL, False)
            else:
                print(f"НІ  хибний рядок {number} «{name}»: невідомий вид {kind}")
                wrong += 1
                continue
        except ValueError:
            continue
        print(f"НІ  хибний рядок {number} «{name}»: прийнято {value!r}, а мав бути відхилений")
        wrong += 1

    print(f"Python: перевірено {len(good)} добрих проб і {len(bad)} хибних, розбіжностей {wrong}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
