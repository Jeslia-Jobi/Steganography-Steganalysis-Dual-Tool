from __future__ import annotations

import json

import numpy as np

from security import generate_salt, keystream, password_hash, xor_bytes
from utils import bytes_to_binary


MAGIC = b"STEG"
HEADER_SIZE = 4 + 4 + 16 + 32


def calculate_capacity(image: np.ndarray) -> dict:
    total_channels = int(image.size)
    usable_bits = total_channels
    usable_bytes = usable_bits // 8
    return {
        "total_channels": total_channels,
        "usable_bits": usable_bits,
        "usable_bytes": usable_bytes,
    }


def _build_payload(message: str, password: str) -> tuple[bytes, dict]:
    message_bytes = message.encode("utf-8")
    salt = generate_salt()
    encrypted = xor_bytes(message_bytes, keystream(password, salt, len(message_bytes)))
    header = MAGIC + len(message_bytes).to_bytes(4, "big") + salt + password_hash(password, salt)
    return header + encrypted, {
        "message_bytes": len(message_bytes),
        "salt_hex": salt.hex(),
    }


def embed_data(image: np.ndarray, message: str, password: str) -> tuple[np.ndarray, dict]:
    if not password:
        raise ValueError("Password is required for secure embedding.")
    if not message:
        raise ValueError("Message is empty.")

    payload, meta = _build_payload(message, password)
    binary = bytes_to_binary(payload)
    flat = image.flatten().copy()

    if len(binary) > flat.size:
        capacity = calculate_capacity(image)
        raise ValueError(
            f"Message is too large for this image. Capacity: {capacity['usable_bytes']} bytes."
        )

    for index, bit in enumerate(binary):
        flat[index] = np.uint8((int(flat[index]) & 0xFE) | int(bit))

    stego_image = flat.reshape(image.shape)
    capacity = calculate_capacity(image)
    metadata = {
        "capacity": capacity,
        "embedded_bytes": len(payload),
        "message_characters": len(message),
        "header_bytes": HEADER_SIZE,
        "payload_preview": json.dumps(meta),
    }
    return stego_image, metadata
