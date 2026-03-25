from __future__ import annotations

import hashlib
import os


def generate_salt(length: int = 16) -> bytes:
    return os.urandom(length)


def password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.sha256(salt + password.encode("utf-8")).digest()


def keystream(password: str, salt: bytes, length: int) -> bytes:
    if length <= 0:
        return b""

    stream = bytearray()
    counter = 0
    seed = salt + password.encode("utf-8")

    while len(stream) < length:
        block = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
        stream.extend(block)
        counter += 1

    return bytes(stream[:length])


def xor_bytes(payload: bytes, key: bytes) -> bytes:
    return bytes(value ^ key[index] for index, value in enumerate(payload))
