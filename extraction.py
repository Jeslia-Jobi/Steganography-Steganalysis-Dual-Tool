from __future__ import annotations

import numpy as np

from security import keystream, password_hash, xor_bytes
from steganography import HEADER_SIZE, MAGIC
from utils import binary_to_bytes


def _extract_bytes(image: np.ndarray, num_bytes: int) -> bytes:
    flat = image.flatten()
    required_bits = num_bytes * 8
    if required_bits > flat.size:
        raise ValueError("Image does not contain enough data for requested extraction.")

    binary = "".join(str(int(flat[index]) & 1) for index in range(required_bits))
    return binary_to_bytes(binary)


def extract_data(image: np.ndarray, password: str) -> tuple[str, dict]:
    if not password:
        raise ValueError("Password is required for extraction.")

    header = _extract_bytes(image, HEADER_SIZE)
    if header[:4] != MAGIC:
        raise ValueError("No structured hidden payload detected.")

    message_length = int.from_bytes(header[4:8], "big")
    salt = header[8:24]
    stored_hash = header[24:56]
    computed_hash = password_hash(password, salt)

    if stored_hash != computed_hash:
        raise ValueError("Password verification failed.")

    encrypted_payload = _extract_bytes(image, HEADER_SIZE + message_length)[HEADER_SIZE:]
    plaintext = xor_bytes(encrypted_payload, keystream(password, salt, message_length))
    message = plaintext.decode("utf-8")

    return message, {
        "message_bytes": message_length,
        "header_bytes": HEADER_SIZE,
        "password_verified": True,
    }
