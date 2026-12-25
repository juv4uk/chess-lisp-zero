"""Контрольні суми й Base64 для журналу навчання — одним місцем.

Винесено з training/replay.py, щоб спільні проби перевіряли саме цей код,
а не власні копії. Модуль без torch: його можна запускати будь-де.
"""

from __future__ import annotations

import base64
import hashlib


def sha256_hex(data: bytes) -> str:
    """SHA-256 у малих hex-літерах (FIPS 180-4)."""
    return hashlib.sha256(data).hexdigest()


def encode_b64(data: bytes) -> str:
    """Base64 за RFC 4648, розділ 4: абетка A-Za-z0-9+/ із вирівнюванням '='."""
    return base64.b64encode(data).decode("ascii")


def decode_b64(text: str) -> bytes:
    """Строгий розбір Base64: будь-який хибний вхід — ValueError.

    Сама лише перевірка validate=True пропускає неканонічні молодші біти
    («YR==» і «YQ==» дають той самий байт), тому звіряємо зі зворотним
    кодуванням.
    """
    raw = base64.b64decode(text, validate=True)
    if encode_b64(raw) != text:
        raise ValueError("неканонічний base64: молодші біти не нулі")
    return raw
